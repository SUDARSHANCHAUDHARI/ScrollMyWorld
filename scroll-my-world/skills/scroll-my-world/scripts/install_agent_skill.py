#!/usr/bin/env python3
"""Plan or run a Scroll My World installation for supported AI agents."""

from __future__ import annotations

import argparse
import json
import shlex
import subprocess
from typing import Callable, Sequence


DEFAULT_SOURCE = (
    "https://github.com/SUDARSHANCHAUDHARI/ScrollMyWorld/"
    "tree/main/scroll-my-world/skills/scroll-my-world"
)
SKILLS_CLI_PACKAGE = "skills@1.5.19"

NATIVE_AGENTS = {
    "claude-code": "Claude Code",
    "codex": "OpenAI Codex",
    "opencode": "OpenCode",
    "kimi-code-cli": "Kimi Code CLI",
    "qwen-code": "Qwen Code",
    "gemini-cli": "Gemini CLI",
    "github-copilot": "GitHub Copilot",
    "cursor": "Cursor",
    "trae": "Trae",
    "trae-cn": "Trae CN",
}

MODEL_BACKENDS = {
    "ollama": {
        "label": "Ollama",
        "host": "opencode",
        "note": (
            "Ollama is a local model runtime. Install the skill for OpenCode, then "
            "configure OpenCode's Ollama provider and select the local model."
        ),
    },
    "grok": {
        "label": "Grok (xAI)",
        "host": "opencode",
        "note": (
            "Grok is an xAI model backend. Install the skill for OpenCode, then "
            "connect OpenCode to xAI and select a Grok model."
        ),
    },
}

ALIASES = {
    "claude": "claude-code",
    "codex-cli": "codex",
    "copilot": "github-copilot",
    "kimi": "kimi-code-cli",
    "qwen": "qwen-code",
    "xai": "grok",
}


def build_catalog() -> dict:
    """Return compatibility metadata without reading credentials or local config."""
    return {
        "nativeAgents": dict(NATIVE_AGENTS),
        "modelBackends": {
            key: {"label": value["label"], "host": value["host"]}
            for key, value in MODEL_BACKENDS.items()
        },
        "aliases": dict(ALIASES),
        "skillsCli": SKILLS_CLI_PACKAGE,
        "source": DEFAULT_SOURCE,
    }


def _normalize_requests(requested: Sequence[str]) -> list[str]:
    normalized: list[str] = []
    for raw_name in requested:
        name = raw_name.strip().lower()
        if name == "all":
            candidates = ["*"]
        else:
            candidates = [ALIASES.get(name, name)]

        for candidate in candidates:
            if (
                candidate != "*"
                and candidate not in NATIVE_AGENTS
                and candidate not in MODEL_BACKENDS
            ):
                supported = ", ".join((*NATIVE_AGENTS, *MODEL_BACKENDS))
                raise ValueError(
                    f"Unsupported agent or model: {raw_name}. Supported: {supported}"
                )
            if candidate not in normalized:
                normalized.append(candidate)
    if not normalized:
        raise ValueError("Select at least one agent or model backend")
    return normalized


def _command_parts(source: str, install_targets: Sequence[str]) -> list[str]:
    parts = ["npx", SKILLS_CLI_PACKAGE, "add", source, "-g"]
    for target in install_targets:
        parts.extend(("-a", target))
    parts.append("-y")
    return parts


def build_install_plan(
    requested: Sequence[str],
    *,
    source: str = DEFAULT_SOURCE,
) -> dict:
    """Build a credential-free skills CLI plan for agents and model bridges."""
    normalized = _normalize_requests(requested)
    install_targets: list[str] = []
    model_backends: list[str] = []
    notes: list[str] = []

    for name in normalized:
        if name == "*":
            target = "*"
        elif name in NATIVE_AGENTS:
            target = name
        else:
            backend = MODEL_BACKENDS[name]
            target = backend["host"]
            model_backends.append(name)
            notes.append(backend["note"])
        if target == "*":
            install_targets = ["*"]
        elif target not in install_targets and "*" not in install_targets:
            install_targets.append(target)

    parts = _command_parts(source, install_targets)
    return {
        "requested": normalized,
        "source": source,
        "installTargets": install_targets,
        "modelBackends": model_backends,
        "command": shlex.join(parts),
        "notes": " ".join(notes),
    }


def render_catalog() -> str:
    lines = ["Common native SKILL.md agents:"]
    lines.extend(f"  {agent:<16} {label}" for agent, label in NATIVE_AGENTS.items())
    lines.append("Model backends via OpenCode:")
    lines.extend(
        f"  {backend:<16} {metadata['label']}"
        for backend, metadata in MODEL_BACKENDS.items()
    )
    lines.append("Use --agent all for the pinned registry; this is an intentional bulk target.")
    lines.append("Use --agent NAME to print a plan; add --execute to install globally.")
    return "\n".join(lines)


def execute_plan(
    plan: dict,
    *,
    runner: Callable = subprocess.run,
    emit: Callable[[str], None] = print,
) -> int:
    """Execute a prepared plan and report missing local tooling cleanly."""
    try:
        completed = runner(
            _command_parts(plan["source"], plan["installTargets"]),
            check=False,
        )
    except OSError as error:
        emit(f"ERROR unable to run npx {SKILLS_CLI_PACKAGE}: {error}")
        return 127
    return completed.returncode


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description=(
            "Install the portable Scroll My World skill for supported agents. "
            "Commands are dry-run plans unless --execute is supplied."
        )
    )
    parser.add_argument(
        "--agent",
        action="append",
        default=[],
        help="Agent/model ID; repeat for multiple targets or use 'all'",
    )
    parser.add_argument(
        "--source",
        default=DEFAULT_SOURCE,
        help="Git URL or local path passed to the Vercel skills CLI",
    )
    parser.add_argument("--json", action="store_true", help="Print JSON output")
    parser.add_argument(
        "--execute",
        action="store_true",
        help=f"Run the generated npx {SKILLS_CLI_PACKAGE} add command",
    )
    parser.add_argument("--list", action="store_true", help="List supported targets")
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    if args.list or not args.agent:
        catalog = build_catalog()
        output = (
            json.dumps(catalog, indent=2, sort_keys=True)
            if args.json
            else render_catalog()
        )
        print(output)
        return 0

    try:
        plan = build_install_plan(args.agent, source=args.source)
    except ValueError as error:
        print(f"ERROR {error}")
        return 2

    print(json.dumps(plan, indent=2, sort_keys=True) if args.json else plan["command"])
    if plan["notes"] and not args.json:
        print(f"NOTE {plan['notes']}")

    if not args.execute:
        if not args.json:
            print("DRY RUN: rerun with --execute to install globally.")
        return 0

    return execute_plan(plan)


if __name__ == "__main__":
    raise SystemExit(main())
