#!/usr/bin/env python3
from __future__ import annotations

import json
import mimetypes
import os
import stat
import time
from dataclasses import dataclass
from datetime import datetime, timezone
from http.client import HTTPConnection, HTTPSConnection
from pathlib import Path
from typing import Any
from urllib.error import HTTPError, URLError
from urllib.parse import quote, urlencode, urlsplit, urlunsplit
from urllib.request import Request, urlopen


PLUGIN_VERSION = "5.1.0"
DEFAULT_BASE_URL = "https://descriptapi.com/v1"
DEFAULT_CONFIG_PATH = Path.home() / ".config" / "descript-codex-plugin" / "config.json"
SIGNED_UPLOAD_CONTENT_TYPE = "application/octet-stream"
TERMINAL_JOB_STATUSES = {
    "canceled",
    "cancelled",
    "complete",
    "completed",
    "error",
    "failed",
    "success",
    "succeeded",
}


@dataclass
class DescriptApiError(RuntimeError):
    message: str
    status_code: int | None = None
    payload: Any = None

    def __str__(self) -> str:
        if self.status_code is None:
            return self.message
        return f"{self.message} (HTTP {self.status_code})"


def default_config_path() -> Path:
    return DEFAULT_CONFIG_PATH


def resolve_config_path(explicit_path: str | Path | None = None) -> Path:
    if explicit_path:
        return Path(explicit_path).expanduser()

    env_path = os.getenv("DESCRIPT_API_TOKEN_FILE")
    if env_path:
        return Path(env_path).expanduser()

    return DEFAULT_CONFIG_PATH


def ensure_parent_directory(path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)


def set_private_permissions(path: Path) -> None:
    if os.name == "posix":
        path.chmod(stat.S_IRUSR | stat.S_IWUSR)


def load_saved_config(config_path: str | Path | None = None) -> dict[str, Any]:
    path = resolve_config_path(config_path)
    if not path.exists():
        return {}

    raw = path.read_text(encoding="utf-8").strip()
    if not raw:
        return {}

    try:
        data = json.loads(raw)
    except json.JSONDecodeError as exc:
        raise DescriptApiError(f"Config file is not valid JSON: {path}") from exc

    if not isinstance(data, dict):
        raise DescriptApiError(f"Config file must contain a JSON object: {path}")

    return data


def save_token_config(token: str, config_path: str | Path | None = None) -> Path:
    path = resolve_config_path(config_path)
    ensure_parent_directory(path)
    payload = {
        "api_token": token,
        "base_url": DEFAULT_BASE_URL,
        "saved_at": datetime.now(timezone.utc).isoformat().replace("+00:00", "Z"),
    }
    path.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    set_private_permissions(path)
    return path


def delete_token_config(config_path: str | Path | None = None) -> bool:
    path = resolve_config_path(config_path)
    if not path.exists():
        return False
    path.unlink()
    return True


def _token_from_file(path: Path) -> str | None:
    if not path.exists():
        return None

    raw = path.read_text(encoding="utf-8").strip()
    if not raw:
        return None

    if raw.startswith("{"):
        try:
            data = json.loads(raw)
        except json.JSONDecodeError:
            return None
        if isinstance(data, dict):
            token = data.get("api_token") or data.get("token")
            if isinstance(token, str) and token.strip():
                return token.strip()
        return None

    return raw


def load_api_token(config_path: str | Path | None = None) -> str | None:
    env_token = os.getenv("DESCRIPT_API_TOKEN", "").strip()
    if env_token:
        return env_token

    env_path = os.getenv("DESCRIPT_API_TOKEN_FILE")
    if env_path:
        token = _token_from_file(Path(env_path).expanduser())
        if token:
            return token

    config = load_saved_config(config_path)
    token = config.get("api_token") or config.get("token")
    if isinstance(token, str) and token.strip():
        return token.strip()

    return None


def is_official_mcp_reachable(timeout_seconds: float = 10.0) -> tuple[bool, str]:
    request = Request(
        "https://api.descript.com/v2/mcp",
        headers={"User-Agent": f"descript-codex-plugin/{PLUGIN_VERSION}"},
    )
    try:
        with urlopen(request, timeout=timeout_seconds) as response:
            return True, f"reachable (HTTP {response.status})"
    except HTTPError as exc:
        return True, f"reachable (HTTP {exc.code})"
    except URLError as exc:
        return False, f"unreachable ({exc.reason})"


def pretty_json(payload: Any) -> str:
    return json.dumps(payload, indent=2, sort_keys=True)


def extract_job_id(payload: Any) -> str | None:
    return _extract_first(payload, ("job_id", "jobId", "id"))


def extract_job_status(payload: Any) -> str | None:
    status = _extract_first(payload, ("status", "state"))
    if status is None:
        return None
    return str(status).strip().lower()


def is_terminal_job_status(status: str | None) -> bool:
    if not status:
        return False
    return status.strip().lower() in TERMINAL_JOB_STATUSES


def _extract_first(payload: Any, keys: tuple[str, ...]) -> str | None:
    if isinstance(payload, dict):
        for key in keys:
            value = payload.get(key)
            if value is not None:
                return str(value)
        for value in payload.values():
            found = _extract_first(value, keys)
            if found is not None:
                return found
    elif isinstance(payload, list):
        for item in payload:
            found = _extract_first(item, keys)
            if found is not None:
                return found
    return None


def infer_content_type(path: str | Path, explicit_content_type: str | None = None) -> str:
    if explicit_content_type:
        return explicit_content_type
    guessed, _ = mimetypes.guess_type(str(path))
    return guessed or "application/octet-stream"


def _normalize_query_params(params: dict[str, Any] | None) -> dict[str, Any]:
    if not params:
        return {}

    normalized: dict[str, Any] = {}
    for key, value in params.items():
        if value is None:
            continue
        if isinstance(value, bool):
            normalized[key] = "true" if value else "false"
        elif isinstance(value, (dict, list)):
            normalized[key] = json.dumps(value)
        else:
            normalized[key] = str(value)
    return normalized


class DescriptApiClient:
    def __init__(
        self,
        token: str,
        *,
        base_url: str = DEFAULT_BASE_URL,
        timeout_seconds: float = 60.0,
    ) -> None:
        self.token = token
        self.base_url = base_url.rstrip("/")
        self.timeout_seconds = timeout_seconds
        self.user_agent = f"descript-codex-plugin/{PLUGIN_VERSION}"

    def request(
        self,
        method: str,
        path: str,
        *,
        params: dict[str, Any] | None = None,
        payload: Any = None,
    ) -> Any:
        normalized_path = path if path.startswith("/") else f"/{path}"
        query = _normalize_query_params(params)
        url = f"{self.base_url}{normalized_path}"
        if query:
            url = f"{url}?{urlencode(query, doseq=True)}"

        headers = {
            "Accept": "application/json",
            "Authorization": f"Bearer {self.token}",
            "User-Agent": self.user_agent,
        }

        data = None
        if payload is not None:
            headers["Content-Type"] = "application/json"
            data = json.dumps(payload).encode("utf-8")

        request = Request(url, method=method.upper(), headers=headers, data=data)
        try:
            with urlopen(request, timeout=self.timeout_seconds) as response:
                return self._parse_response(response.read(), response.headers.get("Content-Type", ""), response.status)
        except HTTPError as exc:
            payload = self._parse_response(exc.read(), exc.headers.get("Content-Type", ""), exc.code)
            raise DescriptApiError(
                f"Descript API request failed for {method.upper()} {normalized_path}",
                status_code=exc.code,
                payload=payload,
            ) from exc
        except URLError as exc:
            raise DescriptApiError(f"Could not reach Descript API: {exc.reason}") from exc

    def import_project_media(self, payload: dict[str, Any]) -> Any:
        return self.request("POST", "/jobs/import/project_media", payload=payload)

    def prompt_project_agent(self, payload: dict[str, Any]) -> Any:
        return self.request("POST", "/jobs/agent", payload=payload)

    def publish_project(self, payload: dict[str, Any]) -> Any:
        return self.request("POST", "/jobs/publish", payload=payload)

    def list_jobs(self, params: dict[str, Any] | None = None) -> Any:
        return self.request("GET", "/jobs", params=params)

    def get_job(self, job_id: str) -> Any:
        safe_job_id = quote(str(job_id), safe="")
        return self.request("GET", f"/jobs/{safe_job_id}")

    def cancel_job(self, job_id: str) -> Any:
        safe_job_id = quote(str(job_id), safe="")
        return self.request("DELETE", f"/jobs/{safe_job_id}")

    def list_projects(self, params: dict[str, Any] | None = None) -> Any:
        return self.request("GET", "/projects", params=params)

    def get_project(self, project_id: str) -> Any:
        safe_project_id = quote(str(project_id), safe="")
        return self.request("GET", f"/projects/{safe_project_id}")

    def get_api_status(self) -> Any:
        return self.request("GET", "/status")

    def get_published_project(self, published_project_slug: str) -> Any:
        safe_slug = quote(str(published_project_slug), safe="")
        return self.request("GET", f"/published_projects/{safe_slug}")

    def create_import_url(self, payload: dict[str, Any]) -> Any:
        return self.request("POST", "/edit_in_descript/schema", payload=payload)

    def wait_for_job(
        self,
        job_id: str,
        *,
        interval_seconds: float = 5.0,
        timeout_seconds: float = 300.0,
    ) -> dict[str, Any]:
        started = time.monotonic()
        last_job = None
        attempts = 0
        sleep_seconds = max(interval_seconds, 0.25)

        while True:
            attempts += 1
            last_job = self.get_job(job_id)
            status = extract_job_status(last_job)
            if is_terminal_job_status(status):
                return {
                    "job_id": job_id,
                    "status": status,
                    "poll_attempts": attempts,
                    "timed_out": False,
                    "job": last_job,
                }

            elapsed = time.monotonic() - started
            if elapsed >= timeout_seconds:
                return {
                    "job_id": job_id,
                    "status": status,
                    "poll_attempts": attempts,
                    "timed_out": True,
                    "job": last_job,
                }

            time.sleep(sleep_seconds)

    @staticmethod
    def _parse_response(body: bytes, content_type: str, status_code: int) -> Any:
        if not body:
            return {"ok": True, "status_code": status_code}

        text = body.decode("utf-8", errors="replace")
        stripped = text.strip()
        if "json" in content_type.lower() or stripped.startswith("{") or stripped.startswith("["):
            try:
                return json.loads(text)
            except json.JSONDecodeError:
                pass

        return {"status_code": status_code, "raw_text": text}


def upload_file_to_signed_url(
    *,
    upload_url: str,
    file_path: str | Path,
    content_type: str,
    timeout_seconds: float = 300.0,
) -> dict[str, Any]:
    path = Path(file_path).expanduser()
    file_size = path.stat().st_size
    parsed = urlsplit(upload_url)
    if parsed.scheme not in {"http", "https"} or not parsed.netloc:
        raise DescriptApiError("Descript returned an invalid signed upload URL.")

    connection_class = HTTPSConnection if parsed.scheme == "https" else HTTPConnection
    target = urlunsplit(("", "", parsed.path or "/", parsed.query, ""))
    headers = {
        "Content-Type": SIGNED_UPLOAD_CONTENT_TYPE,
        "Content-Length": str(file_size),
        "User-Agent": f"descript-codex-plugin/{PLUGIN_VERSION}",
    }

    connection = connection_class(parsed.netloc, timeout=timeout_seconds)
    try:
        with path.open("rb") as handle:
            connection.request("PUT", target, body=handle, headers=headers)
        response = connection.getresponse()
        body = response.read()
    except OSError as exc:
        raise DescriptApiError(f"Could not upload local file to Descript storage: {exc}") from exc
    finally:
        connection.close()

    if response.status < 200 or response.status >= 300:
        payload = DescriptApiClient._parse_response(body, response.getheader("Content-Type", ""), response.status)
        raise DescriptApiError("Descript signed upload failed", status_code=response.status, payload=payload)

    return {
        "file_name": path.name,
        "file_size": file_size,
        "media_content_type": content_type,
        "upload_content_type": SIGNED_UPLOAD_CONTENT_TYPE,
        "status_code": response.status,
    }
