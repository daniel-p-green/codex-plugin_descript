# AGENTS.md

## Project Snapshot

- Repository: `codex-plugin_descript`
- Stack: Markdown docs, plugin-local JSON manifests, Python 3 utility scripts, plugin-local MCP config
- Product: Community Codex plugin for Descript's official MCP plus a local bridge for the documented REST API

## Success Contract

Start each non-trivial task by making these explicit:

- Done means the local `descript` plugin is coherent, runnable, and documented end to end.
- Tested by static validation plus the bundled MCP bridge smoke test before completion.
- No changes to unrelated repos, global config, or Descript account state unless the task explicitly requires it.

## Execution Contract

1. For non-trivial work, write a 3-step plan before editing.
2. Keep the implementation simple and reversible.
3. Prefer static files, small scripts, and explicit behavior over abstractions.
4. If a task can consume Descript credits or media minutes, call that out before executing it.

## Skill Routing

- Use `start-idea` when the scope changes materially and docs need to be refreshed.
- Use `openai-docs` only for Codex / ChatGPT platform integration questions.
- Use `systematic-debugging` before changing behavior to fix a failure.
- Use `requesting-code-review` before handoff when changes are substantial.

## Verification

Run these before claiming completion:

- Lint: `python3 -m py_compile plugins/descript/scripts/*.py`
- Test: `python3 plugins/descript/scripts/validate_plugin.py`
- Build: `python3 plugins/descript/scripts/validate_plugin.py --static-only`

Include a short risk summary covering:

- runtime assumptions
- auth or token assumptions
- network-dependent validation gaps

## Commands

- Dev: `python3 plugins/descript/scripts/descript_setup_wizard.py`
- Test: `python3 plugins/descript/scripts/validate_plugin.py`
- Lint: `python3 -m py_compile plugins/descript/scripts/*.py`
- Build: `python3 plugins/descript/scripts/validate_plugin.py --static-only`

## Guardrails

- Do not commit secrets, tokens, or drive identifiers.
- Prefer non-destructive validation; imports, agent edits, and publish actions are opt-in.
- Treat the official remote MCP as the default Descript surface and the local REST bridge as the completeness layer.
- Do not promise unsupported Descript outcomes such as local file upload or guaranteed publish/export parity beyond the documented endpoints.

## Retrospective

End each task with:

- What would we do differently next time?
