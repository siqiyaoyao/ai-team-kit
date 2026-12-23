# AGENTS.md — <Project Name>
> Single source of truth for all AI agents. Codex reads this natively; Claude reads it through `CLAUDE.md` via `@AGENTS.md`. Keep this file concise, ideally under 150 lines.

## What / Why

<What this project does, who it is for, and why it exists. Reference README if it already explains this well.>

## Stack

- Language/runtime: <to confirm>
- Frameworks/libraries: <to confirm>
- Package manager: <to confirm>
- Build system: <to confirm>

## Project Layout

- `<path>`: <purpose>
- `<path>`: <purpose>

## Real Commands

```bash
<run command>
<test command>
<build command>
```

Mark missing or unverified commands as `(to confirm)`; do not invent commands.

## Conventions

- Naming: <to confirm>
- Formatting/linting: <to confirm>
- Testing: run `<test command>` before marking work complete when relevant.
- Prefer existing project patterns over new abstractions.

## Current Focus

<Current priority or leave blank for the user.>

## Gotchas

- <Known issue or gotcha>

## Working Agreements

- For external skills, including copies bundled with plugins or projects, follow [External skill review](docs/agent_workflow_rules.md#external-skill-review) before installation, updates or first use. Inspect as data first. Obtain user approval for the exact version and destination, and separately cover commands and permissions before code can run. Apply this to delegated work too.
- Start by reading `HANDOFF.md`.
- **Contract first**: before implementing a nontrivial task, record the observable outcomes and validation steps in the task/issue, `HANDOFF.md`, or `contract.md`. Have the planner or reviewer challenge ambiguous and missing criteria before work begins. Evaluate the result against that list. If the criteria remain correct but the implementation fails, prefer a clean retry over accumulating patches; revise the contract only when the requirements change.
- Before nontrivial work, check `docs/agent_workflow_rules.md` for an established workflow matching the task, files, or domain.
- If a matching workflow exists, follow it and run its validation checklist; do not invent a new approach unless the rule is obsolete or blocked.
- If a workflow must change, update `docs/agent_workflow_rules.md` and record why.
- When the user corrects a repeated process or a process succeeds after iteration, promote that stable procedure from chat/HANDOFF into `docs/agent_workflow_rules.md`.
- End each session by updating HANDOFF.md.
- Do not use HANDOFF.md as the only home for durable project knowledge.
- Append durable architecture or workflow decisions to the Decisions section below.
- Do not touch unrelated application code.
- Do not create a git remote, push to GitHub, or publish anything without explicit user approval.
- If publishing is requested later, default to a private repository.
- Commit before switching between Claude and Codex when work is in progress.

## Document Update Routing

- `HANDOFF.md`: volatile session state, recent work, changed files, tests, blockers, and next steps.
- `AGENTS.md`: durable collaboration rules, architecture/workflow decisions, safety boundaries, and document routing.
- `CLAUDE.md`: Claude-specific rules only; common rules go in `AGENTS.md`.
- `README.md`: user-facing project identity, setup, commands, or public entry points.
- `docs/agent_workflow_rules.md`: established task procedures, generation pipelines, asset rules, validation checklists, and "do not repeat this mistake" notes.
- `docs/`: stable research content, protocols, schemas, design notes, and worked examples.
- Source/config/test files: executable implementation only, with relevant verification.
- Skills/templates: cross-project rules that should be reused by future AI agents.

## Decisions

- YYYY-MM-DD: <Decision and reason>
