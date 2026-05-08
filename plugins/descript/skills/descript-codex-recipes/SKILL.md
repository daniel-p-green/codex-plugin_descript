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
- Fall back to advanced direct API tools only when the user needs finer control.
- Treat `raw_api_request` as advanced and unstable.
- For Underlord edits, shape prompts with action, context, tone, format, and constraints.
- Attach project context when available: scenes, script selections, layers, files, speakers, or timestamps.
- Pass known API targets such as `composition_id` as fields, not only prompt text.
- For longer Descript skills, describe the workflow sequence first, keep Underlord prompts self-contained, and offer manual app fallbacks.
- For transcript cuts, show surrounding context and get approval before destructive edits.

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
   - `Import this local media file into Descript with confirm=true.`
   - `Remove filler words from project PROJECT_ID with confirm=true and wait for completion.`

## Prefer These Helper Tools

- `summarize_recent_jobs`
- `draft_underlord_prompt`
- `import_media_url`
- `import_local_file`
- `run_underlord_prompt`
- `remove_filler_words`
- `apply_studio_sound`
- `publish_project_simple`
- `wait_for_job`
- `list_projects`
- `get_project`

## Important Notes

- Helper write tools return a dry-run summary unless `confirm=true`.
- Use `import_media_url` for hosted URLs and `import_local_file` for one local media file.
- Import, publish, and agent edits may consume media minutes or AI credits.
- Advanced direct API tools are available, but they are not the default product path.
