# Descript Codex Plugin

`descript` is a repo-local, Codex-first plugin for working with Descript in two modes:

- the official Descript remote MCP endpoint for OAuth-backed conversational workflows
- a bundled local MCP bridge for the documented token-based REST API

It also includes a beginner setup wizard, task-first helper tools, guided skills, review-ready screenshots, and a validation script so first-time users can get from zero to a safe working setup without hand-editing config.

Canonical tutorial:

- [`docs/tutorials/beginner-setup.md`](/Users/danielgreen/Documents/GitHub/codex-plugin_descript/docs/tutorials/beginner-setup.md)

## Start Here In Codex

Use this rule first:

- Describe the job you want done.
- Let the plugin pick the right Descript surface.
- Use the bridge helper tools when you want a safe, explicit automation flow.
- Treat direct API tools as advanced.

Quick start:

```bash
python3 plugins/descript/scripts/descript_setup_wizard.py setup
python3 plugins/descript/scripts/validate_plugin.py
```

Dedicated live-read proof:

```bash
python3 plugins/descript/scripts/descript_live_read_check.py
```

Then try:

- `List my recent Descript jobs and explain what is still running.`
- `Import this hosted video into Descript with confirm=true and wait for completion.`
- `Import this local media file into Descript with confirm=true and wait for completion.`
- `Remove filler words from project PROJECT_ID with confirm=true and wait for completion.`

## What This Is

- A local Codex plugin packaged in this repo
- A community wrapper around official Descript surfaces
- A practical way to use Descript from Codex for imports, Underlord edits, publishing, import URLs, and job polling
- A trust-first local plugin whose default story is helper workflows first, advanced passthrough second

## What This Is Not

- Not an official Descript-published plugin
- Not a standalone SDK
- Not a web app
- Not a promise of undocumented Descript API support

## Fully Functional Checklist

For this product, fully functional means:

- the local `descript` plugin is enabled in Codex
- the official MCP is reachable
- the local token-backed bridge is configured
- `python3 plugins/descript/scripts/validate_plugin.py` passes
- `python3 plugins/descript/scripts/descript_live_read_check.py` passes
- one safe read prompt works
- write helpers remain explicit and opt-in with `confirm=true`

## Included Surfaces

### 1. Official MCP

Bundled as `descript_official` in [`plugins/descript/.mcp.json`](/Users/danielgreen/Documents/GitHub/codex-plugin_descript/plugins/descript/.mcp.json).

- URL: `https://api.descript.com/v2/mcp`
- Auth: OAuth in supported clients
- Best for: normal conversational Descript workflows

### 2. Local REST API Bridge

Bundled as `descript_api_bridge` in [`plugins/descript/.mcp.json`](/Users/danielgreen/Documents/GitHub/codex-plugin_descript/plugins/descript/.mcp.json), implemented by [`plugins/descript/scripts/descript_api_mcp.py`](/Users/danielgreen/Documents/GitHub/codex-plugin_descript/plugins/descript/scripts/descript_api_mcp.py).

- Auth: Descript personal API token
- Best for: full documented REST coverage, especially publish and import URL flows
- Beginner helper tools:
  - `draft_underlord_prompt`
  - `summarize_recent_jobs`
  - `import_media_url`
  - `import_local_file`
  - `run_underlord_prompt`
  - `remove_filler_words`
  - `apply_studio_sound`
  - `publish_project_simple`
  - `wait_for_job`
- Advanced direct API tools:
  - `import_project_media`
  - `prompt_project_agent`
  - `publish_project`
  - `list_jobs`
  - `get_job`
  - `list_projects`
  - `get_project`
  - `cancel_job`
  - `get_api_status`
  - `get_published_project`
  - `create_import_url`
  - `raw_api_request`
- Advanced and unstable:
  - `raw_api_request` is an escape hatch for power users. It stays available for compatibility, but it is not the recommended path for normal users.
- Supported endpoints:
  - `POST /jobs/import/project_media`
  - `POST /jobs/agent`
  - `POST /jobs/publish`
  - `GET /jobs`
  - `GET /jobs/{job_id}`
  - `DELETE /jobs/{job_id}`
  - `GET /projects`
  - `GET /projects/{project_id}`
  - `GET /status`
  - `GET /published_projects/{publishedProjectSlug}`
  - `POST /edit_in_descript/schema`

## Most Common Descript Tasks

- Check setup safely:
  - `List my recent Descript jobs and explain what is still running.`
- Import one hosted video:
  - `Import this hosted video into Descript with confirm=true and wait for completion.`
- Import one local media file:
  - `Import this local media file into Descript with confirm=true and wait for completion.`
- Remove filler words:
  - `Remove filler words from project PROJECT_ID with confirm=true and wait for completion.`
- Apply Studio Sound:
  - `Apply Studio Sound to project PROJECT_ID with confirm=true and wait for completion.`
- Publish a project:
  - `Publish project PROJECT_ID with confirm=true and wait for completion.`
- Create an Edit in Descript import URL:
  - `Create an Edit in Descript import URL from this schema.`
- Find or inspect projects:
  - `Find Descript projects named Q2 and show their project IDs.`
  - `Inspect project PROJECT_ID and list its media files and compositions.`

## Tutorial

Use the canonical walkthrough in [`docs/tutorials/beginner-setup.md`](/Users/danielgreen/Documents/GitHub/codex-plugin_descript/docs/tutorials/beginner-setup.md) for:

- initial install and enablement
- token setup
- validator and live-read proof commands
- first safe prompt and first opt-in write prompt
- expected success output, dry-run output, and troubleshooting

## When To Use Official MCP Vs Bridge

- Use `descript_official` for normal conversational editing inside Codex.
- Use the bridge helper tools when you want an explicit automated action with safe defaults.
- Use the advanced direct API tools only when helper tools are not expressive enough.
- Use `raw_api_request` only when you explicitly need a documented request shape with full payload control.

## Example Prompts

- `Use the Descript beginner setup skill and walk me through first-run setup.`
- `List my recent Descript jobs and explain what is still running.`
- `Draft an Underlord prompt to turn this podcast into 5 short vertical clips for TikTok.`
- `Run an Underlord prompt on PROJECT_ID and COMPOSITION_ID with action, context, tone, format, and constraints, using confirm=true.`
- `Import this hosted MP4 into Descript with confirm=true and wait for completion.`
- `Import this local WAV into Descript with confirm=true and wait for completion.`
- `Find projects with "podcast" in the name.`
- `Remove filler words from project PROJECT_ID with confirm=true and wait for completion.`
- `Apply Studio Sound to project PROJECT_ID with confirm=true and wait for completion.`
- `Publish project PROJECT_ID with confirm=true and wait for completion.`
- `Create an Edit in Descript import URL from this schema.`

## Skills

- [`plugins/descript/skills/descript-beginner-setup/SKILL.md`](/Users/danielgreen/Documents/GitHub/codex-plugin_descript/plugins/descript/skills/descript-beginner-setup/SKILL.md)
- [`plugins/descript/skills/descript-api-workflows/SKILL.md`](/Users/danielgreen/Documents/GitHub/codex-plugin_descript/plugins/descript/skills/descript-api-workflows/SKILL.md)
- [`plugins/descript/skills/descript-codex-recipes/SKILL.md`](/Users/danielgreen/Documents/GitHub/codex-plugin_descript/plugins/descript/skills/descript-codex-recipes/SKILL.md)
- [`docs/tutorials/codex-recipes.md`](/Users/danielgreen/Documents/GitHub/codex-plugin_descript/docs/tutorials/codex-recipes.md)

## Underlord Prompt Guidance

Descript's help center recommends clear prompts built from the pieces that matter for the job:

- Action: what needs doing
- Context: who it is for or where it will be used
- Tone: how it should feel
- Format: what the output should look like
- Constraints: rules like length, channel, aspect ratio, or what to avoid

Use `draft_underlord_prompt` when the user is still shaping the request. Use `run_underlord_prompt` when they are ready to start a custom edit job on a project with `confirm=true`.

When working through the official MCP or inside Descript, attach relevant project context when available: scenes, script selections, layers, project files, speakers, or timestamps. For complex edits, break the work into steps and iterate from the result.

For `run_underlord_prompt`, prefer `project_id` plus `composition_id` when editing an existing composition. Use `project_name` only when creating a new project from an agent job. Use `callback_url` when another service needs a completion notification.

## Descript Public Skills

Descript also maintains a public skills repo:

- [descriptinc/skills](https://github.com/descriptinc/skills)

Use those skills as workflow examples, not as a replacement for this Codex plugin. Their pattern is useful here:

- skills describe what to do and when
- the MCP connection or API client handles exact calls, parameters, and polling
- API-enabled steps should have a manual fallback in the Descript app
- transcript-based cuts should show surrounding context and get approval before destructive edits
- long workflows should stay sequential and self-contained, especially when calling Underlord

The `podcast-edit` skill is a good reference for non-destructive editing: duplicate before cutting, ignore or mute filler words when reversibility matters, poll jobs until completion, and leave audio-quality judgments such as fades, trim edges, and volume envelopes for human review.

## Wizard And Config

The token-backed bridge reads from:

1. `DESCRIPT_API_TOKEN`
2. `DESCRIPT_API_TOKEN_FILE`
3. `~/.config/descript-codex-plugin/config.json`

The wizard writes the default config file and locks its permissions on POSIX systems.

## Validation

Static validation and MCP smoke test:

```bash
python3 plugins/descript/scripts/validate_plugin.py
```

Static-only validation:

```bash
python3 plugins/descript/scripts/validate_plugin.py --static-only
```

Dedicated live-read proof:

```bash
python3 plugins/descript/scripts/descript_live_read_check.py
```

The validator now checks:

- tool annotations on every bridge tool
- write-tool descriptions for explicit side effects
- helper-first positioning in the docs
- representative helper output redaction rules

See the review-ready scenarios in [`docs/product/review-bundle.md`](/Users/danielgreen/Documents/GitHub/codex-plugin_descript/docs/product/review-bundle.md).

## Output Minimization Policy

The local bridge is intentionally conservative about helper outputs:

- no tokens, secrets, authorization headers, or password-like fields are echoed
- no broad debug, trace, or internal-only payload fields are returned in helper summaries
- helper workflows return user-relevant identifiers and URLs first
- raw payloads are preserved only on advanced/direct tools where that extra detail is part of the purpose

This keeps the default product surface auditable while preserving a power-user escape hatch.

## Current Descript Limitations

These are called out in the official docs and matter for plugin users:

- Hosted URL imports require public or pre-signed URLs that Descript servers can download and that support HTTP Range requests.
- Direct local-file import is supported through `import_local_file`, which first asks Descript for a signed upload URL, then uploads one local media file.
- Import, publish, and AI edit operations can consume media minutes and AI credits.
- Canceling a job is destructive; confirm the exact `job_id` before using `cancel_job`.
- Tokens are scoped to a single Descript drive.
- Job history is limited to 30 days.
- `GET /status` is documented as work in progress and may return an error even though the endpoint exists.
- Beginner bridge helpers return dry-run summaries unless `confirm=true`.

## Review Bundle

For a structured reviewer/demo package, use:

- [`docs/product/review-bundle.md`](/Users/danielgreen/Documents/GitHub/codex-plugin_descript/docs/product/review-bundle.md)

It includes expected prompts, expected tools, expected output shape, and what should not appear in output.

## ChatGPT Developer Mode Appendix

ChatGPT Developer mode can connect directly to the official Descript MCP:

- Enable Developer mode in ChatGPT
- Create an app from remote MCP
- Use `https://api.descript.com/v2/mcp`

The local REST bridge and token wizard in this repo are Codex-oriented and are not packaged as a ChatGPT-hosted app.

Reference:
- [ChatGPT Developer mode](https://developers.openai.com/api/docs/guides/developer-mode/)
- [Descript API help article](https://help.descript.com/hc/en-us/articles/43370311322509-Descript-API)

## Claude Code Appendix

Descript's help docs show this manual setup for Claude Code:

```bash
claude mcp add descript --transport http https://api.descript.com/v2/mcp
```

This repo still adds value in Claude Code as documentation and as a reference implementation for a direct REST bridge, but the packaged local plugin is optimized for Codex first.

## Key Files

- [`README.md`](/Users/danielgreen/Documents/GitHub/codex-plugin_descript/README.md)
- [`plugins/descript/.codex-plugin/plugin.json`](/Users/danielgreen/Documents/GitHub/codex-plugin_descript/plugins/descript/.codex-plugin/plugin.json)
- [`plugins/descript/.mcp.json`](/Users/danielgreen/Documents/GitHub/codex-plugin_descript/plugins/descript/.mcp.json)
- [`plugins/descript/scripts/descript_api_mcp.py`](/Users/danielgreen/Documents/GitHub/codex-plugin_descript/plugins/descript/scripts/descript_api_mcp.py)
- [`plugins/descript/scripts/descript_setup_wizard.py`](/Users/danielgreen/Documents/GitHub/codex-plugin_descript/plugins/descript/scripts/descript_setup_wizard.py)
- [`plugins/descript/scripts/validate_plugin.py`](/Users/danielgreen/Documents/GitHub/codex-plugin_descript/plugins/descript/scripts/validate_plugin.py)
