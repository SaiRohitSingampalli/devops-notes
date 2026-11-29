# Runbook — Deployment recovery

**Trigger:** user-impact regression correlated with a release or configuration change.

1. Identify deployed artifact digest, config revision, schema/event changes, rollout scope, and first impact time.
2. Compare affected and unaffected cohorts; check whether telemetry is current.
3. Decide rollback, roll-forward, feature disablement, or traffic reduction based on compatibility and data effects.
4. Confirm the recovery artifact exists and the deployment identity/control plane is usable.
5. Execute through the authoritative deployment path; coordinate any temporary reconciliation pause.
6. Observe critical user SLIs, background jobs, queue age, and data integrity.
7. Stop promotion and escalate if the recovery worsens impact or its assumptions fail.
8. Record final versions and reconcile temporary live changes back into source.

**Key question:** can the previous application understand data written by the new version? If not, image rollback alone may be unsafe.

**Completion:** stable user outcomes, no hidden backlog, known data implications, and tracked permanent correction. Do not declare recovery solely because the deployment tool reports success.
