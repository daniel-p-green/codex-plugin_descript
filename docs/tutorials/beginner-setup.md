# Beginner Setup Tutorial

## Goal

Get a beginner from zero to a safe, validated Descript setup in Codex.

## Main Rule

Describe the job you want done. The plugin should pick the right Descript surface for you.

## Prerequisites

- Codex can open this repo
- Python 3 is installed
- You have a Descript account

## Walkthrough

1. Enable the local `descript` plugin from this repo.
2. Let Codex connect `descript_official` through OAuth when prompted.
3. Run:

   ```bash
   python3 plugins/descript/scripts/descript_setup_wizard.py setup
   ```

4. If you want full REST coverage, create a Descript API token in Descript Settings -> API tokens and paste it into the wizard.
5. Run:

   ```bash
   python3 plugins/descript/scripts/validate_plugin.py
   ```

6. Try one safe prompt:

   - `List my recent Descript jobs.`
   - `Import this hosted video into Descript with confirm=true.`
   - `Explain which Descript surface you would use for publish workflows and why.`

## Notes

- Use hosted or pre-signed URLs for media import.
- Import, publish, and AI edit actions are explicit write operations.
- Beginner bridge helpers return dry-run summaries unless `confirm=true`.
- The bridge stores tokens outside the repo by default.
