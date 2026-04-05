#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
import py_compile
import select
import subprocess
import sys
from pathlib import Path
from typing import Any
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

from descript_api_common import DescriptApiClient, DescriptApiError, load_api_token


PLUGIN_ROOT = Path(__file__).resolve().parents[1]
REPO_ROOT = Path(__file__).resolve().parents[3]
SCRIPTS_DIR = PLUGIN_ROOT / "scripts"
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
PLUGIN_FACING_FILES = [
    REPO_ROOT / "README.md",
    REPO_ROOT / ".agents" / "plugins" / "marketplace.json",
    PLUGIN_ROOT / "README.md",
    PLUGIN_ROOT / ".codex-plugin" / "plugin.json",
    PLUGIN_ROOT / ".mcp.json",
    REPO_ROOT / "docs" / "tutorials" / "beginner-setup.md",
    REPO_ROOT / "docs" / "tutorials" / "codex-recipes.md",
    PLUGIN_ROOT / "skills" / "descript-beginner-setup" / "SKILL.md",
    PLUGIN_ROOT / "skills" / "descript-api-workflows" / "SKILL.md",
    PLUGIN_ROOT / "skills" / "descript-codex-recipes" / "SKILL.md",
]


class ValidationError(RuntimeError):
    pass


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Validate the local Descript Codex plugin.")
    parser.add_argument(
        "--static-only",
        action="store_true",
        help="Skip network checks and the live bridge smoke test.",
    )
    return parser.parse_args()


def read_json(path: Path) -> Any:
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        raise ValidationError(f"Invalid JSON in {path}") from exc


def validate_json_files() -> tuple[dict[str, Any], dict[str, Any], dict[str, Any]]:
    marketplace = read_json(REPO_ROOT / ".agents" / "plugins" / "marketplace.json")
    manifest = read_json(PLUGIN_ROOT / ".codex-plugin" / "plugin.json")
    mcp_config = read_json(PLUGIN_ROOT / ".mcp.json")

    if manifest.get("mcpServers") != "./.mcp.json":
        raise ValidationError("plugin.json must point mcpServers at ./.mcp.json")

    default_prompt = manifest.get("interface", {}).get("defaultPrompt", [])
    if not isinstance(default_prompt, list) or len(default_prompt) != 3:
        raise ValidationError("plugin.json must define exactly three default prompts")

    plugin_source = marketplace.get("plugins", [{}])[0].get("source", {})
    if plugin_source.get("path") != "./plugins/descript":
        raise ValidationError("marketplace.json must point to ./plugins/descript")

    servers = mcp_config.get("mcpServers", {})
    official = servers.get("descript_official", {})
    bridge = servers.get("descript_api_bridge", {})

    if official.get("url") != "https://api.descript.com/v2/mcp":
        raise ValidationError("Official Descript MCP URL is missing or incorrect")

    bridge_args = bridge.get("args", [])
    if "./scripts/descript_api_mcp.py" not in bridge_args:
        raise ValidationError("Local MCP bridge must execute ./scripts/descript_api_mcp.py")

    return marketplace, manifest, mcp_config


def validate_files_exist(manifest: dict[str, Any]) -> None:
    interface = manifest.get("interface", {})
    for asset_key in ("composerIcon", "logo"):
        asset_path = interface.get(asset_key)
        if not asset_path:
            raise ValidationError(f"plugin.json is missing {asset_key}")
        resolved = PLUGIN_ROOT / asset_path.removeprefix("./")
        if not resolved.exists():
            raise ValidationError(f"Missing asset: {resolved}")

    skills_path = manifest.get("skills")
    if skills_path != "./skills/":
        raise ValidationError("plugin.json skills must point to ./skills/")
    if not (PLUGIN_ROOT / "skills").exists():
        raise ValidationError("skills directory is missing")

    for script_name in ("descript_api_common.py", "descript_api_mcp.py", "descript_setup_wizard.py", "validate_plugin.py"):
        if not (SCRIPTS_DIR / script_name).exists():
            raise ValidationError(f"Missing script: {script_name}")

    for skill_name in ("descript-beginner-setup", "descript-api-workflows", "descript-codex-recipes"):
        skill_file = PLUGIN_ROOT / "skills" / skill_name / "SKILL.md"
        if not skill_file.exists():
            raise ValidationError(f"Missing skill: {skill_file}")


def validate_no_placeholders() -> None:
    for path in PLUGIN_FACING_FILES:
        if "[TODO:" in path.read_text(encoding="utf-8"):
            raise ValidationError(f"Placeholder text remains in {path}")


def compile_python_scripts() -> None:
    for path in sorted(SCRIPTS_DIR.glob("*.py")):
        py_compile.compile(str(path), doraise=True)


def _write_message(stream, message: dict[str, Any]) -> None:
    body = json.dumps(message).encode("utf-8")
    stream.write(f"Content-Length: {len(body)}\r\n\r\n".encode("utf-8"))
    stream.write(body)
    stream.flush()


def _read_message(stream, timeout_seconds: float = 5.0) -> dict[str, Any]:
    ready, _, _ = select.select([stream], [], [], timeout_seconds)
    if not ready:
        raise ValidationError("Timed out waiting for MCP bridge response")

    headers = {}
    while True:
        line = stream.readline()
        if not line:
            raise ValidationError("MCP bridge closed before returning a response")
        if line in (b"\r\n", b"\n"):
            break
        key, _, value = line.decode("utf-8").partition(":")
        headers[key.strip().lower()] = value.strip()

    content_length = int(headers["content-length"])
    payload = stream.read(content_length)
    return json.loads(payload.decode("utf-8"))


def run_bridge_smoke_test() -> None:
    process = subprocess.Popen(
        ["python3", "-u", str(SCRIPTS_DIR / "descript_api_mcp.py")],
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
                    "clientInfo": {"name": "validate_plugin", "version": "1.0.0"},
                },
            },
        )
        initialize_response = _read_message(process.stdout)
        if initialize_response.get("result", {}).get("serverInfo", {}).get("name") != "descript-api-bridge":
            raise ValidationError("Bridge initialize response is missing descript-api-bridge serverInfo")

        _write_message(
            process.stdin,
            {"jsonrpc": "2.0", "method": "notifications/initialized", "params": {}},
        )
        _write_message(
            process.stdin,
            {"jsonrpc": "2.0", "id": 2, "method": "tools/list", "params": {}},
        )
        tools_response = _read_message(process.stdout)
        tool_names = {tool["name"] for tool in tools_response.get("result", {}).get("tools", [])}
        if not EXPECTED_TOOLS.issubset(tool_names):
            raise ValidationError("Bridge tool list does not expose the full documented Descript API surface")
    finally:
        process.terminate()
        process.wait(timeout=5)


def check_official_mcp_reachability() -> None:
    request = Request(
        "https://api.descript.com/v2/mcp",
        headers={"User-Agent": "descript-plugin-validator/1.0"},
    )
    try:
        with urlopen(request, timeout=10) as response:
            print(f"Official MCP reachable: HTTP {response.status}")
    except HTTPError as exc:
        print(f"Official MCP returned HTTP {exc.code}; treating endpoint as reachable.")
    except URLError as exc:
        print(f"Warning: official MCP reachability check failed: {exc.reason}")


def run_live_api_check_if_configured() -> None:
    token = load_api_token()
    if not token:
        print("No Descript API token configured; skipping live REST check.")
        return

    client = DescriptApiClient(token)
    try:
        client.list_jobs({"limit": 1})
    except DescriptApiError as exc:
        raise ValidationError(f"Configured token failed live list_jobs check: {exc}") from exc

    print("Live Descript REST check passed with list_jobs(limit=1).")


def main() -> int:
    args = parse_args()

    try:
        print("Running static validation...")
        _, manifest, _ = validate_json_files()
        validate_files_exist(manifest)
        validate_no_placeholders()
        compile_python_scripts()
        print("Static validation passed.")

        if not args.static_only:
            print("Running MCP bridge smoke test...")
            run_bridge_smoke_test()
            print("Bridge smoke test passed.")
            check_official_mcp_reachability()
            run_live_api_check_if_configured()

        return 0
    except ValidationError as exc:
        print(f"Validation failed: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
