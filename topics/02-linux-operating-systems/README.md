# Linux and operating-system fundamentals

[Repository index](../../README.md) · [Learning path](../../LEARNING-PATH.md) · [Projects](../../projects/README.md) · [Interview bank](../../interview/README.md)

**Prerequisites:** A terminal and a disposable Linux VM or container.  
**Reading levels:** understand the model first; practice the workflow next; use the tradeoffs and exercises for senior/principal preparation.  
**Edition:** 2026-11-29. See [source and version policy](../../CURRENT-STATUS.md).

## Understand what the kernel manages

A process is a running program with memory, file descriptors, credentials, and scheduling state. Threads share much of a process's resources. The kernel schedules CPU time, manages virtual memory, handles filesystems and devices, and enforces isolation. Containers use these facilities; a container is not a separate kernel.

Learn the filesystem hierarchy, absolute and relative paths, ownership, permission bits, ACLs, symbolic links, inodes, mount points, and exit codes. A deleted file can continue consuming space while a process holds it open. A full filesystem and exhausted inodes are distinct problems.

## A diagnostic sequence

Start with a symptom and a time window. These commands are observational; availability and output vary by distribution.

```bash
uname -a
uptime
ps -eo pid,ppid,stat,%cpu,%mem,comm --sort=-%cpu | head
free -h
vmstat 1 5
df -h
df -i
ss -lntp
journalctl -u example.service --since '15 minutes ago' --no-pager
```

Interpret evidence rather than memorizing output. Load average includes runnable work and some tasks waiting in uninterruptible sleep; it is not CPU utilization. Free memory alone is misleading because caches can be reclaimed. High disk latency may come from queueing, a slow device, filesystem work, or a remote volume.

## Service lifecycle

On systems using systemd, distinguish the service process from its unit definition. Editing a unit needs `daemon-reload`; changing application configuration may need a supported reload or restart. Know dependencies, startup ordering, timeouts, restart policy, and rate limiting. Read logs before restarting repeatedly.

Illustrative unit fragment, requiring a real executable and account:

```ini
[Service]
User=example
ExecStart=/opt/example/bin/server
Restart=on-failure
RestartSec=5s
NoNewPrivileges=true
PrivateTmp=true
```

Hardening options can break access to required resources. Validate them against the actual application, and test graceful shutdown under traffic. SIGTERM gives the application a chance to stop; SIGKILL does not.

## Isolation and resource limits

Namespaces isolate views such as process IDs and networking. Cgroups account for and constrain resources. With cgroup v2, inspect the effective group and its CPU, memory, and pressure counters. A process can be throttled or killed within its cgroup even when the host appears healthy. File-descriptor limits and PID limits can also stop a service from accepting work.

Learn virtual memory, resident memory, page faults, swap, the OOM killer, and NUMA at progressively deeper levels. Huge pages and CPU pinning are specialized tools, not universal optimizations. CPU throttling can amplify tail latency even when average utilization seems modest.

## Secure operations and patching

Use individual identities, least-privilege elevation, maintained packages, audited access, and reliable time synchronization. Know your distribution's package manager, repository trust, security lifecycle, kernel update procedure, and reboot requirements. SELinux and AppArmor denials should be investigated; disabling enforcement globally hides the policy problem.

On Windows estates, map the same concepts to services, Event Viewer, PowerShell, ACLs, patch orchestration, and host isolation. Linux commands are not a substitute for understanding those operational differences.

## Troubleshooting and practice

| Symptom | Evidence to collect before acting |
|---|---|
| Process disappears | Exit status, kernel OOM messages, cgroup memory events |
| Port refuses connections | Listener address, process state, firewall, target namespace |
| Disk is full after cleanup | Inodes, deleted-open files, mounted volume, log growth |
| Restart loop | First error, credentials, dependencies, startup timeout |

In a disposable VM, create a service, send SIGTERM, observe shutdown, and deliberately introduce a bad configuration. Document the evidence that separates an application error from a host resource problem.

**Interview:** Explain why adding RAM may not fix an OOMKilled container. The configured cgroup limit can remain the binding constraint; also investigate leaks and workload growth.

## Official references and further study

- [Linux cgroup v2 documentation](https://docs.kernel.org/admin-guide/cgroup-v2.html)
- [systemd service reference](https://www.freedesktop.org/software/systemd/man/latest/systemd.service.html)
- [Linux manual pages](https://www.kernel.org/doc/man-pages/)

The explanations, examples, and exercises are original teaching material. References identify the governing documentation; consult the version matching your environment before using commands in production.
