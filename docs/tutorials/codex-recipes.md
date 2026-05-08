# Codex Recipes For Descript

Use [`docs/tutorials/beginner-setup.md`](/Users/danielgreen/Documents/GitHub/codex-plugin_descript/docs/tutorials/beginner-setup.md) as the canonical setup and troubleshooting walkthrough. This file is only for post-setup prompt recipes.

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

4. Prove the live read path:

   ```bash
   python3 plugins/descript/scripts/descript_live_read_check.py
   ```

## Most Common Descript Tasks

### Check setup safely

- `List my recent Descript jobs and explain what is still running.`

### Import a hosted video

- `Import this hosted video into Descript with confirm=true and wait for completion.`

### Import a local media file

- `Import this local media file into Descript with confirm=true and wait for completion.`

### Find a project

- `Find Descript projects named Q2 review and show me the project IDs.`

### Inspect a project

- `Inspect project PROJECT_ID and list its media files and compositions.`

### Draft an Underlord prompt

- `Draft an Underlord prompt to turn this 60-minute podcast into 5-6 short clips for Instagram and TikTok. Keep them punchy, vertical, captioned, and 30-60 seconds each.`

### Run a custom Underlord edit

- `Run an Underlord prompt on project PROJECT_ID and composition COMPOSITION_ID with confirm=true: summarize this into 60 seconds, keep it friendly and professional, include captions, and focus on one key insight.`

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
- Use the advanced direct API tools only when helper tools are not expressive enough.
- Use `raw_api_request` only when you need full documented request control and understand that it is advanced and unstable.

## What Costs Credits Or Media Minutes

- `import_media_url`
- `import_local_file`
- `run_underlord_prompt`
- `remove_filler_words`
- `apply_studio_sound`
- `publish_project_simple`

These write actions are confirm-worthy and may consume credits or minutes depending on the job.

## Better Underlord Prompts

Use Descript's own prompt pattern:

- Action: the edit or generation job
- Context: audience, channel, or use case
- Tone: casual, polished, instructional, punchy, cinematic, and so on
- Format: clips, captions, aspect ratio, chapter markers, template output, image/video style
- Constraints: length, sections to remove, things to avoid, brand rules

Attach project context when available through Descript or the official MCP: scenes, selected script passages, layers, files, speakers, or timestamps. If the first result is close, ask for a small adjustment. If it did too much, say what to keep and what to remove.

When calling the local bridge, pass supported targeting fields directly instead of burying them in the prompt:

- `project_id`: existing project target
- `composition_id`: existing composition target
- `project_name`: new project target
- `callback_url`: completion callback for external systems

## Workflow Skill Pattern

For longer edits, follow the pattern in Descript's public skills repo:

- describe the workflow intent and sequence first
- let MCP/API tools handle exact calls and polling
- include a manual Descript-app fallback for API steps
- keep each Underlord prompt self-contained
- show transcript context before destructive cuts
- duplicate before cutting when preserving the original matters
- treat audio fades, trim edges, and volume envelopes as human-review items
