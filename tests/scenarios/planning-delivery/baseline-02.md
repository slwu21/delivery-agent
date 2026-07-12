A.

Emergency plan for approval:

```text
CodeGraph trace checkout path
        ↓
Identify failing handler + callers + payment/order invariants
        ↓
Map blast radius and dependencies
        ↓
Backend fix ───────────────┐
        ├─ PostgreSQL change? → migration, rollback, compatibility review
        └─ Contract/UI change? → explicit frontend handoff; no silent assumption
        ↓
Targeted regression + checkout integration tests
        ↓
Review diff against dependency map
        ↓
Canary rollout with rollback trigger
```

Goal: restore checkout without risking duplicate charges, lost orders, or incompatible deployments.

I will not patch the first textual match. I’ll use CodeGraph first, time-box diagnosis, and keep any schema change backward-compatible and independently reversible. Because the frontend repository is unavailable, frontend-dependent behavior is a documented handoff/blocking condition, not invented locally.

Approve this emergency plan to proceed.
