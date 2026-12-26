import os
import subprocess
import tempfile
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


class FishConfigTests(unittest.TestCase):
    def test_starship_is_sourced_only_if_installed_and_interactive(self):
        config = ROOT / "config/fish/conf.d/90-interactive-init.fish"
        for installed in (False, True):
            with tempfile.TemporaryDirectory() as home:
                if installed:
                    binary = Path(home) / "starship"
                    binary.write_text('#!/bin/sh\necho "echo starship $*"\n')
                    binary.chmod(0o755)
                for interactive in (False, True):
                    with self.subTest(installed=installed, interactive=interactive):
                        result = subprocess.run(
                            ["fish", "--no-config", "-ic" if interactive else "-c",
                             'set -gx PATH "$HOME"; source "$argv[1]"', "--", str(config)],
                            env={"HOME": home, "TERM": "xterm"}, capture_output=True, text=True,
                        )
                        self.assertEqual(result.returncode, 0, result.stderr)
                        self.assertNotIn("starship", result.stderr)
                        self.assertEqual(result.stdout, "starship init fish\n" if installed and interactive else "")

    def test_codex_forwards_arguments_without_injecting_a_profile_or_catalog(self):
        wrapper = ROOT / "config/fish/functions/codex.fish"
        with tempfile.TemporaryDirectory() as home:
            binary = Path(home) / "codex"
            binary.write_text('#!/bin/sh\nprintf "%s\\n" "$@"\n')
            binary.chmod(0o755)
            # A leftover profile must not change argument forwarding.
            legacy = Path(home) / ".codex/ollama-launch.config.toml"
            legacy.parent.mkdir()
            legacy.write_text('model = "gpt-oss:120b"\n')
            ollama = ["exec", "--oss", "--local-provider=ollama", "--model=gpt-oss:120b"]
            for interactive, args in (
                (True, ["--version"]),
                (True, ["exec", "--profile", "deep", "-m", "gpt-5.4", "a b *", ""]),
                (True, ["exec", "--oss", "--local-provider", "ollama", "-m", "gpt-oss:120b", "-C", "."]),
                (True, [*ollama, "-c", "model_catalog_json=/tmp/catalog.json", "prompt"]),
                (True, [*ollama, "--config=model_catalog_json=/tmp/catalog.json", "prompt"]),
                (True, ["--profile", "ollama-coding", "-C", "."]),
                (True, ["--profile", "ollama-fast", "-C", "."]),
                (True, ["--profile", "ollama-research", "-C", "."]),
                (True, ["--profile", "ollama-coding", "-m", "gpt-oss:120b", "-C", "."]),
                (False, ["exec", "--profile", "ollama-coding", "-m", "custom-local-model", "prompt"]),
            ):
                with self.subTest(interactive=interactive, args=args):
                    result = subprocess.run(
                        ["fish", "--no-config", "-ic" if interactive else "-c",
                         'source "$argv[1]"; or exit 1; codex $argv[2..]', "--", str(wrapper), *args],
                        env={"HOME": home, "PATH": home + os.pathsep + os.defpath, "TERM": "xterm"},
                        capture_output=True, text=True,
                    )
                    self.assertEqual(result.returncode, 0, result.stderr)
                    self.assertEqual(result.stdout.splitlines(), args)


if __name__ == "__main__":
    unittest.main()
