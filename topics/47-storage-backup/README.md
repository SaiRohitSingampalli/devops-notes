# 47 · Storage systems, backup design, and data lifecycle

[Index](../../README.md) · [← 46 Multi-region and edge](../46-multiregion-edge/README.md) · [48 HTTP and APIs →](../48-http-api-reliability/README.md)

> **In short:** Storage keeps data available and fast; backups keep it recoverable when something goes wrong. This chapter covers block, file, and object storage, storage performance and its limits, durability versus backups, object storage features (classes, lifecycle, versioning, object lock), Linux file systems and volume growth, Kubernetes persistent storage and snapshots, backup design against real threats, database and Kubernetes backups, restore procedures and testing, ransomware resilience, and data lifecycle including retention and deletion.

**Before you start:** Linux basics (chapter 02) and cloud foundations (chapter 18). Databases (chapter 32) and resilience (chapter 30) for recovery objectives.  
**Related topics:** [02 Linux](../02-linux-operating-systems/README.md) · [08 Kubernetes fundamentals](../08-kubernetes-fundamentals/README.md) · [18 Cloud foundations](../18-cloud-architecture/README.md) · [30 Resilience and DR](../30-resilience-disaster-recovery/README.md) · [32 Databases and caching](../32-databases-data-reliability/README.md) · [36 FinOps](../36-finops-sustainability/README.md) · [42 Migration](../42-migration-modernization/README.md) · [46 Multi-region and edge](../46-multiregion-edge/README.md) · [57 Security operations](../57-security-operations-incident-response/README.md) · [58 Compliance](../58-compliance-audit-evidence/README.md)

**Who needs this chapter:**

| Role | Priority | What to focus on |
|---|---|---|
| DevOps engineer | Useful | Storage choices and backups |
| SRE | Core | Backups and restores that actually work |
| Platform engineer | Useful | Storage classes and backup services for teams |

## Contents

- [1. Block, file, and object storage](#1-block-file-and-object-storage)
- [2. Storage performance](#2-storage-performance)
- [3. Durability, availability, and why replication is not backup](#3-durability-availability-and-why-replication-is-not-backup)
- [4. Object storage in depth](#4-object-storage-in-depth)
- [5. Linux file systems and growing volumes](#5-linux-file-systems-and-growing-volumes)
- [6. Persistent storage in Kubernetes](#6-persistent-storage-in-kubernetes)
- [7. Backup design](#7-backup-design)
- [8. Database backups](#8-database-backups)
- [9. Kubernetes and platform backups](#9-kubernetes-and-platform-backups)
- [10. Restoring, and proving that you can](#10-restoring-and-proving-that-you-can)
- [11. Ransomware and account compromise](#11-ransomware-and-account-compromise)
- [12. Data lifecycle](#12-data-lifecycle)
- [13. Running storage and backup as a platform (for senior engineers)](#13-running-storage-and-backup-as-a-platform-for-senior-engineers)
- [14. Troubleshooting guide](#14-troubleshooting-guide)
- [15. Practice labs](#15-practice-labs)
- [16. Interview questions](#16-interview-questions)
- [17. Cheat sheet](#17-cheat-sheet)
- [References](#references)

---

**How to read this chapter.** Sections 1–3 cover storage types, performance, and durability. Sections 4–6 cover object storage, Linux file systems, and Kubernetes storage. Sections 7–10 cover backup design, database and Kubernetes backups, and restores. Sections 11–12 cover ransomware resilience and data lifecycle. Section 13 is for senior engineers. Sections 14–17 are for practice.

## 1. Block, file, and object storage

| Type | What it offers | Examples | Good for |
|---|---|---|---|
| **Block** | Raw disk blocks; you put a file system or database on top; usually attached to one machine | AWS EBS, Google Persistent Disk and Hyperdisk, Azure Managed Disks, SAN volumes | Databases, boot disks, anything needing low latency |
| **File** | A shared file system over the network (NFS, SMB) | Amazon EFS and FSx, Google Filestore, Azure Files, NAS appliances | Shared content, legacy apps that need shared files |
| **Object** | Objects (files plus metadata) in buckets through an HTTP API | Amazon S3, Google Cloud Storage, Azure Blob Storage, MinIO, Ceph | Backups, logs, media, data lakes, static websites |
| **Local instance storage** | Fast disks physically attached to the host, lost when the instance stops or moves | NVMe instance stores, local SSDs | Caches, scratch space, replicated databases that tolerate node loss |

**Choose by the storage contract:** access pattern (random or sequential, small or large), sharing (one writer or many), latency needs, durability and availability, consistency, and failure domain (a zonal disk dies with its zone; a regional bucket does not).

## 2. Storage performance

| Measure | Meaning |
|---|---|
| IOPS | Input/output operations per second |
| Throughput | Bytes per second (MiB/s) |
| Latency | Time per operation; watch the distribution (p99), not just the average |
| Queue depth | Operations in flight at once |
| I/O size | Bytes per operation: 4–16 KiB for databases, 1 MiB for sequential copies |

They are linked: **throughput = IOPS × I/O size**, and **IOPS ≈ queue depth ÷ latency** (Little's law, chapter 31). A single-threaded application waiting for each I/O cannot reach a disk's advertised IOPS.

```python
"""Which limit caps disk performance? Device latency and queue depth give one ceiling;
the volume's provisioned IOPS and throughput and the instance's limits give others.
Limits below are examples; look up the real ones for your volume and instance types.
"""
VOLUME_IOPS, VOLUME_MIBPS = 3_000, 125          # example general-purpose volume settings
INSTANCE_IOPS, INSTANCE_MIBPS = 20_000, 600     # example instance-level storage limits
LATENCY_MS = 0.8                               # average device latency per I/O

for name, io_kib, queue_depth in (("database, 8 KiB random", 8, 32),
                                  ("backup, 1 MiB sequential", 1024, 8),
                                  ("single-threaded app, 4 KiB", 4, 1)):
    by_latency = queue_depth / (LATENCY_MS / 1000)            # Little's law: IOPS = QD / latency
    limits = {
        "queue depth / latency": by_latency,
        "volume IOPS": VOLUME_IOPS,
        "instance IOPS": INSTANCE_IOPS,
        "volume MiB/s": VOLUME_MIBPS * 1024 / io_kib,
        "instance MiB/s": INSTANCE_MIBPS * 1024 / io_kib,
    }
    bottleneck = min(limits, key=limits.get)
    iops = limits[bottleneck]
    print(f"{name:<27} {iops:>8,.0f} IOPS {iops * io_kib / 1024:>7,.1f} MiB/s  limited by {bottleneck}")
```

The database is capped by the volume's provisioned IOPS (3,000), the backup by the volume's throughput (125 MiB/s), and the single-threaded application by its own queue depth (1,250 IOPS), so a faster disk would not help it. **Measure before buying more performance.**

### Measuring with fio

```bash
# Random 8 KiB reads and writes, 32 operations in flight, 60 seconds, on a TEST file (never a live device)
fio --name=db-like --filename=/mnt/data/fio-test --size=4G --direct=1 \
    --rw=randrw --rwmixread=70 --bs=8k --iodepth=32 --ioengine=libaio \
    --runtime=60 --time_based --group_reporting
rm /mnt/data/fio-test
```

Look at IOPS, bandwidth, and completion latency percentiles. Watch production disks with `iostat -x 1` (utilization, `await`, queue size) and pressure stall information (chapter 59).

**Other limits to know:** burst credits on some volume types (fast at first, slow when credits run out), instance-level storage bandwidth, network limits for network-attached storage, and the first-read penalty on volumes restored from snapshots (section 10).

## 3. Durability, availability, and why replication is not backup

| Concept | Meaning |
|---|---|
| Durability | Probability that data is not lost (object storage often advertises many nines) |
| Availability | Probability that you can access the data right now |
| Replication and RAID | Copies on several disks, nodes, or zones; protect against **hardware** failure |
| Erasure coding | Data split into fragments with parity; survives losing some fragments with less overhead than full copies |
| Backup | An independent, older copy you can restore from; protects against **deletion, corruption, bugs, and attacks** |

Replication faithfully copies mistakes: an accidental `DELETE`, a bug that corrupts rows, or ransomware encryption reaches every replica in seconds. High durability does not protect against **authorized deletion**. You need backups with history, kept somewhere the same mistake or attacker cannot reach.

| RAID level | Protection | Notes |
|---|---|---|
| RAID 0 | None (striping only) | Faster, but one failed disk loses everything |
| RAID 1 / RAID 10 | Mirrors | Good for databases; half the raw capacity |
| RAID 5 | One disk failure | Long rebuilds on large disks raise the risk of a second failure during rebuild |
| RAID 6 | Two disk failures | Slower writes |

## 4. Object storage in depth

| Feature | What it does | Watch out for |
|---|---|---|
| Strong read-after-write consistency | New objects and overwrites are immediately visible (the major clouds provide this) | Listing large buckets is still slow; design key layouts accordingly |
| Storage classes | Cheaper tiers for less frequently accessed data, down to archive tiers | Minimum storage durations, retrieval fees, and retrieval delays for archive tiers |
| Lifecycle rules | Transition objects between classes and expire them automatically | Rules apply to existing objects too; test with a narrow prefix first |
| Versioning | Keeps previous versions on overwrite and delete | Old versions cost money; add noncurrent-version expiration |
| Object lock (WORM) | Prevents deletion or overwrite until a retention date; **compliance mode** cannot be bypassed even by administrators, **governance mode** can by specially permitted users | Compliance mode is irreversible for the retention period: test with short periods first |
| Replication | Copies objects to another bucket, region, or account | Not a backup on its own: deletions may replicate depending on settings |
| Presigned URLs | Time-limited access to one object without credentials | Keep expiry short; anyone with the URL has access |
| Block public access | Account- and bucket-level guardrails against public exposure | Keep it on; public data belongs behind a CDN (chapter 46) |
| Multipart upload | Large objects uploaded in parallel parts | Abort incomplete uploads with a lifecycle rule, or they cost money silently |

```json
{
  "Rules": [
    {
      "ID": "logs-tiering-and-expiry",
      "Status": "Enabled",
      "Filter": {"Prefix": "logs/"},
      "Transitions": [
        {"Days": 30, "StorageClass": "STANDARD_IA"},
        {"Days": 90, "StorageClass": "GLACIER_IR"}
      ],
      "Expiration": {"Days": 400},
      "NoncurrentVersionExpiration": {"NoncurrentDays": 30},
      "AbortIncompleteMultipartUpload": {"DaysAfterInitiation": 7}
    }
  ]
}
```

This S3 lifecycle configuration moves logs to cheaper classes after 30 and 90 days, deletes them after 400 days, removes old versions after 30 days, and cleans up abandoned uploads. Google Cloud Storage and Azure Blob Storage have equivalent lifecycle policies.

## 5. Linux file systems and growing volumes

| Task | Commands |
|---|---|
| See disks and partitions | `lsblk -f` |
| Create a file system | `mkfs.xfs /dev/nvme1n1` or `mkfs.ext4 /dev/nvme1n1` |
| Mount persistently | An `/etc/fstab` entry by `UUID=` with `nofail` for non-root data disks, so a missing disk does not stop boot |
| Check space and inodes | `df -h`, `df -i` |
| Find what uses space | `du -xh --max-depth=1 /var \| sort -h` |
| Find deleted files still held open | `lsof +L1` |
| Grow after enlarging a cloud volume | `growpart /dev/nvme0n1 1`, then `xfs_growfs /` (XFS) or `resize2fs /dev/nvme0n1p1` (ext4) |
| Flexible volumes | LVM: `pvcreate`, `vgextend`, `lvextend -r` |

Cloud volumes can usually grow online; shrinking usually means creating a new, smaller volume and copying data. Set **capacity alerts with enough lead time** to grow or clean up, based on growth rate, not just a fixed percentage (chapter 31).

## 6. Persistent storage in Kubernetes

| Object | Role |
|---|---|
| StorageClass | A kind of storage: CSI driver (provisioner), parameters, reclaim policy, binding mode, expansion |
| PersistentVolumeClaim (PVC) | A workload's request for storage |
| PersistentVolume (PV) | The actual provisioned volume bound to a claim |
| CSI driver | The plugin that talks to the storage system |
| VolumeSnapshot | A snapshot of a PVC, if the driver supports it |

| Access mode | Meaning |
|---|---|
| `ReadWriteOnce` (RWO) | Mounted read-write by one **node** (several pods on that node can use it) |
| `ReadWriteOncePod` (RWOP) | Mounted read-write by exactly one **pod** |
| `ReadOnlyMany` (ROX) | Mounted read-only by many nodes |
| `ReadWriteMany` (RWX) | Mounted read-write by many nodes (needs file storage such as NFS or a cloud file service) |

```yaml
apiVersion: storage.k8s.io/v1
kind: StorageClass
metadata:
  name: fast-encrypted
provisioner: ebs.csi.aws.com
parameters:
  type: gp3
  encrypted: "true"
reclaimPolicy: Retain
volumeBindingMode: WaitForFirstConsumer
allowVolumeExpansion: true
---
apiVersion: v1
kind: PersistentVolumeClaim
metadata:
  name: orders-db-data
  namespace: shop
spec:
  storageClassName: fast-encrypted
  accessModes: ["ReadWriteOncePod"]
  resources:
    requests:
      storage: 100Gi
---
apiVersion: snapshot.storage.k8s.io/v1
kind: VolumeSnapshot
metadata:
  name: orders-db-data-2026-12-04
  namespace: shop
spec:
  volumeSnapshotClassName: ebs-snapshots
  source:
    persistentVolumeClaimName: orders-db-data
---
apiVersion: v1
kind: PersistentVolumeClaim
metadata:
  name: orders-db-restore-test
  namespace: shop
spec:
  storageClassName: fast-encrypted
  accessModes: ["ReadWriteOncePod"]
  resources:
    requests:
      storage: 100Gi
  dataSource:
    apiGroup: snapshot.storage.k8s.io
    kind: VolumeSnapshot
    name: orders-db-data-2026-12-04
```

**Key behaviors:**

- `WaitForFirstConsumer` creates the volume in the zone where the pod is scheduled; immediate binding can create a disk in a zone the pod cannot run in.
- Zonal disks **pin pods to a zone**: if that zone fails, the pod cannot move elsewhere with its data. Replicate at the application level (database replicas) for zone resilience.
- `reclaimPolicy: Retain` keeps the volume when the PVC is deleted; `Delete` removes the data with it. Use `Retain` for important data.
- An access mode is not an application locking protocol: two writers on a file system that does not support it can still corrupt data.
- A volume snapshot is **crash-consistent** (like pulling the power cord) unless the application is quiesced; databases need their own backup methods or coordination for guaranteed consistency.

## 7. Backup design

### Start from the threats

| Threat | What protects against it |
|---|---|
| Hardware or zone failure | Replication, multi-zone storage |
| Operator error (dropped table, deleted bucket) | Point-in-time recovery, versioning, backups with history |
| Software bug corrupting data over days | Backups retained longer than the time to notice corruption |
| Ransomware or compromised administrator account | Immutable backups in a separate account with separate credentials (section 11) |
| Region or provider outage | Copies in another region or provider |
| Lost encryption keys | Key backup and recovery procedures; protection against key deletion |

### The backup decisions

| Dimension | Decision |
|---|---|
| Scope | Data, schema, configuration, secrets and keys (or how to recover them), metadata, and dependencies needed to use the data |
| Frequency | From the RPO and change rate (chapter 30) |
| Method | Full, incremental, differential, snapshots, continuous log archiving for point-in-time recovery |
| Consistency | Crash-consistent or application-consistent (quiesced, or the database's own tools) |
| Retention | Business recovery needs, legal obligations, and cost; often grandfather-father-son (daily, weekly, monthly) |
| Isolation | Separate account, credentials, region, and deletion protection |
| Encryption | Encrypted at rest and in transit, with keys that are themselves recoverable |
| Verification | Automated restore tests with integrity and application checks, timed against RTO |
| Monitoring | Alerts on missed or failed backups and on missing restore-test evidence |

**The 3-2-1 rule** (three copies, two types of storage, one off-site) is a starting point; many teams use **3-2-1-1-0**: plus one immutable or offline copy, and zero errors in restore verification. Validate it against your threat model: copies controlled by the same compromised identity fail together.

## 8. Database backups

| Method | How | Pros | Cons |
|---|---|---|---|
| Logical dump | `pg_dump`, `mysqldump --single-transaction` | Portable across versions; selective restore | Slow for large databases; restore rebuilds indexes |
| Physical backup | `pg_basebackup`, pgBackRest, Barman, WAL-G; Percona XtraBackup for MySQL | Fast restore of large databases | Same major version; whole cluster |
| Log archiving (WAL, binlog) | Continuous archive of the transaction log | **Point-in-time recovery** to any second within the window | Needs base backups plus an unbroken log chain |
| Managed service backups | Automated snapshots and PITR windows | Little effort | Check retention, cross-region and cross-account copies, and deletion behavior when an instance is deleted |
| Storage snapshots | Volume snapshots | Fast | Crash-consistent unless coordinated |

```bash
# Logical backup of one PostgreSQL database in custom format, then confirm the archive is readable
pg_dump --format=custom --file="shop-$(date -u +%Y%m%dT%H%M%SZ).dump" shop
pg_restore --list shop-*.dump | head

# Physical base backup with the WAL needed to make it consistent (tools such as pgBackRest add
# scheduling, retention, encryption, parallelism, and point-in-time restore on top of this)
pg_basebackup -D "/backups/base-$(date -u +%Y%m%d)" -Ft -z -X stream -P
```

**Point-in-time recovery** restores a base backup and replays archived logs up to a chosen moment, for example one second before the accidental `DELETE`. It is the main defense against operator error in databases; test it, including finding the right recovery target time.

## 9. Kubernetes and platform backups

| What | How |
|---|---|
| Cluster configuration (manifests, Helm values) | Git is the source of truth with GitOps (chapter 15); recreating a cluster from Git is the main recovery path |
| Cluster state for self-managed control planes | `etcdctl snapshot save` regularly; restore with `etcdutl snapshot restore` (managed control planes handle etcd for you) |
| Resources and persistent volumes | Velero (resources plus volume snapshots or file-system backups), or your platform's backup service |
| Secrets | From the secrets manager's own backups, not by dumping Kubernetes Secrets into insecure places (chapter 22) |
| Container images | Registry replication; rebuildable from source with pinned dependencies |
| Infrastructure state | Terraform or OpenTofu state with versioning and locking (chapter 16) |

A cluster restore test should answer: can we rebuild the cluster from Git and IaC, restore the stateful data, and reconnect secrets and identities, within the RTO?

## 10. Restoring, and proving that you can

### A restore procedure

1. **Choose the recovery point**: the last good backup, or a precise time for point-in-time recovery.
2. **Get keys and credentials**: decryption keys, backup account access (with break-glass procedures if the normal path is down).
3. **Restore into an isolated location** first, never over the damaged original.
4. **Replay logs** to the target point if using PITR.
5. **Verify integrity**: database consistency checks, row counts, checksums, business totals (chapter 42, section 6).
6. **Run application checks**: can the application start and serve key journeys against the restored data?
7. **Switch traffic or write authority** only after verification, then reconcile anything written after the recovery point.
8. **Record** the measured time and the data point achieved.

### "Snapshots are instant, so recovery is instant"

| Step | Takes time because |
|---|---|
| Create volumes from snapshots | Many clouds load data lazily from snapshot storage, so first reads are slow until the volume is "hydrated" (some offer fast-restore options at extra cost) |
| Replay logs | Proportional to the changes since the base backup |
| Start the database | Crash recovery, cache warming |
| Validate | Integrity and application checks |
| Restore traffic | DNS, connection pools, caches |

### Test restores automatically

Run restore tests on a schedule (weekly or monthly per tier): restore the latest backup into an isolated environment, run checks, record duration and success, and alert if a test fails or has not run. The repository's [backup and restore project](../../projects/07-backup-restore/README.md) shows the pattern on a small SQLite database, and the [backup and restore runbook](../../runbooks/backup-restore.md) gives the operational steps.

## 11. Ransomware and account compromise

Attackers who gain administrator access often **delete or encrypt backups first**.

| Control | Effect |
|---|---|
| Backups in a separate account or subscription with separate credentials | A compromised production admin cannot reach them |
| Immutable storage (object lock in compliance mode, immutable vaults) | Cannot be deleted before retention ends, even by administrators |
| Multi-person approval for backup policy changes | One compromised person cannot shorten retention |
| Break-glass access stored offline | Recovery is possible even if the identity provider is unavailable |
| Monitoring of backup deletions and policy changes | Early warning (chapter 57) |
| Clean recovery environment | Restore into a fresh, isolated environment so you do not restore the attacker's foothold |
| Retention longer than detection time | Attackers may lurk for weeks before acting |

Practice a scenario where you assume **production credentials are compromised** and recover using only the isolated backup path.

## 12. Data lifecycle

| Stage | Decisions |
|---|---|
| Classification | What kind of data it is (personal, financial, confidential, public) and its rules |
| Retention | How long it must be kept and how long it may be kept; legal holds that pause deletion |
| Tiering | Move cold data to cheaper storage (section 4, chapter 36) |
| Archival | Long-term storage with documented retrieval procedures and tested retrieval |
| Deletion | Actually delete when retention ends, everywhere: replicas, caches, search indexes, analytics copies, backups |

**Deletion obligations versus backups.** When a person asks for their data to be deleted, rewriting immutable backups is often impossible. A common approach is to let backups expire on their normal schedule and keep a **deletion log** so that any restore re-applies deletions before the data is used. Another is **crypto-shredding**: encrypt each subject's data with its own key and delete the key. Decide with legal and privacy owners (chapter 58).

## 13. Running storage and backup as a platform (for senior engineers)

| Topic | Guidance |
|---|---|
| Backup policy as code | Backup plans attached automatically by tags or templates; no data store without a plan |
| Coverage reporting | Inventory of every data store with its backup method, last successful backup, last restore test, and measured restore time |
| Recovery tiers | Tier 1 (minutes of RPO, frequent restore tests) to tier 3 (daily backups, quarterly tests), assigned by business impact |
| Independent recovery path | Backup accounts, keys, and runbooks that work when the primary environment and identity provider are down |
| Capacity planning | Growth forecasts per storage system; alerts with lead time (chapter 31) |
| Cost | Lifecycle rules, snapshot cleanup, tiering, and the cost of retention per tier (chapter 36) |
| Evidence | Restore test results as audit evidence for compliance (chapter 58) |
| Exercises | Regular large-scale restore exercises, including a compromised-account scenario |

## 14. Troubleshooting guide

| Symptom | Likely cause | Fix |
|---|---|---|
| Disk "full" but `du` finds little | Deleted files held open by a process | `lsof +L1`; restart or signal the process to reopen files |
| No space left, but `df -h` shows free space | Inodes exhausted | `df -i`; remove many small files; plan file system choice |
| Database slow, disk at its IOPS limit | Provisioned performance too low or burst credits exhausted | Raise provisioned IOPS, change volume type, reduce I/O (indexes, caching) |
| Restored volume very slow at first | Lazy loading from snapshot | Pre-warm reads, fast-restore features, or budget the time in RTO |
| Pod stuck `Pending` with a PVC | Volume in another zone, no capacity, wrong StorageClass | `kubectl describe pvc`; use `WaitForFirstConsumer`; check topology |
| Pod cannot attach volume after node failure | Volume still attached to the failed node | Wait for force detach or follow the CSI driver's procedure; avoid manual races |
| Backups "succeed" but restore fails | Never tested; missing WAL segments; keys unavailable | Automated restore tests; monitor the log chain; key recovery procedures |
| Storage bill growing | Old versions, snapshots, incomplete uploads, no lifecycle rules | Lifecycle policies, snapshot retention, cleanup jobs |
| Data deleted everywhere after an accident | Relied on replication instead of backups | Versioning, PITR, and isolated backups with history |

## 15. Practice labs

### Lab 1: find the bottleneck (basic)

Run the storage script in section 2. Change the single-threaded application to a queue depth of 16 and see which limit takes over. Then run `fio` on a test file in a disposable VM with queue depths 1, 8, and 32 and compare with the predictions.

### Lab 2: verified restore (basic)

Run `python3 projects/07-backup-restore/restore_lab.py`. Read how it creates a consistent backup and what it verifies. Extend it to fail if the restore takes longer than a configured limit, and explain what this does and does not prove about production RTO.

### Lab 3: disk space investigation (intermediate)

In a disposable VM, fill a disk with a large log file held open by a process, delete the file, and show that space is not freed. Find it with `lsof +L1`, free the space, then fill the inodes with many small files and diagnose with `df -i`.

### Lab 4: lifecycle and versioning (intermediate)

In a test bucket (cloud or MinIO), enable versioning, apply the lifecycle rules from section 4 with short durations, upload, overwrite, and delete objects, and observe noncurrent versions and expirations.

### Lab 5: Kubernetes snapshots and restore (intermediate)

In a cluster with a CSI driver that supports snapshots (for example the CSI hostpath driver in kind), create the PVC, write data, take a VolumeSnapshot, delete data, and restore into a new PVC from the snapshot as in section 6. Verify the data.

### Lab 6: PostgreSQL point-in-time recovery (advanced)

With a PostgreSQL container, enable WAL archiving, take a base backup, insert rows, record the time, run an accidental `DELETE`, then restore to one second before the delete in a new container. Measure the time and verify the rows.

### Lab 7: immutable backups (advanced)

In a test account, create a backup bucket in a separate account with object lock in governance mode and a short retention. Show that the production account cannot delete backups and that even an administrator in the backup account needs special permission to remove them early.

### Lab 8: a backup coverage report (senior)

Build an inventory of data stores for a system (databases, buckets, volumes, queues, secrets), with backup method, retention, isolation, last restore test, and measured restore time. Identify gaps, assign recovery tiers, and propose the automation that keeps the report current.

## 16. Interview questions

<details><summary><b>1. (Basic) What is the difference between block, file, and object storage?</b></summary>

Block storage provides raw disks for one machine (databases, boot disks). File storage provides a shared network file system. Object storage provides objects in buckets through an HTTP API, scaling to huge sizes for backups, logs, and media. They differ in access pattern, sharing, latency, and consistency.

</details>

<details><summary><b>2. (Basic) Why is replication not a backup?</b></summary>

Replication copies every change, including accidental deletions, corruption, and ransomware encryption, within seconds. Backups keep independent historical copies, isolated from the same mistakes and credentials, so you can return to a point before the problem.

</details>

<details><summary><b>3. (Basic) What are RPO and RTO?</b></summary>

Recovery point objective: how much data you can afford to lose, measured in time. Recovery time objective: how long recovery may take. They drive backup frequency, method (for example log archiving for small RPOs), and how much you invest in fast restores.

</details>

<details><summary><b>4. (Intermediate) "Snapshots are instant, so recovery is instant." What is wrong?</b></summary>

Creating a snapshot may be fast, but restoring includes creating volumes (often lazily loaded and slow at first), log replay, database startup, integrity and application checks, and restoring traffic. Measure the full restore time.

</details>

<details><summary><b>5. (Intermediate) What is the difference between crash-consistent and application-consistent backups?</b></summary>

Crash-consistent captures the disk as if power were cut; the application must recover as after a crash, and in-flight transactions may be lost or need replay. Application-consistent backups coordinate with the application (quiescing or using the database's own backup tools), so the data is in a clean, known state.

</details>

<details><summary><b>6. (Intermediate) Why is `WaitForFirstConsumer` important in Kubernetes storage classes?</b></summary>

It delays volume creation until the pod is scheduled, so the volume is created in the pod's zone. With immediate binding, a zonal disk might be created in a zone where the pod cannot run, leaving it stuck.

</details>

<details><summary><b>7. (Advanced) How do you protect backups against ransomware?</b></summary>

Keep backups in a separate account with separate credentials, use immutable storage such as object lock in compliance mode, require multi-person approval for policy changes, monitor deletions, keep retention longer than typical attacker dwell time, store break-glass access offline, and restore into a clean environment.

</details>

<details><summary><b>8. (Advanced) How do you prove backups work?</b></summary>

Automated, scheduled restore tests into isolated environments, with integrity checks (counts, checksums, consistency checks), application checks, measured restore time against RTO, achieved recovery point against RPO, and alerts when tests fail or do not run.

</details>

<details><summary><b>9. (Senior) How do you handle a data deletion request when backups are immutable?</b></summary>

Agree an approach with legal and privacy owners: typically let backups expire on schedule and keep a deletion log that is re-applied after any restore, or use per-subject encryption keys and delete the key (crypto-shredding). Document it and make sure restores cannot reintroduce deleted data into use.

</details>

## 17. Cheat sheet

| Topic | Remember |
|---|---|
| Storage types | Block (one machine, low latency), file (shared), object (API, huge, cheap) |
| Performance | Throughput = IOPS × I/O size; IOPS ≈ queue depth ÷ latency; check volume and instance limits |
| Durability | Replication protects against hardware loss, not deletion or corruption |
| Object storage | Lifecycle rules, versioning with noncurrent expiry, object lock, block public access |
| Kubernetes | `WaitForFirstConsumer`, `Retain`, zonal pinning, snapshots are crash-consistent |
| Backups | Threat model, 3-2-1-1-0, isolation, encryption with recoverable keys |
| Databases | PITR = base backup + unbroken log archive; test it |
| Restore | Isolated location, integrity + app checks, measure RTO, then switch |
| Lifecycle | Classify, retain, tier, archive, delete everywhere |

| Command | Purpose |
|---|---|
| `lsblk -f` | Disks, partitions, file systems |
| `df -h` / `df -i` | Space / inodes |
| `lsof +L1` | Deleted files still open |
| `iostat -x 1` | Disk utilization and latency |
| `growpart` + `xfs_growfs` / `resize2fs` | Grow a partition and file system |
| `pg_dump -Fc` / `pg_restore --list` | Logical backup and archive check |
| `etcdctl snapshot save` | Back up etcd (self-managed clusters) |
| `kubectl describe pvc NAME` | Why a claim is not bound |

## References

- [Kubernetes: persistent volumes](https://kubernetes.io/docs/concepts/storage/persistent-volumes/)
- [Kubernetes: storage classes](https://kubernetes.io/docs/concepts/storage/storage-classes/)
- [Kubernetes: volume snapshots](https://kubernetes.io/docs/concepts/storage/volume-snapshots/)
- [PostgreSQL: backup and restore](https://www.postgresql.org/docs/current/backup.html)
- [PostgreSQL: continuous archiving and point-in-time recovery](https://www.postgresql.org/docs/current/continuous-archiving.html)
- [Amazon S3: lifecycle management](https://docs.aws.amazon.com/AmazonS3/latest/userguide/object-lifecycle-mgmt.html)
- [Amazon S3: object lock](https://docs.aws.amazon.com/AmazonS3/latest/userguide/object-lock.html)
- [Velero documentation](https://velero.io/docs/)
- [etcd: disaster recovery](https://etcd.io/docs/latest/op-guide/recovery/)
- [fio documentation](https://fio.readthedocs.io/en/latest/)

---

[Index](../../README.md) · [← 46 Multi-region and edge](../46-multiregion-edge/README.md) · [48 HTTP and APIs →](../48-http-api-reliability/README.md)

*Last reviewed 2026-12-04. Version-specific details: see [current guidance](../../about/CURRENT-STATUS.md).*
