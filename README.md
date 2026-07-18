# Scroll My World

An agent skill for Claude Code, Codex, OpenCode, Kimi Code CLI, Qwen Code, and other
`SKILL.md`-compatible agents that turns
any brand, product, place, or idea into an immersive scroll-scrubbed cinematic journey.
As the visitor scrolls, a pre-rendered camera moves continuously through the ordered
scenes; scroll controls time, while the generated video supplies the real camera motion.

The skill interviews the user, estimates generation cost before spending credits,
generates a frame-locked desktop chain and optional native 9:16 chain, validates every
encoded seam, and integrates a dependency-free browser runtime.

## Install

### Claude Code plugin

```text
/plugin marketplace add SUDARSHANCHAUDHARI/ScrollMyWorld
/plugin install scroll-my-world@scroll-my-world
```

Then ask Claude for a scroll-through world or invoke
`/scroll-my-world:scroll-my-world`.

### Codex, OpenCode, Kimi, Qwen, and other agents

Use the open [Vercel skills CLI](https://github.com/vercel-labs/skills). The direct skill
URL works even though the repository also contains plugin packaging and tests:

```bash
npx skills@1.5.19 add https://github.com/SUDARSHANCHAUDHARI/ScrollMyWorld/tree/main/scroll-my-world/skills/scroll-my-world
npx skills@1.5.19 add https://github.com/SUDARSHANCHAUDHARI/ScrollMyWorld/tree/main/scroll-my-world/skills/scroll-my-world -a codex
```

In Codex, invoke `$scroll-my-world`, browse it through `/skills`, or ask naturally for a
scroll-through cinematic landing page.

The repository helper lists verified targets and produces credential-free dry-run plans:

```bash
pnpm agents:list
python3 scroll-my-world/skills/scroll-my-world/scripts/install_agent_skill.py \
  --agent codex --agent claude-code --agent opencode --agent kimi-code-cli --agent qwen-code
```

Add `--execute` only when you want the helper to perform the global installation. See
[agent compatibility](scroll-my-world/skills/scroll-my-world/references/agent-compatibility.md)
for Cursor, GitHub Copilot, Gemini CLI, Trae, and Trae CN targets. Use `--agent all` to
delegate to the pinned skills CLI's complete agent registry.

The pinned skills CLI `1.5.19` declares Node.js 22.20 or newer. Claude marketplace
installation does not depend on that CLI.

### Grok and Ollama

Grok and Ollama are model backends, not standalone `SKILL.md` hosts. Run the skill in
[OpenCode](https://opencode.ai/), which supplies skill loading and tool execution, then
select either the xAI/Grok provider or a local Ollama model:

```bash
python3 scroll-my-world/skills/scroll-my-world/scripts/install_agent_skill.py --agent grok
python3 scroll-my-world/skills/scroll-my-world/scripts/install_agent_skill.py --agent ollama
```

These are dry runs by default and both correctly install the skill for OpenCode. Provider
authentication stays in OpenCode; this repository never reads or stores xAI credentials.

### Manual drop-in

```bash
git clone https://github.com/SUDARSHANCHAUDHARI/ScrollMyWorld.git
cp -R ScrollMyWorld/scroll-my-world/skills/scroll-my-world ~/.claude/skills/
cp -R ScrollMyWorld/scroll-my-world/skills/scroll-my-world ~/.codex/skills/
```

## Requirements

- The official [Higgsfield CLI](https://github.com/higgsfield-ai/cli), authenticated and
  funded, for the default generated-media pipeline.
- `ffmpeg` and `ffprobe` for exact boundary extraction, encoding, synthetic demo assets,
  and decoded seam validation.
- Python 3.9 or newer with Pillow for the optional border-connected background knockout.
- The Codex image-generation tool or CLI is optional as an alternative still-image source.
- Node.js 20 and `pnpm` are sufficient for this repository's tests; the pinned skills
  CLI `1.5.19` declares Node.js 22.20 or newer.

Generated media costs credits and can take time. The skill estimates the chosen desktop
and mobile chains and obtains explicit approval before starting paid jobs.
Provider credentials, generated media, `.env` files, and local authentication state must
never be committed.

## Environment configuration

Copy the example only when building a custom adapter around the official Higgsfield SDK:

```bash
cp .env.example .env
```

The default Higgsfield CLI pipeline does not read credentials from this file. Authenticate
with `higgsfield auth login`; the CLI keeps its device-flow credentials outside the
repository. The empty `HF_CREDENTIALS`, `HF_API_KEY`, and `HF_API_SECRET` entries are
reserved for SDK-based integrations and must remain server-side.

Check the local toolchain without revealing credential values:

```bash
python3 scroll-my-world/skills/scroll-my-world/scripts/check_environment.py
python3 scroll-my-world/skills/scroll-my-world/scripts/check_environment.py --require-higgsfield
```

## What it does

1. **Interviews the user** for the subject, pitch, brand kit, shared art direction,
   ordered scenes, camera architecture, mobile choice, model tier, and budget.
2. **Generates the visual chain** using Higgsfield or existing frame-lockable media. A
   grounded journey uses sequential forward legs; a miniature world can use independent
   dives plus aerial connectors.
3. **Enforces exact handoffs** by extracting the true final decoded frame—not an estimate
   near the end—and using rendered neighbor frames as connector endpoints.
4. **Builds native mobile media when requested** as a complete 9:16 chain rather than an
   unlabelled crop of the desktop film.
5. **Validates final encodes** with SSIM and fails the build when a seam misses the
   configured threshold.
6. **Wires the page** with a framework-agnostic ES-module runtime supporting real
   two-layer crossfades, bounded Blob memory, reduced motion, keyboard section controls,
   responsive source switching, and lifecycle cleanup.

## Skill contents

```text
scroll-my-world/skills/scroll-my-world/
├── SKILL.md
├── agents/openai.yaml
├── references/
│   ├── generation-workflow.md
│   ├── agent-compatibility.md
│   ├── higgsfield-pipeline.md
│   ├── prompt-patterns.md
│   ├── asset-contract.md
│   └── runtime-integration.md
├── scripts/
│   ├── extract_boundary_frame.py
│   ├── check_environment.py
│   ├── install_agent_skill.py
│   ├── validate_seams.py
│   ├── knockout.py
│   └── build_synthetic_demo.py
└── assets/
    ├── runtime/
    └── demo/
```

The repository also contains a Claude marketplace manifest and a Codex plugin manifest.
The portable skill and all of its referenced resources live together inside the nested
plugin package, so marketplace installation and direct skill installation receive the
same implementation.

## Verify

Run the complete no-credit repository gate:

```bash
pnpm install --frozen-lockfile
pnpm verify
```

The Node suite includes DOM integration coverage through the pinned Happy DOM development
dependency. The shipped browser runtime remains dependency-free.

Maintainers with the canonical Codex/Claude validators can additionally run:

```bash
python3 /path/to/plugin-creator/scripts/validate_plugin.py scroll-my-world
python3 /path/to/skill-creator/scripts/quick_validate.py scroll-my-world/skills/scroll-my-world
claude plugin validate .
```

Validate cross-agent discovery locally with the skills CLI:

```bash
npx skills@1.5.19 add ./scroll-my-world --list
```

## No-credit demo

```bash
pnpm demo:build
pnpm demo:validate
python3 -m http.server --directory scroll-my-world/skills/scroll-my-world/assets 8000
```

Open `http://localhost:8000/demo/` manually. Generated demo media is ignored by Git.

## Attribution and license

This project is inspired by and adapts workflow concepts from
[`oso95/scroll-world`](https://github.com/oso95/scroll-world). It retains the upstream MIT
notice in [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md) and adds stricter encoded-frame
validation, a true-last-frame extractor, a lifecycle-safe runtime, and dual Claude/Codex
packaging.

Scroll My World is MIT licensed. See [LICENSE](LICENSE).
Release history is recorded in [CHANGELOG.md](CHANGELOG.md).
