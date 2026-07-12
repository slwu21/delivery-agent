# Delivery Agent

Codex-first development delivery orchestration using native subagents, Superpowers, and optional CodeGraph/MCP tools.

## Installation

### Prerequisites

- A current Codex App or Codex CLI release with plugin support.
- Git access to GitHub.
- Python 3.10 or newer.
- [Superpowers](https://github.com/obra/superpowers) installed.
- Optional: CodeGraph, PostgreSQL MCP, Playwright, and Chrome MCP when a task needs them.

### Codex CLI

Register this repository as a Git marketplace:

```bash
codex plugin marketplace add slwu21/delivery-agent --ref main
```

Install Delivery Agent from the registered marketplace:

```bash
codex plugin add delivery-agent@delivery-agent
```

Start a new Codex task after installation so the plugin skills are loaded.

### Codex App

After registering the marketplace with the CLI command above, open **Plugins** in the Codex sidebar, find **Delivery Agent**, click **+**, and follow the prompts. Start a new task after installation.

### Verify the installation

```bash
codex plugin marketplace list
codex plugin list --marketplace delivery-agent
```

Both commands should list `delivery-agent`.

### Update

Refresh the Git marketplace snapshot, then reinstall the plugin:

```bash
codex plugin marketplace upgrade delivery-agent
codex plugin add delivery-agent@delivery-agent
```

Start a new Codex task to load the updated version.

### First use

Invoke the plugin explicitly in a new task:

```text
@delivery-agent Implement this requirement, run independent review and verification, and stop at the human commit gate.
```

## Safety Boundary

The plugin never performs the final Git commit or push, even with explicit or emergency authority; the final commit is always performed by a human after `READY_FOR_HUMAN_COMMIT`. Publication, deployment, production database writes, and destructive operations require separate explicit authority and remain outside the normal workflow.

## Workflow

1. Understand and approve requirements and the task DAG.
2. Execute dependency-safe tasks with isolated implementers and TDD.
3. Run specification review, quality review, and independent verification.
4. Repair gaps automatically and repeat all gates.
5. Produce a development summary and stop at `READY_FOR_HUMAN_COMMIT`.

## Runtime State

Auditable documents live under `docs/agent-delivery/<task-id>/`. Resumable logs and state live under `.agent-work/<task-id>/` and should be ignored by Git.

## Deterministic Commands

Run `python3 scripts/task_state.py --help`, `python3 scripts/check_artifacts.py --help`, and `python3 scripts/build_summary.py --help` for command details.
