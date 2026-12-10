# Scroll My World

![Version](https://img.shields.io/badge/version-0.3.0-E15C3D)
![Agent Skill](https://img.shields.io/badge/Agent%20Skill-SKILL.md-17181D)
![Node](https://img.shields.io/badge/Node-%3E%3D20-339933?logo=node.js&logoColor=white)
![License](https://img.shields.io/badge/License-MIT-blue)

Scroll My World is a portable AI-agent skill for creating immersive cinematic websites
where scrolling controls a seamless chain of pre-rendered camera clips. It combines a
guided generation workflow, measurable frame-handoff rules, native desktop and portrait
media support, decoded-frame seam validation, and a dependency-free browser runtime.

The project works with Claude Code, OpenAI Codex, OpenCode, Kimi Code CLI, Qwen Code,
Gemini CLI, GitHub Copilot, Cursor, Trae, and other `SKILL.md`-compatible coding agents.
Model backends such as Grok, Ollama, Kimi/Moonshot, Qwen, MiniMax, and Z.AI/GLM can run
the same skill through a tool-capable host such as OpenCode.

> This is a private repository. GitHub installation and release links require access to
> `SUDARSHANCHAUDHARI/ScrollMyWorld`.

## Table of contents

- [Why Scroll My World](#why-scroll-my-world)
- [How it works](#how-it-works)
- [Features](#features)
- [Supported AI agents and models](#supported-ai-agents-and-models)
- [Installation](#installation)
- [Requirements](#requirements)
- [Credentials and security](#credentials-and-security)
- [Using the skill](#using-the-skill)
- [Generation architecture](#generation-architecture)
- [Asset and seam contract](#asset-and-seam-contract)
- [Browser runtime](#browser-runtime)
- [No-credit demo](#no-credit-demo)
- [Development and verification](#development-and-verification)
- [Project structure](#project-structure)
- [Release](#release)
- [Known limitation](#known-limitation)
- [Author and maintainer](#author-and-maintainer)
- [Attribution and license](#attribution-and-license)

## Why Scroll My World

Traditional scroll animation often moves flat layers or interpolates transforms in the
browser. Scroll My World uses another approach: the camera motion is rendered into video,
then scroll position acts as the playback clock. The result can feel like a continuous
journey through a brand, product, place, process, or miniature world.

The difficult part is not playback alone. Adjacent clips must agree on their boundary
image and camera direction. This project treats generation and playback as separate
systems connected by a measurable asset contract:

```text
decoded_final_frame(clip A) ≈ decoded_first_frame(clip B)
camera_velocity_end(clip A) continues camera_velocity_start(clip B)
```

The first condition prevents a visible pop. The second prevents the camera from appearing
to reverse or stutter at the handoff.

## How it works

```mermaid
flowchart LR
    A["Brief, story beats, palette"] --> B["Cost estimate and approval"]
    B --> C["Scene stills"]
    C --> D["Frame-locked video chain"]
    D --> E["Final encoding"]
    E --> F["Decoded seam validation"]
    F --> G["Scroll-driven browser runtime"]
```

1. The agent gathers the subject, brand, visual direction, ordered story beats, mobile
   requirement, provider, and budget.
2. It qualifies the selected model from its live schema and estimates generation cost.
3. It stops for explicit approval before starting any paid batch.
4. It generates cohesive stills using one shared visual preamble.
5. It builds either a sequential forward chain or a dive-and-connector chain.
6. It extracts exact decoded boundary frames and encodes the final deliverables.
7. It validates each desktop and portrait seam with SSIM.
8. It integrates only validated assets into the bundled runtime.

## Features

- Guided creative brief with editable story beats, copy, palette, and art direction.
- Explicit cost estimation and approval before paid generation.
- Higgsfield production workflow with live model-schema qualification.
- Support for existing frame-lockable media when no provider generation is required.
- Sequential forward journeys for grounded, realistic walkthroughs.
- Independent dives plus aerial connectors for intentional miniature or diorama worlds.
- Exact first and final decoded-frame extraction.
- SSIM-based seam validation with failing exit codes.
- Complete native `9:16` portrait chains instead of unlabelled landscape crops.
- Dependency-free ES-module browser runtime and CSS.
- Real two-layer crossfades around clip boundaries.
- Bounded Blob-backed media memory with URL revocation.
- Responsive desktop/mobile source switching and desktop fallback.
- Reduced-motion mode that uses posters without fetching video.
- Native-button section navigation, semantic headings, and lifecycle cleanup.
- Deterministic no-credit desktop and portrait demonstration assets.
- Claude marketplace packaging, Codex plugin packaging, and portable `SKILL.md`
  distribution from one implementation.

## Supported AI agents and models

### Native skill hosts

The repository pins the Vercel skills CLI at `1.5.19`. The helper includes these common
targets and can delegate to the pinned CLI's broader agent registry with `--agent all`.

| Agent host | Skills CLI target | Support path |
| --- | --- | --- |
| Claude Code | `claude-code` | Native marketplace or portable skill |
| OpenAI Codex | `codex` | Portable skill plus `agents/openai.yaml` |
| OpenCode | `opencode` | Portable skill and model-provider bridge |
| Kimi Code CLI | `kimi-code-cli` | Portable skill |
| Qwen Code | `qwen-code` | Portable skill |
| Gemini CLI | `gemini-cli` | Portable skill |
| GitHub Copilot | `github-copilot` | Portable skill |
| Cursor | `cursor` | Portable skill |
| Trae | `trae` | Portable skill |
| Trae CN | `trae-cn` | Portable skill |

See the complete routing notes in
[agent-compatibility.md](scroll-my-world/skills/scroll-my-world/references/agent-compatibility.md).

### Model backends through OpenCode

Grok and Ollama are model backends rather than standalone `SKILL.md` hosts. OpenCode
provides the filesystem, skill loader, and tool execution required by the workflow.

| Model/provider | Host | Notes |
| --- | --- | --- |
| Grok / xAI | OpenCode | Connect xAI, then select a Grok model |
| Ollama | OpenCode | Configure the local Ollama endpoint and select a tool-capable model |
| Kimi / Moonshot | OpenCode | Select a supported Moonshot or compatible provider |
| Qwen | OpenCode | Select a provider exposing the required Qwen model |
| MiniMax | OpenCode | Use OpenCode's provider configuration |
| Z.AI / GLM | OpenCode | Connect Z.AI and select a tool-capable GLM model |
| Anthropic / OpenAI | OpenCode | Use the normal provider connection flow |

Switching models does not require copying or forking the skill. The selected model must
support reliable tool calls because the workflow reads files, runs commands, and validates
media. Chat-only products without filesystem and tool access can read the guidance but
cannot execute the production pipeline.

## Installation

### Claude Code marketplace

```text
/plugin marketplace add SUDARSHANCHAUDHARI/ScrollMyWorld
/plugin install scroll-my-world@scroll-my-world
```

Invoke `/scroll-my-world:scroll-my-world` or ask Claude naturally for a cinematic
scroll-through website.

### Stable portable skill — `v0.3.0`

Use Node.js `22.20` or newer for the pinned skills CLI:

```bash
npx skills@1.5.19 add \
  https://github.com/SUDARSHANCHAUDHARI/ScrollMyWorld/tree/v0.3.0/scroll-my-world/skills/scroll-my-world
```

Target one or more agents explicitly:

```bash
npx skills@1.5.19 add \
  https://github.com/SUDARSHANCHAUDHARI/ScrollMyWorld/tree/v0.3.0/scroll-my-world/skills/scroll-my-world \
  -g -a codex -a claude-code -a opencode -y
```

Use the same URL with `main` instead of `v0.3.0` only when you intentionally want the
latest unreleased repository state.

### Repository helper

The bundled Python helper is a dry run unless `--execute` is supplied:

```bash
pnpm agents:list

python3 scroll-my-world/skills/scroll-my-world/scripts/install_agent_skill.py \
  --agent codex \
  --agent claude-code \
  --agent opencode \
  --agent kimi-code-cli \
  --agent qwen-code
```

Model aliases correctly route to OpenCode:

```bash
python3 scroll-my-world/skills/scroll-my-world/scripts/install_agent_skill.py --agent grok
python3 scroll-my-world/skills/scroll-my-world/scripts/install_agent_skill.py --agent ollama
```

Add `--execute` only when a global installation is intended. Use `--source` to replace
the default GitHub source with a local checkout or a release-pinned URL.

### Manual drop-in

```bash
git clone https://github.com/SUDARSHANCHAUDHARI/ScrollMyWorld.git

cp -R ScrollMyWorld/scroll-my-world/skills/scroll-my-world ~/.claude/skills/
cp -R ScrollMyWorld/scroll-my-world/skills/scroll-my-world ~/.codex/skills/
cp -R ScrollMyWorld/scroll-my-world/skills/scroll-my-world ~/.config/opencode/skills/
```

## Requirements

| Purpose | Requirement |
| --- | --- |
| Repository tests | Node.js `>=20.0.0`, pnpm `10.28.2`, Python `>=3.9` |
| DOM integration tests | Pinned development dependency `happy-dom@20.10.6` |
| Cross-agent skills CLI | Node.js `>=22.20.0`, `skills@1.5.19` |
| Media encoding and validation | `ffmpeg`, `ffprobe`, Python, Pillow |
| Provider command parsing/downloads | `jq`, `curl` |
| Default paid generation | Official Higgsfield CLI, authenticated workspace, credits |
| Optional still generation | Codex image-generation tool or another consistent still provider |

The shipped browser runtime has no npm dependency and requires no runtime credential.

## Credentials and security

### Recommended Higgsfield authentication

```bash
higgsfield auth login
```

The official CLI uses interactive device-flow authentication and keeps its credentials
outside this repository. Never copy its credential file into the project.

### Optional SDK adapter environment

Only custom integrations built around the official Higgsfield SDK use the root example:

```bash
cp .env.example .env
```

Available empty placeholders:

```dotenv
HF_CREDENTIALS=
HF_API_KEY=
HF_API_SECRET=
```

The default CLI pipeline does not read these variables. Never commit a populated `.env`,
provider token, private key, local authentication file, or generated paid media.

Check the environment without revealing credential values:

```bash
python3 scroll-my-world/skills/scroll-my-world/scripts/check_environment.py
python3 scroll-my-world/skills/scroll-my-world/scripts/check_environment.py --require-higgsfield
```

The `v0.3.0` working tree, full Git history, and published plugin ZIP were scanned with
TruffleHog. No secret candidates were detected. Dependency audit also reported no known
vulnerabilities at release time.

## Using the skill

Example prompts:

```text
Turn my coffee brand into a five-scene scroll-driven world.
Build a native desktop and portrait cinematic journey from these existing clips.
Validate the seams in my encoded video chain and explain any failures.
Integrate the bundled runtime into my existing website and return lifecycle cleanup.
Create a no-credit synthetic demonstration before we generate paid media.
```

The skill will normally:

1. Ask for the subject and infer safe brand/context details when possible.
2. Propose ordered story beats for approval.
3. Establish one reusable visual preamble, palette, and copy direction.
4. Choose the camera architecture.
5. Inspect the selected provider's live model capabilities and cost.
6. Ask whether a complete native portrait chain is required.
7. Present the estimated total with reroll headroom.
8. Stop for explicit approval before paid generation.
9. Generate, encode, validate, and integrate the approved chain.
10. Report checks that passed, failed, or could not run.

Detailed workflows:

- [Generation workflow](scroll-my-world/skills/scroll-my-world/references/generation-workflow.md)
- [Higgsfield production pipeline](scroll-my-world/skills/scroll-my-world/references/higgsfield-pipeline.md)
- [Prompt patterns](scroll-my-world/skills/scroll-my-world/references/prompt-patterns.md)

## Generation architecture

### Sequential forward chain

Use for realistic walkthroughs, hospitality, property, manufacturing, product processes,
or any grounded journey where reversing the camera would look like a rewind.

- Cost per orientation: `N` scene videos.
- Each clip after the first starts from the previous clip's exact final decoded frame.
- Do not force an end image when it would reverse terminal camera motion.
- Generation is sequential because every next leg depends on the prior result.

### Dive-and-connector chain

Use only when aerial pull-outs and dives are intentional parts of a miniature, map-like,
or diorama art direction.

- Cost per orientation: `N` dives plus `N-1` connectors.
- Dives can usually generate in parallel.
- Each connector uses the exact final frame of dive `i` and first frame of dive `i+1`.
- Both sides of every connector require decoded-frame validation.

### Native portrait media

Native mobile is a complete second chain, not a metadata flag:

- portrait-composed stills;
- every scene and connector rendered at `9:16`;
- portrait boundary extraction and validation;
- portrait posters matching the first frame of each portrait clip;
- approximately double the video generation work.

If a landscape crop is accepted instead, the result must be labelled as a fallback and
the focal subject must be checked at mobile dimensions.

## Asset and seam contract

Extract real decoded boundaries rather than estimating a timestamp near the end:

```bash
python3 scripts/extract_boundary_frame.py source.mp4 boundary.png --position last
python3 scripts/extract_boundary_frame.py next.mp4 next-first.png --position first
```

Validate final encoded files through a seam manifest:

```json
{
  "seams": [
    { "left": "origin.mp4", "right": "connector-1.mp4" },
    { "left": "connector-1.mp4", "right": "craft.mp4" }
  ]
}
```

```bash
python3 scripts/validate_seams.py \
  --manifest assets/seams.json \
  --threshold 0.985 \
  --report artifacts/seam-report.json
```

Validator exit codes:

| Code | Meaning |
| --- | --- |
| `0` | Every decoded boundary passed |
| `1` | At least one seam fell below the threshold |
| `2` | Input, tooling, or decoding prevented validation |

`SSIM >= 0.985` is the default structural boundary guardrail. It does not prove camera
velocity continuity, so terminal motion must also be reviewed from existing user-provided
media or provider results.

See [asset-contract.md](scroll-my-world/skills/scroll-my-world/references/asset-contract.md)
for encoding baselines, manifests, and interpretation.

## Browser runtime

Copy these files together without changing their relative paths:

```text
runtime/
├── scroll-core.js
├── scroll-my-world.js
└── scroll-my-world.css
```

Mount the ES module into a dedicated container:

```html
<link rel="stylesheet" href="/runtime/scroll-my-world.css">
<div id="world"></div>
<script type="module">
  import { mountScrollMyWorld } from '/runtime/scroll-my-world.js';

  const controller = mountScrollMyWorld(document.getElementById('world'), config);

  // Call during React/Vue/Svelte cleanup or a route transition.
  // controller.destroy();
</script>
```

The controller exposes:

```js
{
  destroy(),
  refresh(),
  jumpTo(sectionIndex),
  get activeSegmentIndex()
}
```

Important runtime behavior:

- Serve assets over HTTP; `file://` is unsupported because clips are fetched as Blobs.
- Mobile mode activates for a coarse pointer or viewport width up to `860px`.
- Missing mobile clips fall back to desktop media.
- `preloadRadius` and `retainRadius` bound the active media neighborhood.
- `frameRate` controls the final displayed seek guard.
- `crossfade` is measured in viewport-height scroll units; `0.04–0.10` is typical.
- `destroy()` aborts fetches, removes global listeners, pauses videos, revokes Blob URLs,
  cancels animation work, and removes the mounted journey.
- Under `prefers-reduced-motion`, video is not fetched.

Full configuration and lifecycle documentation:
[runtime-integration.md](scroll-my-world/skills/scroll-my-world/references/runtime-integration.md).

## No-credit demo

Build deterministic desktop and native portrait media without provider credits:

```bash
pnpm install --frozen-lockfile
pnpm demo:build
pnpm demo:validate
python3 -m http.server \
  --directory scroll-my-world/skills/scroll-my-world/assets \
  8000
```

Open `http://localhost:8000/demo/` manually. Generated demonstration media is excluded
from Git. Browser automation, screenshots, recordings, and traces are not part of this
project's verification process.

## Development and verification

### Install dependencies

```bash
pnpm install --frozen-lockfile
```

Happy DOM is a pinned development-only dependency used to test the real mounted runtime.
The distributed browser code remains dependency-free.

### Commands

| Command | Purpose |
| --- | --- |
| `pnpm test` | Run every Node and Python test |
| `pnpm test:core` | Test timeline, crossfade, and media-source logic |
| `pnpm test:runtime` | Test DOM mounting, reduced motion, cleanup, navigation, and responsive media |
| `pnpm test:python` | Test environment, knockout, seam validation, and installer helpers |
| `pnpm agents:list` | List common native agents and model bridges |
| `pnpm agents:check` | Verify cross-agent install-plan generation without installing |
| `pnpm env:check` | Check the no-credit local toolchain without printing secrets |
| `pnpm demo:build` | Build deterministic demonstration media |
| `pnpm demo:validate` | Validate all generated desktop and portrait seams |
| `pnpm verify` | Run the complete no-credit repository gate |

### Complete gate

```bash
pnpm verify
```

Maintainers with the canonical validators can additionally run:

```bash
python3 /path/to/plugin-creator/scripts/validate_plugin.py scroll-my-world
python3 /path/to/skill-creator/scripts/quick_validate.py \
  scroll-my-world/skills/scroll-my-world
claude plugin validate .
npx skills@1.5.19 add ./scroll-my-world --list
pnpm audit --audit-level high
```

Verified for `v0.3.0`:

- 15 Node tests passed.
- 15 Python tests passed.
- Four desktop and four portrait seams passed at threshold `0.985`.
- Claude marketplace, Codex plugin, portable skill, and extracted release ZIP validated.
- Dependency audit found no known vulnerabilities.
- Working tree, full Git history, and release asset secret scans found no candidates.
- No CI or GitHub Actions workflows are included.

## Project structure

```text
ScrollMyWorld/
├── .claude-plugin/
│   └── marketplace.json
├── scroll-my-world/
│   ├── .claude-plugin/plugin.json
│   ├── .codex-plugin/plugin.json
│   ├── LICENSE
│   ├── THIRD_PARTY_NOTICES.md
│   └── skills/scroll-my-world/
│       ├── SKILL.md
│       ├── agents/openai.yaml
│       ├── references/
│       │   ├── agent-compatibility.md
│       │   ├── asset-contract.md
│       │   ├── generation-workflow.md
│       │   ├── higgsfield-pipeline.md
│       │   ├── prompt-patterns.md
│       │   └── runtime-integration.md
│       ├── scripts/
│       │   ├── build_synthetic_demo.py
│       │   ├── check_environment.py
│       │   ├── extract_boundary_frame.py
│       │   ├── install_agent_skill.py
│       │   ├── knockout.py
│       │   └── validate_seams.py
│       └── assets/
│           ├── demo/
│           └── runtime/
├── tests/
│   ├── package-layout.test.js
│   ├── runtime-dom.test.js
│   ├── scroll-core.test.js
│   └── test_*.py
├── .env.example
├── CHANGELOG.md
├── LICENSE
├── README.md
├── THIRD_PARTY_NOTICES.md
├── package.json
└── pnpm-lock.yaml
```

## Release

Latest private release: [`v0.3.0`](https://github.com/SUDARSHANCHAUDHARI/ScrollMyWorld/releases/tag/v0.3.0)

Release asset:
[scroll-my-world-plugin-v0.3.0.zip](https://github.com/SUDARSHANCHAUDHARI/ScrollMyWorld/releases/download/v0.3.0/scroll-my-world-plugin-v0.3.0.zip)

```text
SHA-256: 44b149b772a7d1e2d6273b1cb57fb529de0c01b3dcf31ba5f1bc0dafaf388b38
```

The artifact contains the Claude manifest, Codex manifest, portable skill, references,
scripts, runtime assets, licenses, and notices. It excludes provider credentials,
generated media, development dependencies, and local configuration.

See [CHANGELOG.md](CHANGELOG.md) for release history.

## Known limitation

The no-credit gate does not authenticate with Higgsfield or start paid generation. A
real provider-backed chain requires:

1. the official Higgsfield CLI;
2. interactive authentication;
3. live model-schema and workspace inspection;
4. a cost estimate with reroll headroom;
5. explicit approval before spending credits.

This limitation does not affect existing-media workflows, the deterministic demo, seam
validation, runtime integration, or cross-agent packaging.

## Author and maintainer

**Sudarshan Chaudhari**

Solo indie developer and maintainer of **SudarshanTechLabs**.

- GitHub: [@SUDARSHANCHAUDHARI](https://github.com/SUDARSHANCHAUDHARI)
- Studio: SudarshanTechLabs
- Project: [SUDARSHANCHAUDHARI/ScrollMyWorld](https://github.com/SUDARSHANCHAUDHARI/ScrollMyWorld)
- Contact: [sudarshantechlabs@gmail.com](mailto:sudarshantechlabs@gmail.com)

## Attribution and license

Scroll My World is inspired by and adapts workflow concepts from
[`oso95/scroll-world`](https://github.com/oso95/scroll-world). The upstream MIT notice is
retained in [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md).

This implementation adds decoded-frame seam validation, exact final-frame extraction,
native portrait contracts, a lifecycle-safe dependency-free runtime, deterministic demo
assets, and cross-agent Claude/Codex/`SKILL.md` packaging.

Scroll My World is licensed under the [MIT License](LICENSE).

---

## About

I'm Sudarshan Kishor Chaudhari, a Senior Quality Engineer, Test Automation specialist, and AI systems builder based in Bangkok, Thailand.

I have 13+ years of experience in software quality engineering, working across SaaS, fintech, gaming, web, mobile, cloud, and digital signage platforms. My background combines hands-on test automation with QA leadership, test strategy, CI/CD, release quality, production investigation, and cross-platform validation.

Alongside my professional QA career, I run [SudarshanTechLabs](https://sudarshantechlabs.com/), my independent engineering and product lab where I design, build, test, and ship software across Android, web, AI, cybersecurity, developer tooling, and cross-platform applications.

### What I work on

- ⚙️ **Quality Engineering & Test Automation** — Playwright, Selenium, Cypress, Appium, API testing, automation frameworks, end-to-end testing, CI/CD, release gates, GitHub Actions, risk-based testing, and production validation
- 🤖 **AI Systems & Automation** — AI agents, multi-agent orchestration, MCP servers, AI-assisted QA, prompt tooling, developer workflows, automation systems, and Claude Code plugins
- 📱 **Mobile & Cross-Platform Applications** — Android applications built with Kotlin and Jetpack Compose, Google Play releases, automated build and publishing pipelines, and cross-platform development spanning iOS, web, Windows, and macOS
- 🌐 **Web Applications & Platforms** — Full-stack applications using Next.js, TypeScript, Firebase, Cloudflare, REST APIs, and modern web infrastructure
- 🛠️ **Developer Tooling & CLI Engineering** — Rust, Python, TypeScript, CLI utilities, multi-repository tooling, build automation, release tooling, and engineering productivity systems
- 🛡️ **Cybersecurity & Observability** — Threat detection, log analysis, security auditing, vulnerability assessment, monitoring, and security-focused developer tools
- 📺 **Digital Signage & Device Platforms** — Content validation, playback testing, device compatibility, production investigation, monitoring, and QA across diverse hardware and operating-system environments

My work sits at the intersection of quality engineering, automation, AI, and software development. I approach products with a QA mindset from the beginning: understanding failure modes, designing for testability, automating repetitive work, and building release confidence into the engineering process.

Through SudarshanTechLabs, I also build products and tools from idea to production, covering architecture, development, testing, CI/CD, release automation, monitoring, and ongoing maintenance.

🌐 [sudarshantechlabs.com](https://sudarshantechlabs.com/) · 💼 [LinkedIn](https://linkedin.com/in/sudarshan-chaudhari) · 🐙 [GitHub](https://github.com/SUDARSHANCHAUDHARI) · ✉️ [sunny.sudarshan@gmail.com](mailto:sunny.sudarshan@gmail.com)
