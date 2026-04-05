---
name: descript-api-workflows
description: Use when the user wants to automate Descript imports, Underlord edits, publishing, job polling, import URLs, or published-project metadata through the official MCP or the bundled Descript API bridge.
---

# Descript API Workflows

Use the Descript surfaces in this order:

1. Prefer `descript_official` for normal conversational Descript work when OAuth is available.
2. Use `descript_api_bridge` when the user needs a documented REST capability that is better expressed directly, especially publish flows, import URL creation, published project metadata, or explicit token-scoped automation.
3. Prefer helper tools before raw tools when the user is new to Descript or asks in goal language rather than API language.

## Safe Usage Rules

- Confirm before actions that may consume AI credits or media minutes:
  - `import_media_url`
  - `remove_filler_words`
  - `apply_studio_sound`
  - `publish_project_simple`
- Ask for hosted or pre-signed URLs. Do not assume local files can be uploaded.
- Remember that tokens are scoped to one Descript drive.
- Prefer returning a job ID immediately unless the user explicitly wants to block and wait for completion.
- For connectivity checks, prefer `list_jobs` with a small limit. The documented `/status` endpoint is marked work in progress.
- The helper tools return dry-run summaries by default. Use `confirm=true` when the user has explicitly approved the write action.

## Helper Tools First

- `summarize_recent_jobs`: best read-only starting point
- `import_media_url`: best one-file import path for beginners
- `remove_filler_words`: simple Underlord helper
- `apply_studio_sound`: simple Underlord helper
- `publish_project_simple`: simple publish helper
- `wait_for_job`: best polling helper for users who only have a `job_id`

## Recommended Sequences

### Import then poll

1. Start `import_media_url` with `confirm=true`
2. Return the `job_id`
3. Use `wait_for_job`, `get_job`, or `list_jobs` to poll

### Agent edit

1. Confirm the prompt and project ID
2. Use `remove_filler_words` or `apply_studio_sound` if the task matches
3. Otherwise fall back to `prompt_project_agent`
4. Poll with `wait_for_job` or `get_job` if needed

### Publish flow

1. Confirm publish intent
2. Run `publish_project_simple` with `confirm=true` for the common case
3. Fall back to `publish_project` for advanced options
4. Poll job status if requested
4. Fetch published metadata with `get_published_project` if the user needs the resulting artifact details

### Partner import URL flow

1. Build the schema carefully
2. Call `create_import_url`
3. Return the one-time import URL and explain expiration / one-time-use constraints

### Advanced passthrough

Use `raw_api_request` only when the user explicitly needs an advanced request shape that is still within the documented REST API.
