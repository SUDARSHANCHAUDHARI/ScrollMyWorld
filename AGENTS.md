# ScrollMyWorld repository instructions

## Scope

- Treat `scroll-my-world/` as the self-contained installable plugin package.
- Keep the root `.claude-plugin/marketplace.json` pointed at `./scroll-my-world`.
- Keep the plugin identifier and its directory name as `scroll-my-world`.
- Keep `SKILL.md` concise and route detailed guidance through `references/`.
- Preserve the upstream MIT attribution in both repository and plugin distributions.
- Keep real credentials in ignored `.env` files or provider-managed credential stores. Only empty placeholders belong in `.env.example`.

## Implementation

- Keep the browser runtime dependency-free and framework-agnostic.
- Preserve real two-layer crossfades and exact decoded-frame handoffs.
- Keep Blob-backed media bounded and release object URLs in `destroy()`.
- Render native portrait media as a complete chain; label landscape crops as fallbacks.
- Do not spend generation credits or start paid jobs without explicit approval.
- Do not add or modify GitHub Actions without Sudarshan's explicit approval.
- Do not use browser automation, screenshots, recordings, or traces.

## Verification

Run before committing runtime, tooling, or skill changes:

```bash
pnpm verify
python3 /path/to/skill-creator/scripts/quick_validate.py scroll-my-world/skills/scroll-my-world
python3 /path/to/plugin-creator/scripts/validate_plugin.py scroll-my-world
claude plugin validate .
npx skills add ./scroll-my-world --list
```

When `ffmpeg` is available, also regenerate the ignored synthetic assets and validate every seam:

```bash
python3 scroll-my-world/skills/scroll-my-world/scripts/build_synthetic_demo.py
python3 scroll-my-world/skills/scroll-my-world/scripts/validate_seams.py \
  --manifest scroll-my-world/skills/scroll-my-world/assets/demo/generated/seams.json
```

Report any skipped check. Stage files explicitly; never use `git add .`.
