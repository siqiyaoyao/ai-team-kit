# AI Team Kit

Durable project memory and handoffs for teams that use Claude Code and Codex on the same codebase.

**Status:** v0.1.0 public release · **Maintainer:** Judy Z

## A real before → after

AI Team Kit was extracted from a real workflow where Claude Code and Codex share the same project.

**Before:** project rules, current-task state, and corrected workflows were scattered across chat history or held by one agent. A new session could repeat solved work, miss a decision, or overwrite handwritten instructions.

**After:** the project keeps four small, versionable layers:

- `AGENTS.md` — shared source of truth, merged with existing human-written rules;
- `CLAUDE.md` — a thin Claude-specific entry point;
- `HANDOFF.md` — current task, changes, tests, blockers, and next step;
- `docs/agent_workflow_rules.md` — durable procedures worth carrying across sessions.

The skill inspects the repository first and merges into existing files instead of replacing them. After cloning this repository, verify the public package with:

```bash
python scripts/validate_release.py
```

The dependency-free validator checks the version, license, required skill files, metadata, package boundaries, and common private-path or secret patterns.

## Why this exists

Multi-agent projects tend to lose decisions in chat history, repeat solved workflows, and hand off work with missing context. AI Team Kit turns those fragile habits into a small set of readable, versionable project files.

It helps an agent safely create or maintain:

- `AGENTS.md` — shared source of truth for all agents.
- `CLAUDE.md` — a thin Claude-specific entry point that imports `AGENTS.md`.
- `HANDOFF.md` — current task, changed files, tests, blockers, and next steps.
- `docs/agent_workflow_rules.md` — durable procedures that should survive future sessions.
- `.gitignore` entries — only when needed to protect local state or secrets.

English and Chinese templates are included.

## What makes it different

- **Merge, do not overwrite.** Existing handwritten rules are preserved.
- **Contract first.** Nontrivial work starts with testable acceptance criteria.
- **Workflow memory.** Repeated or corrected procedures move out of chat and into durable project rules.
- **Knowledge hardening.** Stable procedures can graduate from prose to skills, path rules, scripts, tests, or hooks.
- **Privacy by default.** The skill does not create remotes, push, or publish without explicit approval; publishing starts private by default.
- **Evidence over invention.** Commands and project facts are inspected and marked unverified when they cannot be confirmed.

## Install

Copy the installable folder into the skill directory used by your agent:

### macOS / Linux

```bash
cp -R skill/ai-team-kit ~/.codex/skills/
# or
cp -R skill/ai-team-kit ~/.claude/skills/
```

### Windows PowerShell

```powershell
Copy-Item -Recurse skill\ai-team-kit "$HOME\.codex\skills\"
# or
Copy-Item -Recurse skill\ai-team-kit "$HOME\.claude\skills\"
```

Restart or open a new agent session after installation.

## Use

English:

```text
Use AI Team Kit to set this project up for Claude + Codex collaboration.
```

Chinese:

```text
用 AI Team Kit，把这个项目接入 Claude + Codex 协作，生成中文文件。
```

The skill first inspects the project, identifies existing instructions and real commands, protects the current Git state when appropriate, and then creates or merges the collaboration files. It does not change unrelated application code.

## Typical result

```text
your-project/
├── AGENTS.md
├── CLAUDE.md
├── HANDOFF.md
└── docs/
    └── agent_workflow_rules.md
```

For a tiny or short-lived project, the agent may recommend a lighter setup instead of creating unnecessary structure.

## Repository layout

```text
.
├── .github/workflows/validate.yml
├── scripts/validate_release.py
├── LICENSE
├── README.md
├── VERSION
└── skill/
    └── ai-team-kit/
        ├── SKILL.md
        ├── agents/
        │   └── openai.yaml
        ├── assets/
        │   ├── AGENTS.*.template.md
        │   ├── CLAUDE.*.template.md
        │   ├── HANDOFF.*.template.md
        │   └── AGENT_WORKFLOW_RULES.*.template.md
        └── references/
            └── workflow.md
```

Local maintenance notes are deliberately excluded from the installable skill and release archive.

## Validation

Run the repository's dependency-free validator:

```bash
python scripts/validate_release.py
```

The same command runs automatically on GitHub for every push and pull request.

The v0.1.0 release has:

- passed the skill structure validator;
- been smoke-tested in a temporary empty project;
- been checked for source/install drift;
- been scanned for local absolute paths, secrets, private project names, and maintenance-only files.

## Limits

AI Team Kit provides project scaffolding and operating rules; it is not a background synchronization service. Agents still need to update the handoff and promote durable decisions at the end of real work. Existing projects may also need judgment when merging older instruction files.

## 中文简介

AI Team Kit 把 Claude Code 与 Codex 的协作约定写进项目文件，而不是只留在聊天或某个 agent 的记忆里。它会安全地创建或合并共享规则、短期交接和稳定流程记忆；默认不创建远程仓库、不 push、不公开发布。

## License

MIT License. See [`LICENSE`](LICENSE).

Copyright © 2026 Judy Z. This is an independent, unofficial project and is not affiliated with OpenAI or Anthropic.

## Maintainer

Created and maintained by **Judy Z**.
