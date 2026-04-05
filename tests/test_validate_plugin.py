from __future__ import annotations

import subprocess
import unittest
from pathlib import Path


REPO_ROOT = Path(__file__).resolve().parents[1]
VALIDATE_SCRIPT = REPO_ROOT / "plugins" / "descript" / "scripts" / "validate_plugin.py"


class ValidatePluginTest(unittest.TestCase):
    def test_static_validation_passes(self) -> None:
        result = subprocess.run(
            ["python3", str(VALIDATE_SCRIPT), "--static-only"],
            cwd=REPO_ROOT,
            capture_output=True,
            text=True,
        )

        self.assertEqual(result.returncode, 0, result.stderr or result.stdout)


if __name__ == "__main__":
    unittest.main()
