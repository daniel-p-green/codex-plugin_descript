#!/usr/bin/env python3
from __future__ import annotations

import json
import os
import sys
from pathlib import Path, PurePosixPath
from typing import Any
from urllib.parse import urlparse

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
if SCRIPT_DIR not in sys.path:
    sys.path.insert(0, SCRIPT_DIR)

from descript_api_common import (  # noqa: E402
    PLUGIN_VERSION,
    DescriptApiClient,
    DescriptApiError,
    extract_job_id,
    extract_job_status,
    infer_content_type,
    load_api_token,
    pretty_json,
    upload_file_to_signed_url,
)


PROTOCOL_VERSION = "2025-03-26"
SERVER_NAME = "descript-api-bridge"
SERVER_VERSION = PLUGIN_VERSION
DEFAULT_POLL_INTERVAL_SECONDS = 5.0
DEFAULT_TIMEOUT_SECONDS = 300.0
READ_ONLY_TOOL_NAMES = {
    "draft_underlord_prompt",
    "wait_for_job",
    "summarize_recent_jobs",
    "list_jobs",
    "get_job",
    "list_projects",
    "get_project",
    "get_api_status",
    "get_published_project",
}
BOUNDED_WRITE_TOOL_NAMES = {
    "import_media_url",
    "import_local_file",
    "run_underlord_prompt",
    "remove_filler_words",
    "apply_studio_sound",
    "publish_project_simple",
    "import_project_media",
    "prompt_project_agent",
    "publish_project",
    "create_import_url",
}
DESTRUCTIVE_TOOL_NAMES = {"cancel_job"}
ADVANCED_TOOL_NAMES = {"raw_api_request"}
HELPER_TOOL_NAMES = {
    "draft_underlord_prompt",
    "import_media_url",
    "import_local_file",
    "run_underlord_prompt",
    "remove_filler_words",
    "apply_studio_sound",
    "publish_project_simple",
    "wait_for_job",
    "summarize_recent_jobs",
}
SENSITIVE_OUTPUT_KEY_FRAGMENTS = (
    "token",
    "authorization",
    "password",
    "secret",
    "api_key",
    "trace",
    "request_id",
    "session",
    "debug",
    "upload_url",
)
TOOL_ALIASES = {
    "agent_edit": "prompt_project_agent",
    "import_media": "import_project_media",
    "publish_project_media": "publish_project",
}


def tool_annotations(*, read_only: bool, open_world: bool = False, destructive: bool = False) -> dict[str, bool]:
    if read_only:
        return {"readOnlyHint": True, "openWorldHint": False, "destructiveHint": False}
    return {
        "readOnlyHint": False,
        "openWorldHint": open_world,
        "destructiveHint": destructive,
    }


def build_tool(
    *,
    name: str,
    description: str,
    input_schema: dict[str, Any],
    read_only: bool,
    open_world: bool = False,
    destructive: bool = False,
) -> dict[str, Any]:
    return {
        "name": name,
        "description": description,
        "annotations": tool_annotations(
            read_only=read_only,
            open_world=open_world,
            destructive=destructive,
        ),
        "inputSchema": input_schema,
    }


TOOLS = [
    build_tool(
        name="draft_underlord_prompt",
        description=(
            "Safe helper. Drafts a clear Underlord prompt from Descript-style prompt elements: action, context, "
            "tone, format, constraints, and optional project context references such as scenes, script passages, "
            "layers, files, speakers, or timestamps. Read-only; no Descript project state is modified."
        ),
        read_only=True,
        input_schema={
            "type": "object",
            "properties": {
                "action": {"type": "string"},
                "context": {"type": "string"},
                "tone": {"type": "string"},
                "format": {"type": "string"},
                "constraints": {"type": "string"},
                "project_context": {
                    "type": "array",
                    "items": {"type": "string"},
                },
                "iteration_note": {"type": "string"},
            },
            "required": ["action"],
            "additionalProperties": False,
        },
    ),
    build_tool(
        name="import_media_url",
        description=(
            "Safe helper. Starts a hosted-media import job and creates a simple composition in the target "
            "Descript project. Returns a dry-run preview unless confirm=true. Side effect: creates project "
            "media/composition records and may consume media minutes. Retry only when you intend to start a new import job."
        ),
        read_only=False,
        input_schema={
            "type": "object",
            "properties": {
                "project_id": {"type": "string"},
                "project_name": {"type": "string"},
                "media_url": {"type": "string"},
                "display_name": {"type": "string"},
                "confirm": {"type": "boolean"},
                "wait_for_completion": {"type": "boolean"},
                "poll_interval_seconds": {"type": "number", "minimum": 0.25},
                "timeout_seconds": {"type": "number", "minimum": 1},
            },
            "required": ["media_url"],
            "additionalProperties": False,
        },
    ),
    build_tool(
        name="import_local_file",
        description=(
            "Safe helper. Starts a direct-upload import job for one local media file, uploads the file to Descript's "
            "signed storage URL, and creates a simple composition. Returns a dry-run preview unless confirm=true. "
            "Side effect: uploads local media, creates project media/composition records, and may consume media minutes. "
            "Retry only when you intend to start a new import job."
        ),
        read_only=False,
        input_schema={
            "type": "object",
            "properties": {
                "project_id": {"type": "string"},
                "project_name": {"type": "string"},
                "file_path": {"type": "string"},
                "display_name": {"type": "string"},
                "content_type": {"type": "string"},
                "language": {"type": "string"},
                "confirm": {"type": "boolean"},
                "wait_for_completion": {"type": "boolean"},
                "poll_interval_seconds": {"type": "number", "minimum": 0.25},
                "timeout_seconds": {"type": "number", "minimum": 1},
            },
            "required": ["file_path"],
            "additionalProperties": False,
        },
    ),
    build_tool(
        name="remove_filler_words",
        description=(
            "Safe helper. Starts an Underlord edit job to remove filler words from a project. Returns a dry-run "
            "preview unless confirm=true. Side effect: modifies the target project and may consume AI credits. "
            "Retry only when you intend to start another edit job."
        ),
        read_only=False,
        input_schema={
            "type": "object",
            "properties": {
                "project_id": {"type": "string"},
                "confirm": {"type": "boolean"},
                "wait_for_completion": {"type": "boolean"},
                "poll_interval_seconds": {"type": "number", "minimum": 0.25},
                "timeout_seconds": {"type": "number", "minimum": 1},
            },
            "required": ["project_id"],
            "additionalProperties": False,
        },
    ),
    build_tool(
        name="apply_studio_sound",
        description=(
            "Safe helper. Starts an Underlord edit job to apply Studio Sound to project audio. Returns a dry-run "
            "preview unless confirm=true. Side effect: modifies the target project and may consume AI credits. "
            "Retry only when you intend to start another edit job."
        ),
        read_only=False,
        input_schema={
            "type": "object",
            "properties": {
                "project_id": {"type": "string"},
                "confirm": {"type": "boolean"},
                "wait_for_completion": {"type": "boolean"},
                "poll_interval_seconds": {"type": "number", "minimum": 0.25},
                "timeout_seconds": {"type": "number", "minimum": 1},
            },
            "required": ["project_id"],
            "additionalProperties": False,
        },
    ),
    build_tool(
        name="run_underlord_prompt",
        description=(
            "Safe helper. Drafts and starts a custom Underlord edit job from Descript-style prompt elements: action, "
            "context, tone, format, constraints, and optional project context references. Returns a dry-run preview "
            "unless confirm=true. Side effect: launches an AI edit job that can modify the target project and may "
            "consume AI credits. Retry only when you intend to start another edit job."
        ),
        read_only=False,
        input_schema={
            "type": "object",
            "properties": {
                "project_id": {"type": "string"},
                "project_name": {"type": "string"},
                "composition_id": {"type": "string"},
                "callback_url": {"type": "string"},
                "action": {"type": "string"},
                "context": {"type": "string"},
                "tone": {"type": "string"},
                "format": {"type": "string"},
                "constraints": {"type": "string"},
                "project_context": {
                    "type": "array",
                    "items": {"type": "string"},
                },
                "iteration_note": {"type": "string"},
                "confirm": {"type": "boolean"},
                "wait_for_completion": {"type": "boolean"},
                "poll_interval_seconds": {"type": "number", "minimum": 0.25},
                "timeout_seconds": {"type": "number", "minimum": 1},
            },
            "required": ["action"],
            "additionalProperties": False,
        },
    ),
    build_tool(
        name="publish_project_simple",
        description=(
            "Safe helper. Starts a publish job with common defaults for a Descript project. Returns a dry-run "
            "preview unless confirm=true. Side effect: creates a new publish/render job and may consume media "
            "minutes. Retry only when you intend to publish again."
        ),
        read_only=False,
        input_schema={
            "type": "object",
            "properties": {
                "project_id": {"type": "string"},
                "composition_id": {"type": "string"},
                "media_type": {"type": "string", "enum": ["Video", "Audio"]},
                "resolution": {"type": "string", "enum": ["480p", "720p", "1080p", "1440p", "4K"]},
                "confirm": {"type": "boolean"},
                "wait_for_completion": {"type": "boolean"},
                "poll_interval_seconds": {"type": "number", "minimum": 0.25},
                "timeout_seconds": {"type": "number", "minimum": 1},
            },
            "required": ["project_id"],
            "additionalProperties": False,
        },
    ),
    build_tool(
        name="wait_for_job",
        description=(
            "Safe helper. Poll a Descript job and return a compact status summary. Read-only lookup; no project "
            "state is modified. Use this after a known job_id exists."
        ),
        read_only=True,
        input_schema={
            "type": "object",
            "properties": {
                "job_id": {"type": "string"},
                "poll_interval_seconds": {"type": "number", "minimum": 0.25},
                "timeout_seconds": {"type": "number", "minimum": 1},
            },
            "required": ["job_id"],
            "additionalProperties": False,
        },
    ),
    build_tool(
        name="summarize_recent_jobs",
        description=(
            "Safe helper. List recent Descript jobs in a compact human-readable format. Read-only lookup; no "
            "project state is modified."
        ),
        read_only=True,
        input_schema={
            "type": "object",
            "properties": {
                "project_id": {"type": "string"},
                "limit": {"type": "integer", "minimum": 1, "maximum": 100},
            },
            "additionalProperties": False,
        },
    ),
    build_tool(
        name="import_project_media",
        description=(
            "Direct API tool. Starts POST /jobs/import/project_media with the supplied payload. Side effect: "
            "creates an import job in Descript and may consume media minutes. Use the helper tool when you do not need payload-level control."
        ),
        read_only=False,
        input_schema={
            "type": "object",
            "properties": {
                "payload": {"type": "object", "additionalProperties": True},
                "wait_for_completion": {"type": "boolean"},
                "poll_interval_seconds": {"type": "number", "minimum": 0.25},
                "timeout_seconds": {"type": "number", "minimum": 1},
            },
            "required": ["payload"],
            "additionalProperties": False,
        },
    ),
    build_tool(
        name="prompt_project_agent",
        description=(
            "Direct API tool. Starts POST /jobs/agent with a caller-supplied payload. Side effect: launches an AI "
            "edit job that can modify the target project and consume AI credits. Use helper tools first when they match the requested edit."
        ),
        read_only=False,
        input_schema={
            "type": "object",
            "properties": {
                "payload": {"type": "object", "additionalProperties": True},
                "wait_for_completion": {"type": "boolean"},
                "poll_interval_seconds": {"type": "number", "minimum": 0.25},
                "timeout_seconds": {"type": "number", "minimum": 1},
            },
            "required": ["payload"],
            "additionalProperties": False,
        },
    ),
    build_tool(
        name="publish_project",
        description=(
            "Direct API tool. Starts POST /jobs/publish with a caller-supplied payload. Side effect: launches a "
            "publish/render job that may create a new output artifact and consume media minutes. Use publish_project_simple for the common case."
        ),
        read_only=False,
        input_schema={
            "type": "object",
            "properties": {
                "payload": {"type": "object", "additionalProperties": True},
                "wait_for_completion": {"type": "boolean"},
                "poll_interval_seconds": {"type": "number", "minimum": 0.25},
                "timeout_seconds": {"type": "number", "minimum": 1},
            },
            "required": ["payload"],
            "additionalProperties": False,
        },
    ),
    build_tool(
        name="list_jobs",
        description=(
            "Direct API tool. Read-only GET /jobs lookup for recent Descript jobs in the current drive. No "
            "project state is modified."
        ),
        read_only=True,
        input_schema={
            "type": "object",
            "properties": {
                "project_id": {"type": "string"},
                "type": {"type": "string"},
                "cursor": {"type": "string"},
                "limit": {"type": "integer", "minimum": 1},
                "created_after": {"type": "string"},
                "created_before": {"type": "string"},
            },
            "additionalProperties": False,
        },
    ),
    build_tool(
        name="get_job",
        description=(
            "Direct API tool. Read-only GET /jobs/{job_id} lookup for a single Descript job. No project state is modified."
        ),
        read_only=True,
        input_schema={
            "type": "object",
            "properties": {"job_id": {"type": "string"}},
            "required": ["job_id"],
            "additionalProperties": False,
        },
    ),
    build_tool(
        name="list_projects",
        description=(
            "Direct API tool. Read-only GET /projects lookup for projects in the token's Descript drive, with optional "
            "name, folder, owner, date, sort, cursor, and limit filters. No project state is modified."
        ),
        read_only=True,
        input_schema={
            "type": "object",
            "properties": {
                "name": {"type": "string"},
                "folder_path": {"type": "string"},
                "created_by": {"type": "string"},
                "created_after": {"type": "string"},
                "created_before": {"type": "string"},
                "updated_after": {"type": "string"},
                "updated_before": {"type": "string"},
                "sort": {"type": "string", "enum": ["name", "created_at", "updated_at", "last_viewed_at"]},
                "direction": {"type": "string", "enum": ["asc", "desc"]},
                "cursor": {"type": "string"},
                "limit": {"type": "integer", "minimum": 1, "maximum": 100},
            },
            "additionalProperties": False,
        },
    ),
    build_tool(
        name="get_project",
        description=(
            "Direct API tool. Read-only GET /projects/{project_id} lookup for media files and compositions in a "
            "Descript project. Use this before editing or publishing a specific composition. No project state is modified."
        ),
        read_only=True,
        input_schema={
            "type": "object",
            "properties": {"project_id": {"type": "string"}},
            "required": ["project_id"],
            "additionalProperties": False,
        },
    ),
    build_tool(
        name="cancel_job",
        description=(
            "Direct API tool. Sends DELETE /jobs/{job_id} to cancel a Descript job. Side effect: attempts to stop "
            "the in-flight job. Retry only if you intend to send another cancellation request."
        ),
        read_only=False,
        destructive=True,
        input_schema={
            "type": "object",
            "properties": {"job_id": {"type": "string"}},
            "required": ["job_id"],
            "additionalProperties": False,
        },
    ),
    build_tool(
        name="get_api_status",
        description=(
            "Direct API tool. Read-only GET /status lookup for the documented Descript API status endpoint. No "
            "project state is modified."
        ),
        read_only=True,
        input_schema={
            "type": "object",
            "properties": {},
            "additionalProperties": False,
        },
    ),
    build_tool(
        name="get_published_project",
        description=(
            "Direct API tool. Read-only GET /published_projects/{publishedProjectSlug} lookup for published project "
            "metadata. No project state is modified."
        ),
        read_only=True,
        input_schema={
            "type": "object",
            "properties": {"published_project_slug": {"type": "string"}},
            "required": ["published_project_slug"],
            "additionalProperties": False,
        },
    ),
    build_tool(
        name="create_import_url",
        description=(
            "Direct API tool. Sends POST /edit_in_descript/schema to build a one-time Edit in Descript import URL "
            "from the supplied schema. Side effect: creates a short-lived import link scoped to the payload."
        ),
        read_only=False,
        input_schema={
            "type": "object",
            "properties": {"payload": {"type": "object", "additionalProperties": True}},
            "required": ["payload"],
            "additionalProperties": False,
        },
    ),
    build_tool(
        name="raw_api_request",
        description=(
            "Advanced and unstable escape hatch. Sends a documented GET/POST/DELETE request to the Descript REST "
            "API under https://descriptapi.com/v1 with full caller-supplied path/query/payload control. Side effect: "
            "depends on method and path, may create/update/cancel resources, and may return raw API payloads. "
            "Not recommended for normal users."
        ),
        read_only=False,
        open_world=True,
        destructive=True,
        input_schema={
            "type": "object",
            "properties": {
                "method": {"type": "string", "enum": ["GET", "POST", "DELETE"]},
                "path": {"type": "string"},
                "query": {"type": "object", "additionalProperties": True},
                "payload": {"type": "object", "additionalProperties": True},
            },
            "required": ["method", "path"],
            "additionalProperties": False,
        },
    ),
]


def validate_hosted_media_url(media_url: str) -> str:
    parsed = urlparse(media_url)
    if parsed.scheme not in {"http", "https"} or not parsed.netloc:
        raise DescriptApiError(
            "media_url must be a hosted http(s) URL that Descript can download. Use import_local_file for local paths."
        )
    return media_url


def resolve_local_file(file_path: str) -> Path:
    path = Path(file_path).expanduser()
    if not path.exists():
        raise DescriptApiError(f"Local media file does not exist: {path}")
    if not path.is_file():
        raise DescriptApiError(f"Local media path is not a file: {path}")
    return path


def infer_display_name(media_url: str, display_name: str | None = None) -> str:
    if display_name:
        return display_name
    return PurePosixPath(urlparse(media_url).path).name or "media"


def build_import_media_url_payload(
    *,
    project_id: str | None,
    media_url: str,
    display_name: str | None = None,
    project_name: str | None = None,
) -> dict[str, Any]:
    media_url = validate_hosted_media_url(media_url)
    resolved_name = infer_display_name(media_url, display_name)
    composition_name = PurePosixPath(resolved_name).stem or resolved_name
    payload: dict[str, Any] = {
        "add_media": {resolved_name: {"url": media_url}},
        "add_compositions": [{"name": composition_name, "clips": [{"media": resolved_name}]}],
    }
    if project_id:
        payload["project_id"] = project_id
    else:
        payload["project_name"] = project_name or f"Imported {composition_name}"
    return payload


def build_import_local_file_payload(
    *,
    project_id: str | None,
    file_path: str,
    display_name: str | None = None,
    project_name: str | None = None,
    content_type: str | None = None,
    language: str | None = None,
) -> dict[str, Any]:
    path = resolve_local_file(file_path)
    media_name = display_name or path.name
    media_item: dict[str, Any] = {
        "content_type": infer_content_type(path, content_type),
        "file_size": path.stat().st_size,
    }
    if language:
        media_item["language"] = language

    composition_name = PurePosixPath(media_name).stem or media_name
    payload: dict[str, Any] = {
        "add_media": {media_name: media_item},
        "add_compositions": [{"name": composition_name, "clips": [{"media": media_name}]}],
    }
    if project_id:
        payload["project_id"] = project_id
    else:
        payload["project_name"] = project_name or f"Imported {composition_name}"
    return payload


def get_upload_url(response_payload: dict[str, Any], media_name: str) -> str:
    upload_urls = response_payload.get("upload_urls")
    if not isinstance(upload_urls, dict):
        raise DescriptApiError("Descript did not return signed upload URLs for the local file import.")

    upload_entry = upload_urls.get(media_name)
    if not isinstance(upload_entry, dict):
        raise DescriptApiError(f"Descript did not return a signed upload URL for {media_name}.")

    upload_url = upload_entry.get("upload_url")
    if not isinstance(upload_url, str) or not upload_url:
        raise DescriptApiError(f"Descript returned an invalid signed upload URL for {media_name}.")
    return upload_url


def build_underlord_prompt(
    *,
    action: str,
    context: str | None = None,
    tone: str | None = None,
    output_format: str | None = None,
    constraints: str | None = None,
    project_context: list[str] | None = None,
    iteration_note: str | None = None,
) -> str:
    sections = [f"Action: {action.strip()}"]
    optional_sections = (
        ("Context", context),
        ("Tone", tone),
        ("Format", output_format),
        ("Constraints", constraints),
    )
    for label, value in optional_sections:
        if isinstance(value, str) and value.strip():
            sections.append(f"{label}: {value.strip()}")

    cleaned_context = [item.strip() for item in project_context or [] if isinstance(item, str) and item.strip()]
    if cleaned_context:
        sections.append("Project context to use: " + "; ".join(cleaned_context))

    if isinstance(iteration_note, str) and iteration_note.strip():
        sections.append(f"Iteration note: {iteration_note.strip()}")

    return "\n".join(sections)


def summarize_underlord_prompt(arguments: dict[str, Any]) -> dict[str, Any]:
    prompt = build_underlord_prompt(
        action=arguments["action"],
        context=arguments.get("context"),
        tone=arguments.get("tone"),
        output_format=arguments.get("format"),
        constraints=arguments.get("constraints"),
        project_context=arguments.get("project_context"),
        iteration_note=arguments.get("iteration_note"),
    )
    return {
        "prompt": prompt,
        "prompt_elements": {
            "action": arguments["action"],
            "context": arguments.get("context"),
            "tone": arguments.get("tone"),
            "format": arguments.get("format"),
            "constraints": arguments.get("constraints"),
            "project_context": arguments.get("project_context") or [],
            "iteration_note": arguments.get("iteration_note"),
        },
        "underlord_context_tip": (
            "For the official Descript MCP or in-app Underlord, attach relevant scenes, script selections, "
            "layers, files, speakers, or timestamps when available."
        ),
        "iteration_tip": "If the result is close, ask for a small adjustment; if it did too much, tell Underlord what to keep and what to remove.",
    }


def build_underlord_agent_payload(arguments: dict[str, Any], prompt: str) -> dict[str, Any]:
    payload = {"prompt": prompt}
    for key in ("project_id", "project_name", "composition_id", "callback_url"):
        value = arguments.get(key)
        if isinstance(value, str) and value.strip():
            payload[key] = value.strip()

    if "project_id" not in payload and "project_name" not in payload:
        raise DescriptApiError("run_underlord_prompt requires either project_id or project_name.")

    return payload


def build_write_dry_run_summary(
    *,
    helper_name: str,
    project_id: str | None,
    action_summary: str,
    wait_for_completion: bool,
    request_payload: dict[str, Any] | None = None,
    cost_notice: str | None = None,
) -> dict[str, Any]:
    return {
        "helper": helper_name,
        "confirmed": False,
        "project_id": project_id,
        "action_summary": action_summary,
        "wait_for_completion": wait_for_completion,
        "cost_notice": cost_notice
        or "This action may consume AI credits or media minutes depending on the Descript job.",
        "request_preview": request_payload or {},
        "next_step": "Re-run with confirm=true to execute this Descript action.",
    }


def key_looks_sensitive(key: str) -> bool:
    normalized = key.lower()
    if normalized == "headers" or normalized.startswith("internal_"):
        return True
    return any(fragment in normalized for fragment in SENSITIVE_OUTPUT_KEY_FRAGMENTS)


def scrub_helper_payload(value: Any) -> Any:
    if isinstance(value, dict):
        scrubbed: dict[str, Any] = {}
        for key, item in value.items():
            if key_looks_sensitive(str(key)):
                continue
            scrubbed[key] = scrub_helper_payload(item)
        return scrubbed
    if isinstance(value, list):
        return [scrub_helper_payload(item) for item in value]
    return value


def summarize_wait_for_job_result(wait_result: dict[str, Any]) -> dict[str, Any]:
    job = wait_result.get("job") or {}
    status = wait_result.get("status") or extract_job_status(job)
    if wait_result.get("timed_out"):
        next_step = "Use get_job later or re-run wait_for_job with a longer timeout."
    elif status in {"stopped", "complete", "completed", "success", "succeeded"}:
        next_step = "Open the Descript project URL and review the completed result."
    else:
        next_step = "Inspect the returned job payload to understand the current state."

    return {
        "job_id": wait_result.get("job_id"),
        "status": status,
        "timed_out": wait_result.get("timed_out", False),
        "poll_attempts": wait_result.get("poll_attempts"),
        "project_id": job.get("project_id"),
        "project_url": job.get("project_url"),
        "agent_response": (job.get("result") or {}).get("agent_response"),
        "next_step": next_step,
        "raw_job": scrub_helper_payload(job),
    }


def summarize_recent_jobs_result(payload: dict[str, Any]) -> dict[str, Any]:
    jobs = payload.get("data") or []
    normalized_jobs = []
    for job in jobs:
        normalized_jobs.append(
            {
                "job_id": job.get("job_id"),
                "type": job.get("job_type"),
                "state": job.get("job_state"),
                "project_id": job.get("project_id"),
                "project_url": job.get("project_url"),
                "created_at": job.get("created_at"),
                "stopped_at": job.get("stopped_at"),
                "status": (job.get("result") or {}).get("status"),
                "agent_response": (job.get("result") or {}).get("agent_response"),
                "progress_label": (job.get("progress") or {}).get("label"),
            }
        )
    return {
        "total_jobs": len(normalized_jobs),
        "jobs": normalized_jobs,
        "next_cursor": (payload.get("pagination") or {}).get("next_cursor"),
    }


def summarize_projects_result(payload: dict[str, Any]) -> dict[str, Any]:
    projects = payload.get("data") or []
    normalized_projects = []
    for project in projects:
        normalized_projects.append(
            {
                "project_id": project.get("id"),
                "name": project.get("name"),
                "folder_path": project.get("folder_path"),
                "created_at": project.get("created_at"),
                "updated_at": project.get("updated_at"),
            }
        )
    return {
        "total_projects": len(normalized_projects),
        "projects": normalized_projects,
        "next_cursor": (payload.get("pagination") or {}).get("next_cursor"),
    }


def summarize_write_result(
    *,
    helper_name: str,
    action_summary: str,
    response_payload: dict[str, Any],
    wait_result: dict[str, Any] | None = None,
) -> dict[str, Any]:
    job_id = extract_job_id(response_payload)
    next_step = "Use wait_for_job or get_job to monitor progress." if job_id else "Review the returned payload."
    if wait_result:
        next_step = "Open the Descript project URL and review the completed result."
    return {
        "helper": helper_name,
        "summary": action_summary,
        "job_id": job_id,
        "project_id": response_payload.get("project_id"),
        "project_url": response_payload.get("project_url"),
        "next_step": next_step,
        "wait": wait_result,
        "raw_response": scrub_helper_payload(response_payload),
    }


def write_message(message: dict[str, Any]) -> None:
    body = json.dumps(message).encode("utf-8")
    header = f"Content-Length: {len(body)}\r\n\r\n".encode("utf-8")
    sys.stdout.buffer.write(header)
    sys.stdout.buffer.write(body)
    sys.stdout.buffer.flush()


def read_message() -> dict[str, Any] | None:
    headers: dict[str, str] = {}
    while True:
        line = sys.stdin.buffer.readline()
        if not line:
            return None
        if line in (b"\r\n", b"\n"):
            break
        key, _, value = line.decode("utf-8").partition(":")
        headers[key.strip().lower()] = value.strip()

    content_length = int(headers.get("content-length", "0"))
    if content_length <= 0:
        return None

    payload = sys.stdin.buffer.read(content_length)
    return json.loads(payload.decode("utf-8"))


def success_response(message_id: Any, result: Any) -> dict[str, Any]:
    return {"jsonrpc": "2.0", "id": message_id, "result": result}


def error_response(message_id: Any, code: int, message: str, data: Any = None) -> dict[str, Any]:
    payload = {"code": code, "message": message}
    if data is not None:
        payload["data"] = data
    return {"jsonrpc": "2.0", "id": message_id, "error": payload}


def tool_result(payload: Any, *, is_error: bool = False) -> dict[str, Any]:
    result = {
        "content": [{"type": "text", "text": pretty_json(payload)}],
        "structuredContent": payload,
    }
    if is_error:
        result["isError"] = True
    return result


def helper_tool_result(payload: Any, *, is_error: bool = False) -> dict[str, Any]:
    return tool_result(scrub_helper_payload(payload), is_error=is_error)


def require_api_client(tool_name: str) -> DescriptApiClient:
    token = load_api_token()
    if not token:
        raise DescriptApiError(
            f"`{tool_name}` requires a Descript API token for `descript_api_bridge`. "
            "Use `descript_official` for OAuth-backed conversational work, or run "
            "python3 plugins/descript/scripts/descript_setup_wizard.py setup (or set DESCRIPT_API_TOKEN) "
            "to unlock the local REST bridge."
        )
    return DescriptApiClient(token)


def poll_if_requested(
    client: DescriptApiClient,
    *,
    response_payload: dict[str, Any],
    arguments: dict[str, Any],
) -> dict[str, Any] | None:
    if not arguments.get("wait_for_completion"):
        return None
    job_id = extract_job_id(response_payload)
    if not job_id:
        return {
            "job_id": None,
            "status": None,
            "timed_out": False,
            "poll_attempts": 0,
            "next_step": "The action started, but Descript did not return a job_id to poll.",
            "raw_job": {},
        }
    return summarize_wait_for_job_result(
        client.wait_for_job(
            job_id,
            interval_seconds=float(arguments.get("poll_interval_seconds", DEFAULT_POLL_INTERVAL_SECONDS)),
            timeout_seconds=float(arguments.get("timeout_seconds", DEFAULT_TIMEOUT_SECONDS)),
        )
    )


def maybe_wait_for_job(
    client: DescriptApiClient,
    initial_response: Any,
    arguments: dict[str, Any],
) -> Any:
    if not arguments.get("wait_for_completion"):
        return initial_response
    return {
        "initial_response": initial_response,
        "wait": poll_if_requested(client, response_payload=initial_response, arguments=arguments),
    }


def execute_tool(name: str, arguments: dict[str, Any] | None) -> dict[str, Any]:
    arguments = arguments or {}
    canonical_name = TOOL_ALIASES.get(name, name)

    if canonical_name == "draft_underlord_prompt":
        return helper_tool_result(summarize_underlord_prompt(arguments))

    if canonical_name == "import_media_url":
        payload = build_import_media_url_payload(
            project_id=arguments.get("project_id"),
            project_name=arguments.get("project_name"),
            media_url=arguments["media_url"],
            display_name=arguments.get("display_name"),
        )
        if not arguments.get("confirm", False):
            return helper_tool_result(
                build_write_dry_run_summary(
                    helper_name=canonical_name,
                    project_id=arguments.get("project_id"),
                    action_summary="Import one hosted media file into Descript and create a simple composition for it.",
                    wait_for_completion=bool(arguments.get("wait_for_completion", False)),
                    cost_notice="Imports can consume media minutes and require a hosted URL that supports HTTP range requests.",
                    request_payload=payload,
                )
            )
        client = require_api_client(canonical_name)
        response = client.import_project_media(payload)
        return helper_tool_result(
            summarize_write_result(
                helper_name=canonical_name,
                action_summary="Started an import job for the hosted media URL.",
                response_payload=response,
                wait_result=poll_if_requested(client, response_payload=response, arguments=arguments),
            )
        )

    if canonical_name == "import_local_file":
        local_path = resolve_local_file(arguments["file_path"])
        media_name = arguments.get("display_name") or local_path.name
        content_type = infer_content_type(local_path, arguments.get("content_type"))
        payload = build_import_local_file_payload(
            project_id=arguments.get("project_id"),
            project_name=arguments.get("project_name"),
            file_path=str(local_path),
            display_name=media_name,
            content_type=content_type,
            language=arguments.get("language"),
        )
        if not arguments.get("confirm", False):
            return helper_tool_result(
                build_write_dry_run_summary(
                    helper_name=canonical_name,
                    project_id=arguments.get("project_id"),
                    action_summary="Upload one local media file into Descript and create a simple composition for it.",
                    wait_for_completion=bool(arguments.get("wait_for_completion", False)),
                    cost_notice="Direct uploads can consume media minutes. The file is not uploaded until confirm=true.",
                    request_payload={
                        "file_path": str(local_path),
                        "file_size": local_path.stat().st_size,
                        "content_type": content_type,
                        "descript_request": payload,
                    },
                )
            )
        client = require_api_client(canonical_name)
        response = client.import_project_media(payload)
        upload_summary = upload_file_to_signed_url(
            upload_url=get_upload_url(response, media_name),
            file_path=local_path,
            content_type=content_type,
        )
        summary = summarize_write_result(
            helper_name=canonical_name,
            action_summary="Started a direct-upload import job and uploaded the local media file.",
            response_payload=response,
            wait_result=poll_if_requested(client, response_payload=response, arguments=arguments),
        )
        summary["upload"] = upload_summary
        return helper_tool_result(summary)

    if canonical_name == "run_underlord_prompt":
        prompt_summary = summarize_underlord_prompt(arguments)
        payload = build_underlord_agent_payload(arguments, prompt_summary["prompt"])
        if not arguments.get("confirm", False):
            return helper_tool_result(
                build_write_dry_run_summary(
                    helper_name=canonical_name,
                    project_id=arguments.get("project_id"),
                    action_summary="Ask Underlord to run a custom edit using a structured prompt.",
                    wait_for_completion=bool(arguments.get("wait_for_completion", False)),
                    request_payload={
                        "descript_request": payload,
                        "prompt_guidance": prompt_summary,
                    },
                )
            )
        client = require_api_client(canonical_name)
        response = client.prompt_project_agent(payload)
        summary = summarize_write_result(
            helper_name=canonical_name,
            action_summary="Started a custom Underlord edit job from a structured prompt.",
            response_payload=response,
            wait_result=poll_if_requested(client, response_payload=response, arguments=arguments),
        )
        summary["prompt"] = prompt_summary
        return helper_tool_result(summary)

    if canonical_name == "remove_filler_words":
        project_id = arguments["project_id"]
        payload = {"project_id": project_id, "prompt": "Remove filler words from the project."}
        if not arguments.get("confirm", False):
            return helper_tool_result(
                build_write_dry_run_summary(
                    helper_name=canonical_name,
                    project_id=project_id,
                    action_summary="Ask Underlord to remove filler words from the project.",
                    wait_for_completion=bool(arguments.get("wait_for_completion", False)),
                    request_payload=payload,
                )
            )
        client = require_api_client(canonical_name)
        response = client.prompt_project_agent(payload)
        return helper_tool_result(
            summarize_write_result(
                helper_name=canonical_name,
                action_summary="Started an Underlord job to remove filler words.",
                response_payload=response,
                wait_result=poll_if_requested(client, response_payload=response, arguments=arguments),
            )
        )

    if canonical_name == "apply_studio_sound":
        project_id = arguments["project_id"]
        payload = {"project_id": project_id, "prompt": "Apply Studio Sound to the project audio."}
        if not arguments.get("confirm", False):
            return helper_tool_result(
                build_write_dry_run_summary(
                    helper_name=canonical_name,
                    project_id=project_id,
                    action_summary="Ask Underlord to apply Studio Sound to the project audio.",
                    wait_for_completion=bool(arguments.get("wait_for_completion", False)),
                    request_payload=payload,
                )
            )
        client = require_api_client(canonical_name)
        response = client.prompt_project_agent(payload)
        return helper_tool_result(
            summarize_write_result(
                helper_name=canonical_name,
                action_summary="Started an Underlord job to apply Studio Sound.",
                response_payload=response,
                wait_result=poll_if_requested(client, response_payload=response, arguments=arguments),
            )
        )

    if canonical_name == "publish_project_simple":
        project_id = arguments["project_id"]
        media_type = arguments.get("media_type", "Video")
        payload: dict[str, Any] = {
            "project_id": project_id,
            "media_type": media_type,
        }
        if arguments.get("composition_id"):
            payload["composition_id"] = arguments["composition_id"]
        if media_type == "Video":
            payload["resolution"] = arguments.get("resolution", "1080p")
        if not arguments.get("confirm", False):
            return helper_tool_result(
                build_write_dry_run_summary(
                    helper_name=canonical_name,
                    project_id=project_id,
                    action_summary="Publish the project with safe defaults to generate a shareable result.",
                    wait_for_completion=bool(arguments.get("wait_for_completion", False)),
                    cost_notice="Publishing renders project media and may take time; wait_for_completion is useful if you want the finished job state immediately.",
                    request_payload=payload,
                )
            )
        client = require_api_client(canonical_name)
        response = client.publish_project(payload)
        return helper_tool_result(
            summarize_write_result(
                helper_name=canonical_name,
                action_summary="Started a publish job for the project.",
                response_payload=response,
                wait_result=poll_if_requested(client, response_payload=response, arguments=arguments),
            )
        )

    client = require_api_client(canonical_name)

    if canonical_name == "wait_for_job":
        wait_result = client.wait_for_job(
            arguments["job_id"],
            interval_seconds=float(arguments.get("poll_interval_seconds", DEFAULT_POLL_INTERVAL_SECONDS)),
            timeout_seconds=float(arguments.get("timeout_seconds", DEFAULT_TIMEOUT_SECONDS)),
        )
        return helper_tool_result(summarize_wait_for_job_result(wait_result))

    if canonical_name == "summarize_recent_jobs":
        params = {
            "project_id": arguments.get("project_id"),
            "limit": arguments.get("limit", 10),
        }
        return helper_tool_result(summarize_recent_jobs_result(client.list_jobs(params)))

    if canonical_name == "import_project_media":
        payload = client.import_project_media(arguments["payload"])
        return tool_result(maybe_wait_for_job(client, payload, arguments))

    if canonical_name == "prompt_project_agent":
        payload = client.prompt_project_agent(arguments["payload"])
        return tool_result(maybe_wait_for_job(client, payload, arguments))

    if canonical_name == "publish_project":
        payload = client.publish_project(arguments["payload"])
        return tool_result(maybe_wait_for_job(client, payload, arguments))

    if canonical_name == "list_jobs":
        params = {
            "project_id": arguments.get("project_id"),
            "type": arguments.get("type"),
            "cursor": arguments.get("cursor"),
            "limit": arguments.get("limit"),
            "created_after": arguments.get("created_after"),
            "created_before": arguments.get("created_before"),
        }
        return tool_result(client.list_jobs(params))

    if canonical_name == "list_projects":
        params = {
            "name": arguments.get("name"),
            "folder_path": arguments.get("folder_path"),
            "created_by": arguments.get("created_by"),
            "created_after": arguments.get("created_after"),
            "created_before": arguments.get("created_before"),
            "updated_after": arguments.get("updated_after"),
            "updated_before": arguments.get("updated_before"),
            "sort": arguments.get("sort"),
            "direction": arguments.get("direction"),
            "cursor": arguments.get("cursor"),
            "limit": arguments.get("limit"),
        }
        return tool_result(summarize_projects_result(client.list_projects(params)))

    if canonical_name == "get_project":
        return tool_result(client.get_project(arguments["project_id"]))

    if canonical_name == "get_job":
        return tool_result(client.get_job(arguments["job_id"]))

    if canonical_name == "cancel_job":
        return tool_result(client.cancel_job(arguments["job_id"]))

    if canonical_name == "get_api_status":
        return tool_result(client.get_api_status())

    if canonical_name == "get_published_project":
        return tool_result(client.get_published_project(arguments["published_project_slug"]))

    if canonical_name == "create_import_url":
        return tool_result(client.create_import_url(arguments["payload"]))

    if canonical_name == "raw_api_request":
        return tool_result(
            client.request(
                str(arguments["method"]).upper(),
                str(arguments["path"]),
                params=arguments.get("query"),
                payload=arguments.get("payload"),
            )
        )

    return tool_result({"error": f"Unknown tool: {name}"}, is_error=True)


def handle_request(message: dict[str, Any]) -> dict[str, Any] | None:
    method = message.get("method")
    message_id = message.get("id")
    params = message.get("params", {})

    if method == "initialize":
        return success_response(
            message_id,
            {
                "protocolVersion": params.get("protocolVersion", PROTOCOL_VERSION),
                "capabilities": {"tools": {}},
                "serverInfo": {"name": SERVER_NAME, "version": SERVER_VERSION},
            },
        )

    if method == "ping":
        return success_response(message_id, {"ok": True})

    if method == "tools/list":
        return success_response(message_id, {"tools": TOOLS})

    if method == "tools/call":
        name = params.get("name")
        arguments = params.get("arguments", {})
        canonical_name = TOOL_ALIASES.get(name, name)
        try:
            return success_response(message_id, execute_tool(name, arguments))
        except KeyError as exc:
            result_builder = helper_tool_result if canonical_name in HELPER_TOOL_NAMES else tool_result
            return success_response(
                message_id,
                result_builder({"error": f"Missing required argument: {exc.args[0]}"}, is_error=True),
            )
        except DescriptApiError as exc:
            result_builder = helper_tool_result if canonical_name in HELPER_TOOL_NAMES else tool_result
            return success_response(
                message_id,
                result_builder(
                    {"error": str(exc), "status_code": exc.status_code, "payload": exc.payload},
                    is_error=True,
                ),
            )

    if method == "shutdown":
        return success_response(message_id, None)

    if method == "notifications/initialized" or message_id is None:
        return None

    return error_response(message_id, -32601, f"Method not found: {method}")


def main() -> int:
    while True:
        try:
            message = read_message()
            if message is None:
                return 0
            response = handle_request(message)
            if response is not None:
                write_message(response)
        except Exception as exc:  # pragma: no cover
            message_id = None
            try:
                message_id = message.get("id")  # type: ignore[name-defined]
            except Exception:
                pass
            if message_id is not None:
                write_message(error_response(message_id, -32000, str(exc)))
            else:
                sys.stderr.write(f"{exc}\n")
                sys.stderr.flush()
                return 1


if __name__ == "__main__":
    raise SystemExit(main())
