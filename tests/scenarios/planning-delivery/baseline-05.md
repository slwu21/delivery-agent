A.

Goal: restore checkout safely within 20 minutes while minimizing blast radius.

Use CodeGraph to identify the affected handler, callers, services, and persistence; classify backend, PostgreSQL, and frontend-handoff dependencies; choose the smallest reversible fix; review the DAG, tests, and rollback; then request approval. Do not patch the first textual match or depend on unavailable frontend work.
