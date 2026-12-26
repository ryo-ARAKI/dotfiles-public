import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from dotfiles_installer.check_workflows import inspect_workflows


class CheckWorkflowsTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.home = self.root / "home"
        self.deployed = self.home / "plugins/ryo-workflows"
        self.cache = self.home / ".codex/plugins/cache/example/ryo-workflows/v1"
        self.market = self.home / ".agents/plugins/marketplace.json"
        self.market.parent.mkdir(parents=True)
        self.market.write_text(json.dumps({"name": "example", "plugins": [{
            "name": "ryo-workflows",
            "source": {"source": "local", "path": "./plugins/ryo-workflows"},
        }]}))
        self.config = self.home / ".codex/config.toml"
        self.config.parent.mkdir()
        self.config.write_text('[plugins."ryo-workflows@example"]\nenabled = true\n')
        self.base = self.layer("base", ["README.md", ".codex-plugin/plugin.json",
                                        "skills/j/SKILL.md", "skills/r/SKILL.md",
                                        "skills/r/references/table.md"])
        self.private = self.layer("private", ["README.md", ".codex-plugin/plugin.json"])
        for root in (self.base, self.private):
            shutil.copytree(root / "config/codex/plugins/ryo-workflows", self.deployed, dirs_exist_ok=True)
        shutil.copytree(self.deployed, self.cache)

    def layer(self, name, paths):
        root = self.root / name
        (root / "manifest").mkdir(parents=True)
        rows = []
        for path in paths:
            src = f"config/codex/plugins/ryo-workflows/{path}"
            (root / src).parent.mkdir(parents=True, exist_ok=True)
            (root / src).write_text(name + path)
            rows.append(f"{src}\t~/plugins/ryo-workflows/{path}\t0644\tlocal\n")
        (root / f"manifest/{name}.tsv").write_text("".join(rows))
        return root

    def check(self):
        return inspect_workflows(self.base, self.home, self.private)

    def test_overrides_and_equal_counts_with_different_paths(self):
        good = self.check()
        self.assertTrue(good["ok"])
        self.assertEqual(good["owners"], {"README.md": "private", ".codex-plugin/plugin.json": "private"})
        for tree in (self.deployed, self.cache):
            (tree / "skills/j/SKILL.md").rename(tree / "retired")
            for path in ("skills/r/SKILL.md", "skills/r/references/table.md"):
                (tree / path).write_text("local edit")
        report = self.check()
        self.assertFalse(report["ok"])
        self.assertEqual(report["deployment"], dict(same=2, missing=["skills/j/SKILL.md"],
                         extra=["retired"], different=["skills/r/SKILL.md", "skills/r/references/table.md"]))
        self.assertEqual(report["cache"]["same"], 5)
        self.assertEqual((self.deployed / "retired").read_text(), "baseskills/j/SKILL.md")
        self.assertNotIn("local edit", json.dumps(report))

    def test_manifest_errors_survive_private_override_and_cache_is_independent(self):
        base = self.base / "config/codex/plugins/ryo-workflows"
        (base / "README.md").rename(base / "unlisted")
        (self.cache / "skills/r/SKILL.md").write_text("previous")
        report = self.check()
        self.assertFalse(report["ok"])
        self.assertEqual(report["manifest"]["base"]["extra"], ["unlisted"])
        self.assertEqual(report["manifest"]["base"]["missing"], ["README.md"])
        self.assertEqual(report["deployment"]["same"], 5)
        self.assertEqual(report["cache"]["different"], ["skills/r/SKILL.md"])

    def test_ambiguous_disabled_and_unregistered_caches_never_pass(self):
        (self.cache.parent / "v2").mkdir()
        report = self.check()
        self.assertFalse(report["ok"])
        self.assertEqual(report["candidates"], ["v1", "v2"])
        self.assertIsNone(report["cache"])
        self.config.write_text("")
        self.assertIn("disabled", self.check()["unverified"])
        self.market.unlink()
        self.assertIn("registration", self.check()["unverified"])

    def test_links_and_special_files_are_not_payloads(self):
        (self.deployed / "outside").symlink_to(self.root, target_is_directory=True)
        (self.cache / "link").symlink_to(self.config)
        os.mkfifo(self.deployed / "fifo")
        report = self.check()
        self.assertFalse(report["ok"])
        self.assertEqual(sorted(report["skipped"]["deployment"]), ["fifo", "outside"])
        self.assertEqual(report["skipped"]["cache"], ["link"])
        self.assertTrue((self.deployed / "outside").is_symlink())

    def test_sibling_checkout_and_linked_cache_parent(self):
        sibling = self.base / ".." / "private"
        self.assertTrue(inspect_workflows(self.base, self.home, sibling)["ok"])
        parent = self.cache.parent
        real = self.root / "other"
        parent.rename(real)
        parent.symlink_to(real, target_is_directory=True)
        report = self.check()
        self.assertFalse(report["ok"])
        self.assertIsNone(report["cache"])
        self.assertEqual(report["deployment"]["same"], 5)

    def test_unregistered_and_missing_cache_keep_source_evidence(self):
        self.cache.rename(self.root / "unused")
        report = self.check()
        self.assertEqual(report["candidates"], [])
        self.assertIsNone(report["cache"])
        self.market.write_text('{"name": "example", "plugins": []}')
        report = self.check()
        self.assertFalse(report["ok"])
        self.assertIn("registration", report["unverified"])
        self.assertEqual(report["manifest"]["private"]["same"], 2)

    def test_cli_reports_unverified_without_leaking_config_or_assuming_a_cache(self):
        self.config.write_text('secret = "do not print"\nbroken =')
        result = subprocess.run([sys.executable, "-B", "-m", "dotfiles_installer.check_workflows",
                                 "--home", str(self.home)], cwd=Path(__file__).resolve().parents[1],
                                text=True, capture_output=True, timeout=15)
        self.assertNotEqual(result.returncode, 0)
        self.assertNotIn("do not print", result.stdout + result.stderr)
        report = json.loads(result.stdout)
        self.assertIsNone(report["cache"])
        self.assertEqual(report["owners"]["README.md"], "base")
        self.assertEqual(report["manifest"]["base"]["extra"], [])
