# Review Bundle

## Purpose

Keep the plugin packaging, validator, and user-facing docs aligned on one review contract.

## What Review Should Confirm

- The local `descript` plugin is coherent and runnable end to end.
- `descript_official` stays the default conversational surface.
- `descript_api_bridge` stays the token-backed completeness layer for documented REST workflows.
- Helper tools stay the default happy path before raw tools.
- Validation commands reflect the actual shipped files and docs.

## What Should Appear In Output

- Clear routing between the official MCP and the local REST bridge
- Explicit confirmation requirements for hosted import, local upload import, publish, and AI edit actions that may consume media minutes or AI credits
- Dry-run behavior for helper write tools unless `confirm=true`
- Underlord prompt guidance that reflects Descript's action, context, tone, format, and constraints pattern
- Public Descript skills alignment: workflow intent first, MCP/API execution second, manual fallback available
- Custom Underlord helper passes supported targeting fields directly, especially `composition_id`
- `cancel_job` is presented as destructive
- Practical limits around hosted media URLs, direct-upload signed URLs, drive-scoped tokens, and the partial `/status` endpoint

## What should not appear in output

- Secrets, API tokens, or authorization headers
- Internal debug fields, request traces, session identifiers, or hidden platform metadata unless a debugging task explicitly requires them
- Signed upload URLs from direct local-file import
- Claims of undocumented Descript parity
- Guidance that positions `raw_api_request` as the normal user path
- Generic one-line Underlord prompts when the user has provided richer task context

## Review Notes

- Prefer helper-tool examples over raw endpoint examples in beginner-facing docs.
- Keep validation non-destructive unless the task explicitly asks for live write actions.
- Treat screenshots and basic presentation assets as part of plugin completeness, not optional polish.
- Keep `python3 plugins/descript/scripts/descript_live_read_check.py` working as the dedicated proof command for local MCP `tools/list` plus one safe read-only live tool call.
