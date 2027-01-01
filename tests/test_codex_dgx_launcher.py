import subprocess
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


class CodexDgxLauncherTests(unittest.TestCase):
    def test_local_launcher_replaces_the_legacy_abbreviation(self) -> None:
        launcher = ROOT / "config" / "fish" / "conf.d" / "95-codex-dgx.fish"

        result = subprocess.run(
            [
                "fish",
                "--no-config",
                "-ic",
                f'source "{launcher}"; or exit 1; '
                'if abbr --query codex-dgx; exit 2; end; '
                'functions --query codex-muse codex-flint dgx-connect dgx-disconnect dgx-models dgx-status dgx-muse-stop',
            ],
            capture_output=True,
            text=True,
            check=False,
        )

        self.assertEqual(result.returncode, 0, msg=result.stderr)


if __name__ == "__main__":
    unittest.main()
