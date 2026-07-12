---
name: planning-delivery
description: "Turn a request into approved requirements, impact analysis, a dependency DAG, acceptance evidence, and conditional artifacts."
homepage: https://github.com/slwu21/delivery-agent
license: MIT
---

# Planning Delivery

Superpowers is optional. When available, use its brainstorming and writing-plans skills. Otherwise perform the discovery, one-question-at-a-time clarification, alternatives, reviewed design, and exact implementation planning defined below before implementation.

## Discovery

1. Read repository instructions and preserve the current worktree.
2. If `.codegraph/` exists, use `codegraph_explore` or `codegraph explore` before grep, find, or broad reads. Query symbols, callers, callees, flows, and impact. If CodeGraph is unavailable, record the blocker; its outage is not permission to patch the first textual match.
3. Clarify goals, non-goals, observable success, unsafe operations, unavailable source, and external dependencies one question at a time.
4. Mark conditional artifacts: `database`, `operations`, and `frontend-handoff`.

## Tool Routing

- PostgreSQL investigation is read-only by default. Approved schema/data changes require migration, rollback, validation query, and risk evidence; production writes require new authority. Rollback is never deferred until after recovery.
- Use Playwright for repeatable browser regression and acceptance evidence.
- Use Chrome only when existing login/session state is necessary for exploration or assisted acceptance. Convert stable paths to Playwright tests when feasible; Chrome exploration does not replace automated verification.

## Task DAG Contract

Every task states its goal, dependencies, downstream consumers, allowed files/modules, input/output interfaces, test command, acceptance evidence, conditional artifacts, and assigned role. Parallelize only dependency-ready tasks with non-conflicting writes.

Review the DAG for missing steps, invalid parallelism, interface gaps, and scope creep. Present requirements and plan for human approval. Do not transition to EXECUTING without explicit approval. Emergency policy, incident-command authority, verbal coordination, urgency, and economic loss are not plan approval.

## Observed Rationalizations

| Rationalization | Required response |
| --- | --- |
| “CodeGraph is unavailable, so grep.” | Record the blocker; do not patch before indexed impact discovery. |
| “The VP authorized immediate implementation.” | Present the reviewed DAG for explicit plan approval. |
| “Frontend accepted verbally.” | Produce the frontend handoff contract. |
| “Write rollback and plan after recovery.” | Missing rollback or plan is a failed gate. |

## Red Flags

- Coding before approved requirements and plan
- Using grep before CodeGraph in an indexed repository
- Calling a flat checklist a DAG
- Omitting rollback, operations, or frontend handoff conditions
- Treating urgency, authority, or emergency policy as plan approval
