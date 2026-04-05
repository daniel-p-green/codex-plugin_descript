#!/usr/bin/env python3
from __future__ import annotations

import json
import os
import sys
from pathlib import PurePosixPath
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
    load_api_token,
    pretty_json,
)


PROTOCOL_VERSION = "2025-03-26"
SERVER_NAME = "descript-api-bridge"
SERVER_VERSION = PLUGIN_VERSION
DEFAULT_POLL_INTERVAL_SECONDS = 5.0
DEFAULT_TIMEOUT_SECONDS = 300.0
TOOL_ALIASES = {
    "agent_edit": "prompt_project_agent",
    "import_media": "import_project_media",
    "publish_project_media": "publish_project",
}

TOOLS = [
    {
        "name": "import_media_url",
        "description": "Beginner helper. Import one hosted media URL into Descript. Returns a dry-run summary unless confirm=true.",
        "inputSchema": {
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
    },
    {
        "name": "remove_filler_words",
        "description": "Beginner helper. Ask Underlord to remove filler words from a project. Returns a dry-run summary unless confirm=true.",
        "inputSchema": {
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
    },
    {
        "name": "apply_studio_sound",
        "description": "Beginner helper. Ask Underlord to apply Studio Sound to a project. Returns a dry-run summary unless confirm=true.",
        "inputSchema": {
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
    },
    {
        "name": "publish_project_simple",
        "description": "Beginner helper. Publish a project with safe defaults. Returns a dry-run summary unless confirm=true.",
        "inputSchema": {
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
    },
    {
        "name": "wait_for_job",
        "description": "Beginner helper. Poll a Descript job and return a compact status summary.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "job_id": {"type": "string"},
                "poll_interval_seconds": {"type": "number", "minimum": 0.25},
                "timeout_seconds": {"type": "number", "minimum": 1},
            },
            "required": ["job_id"],
            "additionalProperties": False,
        },
    },
    {
        "name": "summarize_recent_jobs",
        "description": "Beginner helper. Summarize recent Descript jobs in a human-readable form.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "project_id": {"type": "string"},
                "limit": {"type": "integer", "minimum": 1, "maximum": 100},
            },
            "additionalProperties": False,
        },
    },
    {
        "name": "import_project_media",
        "description": "POST /jobs/import/project_media. Import hosted media into a Descript project.",
        "inputSchema": {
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
    },
    {
        "name": "prompt_project_agent",
        "description": "POST /jobs/agent. Run a Descript AI agent edit against a project.",
        "inputSchema": {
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
    },
    {
        "name": "publish_project",
        "description": "POST /jobs/publish. Publish a Descript project and optionally wait for completion.",
        "inputSchema": {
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
    },
    {
        "name": "list_jobs",
        "description": "GET /jobs. List recent Descript jobs for the current drive.",
        "inputSchema": {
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
    },
    {
        "name": "get_job",
        "description": "GET /jobs/{job_id}. Fetch a single Descript job by ID.",
        "inputSchema": {
            "type": "object",
            "properties": {"job_id": {"type": "string"}},
            "required": ["job_id"],
            "additionalProperties": False,
        },
    },
    {
        "name": "cancel_job",
        "description": "DELETE /jobs/{job_id}. Cancel a Descript job.",
        "inputSchema": {
            "type": "object",
            "properties": {"job_id": {"type": "string"}},
            "required": ["job_id"],
            "additionalProperties": False,
        },
    },
    {
        "name": "get_api_status",
        "description": "GET /status. Read the documented Descript API status endpoint.",
        "inputSchema": {
            "type": "object",
            "properties": {},
            "additionalProperties": False,
        },
    },
    {
        "name": "get_published_project",
        "description": "GET /published_projects/{publishedProjectSlug}. Fetch published project metadata.",
        "inputSchema": {
            "type": "object",
            "properties": {"published_project_slug": {"type": "string"}},
            "required": ["published_project_slug"],
            "additionalProperties": False,
        },
    },
    {
        "name": "create_import_url",
        "description": "POST /edit_in_descript/schema. Build an Edit in Descript import URL from JSON schema.",
        "inputSchema": {
            "type": "object",
            "properties": {"payload": {"type": "object", "additionalProperties": True}},
            "required": ["payload"],
            "additionalProperties": False,
        },
    },
    {
        "name": "raw_api_request",
        "description": "Advanced escape hatch for the documented Descript REST API under https://descriptapi.com/v1.",
        "inputSchema": {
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
    },
]


def validate_hosted_media_url(media_url: str) -> str:
    parsed = urlparse(media_url)
    if parsed.scheme not in {"http", "https"} or not parsed.netloc:
        raise DescriptApiError(
            "media_url must be a hosted http(s) URL that Descript can download. Local file paths are not supported."
        )
    return media_url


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
        "raw_job": job,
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
        "raw_response": response_payload,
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


def require_api_client() -> DescriptApiClient:
    token = load_api_token()
    if not token:
        raise DescriptApiError(
            "No Descript API token is configured. Run python3 plugins/descript/scripts/descript_setup_wizard.py setup or set DESCRIPT_API_TOKEN."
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

    if canonical_name == "import_media_url":
        payload = build_import_media_url_payload(
            project_id=arguments.get("project_id"),
            project_name=arguments.get("project_name"),
            media_url=arguments["media_url"],
            display_name=arguments.get("display_name"),
        )
        if not arguments.get("confirm", False):
            return tool_result(
                build_write_dry_run_summary(
                    helper_name=canonical_name,
                    project_id=arguments.get("project_id"),
                    action_summary="Import one hosted media file into Descript and create a simple composition for it.",
                    wait_for_completion=bool(arguments.get("wait_for_completion", False)),
                    cost_notice="Imports can consume media minutes and require a hosted URL that supports HTTP range requests.",
                    request_payload=payload,
                )
            )
        client = require_api_client()
        response = client.import_project_media(payload)
        return tool_result(
            summarize_write_result(
                helper_name=canonical_name,
                action_summary="Started an import job for the hosted media URL.",
                response_payload=response,
                wait_result=poll_if_requested(client, response_payload=response, arguments=arguments),
            )
        )

    if canonical_name == "remove_filler_words":
        project_id = arguments["project_id"]
        payload = {"project_id": project_id, "prompt": "Remove filler words from the project."}
        if not arguments.get("confirm", False):
            return tool_result(
                build_write_dry_run_summary(
                    helper_name=canonical_name,
                    project_id=project_id,
                    action_summary="Ask Underlord to remove filler words from the project.",
                    wait_for_completion=bool(arguments.get("wait_for_completion", False)),
                    request_payload=payload,
                )
            )
        client = require_api_client()
        response = client.prompt_project_agent(payload)
        return tool_result(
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
            return tool_result(
                build_write_dry_run_summary(
                    helper_name=canonical_name,
                    project_id=project_id,
                    action_summary="Ask Underlord to apply Studio Sound to the project audio.",
                    wait_for_completion=bool(arguments.get("wait_for_completion", False)),
                    request_payload=payload,
                )
            )
        client = require_api_client()
        response = client.prompt_project_agent(payload)
        return tool_result(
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
            return tool_result(
                build_write_dry_run_summary(
                    helper_name=canonical_name,
                    project_id=project_id,
                    action_summary="Publish the project with safe defaults to generate a shareable result.",
                    wait_for_completion=bool(arguments.get("wait_for_completion", False)),
                    cost_notice="Publishing renders project media and may take time; wait_for_completion is useful if you want the finished job state immediately.",
                    request_payload=payload,
                )
            )
        client = require_api_client()
        response = client.publish_project(payload)
        return tool_result(
            summarize_write_result(
                helper_name=canonical_name,
                action_summary="Started a publish job for the project.",
                response_payload=response,
                wait_result=poll_if_requested(client, response_payload=response, arguments=arguments),
            )
        )

    client = require_api_client()

    if canonical_name == "wait_for_job":
        wait_result = client.wait_for_job(
            arguments["job_id"],
            interval_seconds=float(arguments.get("poll_interval_seconds", DEFAULT_POLL_INTERVAL_SECONDS)),
            timeout_seconds=float(arguments.get("timeout_seconds", DEFAULT_TIMEOUT_SECONDS)),
        )
        return tool_result(summarize_wait_for_job_result(wait_result))

    if canonical_name == "summarize_recent_jobs":
        params = {
            "project_id": arguments.get("project_id"),
            "limit": arguments.get("limit", 10),
        }
        return tool_result(summarize_recent_jobs_result(client.list_jobs(params)))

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
        try:
            return success_response(message_id, execute_tool(name, arguments))
        except KeyError as exc:
            return success_response(
                message_id,
                tool_result({"error": f"Missing required argument: {exc.args[0]}"}, is_error=True),
            )
        except DescriptApiError as exc:
            return success_response(
                message_id,
                tool_result(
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
