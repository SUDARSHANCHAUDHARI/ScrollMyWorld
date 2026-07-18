---
name: scroll-my-world
description: Build or integrate a cinematic landing page where scrolling scrubs through a seamless chain of pre-rendered camera clips. Use for scroll-driven brand journeys, continuous virtual walkthroughs, generated diorama worlds, product films, native portrait variants, seam diagnosis, and integration of the bundled dependency-free web runtime.
---

# Scroll My World

Build a scroll-driven cinematic journey from generated or existing video clips. Treat asset generation and browser playback as separate systems joined by a measurable frame-handoff contract.

## Non-negotiable rules

- Preserve both image continuity and camera-velocity continuity at every seam.
- Compare decoded frames from final encoded deliverables; never infer continuity from prompts or source stills.
- Obtain explicit approval before spending generation credits or starting a native portrait chain.
- Render mobile clips natively in portrait when requested. Label a landscape crop as a fallback.
- Keep one video model and visual preamble across a chain unless the user approves a documented exception.
- Do not use browser automation, screenshots, recordings, or traces. Use tests, decoded-frame validation, DOM inspection, and user-provided visual evidence.
- Return the runtime controller's `destroy()` method from framework integrations.

## Workflow

### 1. Define the brief

Ask only for information that cannot be inferred safely:

1. Ask the subject as an open question.
2. Capture the brand name, tone, four to six colors, and art direction.
3. Propose five to seven ordered story beats and let the user edit them.
4. Ask whether native portrait rendering is required and state that it approximately doubles video generation.
5. Inspect available providers, model schemas, authentication, and live credit balance.
6. Calibrate cost with one still and one short video when pricing is not exposed, then obtain approval.

Read [generation-workflow.md](references/generation-workflow.md) before creating paid assets.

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

Use a shared, byte-identical visual preamble for every still. Generate all desktop stills before video and reject visibly off-style stills before spending on motion.

Follow [prompt-patterns.md](references/prompt-patterns.md) for still, sequential-leg, dive, and connector prompts. Follow [asset-contract.md](references/asset-contract.md) for exact boundary extraction, encoding, mobile variants, and the seam manifest.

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
- `scripts/validate_seams.py` — calculate SSIM across encoded clip boundaries and return a failing exit code on mismatch.
- `scripts/build_synthetic_demo.py` — create deterministic desktop and native portrait demo chains without generation credits.
- `references/generation-workflow.md` — intake, provider qualification, budgeting, and camera architecture.
- `references/asset-contract.md` — frame handoff, encoding, manifests, and validation.
- `references/prompt-patterns.md` — cohesive still and motion prompt structures.
- `references/runtime-integration.md` — configuration, lifecycle, responsive media, and framework integration.
- `assets/runtime/` — dependency-free ES-module runtime and CSS.
- `assets/demo/` — standalone integration example.
