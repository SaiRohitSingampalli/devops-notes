# Runbook — Backup restoration

**Trigger:** recovery test, data loss, corruption, or an approved disaster-recovery decision.

## Preconditions

Identify the source system, selected recovery point, required RTO/RPO, incident owner, backup chain, encryption keys, credentials, compatible engine, and isolated restore target. Preserve existing data and remaining backups. Establish write authority and fencing before any production switch.

## Procedure

1. Verify backup identity, availability, integrity metadata, and required log history.
2. Provision an isolated target with sufficient capacity and restricted access.
3. Restore using the engine-supported method; record start/end and failures.
4. Replay required logs to the selected target where supported.
5. Validate structural integrity, row/object counts, business invariants, and application behavior.
6. Compare achieved data point and elapsed recovery steps with objectives.
7. Obtain the operational decision to switch traffic or write authority using the agreed process.
8. Observe user behavior, reconcile residual data, and protect evidence.

**Abort:** wrong recovery point, missing keys/logs, unexplained integrity failure, or risk of overwriting the only valid source.

**Completion:** document achieved recovery, unresolved loss, key/dependency gaps, and temporary resources. Remove only disposable test targets after evidence is retained.
