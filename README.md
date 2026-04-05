# Descript Codex Plugin

`descript` is a repo-local, Codex-first plugin for working with Descript in two modes:

- the official Descript remote MCP endpoint for OAuth-backed conversational workflows
- a bundled local MCP bridge for the documented token-based REST API

It also includes a beginner setup wizard, task-first helper tools, guided skills, and a validation script so first-time users can get from zero to a safe working setup without hand-editing config.

## Start Here In Codex

Use this rule first:

- Describe the job you want done.
- Let the plugin pick the right Descript surface.
- Use the bridge helper tools when you want a safe, explicit automation flow.

Quick start:

```bash
python3 plugins/descript/scripts/descript_setup_wizard.py setup
python3 plugins/descript/scripts/validate_plugin.py
```

Then try:

- `List my recent Descript jobs and explain what is still running.`
- `Import this hosted video into Descript with confirm=true and wait for completion.`
- `Remove filler words from project PROJECT_ID with confirm=true and wait for completion.`

## What This Is

- A local Codex plugin packaged in this repo
- A community wrapper around official Descript surfaces
- A practical way to use Descript from Codex for imports, Underlord edits, publishing, import URLs, and job polling

## What This Is Not

- Not an official Descript-published plugin
- Not a standalone SDK
- Not a web app
- Not a promise of undocumented Descript API support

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
  - `summarize_recent_jobs`
  - `import_media_url`
  - `remove_filler_words`
  - `apply_studio_sound`
  - `publish_project_simple`
  - `wait_for_job`
- Public tools:
  - `import_project_media`
  - `prompt_project_agent`
  - `publish_project`
  - `list_jobs`
  - `get_job`
  - `cancel_job`
  - `get_api_status`
  - `get_published_project`
  - `create_import_url`
  - `raw_api_request`
- Supported endpoints:
  - `POST /jobs/import/project_media`
  - `POST /jobs/agent`
  - `POST /jobs/publish`
  - `GET /jobs`
  - `GET /jobs/{job_id}`
  - `DELETE /jobs/{job_id}`
  - `GET /status`
  - `GET /published_projects/{publishedProjectSlug}`
  - `POST /edit_in_descript/schema`

## Most Common Descript Tasks

- Check setup safely:
  - `List my recent Descript jobs and explain what is still running.`
- Import one hosted video:
  - `Import this hosted video into Descript with confirm=true and wait for completion.`
- Remove filler words:
  - `Remove filler words from project PROJECT_ID with confirm=true and wait for completion.`
- Apply Studio Sound:
  - `Apply Studio Sound to project PROJECT_ID with confirm=true and wait for completion.`
- Publish a project:
  - `Publish project PROJECT_ID with confirm=true and wait for completion.`
- Create an Edit in Descript import URL:
  - `Create an Edit in Descript import URL from this schema.`

## Beginner Tutorial

### Step 1: Open The Repo In Codex

This repo includes a local marketplace entry at [`/.agents/plugins/marketplace.json`](/Users/danielgreen/Documents/GitHub/codex-plugin_descript/.agents/plugins/marketplace.json). Open the repo in Codex and enable the local `descript` plugin.

### Step 2: Use The Official MCP First

For normal editing workflows, let Codex connect the official Descript MCP with OAuth. The first connection should trigger the Descript login flow in supported clients.

### Step 3: Run The Beginner Wizard

For full REST API support, run:

```bash
python3 plugins/descript/scripts/descript_setup_wizard.py setup
```

The wizard will:

- explain which Descript surface to use in plain language
- help you create or paste a Descript API token
- store the token outside the repo
- report official MCP reachability
- optionally run a safe bridge connectivity check
- show recommended Codex prompts

### Step 4: Validate The Plugin

```bash
python3 plugins/descript/scripts/validate_plugin.py
```

## When To Use Official MCP Vs Bridge

- Use `descript_official` for normal conversational editing inside Codex.
- Use the bridge helper tools when you want an explicit automated action with safe defaults.
- Use the raw bridge tools when you need full payload control.

## Example Prompts

- `Use the Descript beginner setup skill and walk me through first-run setup.`
- `List my recent Descript jobs and explain what is still running.`
- `Import this hosted MP4 into Descript with confirm=true and wait for completion.`
- `Remove filler words from project PROJECT_ID with confirm=true and wait for completion.`
- `Apply Studio Sound to project PROJECT_ID with confirm=true and wait for completion.`
- `Publish project PROJECT_ID with confirm=true and wait for completion.`
- `Create an Edit in Descript import URL from this schema.`

## Skills

- [`plugins/descript/skills/descript-beginner-setup/SKILL.md`](/Users/danielgreen/Documents/GitHub/codex-plugin_descript/plugins/descript/skills/descript-beginner-setup/SKILL.md)
- [`plugins/descript/skills/descript-api-workflows/SKILL.md`](/Users/danielgreen/Documents/GitHub/codex-plugin_descript/plugins/descript/skills/descript-api-workflows/SKILL.md)
- [`plugins/descript/skills/descript-codex-recipes/SKILL.md`](/Users/danielgreen/Documents/GitHub/codex-plugin_descript/plugins/descript/skills/descript-codex-recipes/SKILL.md)
- [`docs/tutorials/codex-recipes.md`](/Users/danielgreen/Documents/GitHub/codex-plugin_descript/docs/tutorials/codex-recipes.md)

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

## Current Descript Limitations

These are called out in the official docs and matter for plugin users:

- No direct local file upload for the documented REST import flow. Use public or pre-signed media URLs.
- Import, publish, and AI edit operations can consume media minutes and AI credits.
- Tokens are scoped to a single Descript drive.
- Job history is limited.
- `GET /status` is documented as work in progress and may return an error even though the endpoint exists.
- Beginner bridge helpers return dry-run summaries unless `confirm=true`.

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
