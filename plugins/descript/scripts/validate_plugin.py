#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
import py_compile
import sys
from pathlib import Path
from typing import Any
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

import descript_api_mcp
from descript_api_common import DescriptApiClient, DescriptApiError, load_api_token
from descript_mcp_probe import McpBridgeProbe, McpProbeError


PLUGIN_ROOT = Path(__file__).resolve().parents[1]
REPO_ROOT = Path(__file__).resolve().parents[3]
SCRIPTS_DIR = PLUGIN_ROOT / "scripts"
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
PLUGIN_FACING_FILES = [
    REPO_ROOT / "README.md",
    REPO_ROOT / ".agents" / "plugins" / "marketplace.json",
    PLUGIN_ROOT / "README.md",
    PLUGIN_ROOT / ".codex-plugin" / "plugin.json",
    PLUGIN_ROOT / ".mcp.json",
    REPO_ROOT / "docs" / "tutorials" / "beginner-setup.md",
    REPO_ROOT / "docs" / "tutorials" / "codex-recipes.md",
    REPO_ROOT / "docs" / "product" / "review-bundle.md",
    PLUGIN_ROOT / "skills" / "descript-beginner-setup" / "SKILL.md",
    PLUGIN_ROOT / "skills" / "descript-api-workflows" / "SKILL.md",
    PLUGIN_ROOT / "skills" / "descript-codex-recipes" / "SKILL.md",
]
DOC_FILES_EXPECTING_HELPER_GUIDANCE = [
    REPO_ROOT / "README.md",
    REPO_ROOT / "docs" / "tutorials" / "codex-recipes.md",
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
    screenshots = interface.get("screenshots", [])
    if not isinstance(screenshots, list) or not screenshots:
        raise ValidationError("plugin.json must define at least one screenshot")
    for screenshot_path in screenshots:
        resolved = PLUGIN_ROOT / str(screenshot_path).removeprefix("./")
        if not resolved.exists():
            raise ValidationError(f"Missing screenshot asset: {resolved}")

    skills_path = manifest.get("skills")
    if skills_path != "./skills/":
        raise ValidationError("plugin.json skills must point to ./skills/")
    if not (PLUGIN_ROOT / "skills").exists():
        raise ValidationError("skills directory is missing")

    for script_name in (
        "descript_api_common.py",
        "descript_api_mcp.py",
        "descript_mcp_probe.py",
        "descript_live_read_check.py",
        "descript_setup_wizard.py",
        "validate_plugin.py",
    ):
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


def validate_tool_metadata() -> None:
    seen_tool_names = set()
    for tool in descript_api_mcp.TOOLS:
        name = tool.get("name")
        description = tool.get("description", "")
        annotations = tool.get("annotations")

        if name in seen_tool_names:
            raise ValidationError(f"Duplicate MCP tool name detected: {name}")
        seen_tool_names.add(name)

        if not isinstance(annotations, dict):
            raise ValidationError(f"{name} is missing annotations")
        for hint_key in ("readOnlyHint", "openWorldHint", "destructiveHint"):
            if not isinstance(annotations.get(hint_key), bool):
                raise ValidationError(f"{name} is missing boolean annotation {hint_key}")

        if name in descript_api_mcp.READ_ONLY_TOOL_NAMES:
            expected = {"readOnlyHint": True, "openWorldHint": False, "destructiveHint": False}
        elif name in descript_api_mcp.BOUNDED_WRITE_TOOL_NAMES:
            expected = {"readOnlyHint": False, "openWorldHint": False, "destructiveHint": False}
        elif name in descript_api_mcp.DESTRUCTIVE_TOOL_NAMES:
            expected = {"readOnlyHint": False, "openWorldHint": False, "destructiveHint": True}
        elif name in descript_api_mcp.ADVANCED_TOOL_NAMES:
            expected = {"readOnlyHint": False, "openWorldHint": True, "destructiveHint": True}
        else:
            raise ValidationError(f"{name} is not classified as read-only, bounded write, or advanced")

        if annotations != expected:
            raise ValidationError(f"{name} annotations do not match expected classification: {expected}")

        if name not in descript_api_mcp.READ_ONLY_TOOL_NAMES and "Side effect:" not in description:
            raise ValidationError(f"{name} description must state side effects explicitly")

        if name in {
            "import_media_url",
            "import_local_file",
            "run_underlord_prompt",
            "remove_filler_words",
            "apply_studio_sound",
            "publish_project_simple",
        }:
            if "confirm=true" not in description:
                raise ValidationError(f"{name} helper description must mention confirm=true approval flow")

        if name == "raw_api_request":
            if "Advanced" not in description or "Not recommended for normal users" not in description:
                raise ValidationError("raw_api_request must be clearly labeled as advanced and discouraged")
            if "raw API payloads" not in description:
                raise ValidationError("raw_api_request must disclose that it may return raw API payloads")

    if seen_tool_names != EXPECTED_TOOLS:
        raise ValidationError("Bridge tool metadata does not match the expected documented tool set")


def contains_sensitive_keys(value: Any) -> bool:
    if isinstance(value, dict):
        for key, item in value.items():
            if descript_api_mcp.key_looks_sensitive(str(key)):
                return True
            if contains_sensitive_keys(item):
                return True
        return False
    if isinstance(value, list):
        return any(contains_sensitive_keys(item) for item in value)
    return False


def validate_output_minimization_policy() -> None:
    wait_summary = descript_api_mcp.summarize_wait_for_job_result(
        {
            "job_id": "job-123",
            "status": "running",
            "timed_out": False,
            "poll_attempts": 2,
            "job": {
                "project_id": "project-123",
                "project_url": "https://example.com/project-123",
                "request_id": "req-hidden",
                "internal_account_id": "acct-hidden",
                "headers": {"authorization": "Bearer secret"},
                "result": {
                    "agent_response": "Working",
                    "debug_log": "hidden",
                },
            },
        }
    )
    if contains_sensitive_keys(wait_summary["raw_job"]):
        raise ValidationError("Helper wait_for_job output leaked banned sensitive/internal keys")

    write_summary = descript_api_mcp.summarize_write_result(
        helper_name="publish_project_simple",
        action_summary="Started a publish job for the project.",
        response_payload={
            "project_id": "project-123",
            "project_url": "https://example.com/project-123",
            "request_id": "req-hidden",
            "debug_info": "hidden",
            "headers": {"authorization": "Bearer secret"},
        },
    )
    if contains_sensitive_keys(write_summary["raw_response"]):
        raise ValidationError("Helper write output leaked banned sensitive/internal keys")


def validate_docs_positioning() -> None:
    for path in DOC_FILES_EXPECTING_HELPER_GUIDANCE:
        content = path.read_text(encoding="utf-8")
        if "helper tool" not in content and "helper tools" not in content:
            raise ValidationError(f"{path} must position helper tools as the default happy path")
    readme_content = (REPO_ROOT / "README.md").read_text(encoding="utf-8")
    if "Advanced and unstable" not in readme_content:
        raise ValidationError("README.md must clearly label raw_api_request as advanced and unstable")
    if "docs/tutorials/beginner-setup.md" not in readme_content:
        raise ValidationError("README.md must point users to the canonical beginner-setup tutorial")
    beginner_tutorial = (REPO_ROOT / "docs" / "tutorials" / "beginner-setup.md").read_text(encoding="utf-8")
    if "fully functional" not in beginner_tutorial.lower():
        raise ValidationError("beginner-setup.md must define what fully functional means")
    if "descript_live_read_check.py" not in beginner_tutorial:
        raise ValidationError("beginner-setup.md must include the live-read proof command")
    recipes_content = (REPO_ROOT / "docs" / "tutorials" / "codex-recipes.md").read_text(encoding="utf-8")
    if "canonical setup" not in recipes_content.lower():
        raise ValidationError("codex-recipes.md must defer setup guidance to the canonical tutorial")
    review_bundle_content = (REPO_ROOT / "docs" / "product" / "review-bundle.md").read_text(encoding="utf-8")
    if "What should not appear in output" not in review_bundle_content:
        raise ValidationError("review-bundle.md must include output exclusion guidance")


def compile_python_scripts() -> None:
    for path in sorted(SCRIPTS_DIR.glob("*.py")):
        py_compile.compile(str(path), doraise=True)


def run_bridge_smoke_test() -> None:
    try:
        with McpBridgeProbe(
            plugin_root=PLUGIN_ROOT,
            client_name="validate_plugin",
            client_version="1.0.0",
        ) as probe:
            probe.expect_server_info("descript-api-bridge")
            listed_tools = probe.list_tools()
        tool_names = {tool["name"] for tool in listed_tools}
        if not EXPECTED_TOOLS.issubset(tool_names):
            raise ValidationError("Bridge tool list does not expose the full documented Descript API surface")
        for tool in listed_tools:
            annotations = tool.get("annotations", {})
            for hint_key in ("readOnlyHint", "openWorldHint", "destructiveHint"):
                if not isinstance(annotations.get(hint_key), bool):
                    raise ValidationError(f"Bridge tools/list is missing annotation {hint_key} for {tool.get('name')}")
    except McpProbeError as exc:
        raise ValidationError(str(exc)) from exc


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
        validate_tool_metadata()
        validate_output_minimization_policy()
        validate_docs_positioning()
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
