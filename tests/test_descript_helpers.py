from __future__ import annotations

import importlib.util
import sys
import unittest
from pathlib import Path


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


if __name__ == "__main__":
    unittest.main()
