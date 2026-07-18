#!/usr/bin/env python3
"""Check the Scroll My World toolchain without exposing credential values."""

from __future__ import annotations

import argparse
import json
import os
import platform
import shutil
from typing import Callable, Mapping, Optional


COMMANDS = ("ffmpeg", "ffprobe", "jq", "curl", "higgsfield", "codex")
CORE_COMMANDS = ("ffmpeg", "ffprobe")
HIGGSFIELD_COMMANDS = ("higgsfield", "jq", "curl")


def has_pillow() -> bool:
    try:
        import PIL  # noqa: F401
    except ImportError:
        return False
    return True


def build_report(
    *,
    env: Optional[Mapping[str, str]] = None,
    which: Callable[[str], Optional[str]] = shutil.which,
    pillow_available: Optional[bool] = None,
    require_higgsfield: bool = False,
) -> dict:
    """Return readiness metadata containing presence flags, never secret values."""
    environment = os.environ if env is None else env
    commands = {command: bool(which(command)) for command in COMMANDS}
    pillow = has_pillow() if pillow_available is None else pillow_available

    combined_sdk_credentials = bool(environment.get("HF_CREDENTIALS"))
    split_sdk_credentials = bool(
        environment.get("HF_API_KEY") and environment.get("HF_API_SECRET")
    )
    if combined_sdk_credentials:
        sdk_source = "HF_CREDENTIALS"
    elif split_sdk_credentials:
        sdk_source = "HF_API_KEY + HF_API_SECRET"
    else:
        sdk_source = None

    required_commands = list(CORE_COMMANDS)
    if require_higgsfield:
        required_commands.extend(HIGGSFIELD_COMMANDS)

    ready = pillow and all(commands[command] for command in required_commands)
    notes = [
        "Higgsfield CLI authentication uses `higgsfield auth login`; no project token is required.",
        "HF_* variables are optional and apply only to a custom official-SDK adapter.",
    ]
    if not commands["higgsfield"]:
        notes.append("Install the Higgsfield CLI before running a paid generation pipeline.")

    return {
        "ready": ready,
        "requiredHiggsfield": require_higgsfield,
        "commands": commands,
        "python": {
            "version": platform.python_version(),
            "pillow": pillow,
        },
        "credentials": {
            "higgsfield_cli": {
                "mode": "device-flow",
                "project_env_required": False,
            },
            "higgsfield_sdk": {
                "configured": combined_sdk_credentials or split_sdk_credentials,
                "source": sdk_source,
            },
        },
        "notes": notes,
    }


def render_text(report: dict) -> str:
    lines = []
    for command, available in report["commands"].items():
        lines.append(f"{'PASS' if available else 'MISS'} command: {command}")
    lines.append(
        f"{'PASS' if report['python']['pillow'] else 'MISS'} Python Pillow"
    )
    sdk = report["credentials"]["higgsfield_sdk"]
    lines.append(
        f"INFO optional Higgsfield SDK credentials: "
        f"{'configured via ' + sdk['source'] if sdk['configured'] else 'not configured'}"
    )
    lines.extend(f"INFO {note}" for note in report["notes"])
    lines.append("READY" if report["ready"] else "NOT READY")
    return "\n".join(lines)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Check local media-generation prerequisites without printing secrets."
    )
    parser.add_argument("--json", action="store_true", help="Print machine-readable output")
    parser.add_argument(
        "--require-higgsfield",
        action="store_true",
        help="Treat the Higgsfield CLI as required for readiness",
    )
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    report = build_report(require_higgsfield=args.require_higgsfield)
    if args.json:
        print(json.dumps(report, indent=2, sort_keys=True))
    else:
        print(render_text(report))
    return 0 if report["ready"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
