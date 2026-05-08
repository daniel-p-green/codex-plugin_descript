#!/usr/bin/env python3
from __future__ import annotations

import argparse
import getpass
from pathlib import Path

from descript_api_common import (
    DEFAULT_BASE_URL,
    DescriptApiClient,
    DescriptApiError,
    default_config_path,
    delete_token_config,
    is_official_mcp_reachable,
    load_api_token,
    load_saved_config,
    save_token_config,
)


NEXT_PROMPTS = [
    "List my recent Descript jobs and explain what is still running.",
    "Draft an Underlord prompt for this edit using action, context, tone, format, and constraints.",
    "Import this hosted video into Descript with confirm=true and wait for completion.",
    "Import this local media file into Descript with confirm=true and wait for completion.",
    "Remove filler words from project PROJECT_ID with confirm=true and wait for completion.",
]


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Codex-first onboarding wizard for the Descript plugin."
    )
    parser.add_argument(
        "mode",
        nargs="?",
        default="setup",
        choices=["setup", "status", "test", "reset"],
        help="Wizard mode. Defaults to setup.",
    )
    parser.add_argument("--config-path", help="Override the default token config path.")
    parser.add_argument("--token", help="Descript API token. If omitted, setup prompts for it.")
    parser.add_argument("--no-test", action="store_true", help="Skip the safe live API connectivity check in setup mode.")
    parser.add_argument("--yes", action="store_true", help="Skip confirmation prompts for reset mode.")
    return parser.parse_args()


def resolve_path(args: argparse.Namespace) -> Path:
    return Path(args.config_path).expanduser() if args.config_path else default_config_path()


def prompt_for_token() -> str:
    token = getpass.getpass("Paste your Descript API token (input hidden): ").strip()
    if not token:
        raise DescriptApiError("No token was provided.")
    return token


def explain_surface_choice() -> None:
    print("Which surface should I use?")
    print("- Start with the official Descript MCP for normal conversational editing inside Codex.")
    print("- Use the local API bridge when you need publishing, import URL creation, or explicit token-backed automation.")
    print("- Describe the job in Codex first. The plugin should usually choose the right surface for you.")
    print()


def print_next_prompts() -> None:
    print("Your next prompts:")
    for prompt in NEXT_PROMPTS:
        print(f"- {prompt}")


def run_safe_test(token: str) -> tuple[bool, str]:
    client = DescriptApiClient(token)
    try:
        client.list_jobs({"limit": 1})
        return True, "token-backed bridge check passed with list_jobs(limit=1)"
    except DescriptApiError as exc:
        return False, str(exc)


def print_status(config_path: Path) -> None:
    print("Descript Codex status")
    print(f"Config path: {config_path}")
    print(f"REST API base URL: {DEFAULT_BASE_URL}")
    print()

    config_exists = config_path.exists()
    if config_exists:
        print("Token config: present")
        try:
            config = load_saved_config(config_path)
            saved_at = config.get("saved_at")
            if saved_at:
                print(f"Saved at: {saved_at}")
        except DescriptApiError as exc:
            print(f"Token config: unreadable ({exc})")
    else:
        print("No token config found.")

    reachable, message = is_official_mcp_reachable()
    print(f"Official MCP: {message}")

    token = load_api_token(config_path)
    if token:
        ok, bridge_message = run_safe_test(token)
        status = "passed" if ok else "failed"
        print(f"Bridge token test: {status} ({bridge_message})")
    else:
        print("Bridge token test: skipped (no token configured)")


def run_setup(args: argparse.Namespace, config_path: Path) -> int:
    print("Descript Codex beginner setup")
    print()
    print("This plugin is optimized for Codex users who may be new to Descript.")
    print("Describe the job first; the plugin should choose the right Descript surface for you.")
    print()
    explain_surface_choice()
    print(f"Token config path: {config_path}")
    print(f"REST API base URL: {DEFAULT_BASE_URL}")
    print()

    token = args.token.strip() if args.token else prompt_for_token()
    if not token:
        raise DescriptApiError("No token was provided.")

    save_token_config(token, config_path)

    reachable, message = is_official_mcp_reachable()
    print(f"Official MCP check: {message}")

    tested = False
    bridge_message = "skipped"
    if not args.no_test:
        ok, bridge_message = run_safe_test(token)
        if not ok:
            raise DescriptApiError(f"Bridge connectivity check failed: {bridge_message}")
        tested = True

    print()
    print("Setup complete.")
    print(f"Saved token config to: {config_path}")
    print(f"Bridge check: {'passed' if tested else 'skipped'} ({bridge_message})")
    print()
    print("Next steps:")
    print("- Canonical walkthrough: docs/tutorials/beginner-setup.md")
    print("- Run: python3 plugins/descript/scripts/validate_plugin.py")
    print("- Run: python3 plugins/descript/scripts/descript_live_read_check.py")
    print("- Safe first prompt: List my recent Descript jobs.")
    print("- Prompt helper: Draft an Underlord prompt with action, context, tone, format, and constraints.")
    print("- First import prompt: Import this hosted video into Descript with confirm=true.")
    print("- Local import prompt: Import this local media file into Descript with confirm=true.")
    print("- First edit prompt: Remove filler words from project PROJECT_ID with confirm=true.")
    print()
    print_next_prompts()
    return 0


def run_test_mode(config_path: Path) -> int:
    token = load_api_token(config_path)
    if not token:
        print("No token configured. Run setup first.")
        return 1

    reachable, message = is_official_mcp_reachable()
    print(f"Official MCP check: {message}")
    ok, bridge_message = run_safe_test(token)
    if not ok:
        print(f"Bridge check failed: {bridge_message}")
        return 1
    print(f"Bridge check passed: {bridge_message}")
    return 0


def run_reset_mode(args: argparse.Namespace, config_path: Path) -> int:
    if not config_path.exists():
        print(f"No token config found at: {config_path}")
        return 0

    if not args.yes:
        answer = input(f"Delete token config at {config_path}? [y/N] ").strip().lower()
        if answer not in {"y", "yes"}:
            print("Reset cancelled.")
            return 0

    delete_token_config(config_path)
    print(f"Deleted token config: {config_path}")
    return 0


def main() -> int:
    args = parse_args()
    config_path = resolve_path(args)

    try:
        if args.mode == "setup":
            return run_setup(args, config_path)
        if args.mode == "status":
            print_status(config_path)
            return 0
        if args.mode == "test":
            return run_test_mode(config_path)
        if args.mode == "reset":
            return run_reset_mode(args, config_path)
        raise DescriptApiError(f"Unsupported mode: {args.mode}")
    except DescriptApiError as exc:
        print(f"Setup failed: {exc}")
        if exc.payload is not None:
            print(exc.payload)
        return 1
    except KeyboardInterrupt:
        print("\nSetup cancelled.")
        return 130


if __name__ == "__main__":
    raise SystemExit(main())
