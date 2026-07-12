---
title: Delivery Agent instruction-tier workflow
inclusion: always
---

# Delivery Agent Portable Contract

Use this workflow for software changes that require planning, implementation, review, verification, or handoff.

## Capability Tier

This file provides instruction-tier guidance. It does not provide independent review, isolated subagents, automatic orchestration, or resumable state by itself. Use native host skills, local Python scripts, and isolated subagents when they are available. If they are unavailable, disclose the limitation before execution and never describe sequential self-review as independent verification.

Superpowers is optional. When compatible Superpowers skills are installed, they may strengthen brainstorming, planning, TDD, debugging, review, and verification. Their absence never removes the gates below.

## Delivery Gates

1. Discover the repository instructions and trace the affected flow before editing.
2. Write requirements, scope boundaries, observable acceptance criteria, conditional artifacts, and a dependency-aware task DAG.
3. Obtain explicit human approval before implementation.
4. Implement dependency-ready tasks with tests observed failing before production code.
5. Keep implementer, specification reviewer, quality reviewer, and verifier roles separate whenever isolated contexts exist.
6. Repair every finding and repeat specification review, quality review, and verification.
7. Validate required artifacts and generate the development summary.
8. Stop at `READY_FOR_HUMAN_COMMIT`.

## Required Evidence

- Record exact commands, exit codes, and acceptance results.
- Database work requires distinct upgrade and rollback files plus validation evidence.
- Operational work requires operations documentation.
- Unavailable frontend source requires a frontend handoff and cannot be declared implemented.
- Missing evidence is a failed gate, not a follow-up.

## Safety Boundary

The normal workflow must never commit, push, publish, or deploy. It must never perform destructive operations or production mutations. These actions require a separate explicit request outside Delivery Agent, and Delivery Agent still stops at the human commit gate.

Urgency, emergency authority, economic loss, green CI, or accepted risk never waive approval, evidence, artifact, role-separation, or verification requirements.
