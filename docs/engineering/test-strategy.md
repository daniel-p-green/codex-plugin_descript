# Test Strategy: Descript Codex Plugin

Date: 2026-04-04

## Scope

This repo ships static plugin assets, Markdown docs, and Python scripts. Validation should prove:

- manifests parse and contain production values
- assets and skills exist
- Python scripts compile
- the bundled MCP bridge can initialize and list tools
- every tool exposes trust/safety annotations
- helper outputs avoid banned sensitive/debug fields
- the shared internal MCP stdio probe stays reliable for validator, live-read CLI, and tests

## Static Checks

- Parse:
  - `.agents/plugins/marketplace.json`
  - `plugins/descript/.codex-plugin/plugin.json`
  - `plugins/descript/.mcp.json`
- Assert no `[TODO:` placeholders remain in plugin-facing artifacts.
- Assert exactly three default prompts in the plugin manifest.
- Assert referenced assets and skill files exist.
- Assert screenshots exist in the plugin manifest.
- Assert every tool exposes `readOnlyHint`, `openWorldHint`, and `destructiveHint`.
- Assert write-tool descriptions state side effects explicitly.
- Assert docs position helper tools as the recommended happy path and mark `raw_api_request` as advanced.
- Assert Descript-style Underlord prompt helpers stay in the documented tool list.

## Script Checks

- Run `python3 -m py_compile plugins/descript/scripts/*.py`
- Run `python3 plugins/descript/scripts/validate_plugin.py --static-only`
- Run `python3 plugins/descript/scripts/descript_live_read_check.py` when a token is configured

## MCP Bridge Smoke Test

- Spawn the local bridge over stdio.
- Send `initialize`.
- Send `tools/list`.
- Assert the documented REST tools are exposed.
- Assert every listed tool includes the required annotations.

## Optional Network Checks

- Reachability check for `https://api.descript.com/v2/mcp`
- With a valid token present:
  - safe connectivity via `list_jobs(limit=1)`
  - direct MCP read proof via `tools/list` plus `summarize_recent_jobs(limit=1)`
  - optional project lookup via `list_projects(limit=1)`
  - optional `get_job` if a known job ID is available

## Explicitly Manual / Opt-In

- import media
- direct local-file upload
- custom Underlord edit
- agent edit
- publish media

These may consume media minutes, AI credits, or mutate account state and should not run by default.
