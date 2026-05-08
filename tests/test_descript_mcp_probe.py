from __future__ import annotations

import sys
import tempfile
import unittest
from pathlib import Path


REPO_ROOT = Path(__file__).resolve().parents[1]
SCRIPTS_DIR = REPO_ROOT / "plugins" / "descript" / "scripts"
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

from descript_mcp_probe import McpBridgeProbe, McpProbeError  # noqa: E402


class DescriptMcpProbeTest(unittest.TestCase):
    def test_probe_reports_early_close_during_initialize(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            fake_bridge = Path(temp_dir) / "fake_bridge.py"
            fake_bridge.write_text(
                "#!/usr/bin/env python3\n"
                "raise SystemExit(0)\n",
                encoding="utf-8",
            )

            with self.assertRaises(McpProbeError) as raised:
                with McpBridgeProbe(
                    plugin_root=Path(temp_dir),
                    bridge_script=fake_bridge,
                    timeout_seconds=0.25,
                ) as probe:
                    probe.expect_server_info()

            self.assertIn("closed before returning a response", str(raised.exception))


if __name__ == "__main__":
    unittest.main()
