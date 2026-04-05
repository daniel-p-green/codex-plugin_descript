---
name: descript-codex-recipes
description: Use when the user wants a Codex-friendly Descript walkthrough, asks for copy-paste prompts, wants task-first help instead of API details, or is new to Descript but wants to get useful work done quickly.
---

# Descript Codex Recipes

This skill is for Codex users who think in tasks, not endpoints.

## Core Rule

Tell the user to describe the job they want done. The plugin should choose the right Descript surface for them.

- Prefer `descript_official` for conversational editing.
- Prefer helper tools on `descript_api_bridge` for beginner-friendly automation.
- Fall back to raw bridge tools only when the user needs finer control.

## Recommended First Flow

1. Start with:

```bash
python3 plugins/descript/scripts/descript_setup_wizard.py setup
```

2. Validate:

```bash
python3 plugins/descript/scripts/validate_plugin.py
```

3. Recommend one of these prompts:
   - `List my recent Descript jobs and explain what is still running.`
   - `Import this hosted video into Descript with confirm=true.`
   - `Remove filler words from project PROJECT_ID with confirm=true and wait for completion.`

## Prefer These Helper Tools

- `summarize_recent_jobs`
- `import_media_url`
- `remove_filler_words`
- `apply_studio_sound`
- `publish_project_simple`
- `wait_for_job`

## Important Notes

- Helper write tools return a dry-run summary unless `confirm=true`.
- Imports require hosted URLs, not local file paths.
- Import, publish, and agent edits may consume media minutes or AI credits.
