# Use Cases: Descript Codex Plugin

Date: 2026-04-04

## 1. Beginner First Run

- User opens the repo in Codex.
- User enables the local `descript` plugin.
- User runs the setup wizard.
- Wizard explains:
  - official MCP uses OAuth
  - local API bridge uses a personal API token
  - token is stored outside the repo
- User completes a safe connectivity check.

## 2. Import Hosted Media

- User has a public or pre-signed media URL.
- Codex uses either the official MCP or the local bridge import tool.
- User chooses whether to wait for completion immediately or poll later.
- Job result includes IDs and a Descript project URL.

## 3. Import Local Media

- User has one local audio or video file in the Codex workspace.
- Codex uses `import_local_file`, which dry-runs until `confirm=true`.
- The bridge asks Descript for a signed upload URL, uploads the file, and returns the job ID and project URL.

## 4. Find And Inspect Projects

- User knows a project name, folder, or ID.
- Codex uses `list_projects` or `get_project`.
- User sees project IDs, media files, and compositions before editing or publishing.

## 5. Prompt Underlord For Edits

- User provides a project ID and an edit prompt.
- User provides a composition ID when the edit should target a specific composition.
- Codex drafts or structures the prompt around action, context, tone, format, and constraints.
- Codex includes available project context references such as scenes, script selections, files, speakers, or timestamps.
- Codex confirms the action may consume AI credits.
- Tool starts the job and either returns immediately or waits for completion.
- User reviews `agent_response` and project URL when complete.

## 6. Publish And Retrieve Metadata

- User needs a token-backed REST-only workflow.
- Codex uses the local bridge to publish project media.
- User later retrieves published metadata or subtitles by slug.

## 7. Create Import URL For Partner Flow

- User wants an Edit in Descript import link from a schema.
- Codex uses the local bridge `create_import_url`.
- User receives the one-time import URL and partner-side constraints.

## 8. Job Operations And Recovery

- User needs to inspect recent jobs, check a status, or cancel a run.
- Codex uses list/get/cancel tools.
- User gets a clear answer about current state, terminal state, or failure.
