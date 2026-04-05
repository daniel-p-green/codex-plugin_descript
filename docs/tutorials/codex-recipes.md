# Codex Recipes For Descript

## Start Here In Codex

1. Enable the local `descript` plugin from this repo.
2. Run:

   ```bash
   python3 plugins/descript/scripts/descript_setup_wizard.py setup
   ```

3. Validate:

   ```bash
   python3 plugins/descript/scripts/validate_plugin.py
   ```

## Most Common Descript Tasks

### Check setup safely

- `List my recent Descript jobs and explain what is still running.`

### Import a hosted video

- `Import this hosted video into Descript with confirm=true and wait for completion.`

### Remove filler words

- `Remove filler words from project PROJECT_ID with confirm=true and wait for completion.`

### Apply Studio Sound

- `Apply Studio Sound to project PROJECT_ID with confirm=true and wait for completion.`

### Publish a project

- `Publish project PROJECT_ID with confirm=true and wait for completion.`

### Create an Edit in Descript import URL

- `Create an Edit in Descript import URL from this schema.`

## When To Use Official MCP Vs Bridge

- Use the official MCP for normal conversational editing and exploration.
- Use the bridge helper tools when you want a task completed with safe, explicit automation.
- Use the raw bridge tools only when you need full request control.

## What Costs Credits Or Media Minutes

- `import_media_url`
- `remove_filler_words`
- `apply_studio_sound`
- `publish_project_simple`

These write actions are confirm-worthy and may consume credits or minutes depending on the job.
