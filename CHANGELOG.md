# Changelog

All notable changes to Scroll My World are recorded here.

## 0.3.0 — 2026-07-18

### Added

- Portable installation plans for Codex, Claude Code, OpenCode, Kimi Code CLI, Qwen
  Code, Gemini CLI, GitHub Copilot, Cursor, Trae, and the broader agent registry.
- OpenCode routing guidance for Grok/xAI, Ollama, Kimi/Moonshot, Qwen, MiniMax, and
  Z.AI/GLM model backends.
- DOM integration tests covering reduced motion, responsive media switching, native
  section navigation, Blob URL cleanup, and controller destruction.

### Changed

- Pinned the Vercel skills CLI to tested release `1.5.19` for reproducible installs.
- Shortened the skill trigger description to improve cross-agent routing precision.
- Added cross-agent compatibility planning to the no-credit verification gate.

### Verification

- Claude marketplace, Codex plugin, and portable skill validators pass.
- The deterministic desktop and native portrait demo chains pass encoded seam checks.
- Provider credentials, generated media, and local authentication remain excluded from
  version control.

### Known limitation

- The no-credit gate does not authenticate with Higgsfield or start paid generation.
  Run the documented provider preflight and approve its live cost estimate before a real
  generated chain.
