import tempfile
import unittest
from pathlib import Path

from dotfiles_installer.codex_agents import plan_codex_agents


class CodexAgentsTests(unittest.TestCase):
    def test_plan_includes_private_local_extra_only_for_local_context(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            private_root = root / "private"
            (private_root / "config" / "codex").mkdir(parents=True)

            common_text = "# Common\n\nShared rules.\n"
            local_text = "## Local\n\nLocal-only rules.\n"
            (private_root / "config" / "codex" / "AGENTS.common.md").write_text(common_text, encoding="utf-8")
            (private_root / "config" / "codex" / "AGENTS.local.extra.md").write_text(
                local_text,
                encoding="utf-8",
            )

            local_plan = plan_codex_agents(private_root, home_root=root / "home", context="local")
            remote_plan = plan_codex_agents(private_root, home_root=root / "home", context="remote")

            self.assertEqual(local_plan.content, f"{common_text}\n\n{local_text}")
            self.assertEqual(remote_plan.content, common_text)
            self.assertIn("AGENTS.local.extra.md", local_plan.source_label)
            self.assertNotIn("AGENTS.local.extra.md", remote_plan.source_label)

    def test_plan_raises_when_private_root_is_missing(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            with self.assertRaisesRegex(ValueError, "dotfiles-private"):
                plan_codex_agents(None, home_root=Path(tmp) / "home")

    def test_plan_raises_when_common_fragment_is_missing(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            private_root = Path(tmp) / "private"
            private_root.mkdir()

            with self.assertRaisesRegex(ValueError, "AGENTS.common.md"):
                plan_codex_agents(private_root, home_root=Path(tmp) / "home")


if __name__ == "__main__":
    unittest.main()
