# Storage systems, backup design, and data lifecycle

[Repository index](../../README.md) · [Learning path](../../LEARNING-PATH.md) · [Projects](../../projects/README.md) · [Interview bank](../../interview/README.md)

**Prerequisites:** Filesystems, persistence, and recovery objectives.  
**Reading levels:** understand the model first; practice the workflow next; use the tradeoffs and exercises for senior/principal preparation.  
**Edition:** 2026-11-29. See [source and version policy](../../CURRENT-STATUS.md).

## Match the storage contract to the workload

Block storage presents addressable blocks for filesystems or databases. File storage exposes shared filesystem semantics. Object storage exposes objects through APIs. Each has different access patterns, concurrency, latency, and operational behavior.

Learn capacity, throughput, IOPS, latency distribution, durability, availability, consistency, and failure domains. A high durability claim does not guarantee continuous access or protect against authorized deletion.

## Storage performance

Small random I/O and large sequential transfers stress different resources. Throughput can be constrained by volume size, provisioned performance, instance limits, network, queue depth, or application serialization. Measure end-to-end behavior rather than attributing every delay to the disk.

Thin provisioning and snapshots can hide future capacity pressure. Monitor usable space, inode availability where relevant, growth rate, and storage-system health. Capacity alarms need enough lead time for expansion or cleanup.

## Kubernetes persistence

Understand StorageClass, PersistentVolume, PersistentVolumeClaim, access modes, volume binding, topology, reclaim policy, and CSI behavior. An access-mode label is not a complete application locking protocol. Storage attachment and node placement can constrain rescheduling.

Snapshots depend on driver and backend support. A volume snapshot may be crash-consistent without being application-consistent. Databases may require coordinated backup mechanisms, logs, or quiescence for the intended recovery guarantee.

## Backup design

| Dimension | Decision |
|---|---|
| Scope | Data, schema, configuration, keys, metadata, dependencies |
| Frequency | Required recovery point and change rate |
| Retention | Business recovery needs and applicable obligations |
| Isolation | Separate credentials/failure domain and deletion protection |
| Verification | Restore, integrity, application checks and timing |
| Lifecycle | Expiry, archive retrieval, cost, secure deletion |

The familiar multiple-copy backup heuristics are starting points. Validate the actual threat model: operator error, malware, region loss, account compromise, or storage corruption. Copies controlled by the same compromised identity may fail together.

## Recovery procedure

Select the intended recovery point, obtain keys and credentials, restore into an isolated location, verify integrity, replay required logs, run application checks, and only then consider traffic or write authority. Record the measured RTO and achieved data point.

A backup's retention setting can conflict with deletion obligations or cost goals; resolve those requirements with the responsible owners before implementation. Do not delete old copies merely because a new job reports success.

## Practice and interview

Use the local SQLite project to validate row count, totals, and integrity after restore. Extend the design on paper to a large database with encrypted backups and cross-region recovery.

**Interview:** “Snapshots are instant, so recovery is instant.” Explain restore hydration, volume creation, log replay, key access, application startup, validation, and traffic restoration.

## Official references and further study

- [Kubernetes persistent volumes](https://kubernetes.io/docs/concepts/storage/persistent-volumes/)
- [Kubernetes volume snapshots](https://kubernetes.io/docs/concepts/storage/volume-snapshots/)
- [PostgreSQL backup documentation](https://www.postgresql.org/docs/current/backup.html)
- [SQLite online backup API](https://www.sqlite.org/backup.html)

The explanations, examples, and exercises are original teaching material. References identify the governing documentation; consult the version matching your environment before using commands in production.
