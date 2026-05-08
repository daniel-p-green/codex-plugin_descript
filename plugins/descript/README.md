# Descript Plugin

Local plugin contents for Codex.

## Components

- `.codex-plugin/plugin.json`: plugin manifest
- `.mcp.json`: official Descript MCP plus local REST bridge
- `skills/`: workflow and onboarding guidance
- `scripts/descript_api_mcp.py`: stdio MCP bridge for the documented REST API
- `scripts/descript_live_read_check.py`: dedicated live-read proof for `tools/list` plus one safe read-only tool call
- `scripts/descript_setup_wizard.py`: beginner token setup wizard
- `scripts/validate_plugin.py`: static validation and MCP smoke test

## Task-First Flow

- Use the official MCP for normal conversational editing.
- Use the bridge helper tools for explicit Codex automation:
  - `draft_underlord_prompt`
  - `summarize_recent_jobs`
  - `import_media_url`
  - `import_local_file`
  - `run_underlord_prompt`
  - `remove_filler_words`
  - `apply_studio_sound`
  - `publish_project_simple`
  - `wait_for_job`
- Use advanced direct API tools only when helper tools are not expressive enough.
- Treat `raw_api_request` as advanced and unstable.

## Quick Start

Run these from the repo root:

```bash
python3 plugins/descript/scripts/descript_setup_wizard.py setup
python3 plugins/descript/scripts/validate_plugin.py
python3 plugins/descript/scripts/descript_live_read_check.py
```

Canonical user walkthrough:

- [`docs/tutorials/beginner-setup.md`](/Users/danielgreen/Documents/GitHub/codex-plugin_descript/docs/tutorials/beginner-setup.md)

## Trust Defaults

- Helper workflows are the default product story.
- Every bridge tool now exposes annotations for read-only, open-world, and destructive impact.
- Helper outputs are minimized to avoid leaking secrets, debug payloads, or internal-only fields.
