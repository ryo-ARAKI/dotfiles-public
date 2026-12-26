import io
import tempfile
import unittest
from importlib import machinery
from importlib import util
from pathlib import Path
from unittest.mock import patch

from dotfiles_installer.apply import apply_entry, plan_entry
from dotfiles_installer.manifest import ManifestEntry


def load_install_module() -> object:
    loader = machinery.SourceFileLoader("install_module", str(Path(__file__).resolve().parents[1] / "install"))
    spec = util.spec_from_loader(loader.name, loader)
    assert spec is not None and spec.loader is not None
    module = util.module_from_spec(spec)
    loader.exec_module(module)
    return module


class ApplyEntryTests(unittest.TestCase):
    def test_private_write_does_not_depend_on_source_after_planning(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            source = root / "source"
            target = root / "target"
            source.write_bytes(b"private content")
            entry = ManifestEntry("private", "source", str(target), "0600", "local")
            plan = plan_entry(entry, root)
            moved = source.rename(root / "moved")
            plan.apply(root / "backup")
            self.assertEqual(target.read_bytes(), moved.read_bytes())
            self.assertEqual(target.stat().st_mtime_ns, moved.stat().st_mtime_ns)
            self.assertEqual(target.stat().st_mode & 0o777, 0o600)

    def test_mode_is_restricted_even_if_final_permissions_cannot_be_set(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            for existing in (False, True):
                target = root / ("existing" if existing else "new")
                if existing:
                    target.write_bytes(b"public")
                    target.chmod(0o644)
                entry = ManifestEntry("private", "source", str(target), "0600", "local")
                plan = plan_entry(entry, root, content=b"private content")
                with patch.object(Path, "chmod", side_effect=OSError("fixture")):
                    with self.assertRaises(OSError):
                        plan.apply(root / "backup")
                self.assertEqual(target.read_bytes(), b"private content")
                self.assertEqual(target.stat().st_mode & 0o077, 0)

    def test_apply_entry_creates_backup_and_writes_target(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            source = root / "repo" / "home" / ".bashrc"
            target = root / "target" / ".bashrc"
            backup_root = root / "backup"
            source.parent.mkdir(parents=True)
            target.parent.mkdir(parents=True)
            source.write_text("new\n", encoding="utf-8")
            target.write_text("old\n", encoding="utf-8")

            entry = ManifestEntry("base", "home/.bashrc", str(target), "0644", "always")
            backup_path = apply_entry(entry, repo_root=source.parents[1], backup_root=backup_root)

            self.assertTrue(backup_path.exists())
            self.assertEqual(backup_path.read_text(encoding="utf-8"), "old\n")
            self.assertEqual(target.read_text(encoding="utf-8"), "new\n")
            self.assertEqual(target.stat().st_mode & 0o777, 0o644)

            source.write_text("next\n")
            with self.assertRaises(FileExistsError):
                apply_entry(entry, repo_root=source.parents[1], backup_root=backup_root)
            self.assertEqual(backup_path.read_text(), "old\n")
            self.assertEqual(target.read_text(), "new\n")


class InstallTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.base = self.root / "base"
        self.home = self.root / "home"
        self.home.mkdir()
        self.source = self.base / "home/.bashrc"
        self.target = self.home / ".bashrc"
        self.source.parent.mkdir(parents=True)
        self.source.write_text("new\n")
        self.manifest = self.base / "manifest/base.tsv"
        self.manifest.parent.mkdir()
        self.manifest.write_text("home/.bashrc\t~/.bashrc\t0644\talways\n")
        config = self.base / "config/codex/config.public.toml"
        config.parent.mkdir(parents=True)
        config.write_text('model = "gpt-5.4"\n')
        self.installer = load_install_module()
        self.installer.ROOT = self.base

    def install(self, *args, answers=(), expected=0):
        with (
            patch.dict("os.environ", HOME=str(self.home)),
            patch("sys.argv", ["install", *args]),
            patch("builtins.input", side_effect=answers) as prompt,
            patch("sys.stdout", new_callable=io.StringIO) as stdout,
            patch("sys.stderr", new_callable=io.StringIO) as stderr,
        ):
            status = self.installer.main()
        self.assertEqual(status, expected, stderr.getvalue())
        return stdout.getvalue(), stderr.getvalue(), prompt.call_count

    def test_install_reprompts_until_valid_response(self):
        self.target.write_text("old\n")
        _, _, prompts = self.install(answers=["maybe", "", "y", "y"])
        self.assertEqual(prompts, 4)
        self.assertEqual(self.target.read_text(), "new\n")

    def test_install_shows_new_file_diff_before_confirmation(self):
        self.source.write_text("new\nline\n")
        output, _, prompts = self.install(answers=["y", "y"])
        self.assertIn("New file: ~/.bashrc", output)
        self.assertIn("--- /dev/null", output)
        self.assertIn("+++ home/.bashrc", output)
        self.assertIn("applied: codex: config/codex/config.public.toml -> ~/.codex/config.toml", output)
        self.assertIn("Summary: applied=2 skipped=0 nochange=0 overridden=0", output)
        self.assertEqual(prompts, 2)
        self.assertEqual(self.target.read_text(), "new\nline\n")

    def test_mode_only_change_and_all_confirmation_cross_file_types(self):
        self.manifest.write_text("home/.bashrc\t~/.bashrc\t0600\talways\n")
        self.target.write_bytes(b"\xff")
        self.source.write_bytes(self.target.read_bytes())
        self.target.chmod(0o644)
        before = self.target.stat().st_mtime_ns
        output, _, prompts = self.install(answers=["a"])
        self.assertEqual(prompts, 1)
        self.assertIn("Mode change: 0644 -> 0600", output)
        self.assertEqual(self.target.stat().st_mode & 0o777, 0o600)
        self.assertEqual(self.target.stat().st_mtime_ns, before)
        self.assertEqual(self.target.read_bytes(), b"\xff")
        self.assertTrue((self.home / ".codex/config.toml").is_file())
        self.assertEqual(len(list((self.home / ".dotfiles-backup").rglob(".bashrc"))), 1)

    def test_confirmation_uses_previewed_bytes(self):
        def edit_source(prompt):
            self.source.write_text("edited\n")
            return "y"

        output, _, _ = self.install("--only", ".bashrc", answers=edit_source)
        self.assertIn("+new", output)
        self.assertEqual(self.target.read_text(), "new\n")

    def test_confirmation_rechecks_destination(self):
        for change in ("target", "mode"):
            with self.subTest(change=change):
                self.target.write_text("old\n")
                self.target.chmod(0o644)

                def edit_target(prompt):
                    if change == "mode":
                        self.target.chmod(0o600)
                    else:
                        self.target.write_text("edited\n")
                    return "y"

                _, error, _ = self.install("--only", ".bashrc", answers=edit_target, expected=1)
                self.assertIn("~/.bashrc", error)
                self.assertEqual(self.target.read_text(), "edited\n" if change == "target" else "old\n")
                self.assertEqual(self.target.stat().st_mode & 0o777, 0o600 if change == "mode" else 0o644)
                self.assertFalse((self.home / ".dotfiles-backup").exists())

    def test_install_uses_private_repo_root_for_private_entries(self):
        private = self.root / "private"
        (private / "manifest").mkdir(parents=True)
        (private / "manifest/private.tsv").write_text("home/.vimrc\t~/.vimrc\t0644\talways\n")
        (private / "home").mkdir()
        (private / "home/.vimrc").write_text("private\n")
        (self.base / "home/.vimrc").write_text("wrong\n")
        (private / "config/codex").mkdir(parents=True)
        (private / "config/codex/config.private.toml").write_text(
            '[projects."/tmp/private-project"]\ntrust_level = "trusted"\n')
        self.target.write_text("old base\n")
        (self.home / ".vimrc").write_text("old private\n")
        self.install("--yes", "--private", str(private))
        self.assertEqual(self.target.read_text(), "new\n")
        self.assertEqual((self.home / ".vimrc").read_text(), "private\n")

    def test_install_uses_host_repo_root_for_host_entries(self):
        hosts = self.root / "hosts"
        (hosts / "manifest").mkdir(parents=True)
        (hosts / "manifest/h200.tsv").write_bytes(self.manifest.read_bytes())
        (hosts / "home").mkdir()
        (hosts / "home/.bashrc").write_text("host\n")
        self.target.write_text("old\n")
        self.install("--yes", "--hosts", str(hosts), "--host-name", "h200")
        self.assertEqual(self.target.read_text(), "host\n")

    def test_codex_failure_reports_applied_pending_and_backup_targets_without_error_text(self):
        target_config = self.home / ".codex/config.toml"
        target_config.parent.mkdir()
        target_config.write_text('model = "old"\n')
        with patch.object(self.installer, "apply_codex_file", side_effect=OSError("synthetic-secret")):
            _, error, _ = self.install("--yes", expected=1)
        self.assertEqual(self.target.read_text(), "new\n")
        self.assertEqual(target_config.read_text(), 'model = "old"\n')
        self.assertIn("Previously applied targets: ~/.bashrc", error)
        self.assertIn("Codex targets not applied: ~/.codex/config.toml", error)
        self.assertIn("Backups:", error)
        self.assertNotIn("synthetic-secret", error)


if __name__ == "__main__":
    unittest.main()
