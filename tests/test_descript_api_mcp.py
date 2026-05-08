from __future__ import annotations

import os
import sys
import tempfile
import unittest
from pathlib import Path


PLUGIN_ROOT = Path(__file__).resolve().parents[1] / "plugins" / "descript"
SCRIPTS_DIR = PLUGIN_ROOT / "scripts"
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

from descript_mcp_probe import McpBridgeProbe  # noqa: E402

EXPECTED_TOOLS = {
    "draft_underlord_prompt",
    "import_media_url",
    "import_local_file",
    "run_underlord_prompt",
    "remove_filler_words",
    "apply_studio_sound",
    "publish_project_simple",
    "wait_for_job",
    "summarize_recent_jobs",
    "import_project_media",
    "prompt_project_agent",
    "publish_project",
    "list_jobs",
    "get_job",
    "list_projects",
    "get_project",
    "cancel_job",
    "get_api_status",
    "get_published_project",
    "create_import_url",
    "raw_api_request",
}


class DescriptApiMcpTest(unittest.TestCase):
    def test_bridge_initializes_and_lists_documented_tools(self) -> None:
        with McpBridgeProbe(
            plugin_root=PLUGIN_ROOT,
            client_name="unittest",
            client_version="1.0.0",
        ) as probe:
            server_info = probe.expect_server_info("descript-api-bridge")
            self.assertEqual(server_info["name"], "descript-api-bridge")
            tools = probe.list_tools()
            tool_names = {tool["name"] for tool in tools}
            self.assertTrue(EXPECTED_TOOLS.issubset(tool_names))
            for tool in tools:
                annotations = tool.get("annotations", {})
                self.assertIsInstance(annotations.get("readOnlyHint"), bool)
                self.assertIsInstance(annotations.get("openWorldHint"), bool)
                self.assertIsInstance(annotations.get("destructiveHint"), bool)

    def test_bridge_returns_helpful_error_when_no_token_is_configured(self) -> None:
        with tempfile.TemporaryDirectory() as temp_home:
            env = os.environ.copy()
            env.pop("DESCRIPT_API_TOKEN", None)
            env.pop("DESCRIPT_API_TOKEN_FILE", None)
            env["HOME"] = temp_home

            with McpBridgeProbe(
                plugin_root=PLUGIN_ROOT,
                env=env,
                client_name="unittest",
                client_version="1.0.0",
            ) as probe:
                result = probe.call_tool("list_jobs", {"limit": 1})
                self.assertTrue(result["isError"])
                self.assertIn("`list_jobs` requires a Descript API token", result["content"][0]["text"])
                self.assertIn("descript_official", result["content"][0]["text"])


if __name__ == "__main__":
    unittest.main()
