from __future__ import annotations

import json
import os
import select
import subprocess
import tempfile
import unittest
from pathlib import Path


PLUGIN_ROOT = Path(__file__).resolve().parents[1] / "plugins" / "descript"
BRIDGE_SCRIPT = PLUGIN_ROOT / "scripts" / "descript_api_mcp.py"
EXPECTED_TOOLS = {
    "import_media_url",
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
    "cancel_job",
    "get_api_status",
    "get_published_project",
    "create_import_url",
    "raw_api_request",
}


def _write_message(stream, message: dict) -> None:
    body = json.dumps(message).encode("utf-8")
    stream.write(f"Content-Length: {len(body)}\r\n\r\n".encode("utf-8"))
    stream.write(body)
    stream.flush()


def _read_message(stream, timeout_seconds: float = 5.0) -> dict:
    ready, _, _ = select.select([stream], [], [], timeout_seconds)
    if not ready:
        raise AssertionError("Timed out waiting for MCP response")

    headers = {}
    while True:
        line = stream.readline()
        if not line:
            raise AssertionError("Bridge closed before sending a response")
        if line in (b"\r\n", b"\n"):
            break
        key, _, value = line.decode("utf-8").partition(":")
        headers[key.strip().lower()] = value.strip()

    content_length = int(headers["content-length"])
    payload = stream.read(content_length)
    return json.loads(payload.decode("utf-8"))


class DescriptApiMcpTest(unittest.TestCase):
    def test_bridge_initializes_and_lists_documented_tools(self) -> None:
        process = subprocess.Popen(
            ["python3", "-u", str(BRIDGE_SCRIPT)],
            cwd=PLUGIN_ROOT,
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
        )

        try:
            assert process.stdin is not None
            assert process.stdout is not None

            _write_message(
                process.stdin,
                {
                    "jsonrpc": "2.0",
                    "id": 1,
                    "method": "initialize",
                    "params": {
                        "protocolVersion": "2025-03-26",
                        "capabilities": {},
                        "clientInfo": {"name": "unittest", "version": "1.0.0"},
                    },
                },
            )
            initialize_response = _read_message(process.stdout)
            self.assertEqual(initialize_response["id"], 1)
            self.assertIn("result", initialize_response)

            _write_message(
                process.stdin,
                {
                    "jsonrpc": "2.0",
                    "method": "notifications/initialized",
                    "params": {},
                },
            )
            _write_message(
                process.stdin,
                {"jsonrpc": "2.0", "id": 2, "method": "tools/list", "params": {}},
            )
            tools_response = _read_message(process.stdout)
            self.assertEqual(tools_response["id"], 2)
            tool_names = {tool["name"] for tool in tools_response["result"]["tools"]}
            self.assertTrue(EXPECTED_TOOLS.issubset(tool_names))
        finally:
            if process.stdin is not None:
                process.stdin.close()
            if process.stdout is not None:
                process.stdout.close()
            if process.stderr is not None:
                process.stderr.close()
            process.terminate()
            process.wait(timeout=5)

    def test_bridge_returns_helpful_error_when_no_token_is_configured(self) -> None:
        with tempfile.TemporaryDirectory() as temp_home:
            env = os.environ.copy()
            env.pop("DESCRIPT_API_TOKEN", None)
            env.pop("DESCRIPT_API_TOKEN_FILE", None)
            env["HOME"] = temp_home

            process = subprocess.Popen(
                ["python3", "-u", str(BRIDGE_SCRIPT)],
                cwd=PLUGIN_ROOT,
                stdin=subprocess.PIPE,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                env=env,
            )

            try:
                assert process.stdin is not None
                assert process.stdout is not None

                _write_message(
                    process.stdin,
                    {
                        "jsonrpc": "2.0",
                        "id": 1,
                        "method": "initialize",
                        "params": {
                            "protocolVersion": "2025-03-26",
                            "capabilities": {},
                            "clientInfo": {"name": "unittest", "version": "1.0.0"},
                        },
                    },
                )
                _read_message(process.stdout)

                _write_message(
                    process.stdin,
                    {
                        "jsonrpc": "2.0",
                        "id": 2,
                        "method": "tools/call",
                        "params": {
                            "name": "list_jobs",
                            "arguments": {"limit": 1},
                        },
                    },
                )
                call_response = _read_message(process.stdout)
                result = call_response["result"]
                self.assertTrue(result["isError"])
                self.assertIn("No Descript API token", result["content"][0]["text"])
            finally:
                if process.stdin is not None:
                    process.stdin.close()
                if process.stdout is not None:
                    process.stdout.close()
                if process.stderr is not None:
                    process.stderr.close()
                process.terminate()
                process.wait(timeout=5)


if __name__ == "__main__":
    unittest.main()
