# Idea Brief: Descript Codex Plugin

Date: 2026-04-04
Repository: `codex-plugin_descript`
Working stack: Markdown, JSON manifests, Python 3 scripts, plugin-local MCP config

## 1) Problem

Descript offers an official remote MCP endpoint for conversational editing, but advanced Codex users still need a clear repo-local plugin package, beginner onboarding, and access to the documented REST API surface that may extend beyond MCP coverage. Today that means too much hand setup, fragmented docs, and no safe starter path for first-time users.

## 2) Target User

- Primary user: Codex users who want to automate Descript imports, edits, publishing workflows, and job polling from a local plugin.
- Secondary user: beginners who need a guided first-run setup for OAuth and API token configuration.
- Out of scope: non-Codex packaging, browser UI dashboards, and a full standalone SDK.

## 3) Outcome

Users can install one repo-local plugin that:

- connects to Descript's official MCP with OAuth
- exposes the documented REST API through a local bridge for fuller coverage
- includes a beginner setup wizard and tutorial
- gives Codex clear skill guidance for safe, effective Descript workflows

## 4) Success Signals

- Leading indicator: the plugin validates locally and the bundled bridge responds to `initialize` and `tools/list`
- Lagging indicator: a beginner can complete setup with the wizard and run a safe connectivity check without editing code
- Manual acceptance check: Codex sees the local plugin, the official MCP endpoint is reachable, and the local bridge exposes the documented API tools

## 5) Constraints

- Technical: keep the repo lightweight, avoid a full app stack, and prefer zero-dependency Python where practical
- Product: clearly separate official Descript surfaces from community plugin code
- Safety: no token storage in repo files, and destructive API actions remain explicit and opt-in

## 6) Non-Goals

- This effort will not build a custom frontend app or dashboard.
- This effort will not try to reverse engineer private or undocumented Descript endpoints.
- This effort will not automate a live Descript account without explicit user-triggered authentication or tokens.

## 7) Assumptions

- The documented Descript REST API is the correct source of truth for "full functionality" in this repo.
- The official Descript MCP endpoint remains available at `https://api.descript.com/v2/mcp`.
- Python 3 is available in the Codex environment.

## 8) Open Questions

- Whether future Codex plugin packaging will support richer first-run UI than a terminal wizard.
- Whether Descript expands the REST surface enough to justify codegen from OpenAPI later.
