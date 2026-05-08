from __future__ import annotations

import os
import subprocess
import tempfile
import unittest
from pathlib import Path


REPO_ROOT = Path(__file__).resolve().parents[1]
LIVE_READ_SCRIPT = REPO_ROOT / "plugins" / "descript" / "scripts" / "descript_live_read_check.py"


class DescriptLiveReadCheckTest(unittest.TestCase):
    def test_live_read_check_reports_missing_token(self) -> None:
        with tempfile.TemporaryDirectory() as temp_home:
            env = os.environ.copy()
            env.pop("DESCRIPT_API_TOKEN", None)
            env.pop("DESCRIPT_API_TOKEN_FILE", None)
            env["HOME"] = temp_home

            result = subprocess.run(
                ["python3", str(LIVE_READ_SCRIPT)],
                cwd=REPO_ROOT,
                capture_output=True,
                text=True,
                env=env,
            )

            self.assertEqual(result.returncode, 1)
            self.assertIn("Live read check failed:", result.stderr)
            self.assertIn("requires a Descript API token", result.stderr)


if __name__ == "__main__":
    unittest.main()
