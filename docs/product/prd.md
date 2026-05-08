# PRD: Descript Codex Plugin

Date: 2026-04-04
Owner: Daniel Green
Status: v5.1 scope

## Summary

Ship a repo-local Codex plugin for Descript that combines:

1. the official Descript remote MCP endpoint for OAuth-backed conversational workflows
2. a bundled local MCP bridge for the documented REST API
3. a beginner setup wizard and tutorial

The result should feel installable, understandable, and usable by both advanced and first-time Codex users.

## Problem Statement

Current Descript API access is split across:

- an official remote MCP endpoint
- token-based REST endpoints
- separate documentation for CLI, MCP, and direct HTTP use

That fragmentation makes Codex usage awkward. Users need one plugin package that can cover normal editing workflows, the documented REST API surface, and first-run onboarding.

## Goals

- Provide a Codex-first local plugin that works from this repo with no extra app shell.
- Expose the documented REST endpoints through a local MCP bridge.
- Keep the official remote MCP available for native OAuth-backed workflows.
- Give beginners a guided setup path for API token configuration and first validation.
- Document safe usage patterns for credit-consuming or long-running operations.

## Non-Goals

- Full SDK generation from the OpenAPI spec
- A hosted service or proxy
- A web UI
- Coverage of undocumented or partner-only capabilities beyond the public docs

## User Stories

- As a Codex user, I want to ask Descript to import hosted or local media and optionally wait for completion.
- As a Codex user, I want to find projects and inspect media/compositions before asking Underlord to edit.
- As a Codex user, I want to run Underlord edits against an existing project from a plugin-local tool surface.
- As a Codex user, I want help turning a vague Underlord request into a clear prompt with action, context, tone, format, and constraints.
- As a Codex user, I want custom Underlord jobs to pass project, composition, and callback fields as API payload fields rather than prompt prose.
- As a Codex user, I want longer Descript workflows to behave like skills: intent and sequence first, API execution second, manual fallback always available.
- As a Codex user, I want access to publish, published-project metadata, and import URL creation from the same plugin.
- As a beginner, I want a wizard that explains OAuth vs token auth and helps me set up the token-backed bridge safely.
- As a cautious user, I want the plugin docs to tell me which actions consume AI credits or media minutes before I run them.

## Functional Requirements

- Repo-local marketplace entry for `descript`
- Plugin manifest with polished metadata and exactly three starter prompts
- `.mcp.json` defining:
  - `descript_official` remote HTTP MCP
  - `descript_api_bridge` local stdio MCP server
- Local bridge tools for the documented REST surface:
  - import media job
  - direct local-file import helper
  - Underlord prompt drafting helper
  - structured custom Underlord edit helper
  - agent edit job
  - publish project media job
  - list jobs
  - get job
  - list projects
  - get project details
  - cancel job
  - get API status
  - get published project metadata
  - create import URL
- Beginner setup wizard that can persist a token outside the repo
- Tutorial and skill content that explains when to use each surface
- Validation script with static checks and local MCP smoke test

## Acceptance Criteria

- `python3 plugins/descript/scripts/validate_plugin.py` passes in a clean environment without a token
- the local bridge responds to `initialize` and `tools/list`
- the plugin manifest contains no placeholder values
- the plugin docs clearly distinguish OAuth-backed official MCP usage from token-backed bridge usage
- beginner docs include a minimal first successful workflow

## Risks

- Plugin-local stdio server launch behavior may vary across clients
- Descript's `/status` endpoint is documented as work in progress and may fail even with a valid token
- REST coverage may diverge from official MCP coverage over time
