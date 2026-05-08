from __future__ import annotations

import importlib.util
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch


REPO_ROOT = Path(__file__).resolve().parents[1]
MODULE_PATH = REPO_ROOT / "plugins" / "descript" / "scripts" / "descript_api_mcp.py"


def _load_module():
    scripts_dir = str(MODULE_PATH.parent)
    if scripts_dir not in sys.path:
        sys.path.insert(0, scripts_dir)
    spec = importlib.util.spec_from_file_location("descript_api_mcp_for_tests", MODULE_PATH)
    module = importlib.util.module_from_spec(spec)
    assert spec is not None
    assert spec.loader is not None
    spec.loader.exec_module(module)
    return module


class DescriptHelperTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.module = _load_module()

    def test_import_media_helper_builds_documented_payload(self) -> None:
        payload = self.module.build_import_media_url_payload(
            project_id="project-123",
            media_url="https://example.com/video.mp4",
            display_name="intro.mp4",
        )

        self.assertEqual(payload["project_id"], "project-123")
        self.assertEqual(
            payload["add_media"],
            {"intro.mp4": {"url": "https://example.com/video.mp4"}},
        )
        self.assertEqual(payload["add_compositions"][0]["clips"], [{"media": "intro.mp4"}])

    def test_import_media_helper_rejects_non_hosted_urls(self) -> None:
        with self.assertRaises(self.module.DescriptApiError):
            self.module.build_import_media_url_payload(
                project_id="project-123",
                media_url="/tmp/video.mp4",
            )

    def test_import_local_file_helper_builds_direct_upload_payload(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            media_path = Path(temp_dir) / "clip.mp4"
            media_path.write_bytes(b"test-media")

            payload = self.module.build_import_local_file_payload(
                project_id="project-123",
                file_path=str(media_path),
            )

        self.assertEqual(payload["project_id"], "project-123")
        media = payload["add_media"]["clip.mp4"]
        self.assertEqual(media["content_type"], "video/mp4")
        self.assertEqual(media["file_size"], len(b"test-media"))
        self.assertNotIn("url", media)
        self.assertEqual(payload["add_compositions"][0]["clips"], [{"media": "clip.mp4"}])

    def test_signed_upload_uses_octet_stream_header(self) -> None:
        class FakeResponse:
            status = 200

            def read(self) -> bytes:
                return b""

            def getheader(self, name: str, default: str = "") -> str:
                return default

        class FakeConnection:
            requests = []

            def __init__(self, host: str, timeout: float) -> None:
                self.host = host
                self.timeout = timeout

            def request(self, method: str, target: str, body, headers: dict[str, str]) -> None:
                self.requests.append({"method": method, "target": target, "headers": headers})
                body.read()

            def getresponse(self) -> FakeResponse:
                return FakeResponse()

            def close(self) -> None:
                pass

        with tempfile.TemporaryDirectory() as temp_dir:
            media_path = Path(temp_dir) / "clip.mp4"
            media_path.write_bytes(b"test-media")

            with patch("descript_api_common.HTTPSConnection", FakeConnection):
                result = self.module.upload_file_to_signed_url(
                    upload_url="https://uploads.example.com/path?signature=abc",
                    file_path=media_path,
                    content_type="video/mp4",
                )

        self.assertEqual(FakeConnection.requests[0]["headers"]["Content-Type"], "application/octet-stream")
        self.assertEqual(result["media_content_type"], "video/mp4")
        self.assertEqual(result["upload_content_type"], "application/octet-stream")

    def test_write_helper_returns_dry_run_summary_by_default(self) -> None:
        summary = self.module.build_write_dry_run_summary(
            helper_name="remove_filler_words",
            project_id="project-123",
            action_summary="Ask Underlord to remove filler words from the project.",
            wait_for_completion=False,
        )

        self.assertFalse(summary["confirmed"])
        self.assertEqual(summary["next_step"], "Re-run with confirm=true to execute this Descript action.")
        self.assertIn("AI credits", summary["cost_notice"])

    def test_underlord_prompt_builder_uses_descript_prompt_elements(self) -> None:
        summary = self.module.summarize_underlord_prompt(
            {
                "action": "Turn this recording into 5 short clips",
                "context": "for Instagram and TikTok",
                "tone": "punchy and attention-grabbing",
                "format": "vertical with bold captions",
                "constraints": "30-60 seconds each and one key insight per clip",
                "project_context": ["Speaker: Daniel", "Timestamp: 00:10:00-00:18:00"],
                "iteration_note": "Keep captions, remove music if it feels too busy.",
            }
        )

        prompt = summary["prompt"]
        self.assertIn("Action: Turn this recording into 5 short clips", prompt)
        self.assertIn("Context: for Instagram and TikTok", prompt)
        self.assertIn("Tone: punchy and attention-grabbing", prompt)
        self.assertIn("Format: vertical with bold captions", prompt)
        self.assertIn("Constraints: 30-60 seconds each", prompt)
        self.assertIn("Speaker: Daniel", prompt)
        self.assertIn("Iteration note:", prompt)
        self.assertIn("scenes", summary["underlord_context_tip"])

    def test_tool_annotations_cover_every_tool(self) -> None:
        expected_annotations = {
            "draft_underlord_prompt": {"readOnlyHint": True, "openWorldHint": False, "destructiveHint": False},
            "wait_for_job": {"readOnlyHint": True, "openWorldHint": False, "destructiveHint": False},
            "summarize_recent_jobs": {"readOnlyHint": True, "openWorldHint": False, "destructiveHint": False},
            "list_jobs": {"readOnlyHint": True, "openWorldHint": False, "destructiveHint": False},
            "get_job": {"readOnlyHint": True, "openWorldHint": False, "destructiveHint": False},
            "list_projects": {"readOnlyHint": True, "openWorldHint": False, "destructiveHint": False},
            "get_project": {"readOnlyHint": True, "openWorldHint": False, "destructiveHint": False},
            "get_api_status": {"readOnlyHint": True, "openWorldHint": False, "destructiveHint": False},
            "get_published_project": {"readOnlyHint": True, "openWorldHint": False, "destructiveHint": False},
            "import_media_url": {"readOnlyHint": False, "openWorldHint": False, "destructiveHint": False},
            "import_local_file": {"readOnlyHint": False, "openWorldHint": False, "destructiveHint": False},
            "run_underlord_prompt": {"readOnlyHint": False, "openWorldHint": False, "destructiveHint": False},
            "remove_filler_words": {"readOnlyHint": False, "openWorldHint": False, "destructiveHint": False},
            "apply_studio_sound": {"readOnlyHint": False, "openWorldHint": False, "destructiveHint": False},
            "publish_project_simple": {"readOnlyHint": False, "openWorldHint": False, "destructiveHint": False},
            "import_project_media": {"readOnlyHint": False, "openWorldHint": False, "destructiveHint": False},
            "prompt_project_agent": {"readOnlyHint": False, "openWorldHint": False, "destructiveHint": False},
            "publish_project": {"readOnlyHint": False, "openWorldHint": False, "destructiveHint": False},
            "cancel_job": {"readOnlyHint": False, "openWorldHint": False, "destructiveHint": True},
            "create_import_url": {"readOnlyHint": False, "openWorldHint": False, "destructiveHint": False},
            "raw_api_request": {"readOnlyHint": False, "openWorldHint": True, "destructiveHint": True},
        }

        actual = {tool["name"]: tool["annotations"] for tool in self.module.TOOLS}
        self.assertEqual(actual, expected_annotations)

    def test_summarize_recent_jobs_formats_human_readable_items(self) -> None:
        result = self.module.summarize_recent_jobs_result(
            {
                "data": [
                    {
                        "job_id": "job-1",
                        "job_type": "agent",
                        "job_state": "running",
                        "project_id": "project-123",
                        "result": {"status": "success"},
                    }
                ]
            }
        )

        self.assertEqual(result["total_jobs"], 1)
        self.assertEqual(result["jobs"][0]["job_id"], "job-1")
        self.assertEqual(result["jobs"][0]["state"], "running")

    def test_summarize_projects_formats_project_items(self) -> None:
        result = self.module.summarize_projects_result(
            {
                "data": [
                    {
                        "id": "project-123",
                        "name": "Launch Video",
                        "folder_path": "Clients/Acme",
                        "created_at": "2026-05-08T12:00:00Z",
                        "updated_at": "2026-05-08T13:00:00Z",
                    }
                ],
                "pagination": {"next_cursor": "cursor-1"},
            }
        )

        self.assertEqual(result["total_projects"], 1)
        self.assertEqual(result["projects"][0]["project_id"], "project-123")
        self.assertEqual(result["next_cursor"], "cursor-1")

    def test_import_media_url_tool_returns_dry_run_without_token(self) -> None:
        result = self.module.execute_tool(
            "import_media_url",
            {
                "project_id": "project-123",
                "media_url": "https://example.com/video.mp4",
            },
        )

        self.assertFalse(result["structuredContent"]["confirmed"])
        self.assertEqual(result["structuredContent"]["helper"], "import_media_url")

    def test_import_local_file_tool_returns_dry_run_without_token(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            media_path = Path(temp_dir) / "clip.wav"
            media_path.write_bytes(b"test-media")

            result = self.module.execute_tool(
                "import_local_file",
                {
                    "project_id": "project-123",
                    "file_path": str(media_path),
                },
            )

        self.assertFalse(result["structuredContent"]["confirmed"])
        self.assertEqual(result["structuredContent"]["helper"], "import_local_file")
        self.assertIn(result["structuredContent"]["request_preview"]["content_type"], {"audio/wav", "audio/x-wav"})

    def test_draft_underlord_prompt_tool_is_read_only_without_token(self) -> None:
        result = self.module.execute_tool(
            "draft_underlord_prompt",
            {
                "action": "Summarize this into 60 seconds",
                "tone": "clear and friendly",
            },
        )

        self.assertIn("Action: Summarize this into 60 seconds", result["structuredContent"]["prompt"])
        self.assertIn("Tone: clear and friendly", result["structuredContent"]["prompt"])

    def test_run_underlord_prompt_tool_returns_dry_run_without_token(self) -> None:
        result = self.module.execute_tool(
            "run_underlord_prompt",
            {
                "project_id": "project-123",
                "composition_id": "composition-123",
                "action": "Summarize this into 60 seconds",
                "constraints": "Keep the captions, remove the music.",
                "callback_url": "https://example.com/callback",
            },
        )

        self.assertFalse(result["structuredContent"]["confirmed"])
        self.assertEqual(result["structuredContent"]["helper"], "run_underlord_prompt")
        preview = result["structuredContent"]["request_preview"]
        self.assertIn("Action: Summarize this into 60 seconds", preview["descript_request"]["prompt"])
        self.assertEqual(preview["descript_request"]["composition_id"], "composition-123")
        self.assertEqual(preview["descript_request"]["callback_url"], "https://example.com/callback")

    def test_run_underlord_prompt_accepts_project_name(self) -> None:
        result = self.module.execute_tool(
            "run_underlord_prompt",
            {
                "project_name": "New Training Cut",
                "action": "Turn this recording into a 12-18 minute training video.",
            },
        )

        preview = result["structuredContent"]["request_preview"]
        self.assertEqual(preview["descript_request"]["project_name"], "New Training Cut")

    def test_run_underlord_prompt_requires_project_target(self) -> None:
        with self.assertRaises(self.module.DescriptApiError):
            self.module.execute_tool(
                "run_underlord_prompt",
                {
                    "action": "Summarize this into 60 seconds",
                },
            )

    def test_remove_filler_words_tool_returns_dry_run_without_token(self) -> None:
        result = self.module.execute_tool(
            "remove_filler_words",
            {
                "project_id": "project-123",
            },
        )

        self.assertFalse(result["structuredContent"]["confirmed"])
        self.assertEqual(result["structuredContent"]["helper"], "remove_filler_words")

    def test_apply_studio_sound_tool_returns_dry_run_without_token(self) -> None:
        result = self.module.execute_tool(
            "apply_studio_sound",
            {
                "project_id": "project-123",
            },
        )

        self.assertFalse(result["structuredContent"]["confirmed"])
        self.assertEqual(result["structuredContent"]["helper"], "apply_studio_sound")

    def test_publish_project_simple_tool_returns_dry_run_without_token(self) -> None:
        result = self.module.execute_tool(
            "publish_project_simple",
            {
                "project_id": "project-123",
            },
        )

        self.assertFalse(result["structuredContent"]["confirmed"])
        self.assertEqual(result["structuredContent"]["helper"], "publish_project_simple")

    def test_helper_output_minimization_strips_sensitive_fields(self) -> None:
        summary = self.module.summarize_write_result(
            helper_name="publish_project_simple",
            action_summary="Started a publish job for the project.",
            response_payload={
                "project_id": "project-123",
                "project_url": "https://example.com/project-123",
                "request_id": "req-hidden",
                "internal_account_id": "acct-hidden",
                "headers": {"authorization": "Bearer secret"},
                "debug_info": "hidden",
            },
        )

        self.assertEqual(summary["raw_response"]["project_id"], "project-123")
        self.assertNotIn("request_id", summary["raw_response"])
        self.assertNotIn("internal_account_id", summary["raw_response"])
        self.assertNotIn("headers", summary["raw_response"])
        self.assertNotIn("debug_info", summary["raw_response"])

    def test_helper_output_minimization_strips_signed_upload_urls(self) -> None:
        summary = self.module.summarize_write_result(
            helper_name="import_local_file",
            action_summary="Started a direct-upload import job.",
            response_payload={
                "project_id": "project-123",
                "upload_urls": {
                    "clip.mp4": {
                        "upload_url": "https://storage.example/upload?signed=true",
                        "asset_id": "asset-123",
                    }
                },
            },
        )

        self.assertNotIn("upload_urls", summary["raw_response"])

    def test_require_api_client_error_is_tool_aware(self) -> None:
        with patch.object(self.module, "load_api_token", return_value=None):
            with self.assertRaises(self.module.DescriptApiError) as raised:
                self.module.require_api_client("list_jobs")

        message = str(raised.exception)
        self.assertIn("`list_jobs` requires a Descript API token", message)
        self.assertIn("descript_official", message)
        self.assertNotIn("Bearer", message)


if __name__ == "__main__":
    unittest.main()
