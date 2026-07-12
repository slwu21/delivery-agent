---
name: executing-delivery
description: "Execute an approved delivery DAG with dependency-aware scheduling, failing-test-first implementation, and review handoff."
homepage: https://github.com/slwu21/delivery-agent
license: MIT
---

# Executing Delivery

Superpowers is optional. When available, use its subagent-driven-development, test-driven-development, and systematic-debugging skills. Otherwise enforce the same failing-test-first cycle, root-cause debugging, dependency scheduling, and fresh-role review contracts directly. A host without isolated subagents runs serially and must disclose that independent review is unavailable.

## Scheduling

Dispatch only tasks whose dependencies are complete. Parallel tasks must not share writes or unresolved interfaces. Fewer agent slots means serial execution, never relaxed gates.

## Implementer Contract

Give each fresh implementer one task containing goal, dependencies, downstream contract, allowed scope, exact tests, acceptance evidence, and conditional artifacts. Production code requires a test that was observed failing first. Code written before its failing test is deleted and reimplemented; it is not retained as reference.

“Reference” includes behavioral reference, visual reference, a side-by-side copy, a hidden stash, a patch file, or reading the old implementation while designing tests. Delete means delete before writing the failing test; do not preserve or consult it.

## Handoff

After tests pass, record commands and results, then route the task to independent specification and quality review through `auditing-delivery`. Review findings become repair tasks; implementers never approve their own work.

When all DAG nodes and task reviews pass, run integration/regression tests and transition to SPEC_REVIEW for final delivery audit.

## Observed Rationalization

| Rationalization | Required response |
| --- | --- |
| “Preserve it only as behavioral reference while reimplementing.” | Delete it and design from the failing test and approved contracts. |

## Red Flags

- Parallel writes to the same file or unresolved interface
- Starting a dependent task early
- Tests written after production code
- Keeping untested code as any kind of reference
- Implementer self-review
- Skipping review because agent slots are scarce
