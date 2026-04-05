# Test Strategy: Descript Codex Plugin

Date: 2026-04-04

## Scope

This repo ships static plugin assets, Markdown docs, and Python scripts. Validation should prove:

- manifests parse and contain production values
- assets and skills exist
- Python scripts compile
- the bundled MCP bridge can initialize and list tools

## Static Checks

- Parse:
  - `.agents/plugins/marketplace.json`
  - `plugins/descript/.codex-plugin/plugin.json`
  - `plugins/descript/.mcp.json`
- Assert no `[TODO:` placeholders remain in plugin-facing artifacts.
- Assert exactly three default prompts in the plugin manifest.
- Assert referenced assets and skill files exist.

## Script Checks

- Run `python3 -m py_compile plugins/descript/scripts/*.py`
- Run `python3 plugins/descript/scripts/validate_plugin.py --static-only`

## MCP Bridge Smoke Test

- Spawn the local bridge over stdio.
- Send `initialize`.
- Send `tools/list`.
- Assert the documented REST tools are exposed.

## Optional Network Checks

- Reachability check for `https://api.descript.com/v2/mcp`
- With a valid token present:
  - safe connectivity via `list_jobs(limit=1)`
  - optional `get_job` if a known job ID is available

## Explicitly Manual / Opt-In

- import media
- agent edit
- publish media

These may consume media minutes, AI credits, or mutate account state and should not run by default.
