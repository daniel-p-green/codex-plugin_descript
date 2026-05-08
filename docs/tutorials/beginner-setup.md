# Beginner Setup Tutorial

This is the canonical tutorial for getting the Descript plugin fully functional in Codex.

## Goal

Get a beginner from zero to a safe, validated Descript setup in Codex.

## Fully Functional Means

For this repo, "fully functional" means all of the following are true:

- the local `descript` plugin is enabled in Codex
- the official Descript MCP is reachable
- the local token-backed bridge is configured
- `python3 plugins/descript/scripts/validate_plugin.py` passes
- `python3 plugins/descript/scripts/descript_live_read_check.py` passes
- you can run one safe read prompt successfully
- you understand that helper write flows stay opt-in and require `confirm=true`

This does not mean write-path helpers run automatically, and it does not include ChatGPT-hosted OAuth/app behavior.

## Main Rule

Describe the job you want done. The plugin should pick the right Descript surface for you.

## Prerequisites

- Codex can open this repo
- Python 3 is installed
- You have a Descript account

## What This Plugin Is

- `descript_official`: the normal OAuth-backed MCP surface for conversational editing
- `descript_api_bridge`: the local token-backed completeness layer for documented REST workflows
- helper tools: the default safe path for common jobs
- advanced direct API tools: the fallback when helper tools are not expressive enough

## Walkthrough

1. Enable the local `descript` plugin from this repo.
2. Let Codex connect `descript_official` through OAuth when prompted.
3. Run:

   ```bash
   python3 plugins/descript/scripts/descript_setup_wizard.py setup
   ```

4. If you want full REST coverage, create a Descript API token in Descript Settings -> API tokens and paste it into the wizard.
5. Run:

   ```bash
   python3 plugins/descript/scripts/validate_plugin.py
   ```

6. Prove the live read path end to end:

   ```bash
   python3 plugins/descript/scripts/descript_live_read_check.py
   ```

7. Run the first safe prompt:

   - `List my recent Descript jobs and explain what is still running.`

8. Run the first opt-in write prompt:

   - `Import this hosted video into Descript with confirm=true and wait for completion.`
   - or `Import this local media file into Descript with confirm=true and wait for completion.`
   - or `Run an Underlord prompt on PROJECT_ID and COMPOSITION_ID with confirm=true using action, context, tone, format, and constraints.`
   - or `Remove filler words from project PROJECT_ID with confirm=true and wait for completion.`

## What Success Looks Like

- `validate_plugin.py` reports static validation passed, MCP bridge smoke test passed, official MCP reachable, and a live REST `list_jobs(limit=1)` check if a token is configured
- `descript_live_read_check.py` reports:
  - `Live read check passed.`
  - `Read tool: summarize_recent_jobs`
  - the expected read-only annotations
  - a job count, which may legitimately be `0`
- the safe read prompt returns either a recent job summary or an empty jobs list without error

## What Dry-Run Looks Like

Helper write tools do not execute unless you pass `confirm=true`.

Expected dry-run behavior:

- the tool explains the planned action
- the tool says the action was not yet confirmed
- the tool tells you to rerun with `confirm=true`
- no Descript job is started

## Common Failure Messages

- `requires a Descript API token`
  - the local bridge is not configured yet, or Codex is not seeing the saved token
- `Bridge check failed`
  - the token is present but the REST call failed
- `Official MCP: unreachable`
  - the hosted MCP endpoint could not be reached from the current network
- `Jobs returned: 0`
  - this is not a failure; it usually means the account has no recent jobs available through the API

## Troubleshooting

### No token

- Run `python3 plugins/descript/scripts/descript_setup_wizard.py setup`
- Or set `DESCRIPT_API_TOKEN`
- Or point `DESCRIPT_API_TOKEN_FILE` at a token/config file

### No jobs returned

- Treat `0` jobs as a valid read result
- Start with the safe prompt anyway so Codex can confirm the tool routing

### Official MCP reachable but REST token failing

- Re-run the wizard and replace the token
- Confirm the token belongs to the intended Descript drive
- Run `python3 plugins/descript/scripts/validate_plugin.py` again

### Media import requirements

- Use public or pre-signed URLs for `import_media_url`.
- Use `import_local_file` for one local media file. It asks Descript for a signed upload URL, uploads the file, then lets the import job process it.
- Direct uploads may take time and can consume media minutes.

### Drive-scoped token mismatch

- Descript tokens are scoped to one drive
- If project IDs or publish targets look wrong, regenerate the token in the correct drive context

## Notes

- Use hosted or pre-signed URLs for URL import, or `import_local_file` for one local media file.
- Import, publish, and AI edit actions are explicit write operations.
- Beginner bridge helpers return dry-run summaries unless `confirm=true`.
- Better Underlord prompts usually include action, context, tone, format, and constraints.
- Attach project context when available: scenes, script selections, layers, project files, speakers, or timestamps.
- Target custom Underlord bridge jobs with `project_id` and, when relevant, `composition_id`.
- The bridge stores tokens outside the repo by default.
- The official MCP remains the preferred OAuth path; the token-backed bridge is the completeness layer.
- Advanced direct API tools and `raw_api_request` are not the recommended starting point for beginners.
- ChatGPT-hosted OAuth/app-grade auth is Phase 2 and is not part of this local stdio bridge.
