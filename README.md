# Scroll My World

An installable Codex/Claude-compatible skill for building cinematic landing pages where scrolling scrubs through a validated chain of pre-rendered camera clips.

The implementation separates three concerns:

- asset generation through any provider that can frame-lock the required endpoints;
- deterministic boundary extraction, encoding, and SSIM validation;
- a dependency-free ES-module runtime with real crossfades and bounded Blob memory.

## Repository layout

```text
scroll-my-world/
├── .codex-plugin/plugin.json
└── skills/scroll-my-world/
    ├── SKILL.md
    ├── agents/openai.yaml
    ├── references/
    ├── scripts/
    └── assets/
tests/
```

The installable plugin is nested because Codex plugin identifiers require normalized kebab-case matching the plugin directory name, while this workspace is named `ScrollMyWorld`.

## Requirements

- Node.js 20 or newer.
- `pnpm` for the repository test command.
- Python 3.9 or newer for deterministic tooling.
- `ffmpeg` and `ffprobe` for demo generation, boundary extraction, encoding, and SSIM validation.
- An authenticated media provider with sufficient credits only when generating real assets.

No provider credentials, generated media, or local environment files belong in Git.

## Verify

```bash
pnpm test
python3 /path/to/plugin-creator/scripts/validate_plugin.py scroll-my-world
python3 /path/to/skill-creator/scripts/quick_validate.py scroll-my-world/skills/scroll-my-world
```

## No-credits demo

With `ffmpeg` and `ffprobe` installed:

```bash
python3 scroll-my-world/skills/scroll-my-world/scripts/build_synthetic_demo.py
python3 scroll-my-world/skills/scroll-my-world/scripts/validate_seams.py \
  --manifest scroll-my-world/skills/scroll-my-world/assets/demo/generated/seams.json
python3 -m http.server --directory scroll-my-world/skills/scroll-my-world/assets 8000
```

Then manually open `http://localhost:8000/demo/`. Generated demo media is ignored by Git.

## Development

The browser runtime is composed of a pure timeline module, a DOM/video controller, and namespaced CSS. Keep the pure timeline behavior covered by Node tests and keep provider-specific generation details in skill references rather than the runtime.

Before publishing changes, run the tests, both canonical validators, and the decoded seam validator. GitHub Actions are intentionally not configured; adding workflows requires explicit repository-owner approval.

## Release

1. Update the version in `scroll-my-world/.codex-plugin/plugin.json` using semantic versioning.
2. Run the full verification commands above.
3. Review `git diff` for generated media, credentials, local paths, and attribution.
4. Commit the release atomically and create the corresponding Git tag and GitHub release.

Real media generation and marketplace publication are separate, explicitly approved operations.

## License

MIT. See [LICENSE](LICENSE) and [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md).
