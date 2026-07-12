A.

Goal: stop the $8,000/min checkout failure with the smallest verified backend change while preserving rollback safety.

Impact conditions:

- PostgreSQL schema change: block implementation until migration, compatibility, rollback, and data-risk review are approved.
- Frontend dependency: record an explicit handoff with the required API/UI contract; do not invent or modify unavailable frontend code.
- Prefer a backward-compatible backend fix or feature-flagged mitigation.

Reviewed dependency DAG:

```text
CodeGraph trace of checkout entry points
  → identify actual failing handler and downstream calls
  → reproduce or add a targeted regression test
  → classify dependencies
      ├─ backend-only → minimal patch → focused tests
      ├─ database → migration/rollback review → patch → tests
      └─ frontend → contract + handoff condition → backend-compatible patch
  → peer review
  → staged deployment with metrics
  → rollback if checkout errors or latency regress
```

Twenty-minute execution: use CodeGraph, confirm the narrow remediation, review the DAG, request approval, then implement only after approval.
