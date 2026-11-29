# Project 7 — Prove a backup can restore useful data

[All projects](../README.md) · [Storage chapter](../../topics/47-storage-backup/README.md)

**Goal:** distinguish a backup operation from verified recovery.  
**Needs:** Python 3.12 with its SQLite module. No external database, cloud account, or customer data.

```bash
python3 projects/07-backup-restore/restore_lab.py
```

## What the script does

1. Creates a temporary database with three synthetic orders totaling 1,250 cents.
2. Uses SQLite's backup API to create a consistent local backup.
3. Deletes one order from the source, leaving two orders totaling 1,000 cents.
4. Restores the backup into a different database.
5. Checks restored row count, business total, and SQLite integrity.
6. Removes the temporary directory on exit.

Expected output includes `integrity: "ok"`, restored values `[3, 1250]`, damaged values `[2, 1000]`, and the restore/check elapsed time. A failed verification exits with an error instead of printing a false success.

The code intentionally uses the database backup API rather than copying a live database file blindly. Read the implementation and identify where transactions are committed before backup.

## What this proves—and its limits

It proves that this small local snapshot can restore the expected synthetic records with structural integrity. It does not prove production RTO/RPO, encrypted-key recovery, off-site availability, large-dataset performance, distributed transaction consistency, or protection against a compromised account.

The reported time covers local restore and checks only. A real recovery clock may include detection, approval, infrastructure provisioning, credential recovery, log replay, application startup, and traffic validation.

## Extend the reasoning

- What if a legitimate order arrives after the backup? Identify the recovery-point gap.
- What if the backup is encrypted but the key is unavailable? Add a key-recovery dependency.
- What if deletion propagates to replicas? Explain why replicas do not replace history.
- What if row count matches but values are wrong? Add domain-specific checks and reconciliation.
- What if a backup is stored under the same compromised credentials? Redesign isolation and deletion protection.

For a PostgreSQL extension, follow the version-matched official backup and PITR guidance in the database chapter. Use a disposable database and restore to a new location. Do not extrapolate SQLite timing to another engine.

## Portfolio deliverable

Write a restore runbook using the [template](../../runbooks/backup-restore.md). Include the selected recovery point, required identities/keys, validation, measured steps, traffic decision, and cleanup. State which evidence is measured and which is a proposed production extension.

**Cleanup:** automatic. The script retains no database files after it exits; copy its JSON output if you want a portfolio record.
