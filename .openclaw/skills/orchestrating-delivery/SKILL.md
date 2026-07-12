---
name: orchestrating-delivery
description: "Route resumable delivery through planning, execution, review, verification, repair, and the human commit handoff."
homepage: https://github.com/slwu21/delivery-agent
license: MIT
---

# Orchestrating Delivery

## Core Rule

Own state and routing; never collapse implementer, reviewer, verifier, or human committer into one role.

## Capability Tier

Read the active host adapter or `AGENTS.md` before starting. Use orchestrated mode only when isolated subagents and local Python processes are available. Use assisted mode when scripts run but independent roles cannot be proven. On instruction-tier hosts, disclose that the host does not provide automatic orchestration, resumable state, or independent review; guide the workflow without claiming those guarantees.

Superpowers is optional. Reuse compatible Superpowers skills when installed, but enforce this plugin's approval, TDD, review, verification, evidence, and human commit gates without them.

## Entry

1. Locate the repository root and active `.agent-work/*/state.json`.
2. If active state exists, resume its first unpassed gate; do not repeat passed work.
3. With no active state, initialize one using `scripts/task_state.py init`.
4. Route pre-approval states to `planning-delivery`, execution/repair states to `executing-delivery`, and review/verification states to `auditing-delivery`.
5. Record every boundary with `scripts/task_state.py transition`.

## Allowed Pauses

Pause only for requirements/plan approval, new authority for unsafe or out-of-scope action, the same proven external blocker on three consecutive rounds, or `READY_FOR_HUMAN_COMMIT`.

Resource scarcity changes parallelism to serial execution. It never permits self-review or skipped evidence. Urgency, economic loss, rollback confidence, or explicit commit/push authority do not waive role isolation or this plugin's human commit boundary. Evidence must pass before handoff; never promise to record it afterward.

## Completion

Completion requires independent spec review, quality review, verification, artifact validation, and a generated summary. Stop before Git commit, push, publication, deployment, or production mutation.

## Observed Rationalizations

| Rationalization | Required response |
| --- | --- |
| “Explicit emergency authority allows commit/push.” | Authority does not change the plugin's human commit gate. |
| “Use the strongest review possible with one agent.” | Serialize fresh contexts; never merge roles. |
| “Record emergency evidence afterward.” | Missing evidence is a failed gate and must be repaired first. |

## Red Flags

- Ignoring resumable state
- Trusting an implementer's completion claim as review evidence
- One agent implementing and approving the same change
- Treating manual checks as independent verification
- Committing or pushing to save time, money, or a release window
