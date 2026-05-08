---
name: descript-api-workflows
description: Use when the user wants to automate Descript imports, Underlord edits, publishing, job polling, import URLs, or published-project metadata through the official MCP or the bundled Descript API bridge.
---

# Descript API Workflows

Use the Descript surfaces in this order:

1. Prefer `descript_official` for normal conversational Descript work when OAuth is available.
2. Use `descript_api_bridge` when the user needs a documented REST capability that is better expressed directly, especially publish flows, import URL creation, published project metadata, or explicit token-scoped automation.
3. Prefer helper tools before raw tools when the user is new to Descript or asks in goal language rather than API language.
4. Treat direct API tools as advanced and `raw_api_request` as advanced and unstable.

## Safe Usage Rules

- Confirm before actions that may consume AI credits or media minutes:
  - `import_media_url`
  - `import_local_file`
  - `run_underlord_prompt`
  - `remove_filler_words`
  - `apply_studio_sound`
  - `publish_project_simple`
- Ask for hosted or pre-signed URLs for `import_media_url`.
- Use `import_local_file` for one local media file; it requests a signed upload URL and uploads the file after `confirm=true`.
- Remember that tokens are scoped to one Descript drive.
- Prefer returning a job ID immediately unless the user explicitly wants to block and wait for completion.
- For connectivity checks, prefer `list_jobs` with a small limit. The documented `/status` endpoint is marked work in progress.
- The helper tools return dry-run summaries by default. Use `confirm=true` when the user has explicitly approved the write action.
- For custom Underlord prompts, use Descript's prompt elements: action, context, tone, format, and constraints.
- Add project context references when available: scenes, script selections, layers, project files, speakers, or timestamps.
- Pass `composition_id`, `project_name`, and `callback_url` as fields when they are known; do not hide API targets in prompt prose.
- For long workflows, describe intent and sequence; let the MCP/API tools handle exact calls and polling.
- Keep each Underlord API prompt self-contained. Do not assume a prior multi-turn Underlord state.
- Offer a manual Descript-app fallback for API-enabled steps.
- Before destructive transcript cuts, show surrounding transcript context and get approval.

## Helper Tools First

- `summarize_recent_jobs`: best read-only starting point
- `draft_underlord_prompt`: best no-token prompt-shaping helper
- `import_media_url`: best one-file import path for beginners
- `import_local_file`: best one-file local upload path for Codex app users
- `run_underlord_prompt`: best custom Underlord edit helper when the canned helper does not fit
- `remove_filler_words`: simple Underlord helper
- `apply_studio_sound`: simple Underlord helper
- `publish_project_simple`: simple publish helper
- `wait_for_job`: best polling helper for users who only have a `job_id`
- `list_projects` and `get_project`: best project lookup and pre-edit inspection tools

## Recommended Sequences

### Import then poll

1. Start `import_media_url` or `import_local_file` with `confirm=true`
2. Return the `job_id`
3. Use `wait_for_job`, `get_job`, or `list_jobs` to poll

### Agent edit

1. Confirm the prompt and project ID
2. Use `remove_filler_words` or `apply_studio_sound` if the task matches
3. Use `draft_underlord_prompt` if the user's request is vague
4. Use `run_underlord_prompt` for custom edits with action, context, tone, format, constraints, and the target `composition_id` when available
5. Fall back to `prompt_project_agent` only when direct payload control is needed
6. Poll with `wait_for_job` or `get_job` if needed

### Sequential editing workflow

1. Identify the original project and composition
2. Duplicate before destructive cuts when reversibility matters
3. Work from transcript evidence when audio cannot be reviewed directly
4. Show 10-15 words around proposed cut points before asking for approval
5. Send one complete Underlord instruction at a time
6. Poll each job before continuing
7. Tell the user which audio-quality details still need manual review in Descript

### Cancellation

1. Confirm the exact `job_id`
2. Treat `cancel_job` as destructive because it attempts to stop an in-flight job
3. Re-check job state after cancellation

### Publish flow

1. Confirm publish intent
2. Run `publish_project_simple` with `confirm=true` for the common case
3. Fall back to `publish_project` for advanced options
4. Poll job status if requested
5. Fetch published metadata with `get_published_project` if the user needs the resulting artifact details

### Partner import URL flow

1. Build the schema carefully
2. Call `create_import_url`
3. Return the one-time import URL and explain expiration / one-time-use constraints

### Advanced passthrough

Use `raw_api_request` only when the user explicitly needs an advanced request shape that is still within the documented REST API. It is advanced and unstable, may return raw API payloads, and is not the recommended path for normal users.
