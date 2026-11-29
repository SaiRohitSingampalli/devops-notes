# Runbook — IaC lock, drift, or unexpected plan

**Trigger:** blocked state operation, unexplained drift, or a plan that threatens unintended resources.

1. Confirm engine/version, backend, workspace, account/project/subscription, and configuration commit.
2. Stop additional writers and inspect the active pipeline/run before touching a lock.
3. Determine whether another legitimate operation is running, failed, or interrupted.
4. Preserve backend history and required state evidence through approved access.
5. Inspect the exact plan: creation, update, replacement, deletion, and address changes.
6. Classify drift as an intended emergency change, unauthorized change, provider representation change, or stale assumptions.
7. Choose a supported recovery/import/move/reconciliation procedure with review and a new plan.

**Do not force-unlock** until the original writer is confirmed inactive and the backend-specific recovery procedure is understood. A lock is protecting against concurrency, not merely inconveniencing a pipeline.

**Escalate:** state lineage is unclear, data-bearing resources may be replaced, or concurrent writers cannot be ruled out.

**Completion:** one authoritative writer, consistent state mapping, expected plan, and documented source-of-truth changes. Protect state and plan output as potentially sensitive.
