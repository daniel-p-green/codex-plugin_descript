---
name: descript-beginner-setup
description: Use when the user is new to this plugin, asks for setup help, wants a tutorial or wizard, needs to configure a Descript API token, or is unsure whether to use the official MCP or the direct API bridge.
---

# Descript Beginner Setup

Use this skill for first-run onboarding.

## Goal

Get the user from zero to a safe first successful Descript workflow in Codex.

## Workflow

1. Start with the Codex-first rule:
   - tell the user to describe the job, not the transport
   - prefer `descript_official` for normal conversational editing
   - prefer `descript_api_bridge` when they need publish, import URL creation, or explicit token-backed automation
2. Ask the user to run the wizard:

```bash
python3 plugins/descript/scripts/descript_setup_wizard.py setup
```

3. If they want the full REST surface, tell them to create a Descript API token in Descript Settings -> API tokens and paste it into the wizard.
4. Use helper tools first:
   - `summarize_recent_jobs`
   - `import_media_url`
   - `remove_filler_words`
   - `apply_studio_sound`
   - `publish_project_simple`
5. After setup, tell them to validate:

```bash
python3 plugins/descript/scripts/validate_plugin.py
```

6. Recommend a safe first prompt:
   - `List my recent Descript jobs.`
   - `Explain which Descript surface you would use for this task and why.`
   - `Import this hosted video into Descript with confirm=true.`

## Important Notes

- The direct API bridge stores tokens outside the repo by default.
- Imports require hosted or pre-signed URLs. Local file upload is not supported by the documented REST import flow.
- Import, publish, and Underlord edit actions may consume media minutes or AI credits.
- Beginner helper tools return dry-run summaries unless `confirm=true`.
