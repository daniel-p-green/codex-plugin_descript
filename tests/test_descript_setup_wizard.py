from __future__ import annotations

import json
import os
import stat
import subprocess
import tempfile
import unittest
from pathlib import Path


REPO_ROOT = Path(__file__).resolve().parents[1]
WIZARD_SCRIPT = REPO_ROOT / "plugins" / "descript" / "scripts" / "descript_setup_wizard.py"


class DescriptSetupWizardTest(unittest.TestCase):
    def test_status_mode_reports_missing_config(self) -> None:
        with tempfile.TemporaryDirectory() as temp_home:
            result = subprocess.run(
                ["python3", str(WIZARD_SCRIPT), "status"],
                cwd=REPO_ROOT,
                capture_output=True,
                text=True,
                env={**os.environ, "HOME": temp_home},
            )

            self.assertEqual(result.returncode, 0, result.stderr or result.stdout)
            self.assertIn("No token config found", result.stdout)

    def test_wizard_writes_token_config_without_live_test(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            config_path = Path(temp_dir) / "config.json"

            result = subprocess.run(
                [
                    "python3",
                    str(WIZARD_SCRIPT),
                    "--token",
                    "test-token-123",
                    "--no-test",
                    "--config-path",
                    str(config_path),
                ],
                cwd=REPO_ROOT,
                capture_output=True,
                text=True,
            )

            self.assertEqual(result.returncode, 0, result.stderr or result.stdout)
            self.assertTrue(config_path.exists())

            saved = json.loads(config_path.read_text(encoding="utf-8"))
            self.assertEqual(saved["api_token"], "test-token-123")

            if os.name == "posix":
                mode = stat.S_IMODE(config_path.stat().st_mode)
                self.assertEqual(mode, 0o600)

    def test_reset_mode_removes_existing_config(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            config_path = Path(temp_dir) / "config.json"
            config_path.write_text('{"api_token":"test-token"}\n', encoding="utf-8")

            result = subprocess.run(
                [
                    "python3",
                    str(WIZARD_SCRIPT),
                    "reset",
                    "--config-path",
                    str(config_path),
                    "--yes",
                ],
                cwd=REPO_ROOT,
                capture_output=True,
                text=True,
            )

            self.assertEqual(result.returncode, 0, result.stderr or result.stdout)
            self.assertFalse(config_path.exists())


if __name__ == "__main__":
    unittest.main()
