#!/usr/bin/env python3
from __future__ import annotations

import json
import sys
from typing import Any

from descript_mcp_probe import McpBridgeProbe, McpProbeError

EXPECTED_READ_TOOL = "summarize_recent_jobs"


class LiveReadCheckError(RuntimeError):
    pass

def run_live_read_check() -> dict[str, Any]:
    try:
        with McpBridgeProbe(
            client_name="descript_live_read_check",
            client_version="1.0.0",
            timeout_seconds=10.0,
        ) as probe:
            probe.expect_server_info("descript-api-bridge")
            tools = probe.list_tools()
        tool_by_name = {tool.get("name"): tool for tool in tools}

        read_tool = tool_by_name.get(EXPECTED_READ_TOOL)
        if not isinstance(read_tool, dict):
            raise LiveReadCheckError(f"Bridge tools/list did not expose {EXPECTED_READ_TOOL}")

        annotations = read_tool.get("annotations", {})
        expected_annotations = {
            "readOnlyHint": True,
            "openWorldHint": False,
            "destructiveHint": False,
        }
        if annotations != expected_annotations:
            raise LiveReadCheckError(
                f"{EXPECTED_READ_TOOL} annotations were {annotations}, expected {expected_annotations}"
            )

        result = probe.call_tool(EXPECTED_READ_TOOL, {"limit": 1})
        if result.get("isError"):
            raise LiveReadCheckError(result.get("content", [{}])[0].get("text", "Unknown bridge error"))

        structured_content = result.get("structuredContent")
        if not isinstance(structured_content, dict):
            raise LiveReadCheckError(f"{EXPECTED_READ_TOOL} did not return structuredContent")

        jobs = structured_content.get("jobs")
        if not isinstance(jobs, list):
            raise LiveReadCheckError(f"{EXPECTED_READ_TOOL} did not return a jobs list")

        return {
            "tool_name": EXPECTED_READ_TOOL,
            "annotations": annotations,
            "job_count": len(jobs),
            "content_preview": result.get("content", [{}])[0].get("text", "")[:240],
        }
    except McpProbeError as exc:
        raise LiveReadCheckError(str(exc)) from exc


def main() -> int:
    try:
        result = run_live_read_check()
        print("Live read check passed.")
        print(f"Read tool: {result['tool_name']}")
        print(f"Annotations: {json.dumps(result['annotations'], sort_keys=True)}")
        print(f"Jobs returned: {result['job_count']}")
        print("Content preview:")
        print(result["content_preview"] or "<empty>")
        return 0
    except LiveReadCheckError as exc:
        print(f"Live read check failed: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
