# Descript Plugin

Local plugin contents for Codex.

## Components

- `.codex-plugin/plugin.json`: plugin manifest
- `.mcp.json`: official Descript MCP plus local REST bridge
- `skills/`: workflow and onboarding guidance
- `scripts/descript_api_mcp.py`: stdio MCP bridge for the documented REST API
- `scripts/descript_setup_wizard.py`: beginner token setup wizard
- `scripts/validate_plugin.py`: static validation and MCP smoke test

## Task-First Flow

- Use the official MCP for normal conversational editing.
- Use the bridge helper tools for explicit Codex automation:
  - `summarize_recent_jobs`
  - `import_media_url`
  - `remove_filler_words`
  - `apply_studio_sound`
  - `publish_project_simple`
  - `wait_for_job`

## Quick Start

```bash
python3 scripts/descript_setup_wizard.py setup
python3 scripts/validate_plugin.py
```
