# AI Team Kit

Durable project memory and handoffs for teams that use Claude Code and Codex on the same codebase.

**Latest release** [v0.1.0](https://github.com/siqiyaoyao/ai-team-kit/releases/tag/v0.1.0) · **Maintainer** Judy Z

The `main` branch adds [external skill review](#review-an-external-skill) and an optional offline inventory tool. The v0.1.0 downloads predate this change.

## A real before → after

AI Team Kit was extracted from a real workflow where Claude Code and Codex share the same project.

**Before:** project rules, current-task state, and corrected workflows were scattered across chat history or held by one agent. A new session could repeat solved work, miss a decision, or overwrite handwritten instructions.

**After:** the project keeps four small, versionable layers:

- `AGENTS.md` — shared source of truth, merged with existing human-written rules;
- `CLAUDE.md` — a thin Claude-specific entry point;
- `HANDOFF.md` — current task, changes, tests, blockers, and next step;
- `docs/agent_workflow_rules.md` — durable procedures worth carrying across sessions.

The skill inspects the repository first and merges into existing files instead of replacing them. Before running any downloaded code, verify the repository owner, pin the revision and inspect the files outside your agent’s discovery paths. Once you trust this checkout, run the package checks.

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

For a fresh install, create the destination skills directory if needed and copy the reviewed folder into it. For an update, back up the installed copy and compare inventories first. Install the approved version into a clean destination and verify the resulting files.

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

## Review an external skill

Suppose a writing skill asks your agent to run a project setup check. Read the instructions, hooks and dependencies as text before letting it run. Confirm the publisher and exact revision. Ask the agent to show what changed, which commands it would run, what the commands can access and where data would go.

The [English](skill/ai-team-kit/assets/AGENT_WORKFLOW_RULES.en.template.md#external-skill-review) and [Chinese](skill/ai-team-kit/assets/AGENT_WORKFLOW_RULES.zh.template.md#外部技能审查) templates separate permission to install from permission to execute. If installation itself runs code, both permissions must be explicit before proceeding. One answer can cover both. For an existing project, try this request.

> Use AI Team Kit to merge only the external skill review rules. Preserve our stricter checks and leave other files and Git history alone.

### Optional offline check

Use Python 3.10+ and a trusted copy of [review_skill.py](skill/ai-team-kit/scripts/review_skill.py). Keep the unpacked candidate outside auto-loaded directories. Run these examples from the trusted kit repository, with a new private output path outside the candidate. Replace the example paths with your own.

```sh
python -I -B skill/ai-team-kit/scripts/review_skill.py /path/to/candidate > /private/path/candidate.json
# After review and approval, check a separate installed copy against that inventory.
python -I -B skill/ai-team-kit/scripts/review_skill.py /path/to/installed --compare /private/path/candidate.json
```

On Windows, save the JSON as UTF-8. For an upgrade, compare the candidate to the previous reviewed inventory first. Keep the original receipt intact.

| Status | Exit | What to do |
| --- | --- | --- |
| `review` or `match` | 0 | Review the inventory or confirm equal file paths and SHA-256 hashes. Check permissions separately. |
| `incomplete` | 1 | Stop. Resolve unreadable inputs, links or size limits. |
| `hold` | 2 | Inspect the flagged files or a previously held inventory. |
| `changed` | 3 | Check the listed additions, removals and modifications before proceeding. |

The helper reads local files and emits JSON. It never installs a skill or runs its contents. Treat missing output as incomplete. Matching bytes cannot establish trust in a publisher or cover runtime behavior, remote dependencies or rules outside the folder. These are agent instructions and a manual check. They do not enforce system permissions. See [scope and limits](skill/ai-team-kit/references/workflow.md#external-skill-review).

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
├── tests/test_review_skill.py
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
        ├── references/
        │   └── workflow.md
        └── scripts/
            └── review_skill.py
```

Local maintenance notes are deliberately excluded from the installable skill and release archive.

## Validation

From a trusted checkout, run the dependency-free validator and local tests.

```bash
python scripts/validate_release.py
python -I -B -m unittest discover -s tests -v
```

GitHub Actions runs both checks on pushes and pull requests.

The v0.1.0 release has:

- passed the skill structure validator;
- been smoke-tested in a temporary empty project;
- been checked for source/install drift;
- been scanned for local absolute paths, secrets, private project names, and maintenance-only files.

## Limits

AI Team Kit provides project scaffolding and operating rules; it is not a background synchronization service. Agents still need to update the handoff and promote durable decisions at the end of real work. Existing projects may also need judgment when merging older instruction files.

## 中文简介

`main` 新增[外部技能审查](skill/ai-team-kit/assets/AGENT_WORKFLOW_RULES.zh.template.md#外部技能审查)和可选的离线清单工具。安装或升级前核对来源、固定版本和文件差异。首次运行脚本另核授权，安装时会自动运行的须事先取得两项许可。v0.1.0 下载包尚未包含这些改动。

AI Team Kit 把 Claude Code 与 Codex 的协作约定写进项目文件，而不是只留在聊天或某个 agent 的记忆里。它会安全地创建或合并共享规则、短期交接和稳定流程记忆；默认不创建远程仓库、不 push、不公开发布。

## License

MIT License. See [`LICENSE`](LICENSE).

Copyright © 2026 Judy Z. This is an independent, unofficial project and is not affiliated with OpenAI or Anthropic.

## Maintainer

Created and maintained by **Judy Z**.
