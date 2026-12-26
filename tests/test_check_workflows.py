import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from dotfiles_installer.check_workflows import inspect_workflows


ROOT = Path(__file__).resolve().parents[1]
SOURCE = Path("config/codex/plugins/ryo-workflows")
DEPLOYED = Path("plugins/ryo-workflows")
CACHE = Path(".codex/plugins/cache/example/ryo-workflows/v1")
MARKET = Path(".agents/plugins/marketplace.json")
CONFIG = Path(".codex/config.toml")
MATCH = dict(same=5, missing=[], extra=[], different=[])


def prepare_home(home: Path, *sources: Path) -> None:
    market = home / MARKET
    market.parent.mkdir(parents=True)
    market.write_text(json.dumps({"name": "example", "plugins": [{
        "name": "ryo-workflows",
        "source": {"source": "local", "path": "./plugins/ryo-workflows"},
    }]}))
    config = home / CONFIG
    config.parent.mkdir()
    config.write_text('[plugins."ryo-workflows@example"]\nenabled = true\n')
    for source in sources:
        shutil.copytree(source, home / DEPLOYED, dirs_exist_ok=True)
    shutil.copytree(home / DEPLOYED, home / CACHE)


class CheckWorkflowsTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.home = self.root / "home"
        self.deployed = self.home / DEPLOYED
        self.cache = self.home / CACHE
        self.market = self.home / MARKET
        self.base = self.layer("base", ["README.md", ".codex-plugin/plugin.json",
                                        "skills/j/SKILL.md", "skills/r/SKILL.md",
                                        "skills/r/references/table.md"])
        self.private = self.layer("private", ["README.md", ".codex-plugin/plugin.json"])
        prepare_home(self.home, self.base / SOURCE, self.private / SOURCE)

    def layer(self, name, paths):
        root = self.root / name
        (root / "manifest").mkdir(parents=True)
        rows = []
        for path in paths:
            src = SOURCE / path
            (root / src).parent.mkdir(parents=True, exist_ok=True)
            (root / src).write_text(name + path)
            rows.append(f"{src}\t~/plugins/ryo-workflows/{path}\t0644\tlocal\n")
        (root / f"manifest/{name}.tsv").write_text("".join(rows))
        return root

    def check(self):
        return inspect_workflows(self.base, self.home, self.private)

    def test_private_overrides_from_sibling_checkout(self):
        sibling = self.base / ".." / "private"
        report = inspect_workflows(self.base, self.home, sibling)
        self.assertTrue(report["ok"])
        self.assertEqual(report["owners"], {"README.md": "private", ".codex-plugin/plugin.json": "private"})

    def test_equal_counts_with_different_paths(self):
        for tree in (self.deployed, self.cache):
            (tree / "skills/j/SKILL.md").rename(tree / "retired")
            for path in ("skills/r/SKILL.md", "skills/r/references/table.md"):
                (tree / path).write_text("local edit")
        report = self.check()
        self.assertFalse(report["ok"])
        self.assertEqual(report["deployment"], dict(same=2, missing=["skills/j/SKILL.md"],
                         extra=["retired"], different=["skills/r/SKILL.md", "skills/r/references/table.md"]))
        self.assertEqual(report["cache"], MATCH)
        self.assertEqual((self.deployed / "skills/r/SKILL.md").read_text(), "local edit")
        self.assertEqual((self.deployed / "retired").read_text(), "baseskills/j/SKILL.md")
        self.assertNotIn("local edit", json.dumps(report))

    def test_base_manifest_error_survives_private_override(self):
        base = self.base / SOURCE
        (base / "README.md").rename(base / "unlisted")
        report = self.check()
        self.assertEqual(report["manifest"]["base"]["extra"], ["unlisted"])
        self.assertEqual(report["manifest"]["base"]["missing"], ["README.md"])
        self.assertEqual(report["deployment"], MATCH)
        self.assertEqual(report["cache"], MATCH)
        self.assertFalse(report["ok"])

    def test_stale_cache_only(self):
        path = "skills/r/SKILL.md"
        (self.cache / path).write_text("previous")
        report = self.check()
        self.assertEqual(report["deployment"], MATCH)
        self.assertEqual(report["cache"], dict(same=4, missing=[], extra=[], different=[path]))
        self.assertFalse(report["ok"])

    def test_changed_reference_with_matching_cache(self):
        path = "skills/r/references/table.md"
        for tree in (self.deployed, self.cache):
            (tree / path).write_text("local edit")
        report = self.check()
        self.assertEqual(report["deployment"], dict(same=4, missing=[], extra=[], different=[path]))
        self.assertEqual(report["cache"], MATCH)
        self.assertFalse(report["ok"])

    def assert_unverified(self, reason):
        report = self.check()
        self.assertFalse(report["ok"])
        self.assertIsNone(report["cache"])
        self.assertIn(reason, report["unverified"])
        self.assertEqual(report["manifest"]["base"], MATCH)
        self.assertEqual(report["manifest"]["private"]["same"], 2)
        self.assertEqual(report["deployment"], MATCH)
        return report

    def test_ambiguous_cache(self):
        (self.cache.parent / "v2").mkdir()
        report = self.assert_unverified("no unique cache")
        self.assertEqual(report["candidates"], ["v1", "v2"])

    def test_missing_cache(self):
        self.cache.rename(self.root / "unused")
        report = self.assert_unverified("no unique cache")
        self.assertEqual(report["candidates"], [])

    def test_disabled_plugin(self):
        (self.home / CONFIG).write_text('[plugins."ryo-workflows@example"]\nenabled = false\n')
        self.assert_unverified("disabled")

    def test_missing_plugin_settings(self):
        (self.home / CONFIG).write_text("")
        self.assert_unverified("disabled")

    def test_missing_marketplace(self):
        self.market.unlink()
        self.assert_unverified("missing registration")

    def test_unregistered_plugin(self):
        self.market.write_text('{"name": "example", "plugins": []}')
        self.assert_unverified("registration")

    def test_links_and_special_files_are_not_payloads(self):
        (self.deployed / "outside").symlink_to(self.root, target_is_directory=True)
        (self.cache / "link").symlink_to(self.home / CONFIG)
        os.mkfifo(self.deployed / "fifo")
        report = self.check()
        self.assertFalse(report["ok"])
        self.assertEqual(sorted(report["skipped"]["deployment"]), ["fifo", "outside"])
        self.assertEqual(report["skipped"]["cache"], ["link"])
        self.assertTrue((self.deployed / "outside").is_symlink())

    def test_linked_cache_parent(self):
        parent = self.cache.parent
        real = self.root / "other"
        parent.rename(real)
        parent.symlink_to(real, target_is_directory=True)
        self.assert_unverified("unsafe")
        self.assertTrue(parent.is_symlink())


class CheckWorkflowsCliTests(unittest.TestCase):
    def test_public_deployment_then_invalid_config(self):
        with tempfile.TemporaryDirectory() as temporary:
            home = Path(temporary) / "home"
            empty = Path(temporary) / "empty"
            empty.mkdir()
            prepare_home(home, ROOT / SOURCE)

            def run_check():
                return subprocess.run(
                    [sys.executable, "-B", "-m", "dotfiles_installer.check_workflows", "--home", str(home)],
                    cwd=ROOT, env={**os.environ, "HOME": str(empty)}, text=True, capture_output=True, timeout=15,
                )

            result = run_check()
            self.assertEqual(result.returncode, 0, result.stderr)
            report = json.loads(result.stdout)
            self.assertTrue(report["ok"])
            self.assertEqual(report["owners"]["README.md"], "base")

            (home / CONFIG).write_text('secret = "do not print"\nbroken =')
            result = run_check()
            self.assertNotEqual(result.returncode, 0)
            self.assertNotIn("do not print", result.stdout + result.stderr)
            report = json.loads(result.stdout)
            self.assertFalse(report["ok"])
            self.assertIsNone(report["cache"])
            self.assertIn("config", report["unverified"])
