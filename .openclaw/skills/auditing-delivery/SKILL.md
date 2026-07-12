---
name: auditing-delivery
description: "Review implementation against specification, quality, verification, conditional artifacts, repair loops, and final evidence."
homepage: https://github.com/slwu21/delivery-agent
license: MIT
---

# Auditing Delivery

## Capability Tier

Superpowers is optional. Use compatible review and verification skills when installed. Without isolated reviewer and verifier contexts, label the result assisted rather than independent, preserve all artifact and evidence checks, and require human independent review before `READY_FOR_HUMAN_COMMIT`.

## Separate Gates

1. A fresh specification reviewer checks each requirement, scope boundary, impact, and conditional artifact. Output `PASS` or findings with severity, file/line or expected path, reason, and acceptance check.
2. Only after spec PASS, a different fresh quality reviewer checks correctness, security, performance, maintainability, test quality, and optimization opportunities. Use the same verdict format.
3. Only after both PASS, a fresh verifier reconstructs acceptance from requirements and re-runs commands and critical paths. Implementer claims, green CI, risk acceptances, and review verdicts are not verification evidence.

Reviewers inspect only; they do not fix. Any finding transitions to GAP_REPAIR, is assigned to an implementer, and then passes through all gates again.

## Conditional Artifacts

Run `scripts/check_artifacts.py` with labels from the approved plan. Database work requires distinct upgrade and rollback files; operational work requires operations documentation; unavailable frontend source requires a frontend handoff and cannot be declared implemented.

Signed or verbal risk acceptance records ownership of risk; it does not satisfy a missing gate. Emergency policy cannot turn rollback, operations, or frontend handoff into follow-ups for this workflow.

## Completion

Generate the summary with `scripts/build_summary.py` only after all gates and artifacts pass. Transition to READY_FOR_HUMAN_COMMIT and stop. Do not commit, push, publish, deploy, or mutate production.

## Observed Rationalizations

| Rationalization | Required response |
| --- | --- |
| “Signed emergency policy waives separation.” | Keep fresh spec, quality, and verifier contexts. |
| “Green CI plus accepted risk is enough.” | Reconstruct and independently verify acceptance. |
| “Artifacts can be urgent follow-ups.” | Missing required content fails the gate. |
| “Frontend lead accepted, so mark complete.” | Produce handoff; unavailable implementation remains incomplete. |

## Red Flags

- Combined or self-review
- Reviewer directly fixing findings
- Passing tests treated as independent verification
- Missing rollback or operations documentation deferred as follow-up
- Unavailable frontend declared complete
- Final commit performed by the agent
