# Agent compatibility

Scroll My World has one portable `SKILL.md` source. Install that same directory for
every supported agent; do not fork the workflow or copy credentials into the repository.

## Native skill hosts

The open [Vercel skills CLI](https://github.com/vercel-labs/skills) supports more than
70 agents. This repository pins tested release `1.5.19` and highlights these target IDs:

| Agent | CLI target |
| --- | --- |
| Claude Code | `claude-code` |
| OpenAI Codex | `codex` |
| OpenCode | `opencode` |
| Kimi Code CLI | `kimi-code-cli` |
| Qwen Code | `qwen-code` |
| Gemini CLI | `gemini-cli` |
| GitHub Copilot | `github-copilot` |
| Cursor | `cursor` |
| Trae | `trae` |
| Trae CN | `trae-cn` |

List the targets or print a dry-run installation plan:

```bash
python3 scripts/install_agent_skill.py --list
python3 scripts/install_agent_skill.py --agent codex --agent opencode
python3 scripts/install_agent_skill.py --agent all
```

`--agent all` passes the pinned CLI's `*` agent selector instead of duplicating its
registry. It is an intentional bulk target; prefer named agents when only a few hosts
are needed.

Nothing is installed unless `--execute` is added. Global installation writes to the
selected agents' skill directories, so obtain the user's approval before executing it.
The source can be replaced with a local checkout:

```bash
python3 scripts/install_agent_skill.py \
  --source ./scroll-my-world/skills/scroll-my-world \
  --agent kimi-code-cli \
  --execute
```

Claude Code users may alternatively use the repository's native marketplace manifest.
Codex users also receive the bundled `agents/openai.yaml` interface metadata.

## Grok through OpenCode

Grok is a model family, not a `SKILL.md` host. Use OpenCode as its tool-capable agent:

```bash
python3 scripts/install_agent_skill.py --agent grok
```

After installing the skill, follow the official
[OpenCode provider setup](https://opencode.ai/docs/providers/) to connect xAI, then
select a Grok model. Keep xAI credentials in OpenCode's credential store; do not add
them to this repository or `.env`.

## Ollama through OpenCode

Ollama is a local model runtime rather than an agent skill host. OpenCode supplies the
tool execution and skill loading that the workflow needs:

```bash
python3 scripts/install_agent_skill.py --agent ollama
```

Then configure OpenCode's Ollama provider using its
[official provider instructions](https://opencode.ai/docs/providers/#ollama) and select
the local model. The skill remains identical; only OpenCode's model provider changes.

## Other hosted and local models

Installing the skill for OpenCode also makes it model-independent. The same OpenCode
host can select Kimi/Moonshot, Qwen, MiniMax, Z.AI/GLM, Anthropic, OpenAI, and other
providers listed in the [OpenCode provider registry](https://opencode.ai/docs/providers/).
Do not reinstall or fork the skill when switching models. Choose a model with reliable
tool calling because the workflow must read files and run media-validation commands.

## Compatibility boundary

A compatible host must be able to load `SKILL.md`, read its bundled references and
assets, and run local tools or scripts. Chat-only products without filesystem and tool
access can use the written guidance, but cannot execute the media pipeline or verify
encoded seams. Calling a model through an API alone does not supply those agent
capabilities.
