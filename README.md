# Delivery Agent

Codex-first development delivery orchestration using native subagents, Superpowers, and optional CodeGraph/MCP tools.

## Prerequisites

- Codex with multi-agent support enabled.
- Superpowers installed.
- Python 3.10 or newer.
- Optional: CodeGraph, PostgreSQL MCP, Playwright, and Chrome MCP when a task needs them.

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
