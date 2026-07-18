---
name: scroll-my-world
description: Build or integrate a cinematic landing page where scrolling scrubs through a seamless chain of pre-rendered camera clips. Use for Higgsfield-generated scroll-through brand worlds, continuous virtual walkthroughs, diorama journeys, product films, native portrait variants, seam diagnosis, and integration of the bundled dependency-free web runtime from Claude Code, Codex, OpenCode, Kimi Code CLI, Qwen Code, or another SKILL.md-compatible agent.
---

# Scroll My World

Build a scroll-driven cinematic journey from generated or existing video clips. Treat asset generation and browser playback as separate systems joined by a measurable frame-handoff contract. The default paid pipeline uses the official Higgsfield CLI; existing frame-lockable media providers remain valid.

## Non-negotiable rules

- Preserve both image continuity and camera-velocity continuity at every seam.
- Compare decoded frames from final encoded deliverables; never infer continuity from prompts or source stills.
- Obtain explicit approval before spending generation credits or starting a native portrait chain.
- Render mobile clips natively in portrait when requested. Label a landscape crop as a fallback.
- Keep one video model and visual preamble across a chain unless the user approves a documented exception.
- Do not use browser automation, screenshots, recordings, or traces. Use tests, decoded-frame validation, DOM inspection, and user-provided visual evidence.
- Return the runtime controller's `destroy()` method from framework integrations.

## Workflow

When asked about installation, agent support, Grok, or Ollama, read
[agent-compatibility.md](references/agent-compatibility.md). Use
`scripts/install_agent_skill.py` to list targets or print a dry-run plan. Add
`--execute` only after the user approves a global installation.

### 0. Check the toolchain

1. Run `python3 scripts/check_environment.py --require-higgsfield` for a Higgsfield build, or without the flag when validating only existing media. Resolve the script relative to this skill directory.
2. For a Higgsfield build, confirm the `higgsfield` CLI exists. If it is missing, show the official installation options and let the user approve installation. Ask the user to run `higgsfield auth login` when authentication is required; do not handle credentials.
3. Inspect the live model schemas with `higgsfield model get`. Require start-image support for sequential chains and both start- and end-image support for connector chains.
4. When Codex image generation is available, offer it as the still-image source. Use one still source for the entire build.

Read [higgsfield-pipeline.md](references/higgsfield-pipeline.md) before executing Higgsfield commands.

### 1. Define the brief

Ask only for information that cannot be inferred safely:

1. Ask the subject as an open question.
2. Capture the brand name, tone, four to six colors, and art direction.
3. Propose five to seven ordered story beats and let the user edit them.
4. Ask whether native portrait rendering is required and state that it approximately doubles video generation.
5. Inspect available providers, model schemas, authentication, and live credit balance.
6. Use the provider's cost command when available. Otherwise calibrate with one still and one short video. Include reroll headroom, state the total, then obtain approval.

Read [generation-workflow.md](references/generation-workflow.md) before creating paid assets. Never start a paid generation merely because the user requested the finished page; credit spending needs its own explicit approval after the estimate.

### 2. Choose the camera architecture

- Use a sequential forward chain for realistic walkthroughs, hospitality, property, industrial processes, and any experience where reversing direction would read as a rewind.
- Use independent dives plus aerial connectors only for miniature, map-like, or diorama worlds where pulling out between scenes is intentional.

Do not add an end image merely to force a destination when it reverses camera direction. Prompt the destination and hand the next clip the previous clip's actual final frame.

### 3. Prove the runtime without credits

Copy `assets/runtime/` and `assets/demo/` into a project. Generate the deterministic control assets:

```bash
python3 scripts/build_synthetic_demo.py
```

Serve `assets/` over HTTP and review `demo/` manually. Do not use `file://`; the runtime fetches clips into Blob URLs.

### 4. Generate and encode assets

Use a shared, byte-identical visual preamble for every still. Generate all desktop stills before video and reject visibly off-style stills before spending on motion. For floating dioramas, use `scripts/knockout.py` only on poster copies; retain solid-background stills as video inputs.

Follow [prompt-patterns.md](references/prompt-patterns.md) for still, sequential-leg, dive, and connector prompts. Follow [higgsfield-pipeline.md](references/higgsfield-pipeline.md) for copyable provider commands. Follow [asset-contract.md](references/asset-contract.md) for exact boundary extraction, encoding, mobile variants, and the seam manifest.

### 5. Validate every seam

Run validation against the final encoded files:

```bash
python3 scripts/validate_seams.py --manifest path/to/seams.json --report path/to/seam-report.json
```

Do not ship when validation fails. Fix the handoff, trim, scale, or encode mismatch and rerun it. A crossfade is insurance for tiny codec differences, not a substitute for matching content.

### 6. Integrate the runtime

Read [runtime-integration.md](references/runtime-integration.md), then copy:

- `assets/runtime/scroll-core.js`
- `assets/runtime/scroll-my-world.js`
- `assets/runtime/scroll-my-world.css`

Mount the journey into a dedicated container. Keep surrounding page content outside that container. Save the returned controller and call `controller.destroy()` on unmount.

### 7. Verify

Run:

- the project's unit tests and static checks;
- the seam validator for desktop and portrait chains;
- reduced-motion DOM checks confirming video is not fetched;
- keyboard checks for section navigation and calls to action;
- manual phone review using user-provided evidence when visual judgment remains.

Report which checks ran, which were skipped, and whether generation costs remain unspent.

## Bundled resources

- `scripts/extract_boundary_frame.py` — extract the true first or final decoded frame.
- `scripts/check_environment.py` — report required command/Pillow readiness and optional SDK credential presence without printing values.
- `scripts/install_agent_skill.py` — plan or run credential-free installation for native agents and OpenCode model bridges.
- `scripts/validate_seams.py` — calculate SSIM across encoded clip boundaries and return a failing exit code on mismatch.
- `scripts/build_synthetic_demo.py` — create deterministic desktop and native portrait demo chains without generation credits.
- `scripts/knockout.py` — remove only a flat border-connected still background while preserving enclosed matching details.
- `references/generation-workflow.md` — intake, provider qualification, budgeting, and camera architecture.
- `references/agent-compatibility.md` — native agent targets plus Grok/xAI and Ollama routing through OpenCode.
- `references/higgsfield-pipeline.md` — current CLI preflight, still/video recipes, architecture-specific chaining, and recovery.
- `references/asset-contract.md` — frame handoff, encoding, manifests, and validation.
- `references/prompt-patterns.md` — cohesive still and motion prompt structures.
- `references/runtime-integration.md` — configuration, lifecycle, responsive media, and framework integration.
- `assets/runtime/` — dependency-free ES-module runtime and CSS.
- `assets/demo/` — standalone integration example.
