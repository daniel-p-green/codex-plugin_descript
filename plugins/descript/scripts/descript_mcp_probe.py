#!/usr/bin/env python3
from __future__ import annotations

import json
import select
import subprocess
from pathlib import Path
from typing import Any


PROTOCOL_VERSION = "2025-03-26"
PLUGIN_ROOT = Path(__file__).resolve().parents[1]
DEFAULT_BRIDGE_SCRIPT = PLUGIN_ROOT / "scripts" / "descript_api_mcp.py"
DEFAULT_TIMEOUT_SECONDS = 5.0


class McpProbeError(RuntimeError):
    pass


class McpBridgeProbe:
    def __init__(
        self,
        *,
        plugin_root: Path | None = None,
        bridge_script: Path | None = None,
        env: dict[str, str] | None = None,
        client_name: str = "descript_mcp_probe",
        client_version: str = "1.0.0",
        timeout_seconds: float = DEFAULT_TIMEOUT_SECONDS,
    ) -> None:
        self.plugin_root = plugin_root or PLUGIN_ROOT
        self.bridge_script = bridge_script or DEFAULT_BRIDGE_SCRIPT
        self.env = env
        self.client_name = client_name
        self.client_version = client_version
        self.timeout_seconds = timeout_seconds
        self.process: subprocess.Popen[bytes] | None = None
        self._next_id = 1
        self.initialize_response: dict[str, Any] | None = None

    def __enter__(self) -> McpBridgeProbe:
        self.start()
        return self

    def __exit__(self, exc_type, exc, tb) -> None:
        self.close()

    def start(self) -> dict[str, Any]:
        if self.process is not None:
            return self.initialize_response or {}

        try:
            self.process = subprocess.Popen(
                ["python3", "-u", str(self.bridge_script)],
                cwd=self.plugin_root,
                stdin=subprocess.PIPE,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                env=self.env,
            )

            message_id = self._next_message_id()
            self._write_message(
                {
                    "jsonrpc": "2.0",
                    "id": message_id,
                    "method": "initialize",
                    "params": {
                        "protocolVersion": PROTOCOL_VERSION,
                        "capabilities": {},
                        "clientInfo": {"name": self.client_name, "version": self.client_version},
                    },
                }
            )
            self.initialize_response = self._read_message()
            if self.initialize_response.get("id") != message_id:
                raise McpProbeError(
                    f"Unexpected MCP response id for initialize: {self.initialize_response.get('id')}"
                )
            self._notify("notifications/initialized", {})
            return self.initialize_response
        except Exception:
            self.close()
            raise

    def expect_server_info(self, expected_name: str = "descript-api-bridge") -> dict[str, Any]:
        response = self.start()
        server_info = response.get("result", {}).get("serverInfo", {})
        if server_info.get("name") != expected_name:
            raise McpProbeError(f"Bridge initialize response is missing {expected_name} serverInfo")
        return server_info

    def list_tools(self) -> list[dict[str, Any]]:
        response = self._request("tools/list", {})
        tools = response.get("result", {}).get("tools", [])
        if not isinstance(tools, list):
            raise McpProbeError("Bridge tools/list did not return a tools array")
        return tools

    def call_tool(self, name: str, arguments: dict[str, Any] | None = None) -> dict[str, Any]:
        response = self._request(
            "tools/call",
            {"name": name, "arguments": arguments or {}},
        )
        result = response.get("result")
        if not isinstance(result, dict):
            raise McpProbeError(f"Bridge tools/call for {name} did not return a result object")
        return result

    def close(self) -> None:
        if self.process is None:
            return
        process = self.process
        self.process = None
        for stream_name in ("stdin", "stdout", "stderr"):
            stream = getattr(process, stream_name)
            if stream is not None and not stream.closed:
                stream.close()
        if process.poll() is None:
            process.terminate()
        process.wait(timeout=5)

    def _request(self, method: str, params: dict[str, Any]) -> dict[str, Any]:
        if self.process is None:
            self.start()
        message_id = self._next_message_id()
        self._write_message(
            {
                "jsonrpc": "2.0",
                "id": message_id,
                "method": method,
                "params": params,
            }
        )
        response = self._read_message()
        if response.get("id") != message_id:
            raise McpProbeError(f"Unexpected MCP response id for {method}: {response.get('id')}")
        return response

    def _notify(self, method: str, params: dict[str, Any]) -> None:
        if self.process is None:
            self.start()
        self._write_message({"jsonrpc": "2.0", "method": method, "params": params})

    def _next_message_id(self) -> int:
        message_id = self._next_id
        self._next_id += 1
        return message_id

    def _write_message(self, message: dict[str, Any]) -> None:
        if self.process is None or self.process.stdin is None:
            raise McpProbeError("MCP bridge stdin is unavailable")
        body = json.dumps(message).encode("utf-8")
        self.process.stdin.write(f"Content-Length: {len(body)}\r\n\r\n".encode("utf-8"))
        self.process.stdin.write(body)
        self.process.stdin.flush()

    def _read_message(self) -> dict[str, Any]:
        if self.process is None or self.process.stdout is None:
            raise McpProbeError("MCP bridge stdout is unavailable")

        ready, _, _ = select.select([self.process.stdout], [], [], self.timeout_seconds)
        if not ready:
            raise McpProbeError(f"Timed out waiting for MCP bridge response after {self.timeout_seconds} seconds")

        headers = {}
        while True:
            line = self.process.stdout.readline()
            if not line:
                raise McpProbeError(self._build_process_error("MCP bridge closed before returning a response"))
            if line in (b"\r\n", b"\n"):
                break
            key, _, value = line.decode("utf-8").partition(":")
            headers[key.strip().lower()] = value.strip()

        try:
            content_length = int(headers["content-length"])
        except (KeyError, ValueError) as exc:
            raise McpProbeError("MCP bridge response is missing a valid content-length header") from exc

        payload = self.process.stdout.read(content_length)
        if len(payload) != content_length:
            raise McpProbeError(self._build_process_error("MCP bridge returned a truncated response payload"))
        return json.loads(payload.decode("utf-8"))

    def _build_process_error(self, message: str) -> str:
        stderr_text = self._read_available_stderr()
        if stderr_text:
            return f"{message}. stderr: {stderr_text}"
        return message

    def _read_available_stderr(self) -> str:
        if self.process is None or self.process.stderr is None:
            return ""
        ready, _, _ = select.select([self.process.stderr], [], [], 0)
        if not ready:
            return ""
        chunk = self.process.stderr.read1(2048)
        if not chunk:
            return ""
        return chunk.decode("utf-8", errors="replace").strip()
