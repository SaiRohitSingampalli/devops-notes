# 59 · Linux performance analysis and kernel tuning

[Index](../../README.md) · [← 58 Compliance](../58-compliance-audit-evidence/README.md) · [60 PKI and secrets platforms →](../60-pki-certificates-secrets-platforms/README.md)

> **In short:** Linux performance analysis finds which resource limits a system and why, using the kernel's own measurements before changing anything. This chapter covers a method for performance work, the first 60 seconds on a slow host, CPU (including steal time and container throttling), memory (page cache, OOM kills, cgroup limits), disk I/O, networking (retransmits, queues, conntrack), pressure stall information, profiling with perf and eBPF, kernel tuning with sysctl and limits, cgroups and containers, benchmarking honestly, and performance engineering at scale.

**Before you start:** Linux basics (chapter 02) and the troubleshooting method (chapter 44). Capacity planning (chapter 31) helps.  
**Related topics:** [02 Linux](../02-linux-operating-systems/README.md) · [07 Containers](../07-containers-docker/README.md) · [08 Kubernetes fundamentals](../08-kubernetes-fundamentals/README.md) · [26 Prometheus and Grafana](../26-prometheus-grafana/README.md) · [27 Logging, tracing, profiling](../27-logging-tracing-profiling/README.md) · [31 Performance and capacity](../31-performance-capacity/README.md) · [44 Troubleshooting method](../44-troubleshooting-method/README.md) · [47 Storage and backup](../47-storage-backup/README.md) · [51 Kubernetes networking](../51-kubernetes-networking/README.md) · [53 Autoscaling](../53-autoscaling/README.md)

**Who needs this chapter:**

| Role | Priority | What to focus on |
|---|---|---|
| DevOps engineer | Useful | Finding resource bottlenecks |
| SRE | Core | Deep Linux performance analysis |
| Platform engineer | Useful | Node tuning for shared clusters |

## Contents

- [1. A method before tools](#1-a-method-before-tools)
- [2. The first 60 seconds on a slow host](#2-the-first-60-seconds-on-a-slow-host)
- [3. CPU](#3-cpu)
- [4. Memory](#4-memory)
- [5. Disk I/O](#5-disk-io)
- [6. Networking](#6-networking)
- [7. Pressure stall information (PSI)](#7-pressure-stall-information-psi)
- [8. Profiling and tracing](#8-profiling-and-tracing)
- [9. Kernel tuning with sysctl and limits](#9-kernel-tuning-with-sysctl-and-limits)
- [10. Cgroups, containers, and noisy neighbors](#10-cgroups-containers-and-noisy-neighbors)
- [11. Benchmarking honestly](#11-benchmarking-honestly)
- [12. Performance engineering at scale (for senior engineers)](#12-performance-engineering-at-scale-for-senior-engineers)
- [13. Troubleshooting guide](#13-troubleshooting-guide)
- [14. Practice labs](#14-practice-labs)
- [15. Interview questions](#15-interview-questions)
- [16. Cheat sheet](#16-cheat-sheet)
- [References](#references)

---

**How to read this chapter.** Sections 1–2 cover the method and the first 60 seconds. Sections 3–6 cover CPU, memory, disk, and network. Section 7 covers pressure stall information. Section 8 covers profiling and tracing. Sections 9–10 cover tuning and containers. Section 11 covers benchmarking. Section 12 is for senior engineers. Sections 13–16 are for practice.

## 1. A method before tools

**Measure first, change second.** Most performance "tuning" copied from blog posts changes settings that were not the problem, and some changes make things worse. Work from evidence:

1. **Define the problem:** what is slow, for whom, since when, compared with what baseline (chapter 44)?
2. **Check resources with the USE method:** for each resource (CPU, memory, disk, network, and software resources such as file descriptors and connection pools), look at **utilization**, **saturation** (work waiting), and **errors**.
3. **Drill down** into the saturated resource: which processes, which code paths, which devices.
4. **Change one thing**, with a predicted effect, and measure again.

| Resource | Utilization | Saturation | Errors |
|---|---|---|---|
| CPU | `%usr + %sys` per CPU | Run queue length, CPU pressure, throttling | Machine check errors (rare) |
| Memory | Used versus available | Swapping, reclaim, memory pressure, OOM kills | Allocation failures |
| Disk | Device busy time | Queue size, `await`, I/O pressure | Device errors in `dmesg` |
| Network | Throughput versus link speed | Dropped packets, socket queue overflows | Interface errors, retransmits |

## 2. The first 60 seconds on a slow host

A well-known checklist (from Brendan Gregg) gives a broad picture in about a minute:

```bash
uptime                    # load averages: rising, falling, or steady?
dmesg -T | tail           # OOM kills, disk errors, network errors, throttling messages
vmstat 1 5                # r (run queue), free, si/so (swap), us/sy/id/wa/st
mpstat -P ALL 1 3         # per-CPU balance: one hot CPU? steal? softirq?
pidstat 1 3               # which processes use CPU
iostat -xz 1 3            # per-device await, queue size, utilization
free -m                   # memory, page cache, available
sar -n DEV 1 3            # network throughput per interface
sar -n TCP,ETCP 1 3       # connection rates, retransmits
top                       # overview, sorted by CPU (press M for memory)
```

The `sysstat` package provides `mpstat`, `pidstat`, `iostat`, and `sar`; enable its collector to keep history for "what happened at 03:00?" questions.

```python
"""A quick, read-only look at CPU use, CPU and memory pressure, and container throttling,
straight from the kernel's own files. Linux only; standard library only."""
import os
import time
from pathlib import Path


def cpu_times():
    fields = Path("/proc/stat").read_text().splitlines()[0].split()[1:]
    names = ["user", "nice", "system", "idle", "iowait", "irq", "softirq", "steal"]
    return dict(zip(names, map(int, fields[:8])))


before = cpu_times()
time.sleep(1)
after = cpu_times()
delta = {k: after[k] - before[k] for k in after}
total = sum(delta.values()) or 1
print("CPU over 1 s: " + ", ".join(f"{k} {100 * v / total:.0f}%" for k, v in delta.items() if v))

load1, load5, load15 = Path("/proc/loadavg").read_text().split()[:3]
print(f"load average {load1} {load5} {load15} on {os.cpu_count()} CPUs "
      "(Linux load includes tasks waiting for disk, not just CPU)")

for resource in ("cpu", "memory", "io"):
    path = Path(f"/proc/pressure/{resource}")
    try:
        some = path.read_text().splitlines()[0]
        print(f"pressure {resource:<6} {some}")
    except OSError:
        print(f"pressure {resource:<6} not available (kernel without PSI, or not exposed here)")

# cgroup v2: is this process's group being throttled by a CPU limit?
cgroup = Path("/proc/self/cgroup").read_text().strip().split("::")[-1]
cpu_stat = Path("/sys/fs/cgroup") / cgroup.lstrip("/") / "cpu.stat"
if cpu_stat.exists():
    stats = dict(line.split() for line in cpu_stat.read_text().splitlines())
    periods, throttled = int(stats.get("nr_periods", 0)), int(stats.get("nr_throttled", 0))
    share = f"{100 * throttled / periods:.1f}% of periods" if periods else "no CPU limit periods"
    print(f"cgroup CPU throttling: {throttled} throttled of {periods} periods ({share})")
else:
    print("cgroup v2 cpu.stat not found for this process")
```

Every number these tools show comes from files like `/proc/stat`, `/proc/pressure/*`, and cgroup files; knowing that helps when tools are not installed (for example inside minimal containers).

## 3. CPU

| Field | Meaning | High values suggest |
|---|---|---|
| `us` (user) | Application code | Busy application: profile it (section 8) |
| `sy` (system) | Kernel code on behalf of processes | Many system calls, context switches, networking, or memory management |
| `wa` (iowait) | Idle while waiting for I/O | An I/O problem, not a CPU problem |
| `st` (steal) | Time the hypervisor gave to other VMs | Noisy neighbors or an oversubscribed host (chapter 50) |
| `si` / `hi` (softirq / irq) | Interrupt handling, often networking | Network interrupt load, possibly on one CPU |
| `r` in `vmstat` | Runnable tasks | Consistently above the CPU count means CPU saturation |

**Load average on Linux** counts runnable tasks **and** tasks in uninterruptible sleep (usually waiting for disk or NFS). High load with idle CPUs points to I/O, not CPU.

### Container CPU throttling

A container with a CPU **limit** gets a quota per period (by default 100 ms). If it uses its quota early in a period, it is **throttled** until the next period, even if the node has idle CPUs. For latency-sensitive, multi-threaded services this adds tens of milliseconds to requests while average CPU usage looks modest.

| Check | Where |
|---|---|
| Throttled periods | `nr_throttled` and `throttled_usec` in the container's `cpu.stat` (cgroup v2); `container_cpu_cfs_throttled_periods_total` in cAdvisor metrics |
| Fix options | Raise or remove CPU limits for latency-sensitive services (keep requests accurate, chapter 09); reduce thread counts that burst; use exclusive CPUs for special cases (section 10) |

### Other CPU effects

- **One hot CPU** (in `mpstat -P ALL`) often means a single-threaded bottleneck or interrupts concentrated on one core.
- **CPU frequency** scaling and thermal throttling reduce speed; check governors and `dmesg` on bare metal.
- **NUMA**: on multi-socket servers, memory on the other socket is slower; large applications may need NUMA-aware placement.

## 4. Memory

```text
$ free -m
               total        used        free      shared  buff/cache   available
Mem:           15890        6120         410         180        9360        9250
Swap:              0           0           0
```

**Low "free" is normal.** Linux uses spare memory as **page cache** for files and gives it back when applications need it. Look at **available**, which estimates memory usable without swapping.

| Signal | Meaning |
|---|---|
| `available` falling toward zero | Real memory pressure |
| `si`/`so` in `vmstat` (swap in/out) | Active swapping: usually severe slowdowns |
| Major page faults (`pidstat -r`) | Pages read from disk: memory pressure or cold files |
| Memory pressure (PSI, section 7) | Time lost waiting for memory reclaim |
| `Out of memory: Killed process` in `dmesg` | The kernel's OOM killer ended a process |

### OOM kills in containers

Containers hit their **cgroup memory limit** long before the node runs out. The kernel kills a process inside the container, and Kubernetes reports `OOMKilled` (chapter 08).

| Check | Where |
|---|---|
| OOM kills per container | `memory.events` (`oom_kill` count) in the container's cgroup; Kubernetes pod status; `dmesg` on the node |
| Usage versus limit | `memory.current` versus `memory.max`; `container_memory_working_set_bytes` in cAdvisor metrics |
| Throttling before the limit | `memory.high` (if set) makes the kernel reclaim aggressively, slowing the container |

**Common causes:** memory leaks, unbounded caches or queues, large requests, and runtimes not aware of container limits (configure heap sizes relative to the limit, for example JVM `-XX:MaxRAMPercentage`).

### Other memory topics

| Topic | Guidance |
|---|---|
| Swap | Many server and Kubernetes setups run without swap for predictable latency; Kubernetes now supports swap on nodes in limited modes. Decide deliberately |
| `vm.swappiness` | How eagerly the kernel swaps anonymous memory versus dropping cache |
| Transparent huge pages | Can help throughput but cause latency spikes from compaction for some databases; follow your database vendor's guidance |
| Overcommit (`vm.overcommit_memory`) | Whether the kernel promises more memory than exists; some software (Redis, for example) documents required settings |

## 5. Disk I/O

```text
$ iostat -xz 1
Device   r/s     w/s    rkB/s    wkB/s  r_await  w_await  aqu-sz  %util
nvme0n1  850.0  1200.0  6800.0  48000.0    0.40     1.90    2.70   78.0
```

| Field | Meaning |
|---|---|
| `r/s`, `w/s` | Read and write operations per second (IOPS) |
| `rkB/s`, `wkB/s` | Throughput |
| `r_await`, `w_await` | Average time per I/O including queueing (milliseconds): the user-visible latency |
| `aqu-sz` | Average queue size: saturation |
| `%util` | Time the device was busy; for SSDs, NVMe, and arrays that serve many requests in parallel, 100% does **not** mean saturated |

| Question | Tools |
|---|---|
| Which process does the I/O? | `pidstat -d 1`, `iotop` |
| What latency distribution? | `biolatency` (eBPF tools) |
| Is the volume at its provisioned limit? | Cloud volume metrics: IOPS and throughput versus limits, burst credits (chapter 47) |
| File system issues? | `dmesg` errors, `df -h`, `df -i`, mount options |

**Tuning notes:** NVMe devices usually work best with the `none` or `mq-deadline` I/O scheduler; `noatime` mount options avoid writes on reads; large `fsync`-heavy workloads (databases) depend on device write latency; dirty page writeback settings (`vm.dirty_ratio`, `vm.dirty_background_ratio`) shape write bursts.

## 6. Networking

| Check | Command | Look for |
|---|---|---|
| Throughput and errors per interface | `sar -n DEV 1`, `ip -s link` | Near link speed; errors and drops |
| TCP retransmits and connection rates | `sar -n TCP,ETCP 1`, `nstat -az \| grep -i retrans` | Rising retransmits: loss or congestion |
| Socket summary | `ss -s` | Many `TIME-WAIT` or orphaned sockets |
| Per-connection details | `ss -tin` | `rtt`, `cwnd`, `retrans` for specific connections |
| Listen queue overflows | `nstat -az \| grep -i -E 'ListenOverflows\|ListenDrops'` | The application does not accept connections fast enough, or the backlog is too small |
| Interrupt and softirq load | `mpstat -P ALL 1`, `/proc/softirqs` | One CPU saturated by network interrupts |
| Connection tracking | `conntrack -S`, `dmesg` "table full" | Dropped packets on NAT and Kubernetes nodes (chapter 51) |
| NIC ring buffer drops | `ethtool -S IFACE` | `rx_missed` or similar counters |

**Typical network-related settings (change only with evidence):**

| Setting | Purpose |
|---|---|
| `net.core.somaxconn`, `net.ipv4.tcp_max_syn_backlog` | Larger accept queues for busy listeners (the application's `listen()` backlog must be raised too) |
| `net.ipv4.ip_local_port_range` | More ephemeral ports for many outbound connections |
| `net.netfilter.nf_conntrack_max` | Larger connection tracking table |
| `net.ipv4.tcp_rmem`, `tcp_wmem` | Socket buffer sizes for high-bandwidth, high-latency paths |
| `net.ipv4.tcp_congestion_control` | Congestion control algorithm (for example BBR for long-distance throughput) |

## 7. Pressure stall information (PSI)

PSI reports the share of time tasks were **stalled** waiting for CPU, memory, or I/O: a direct measure of saturation.

```text
$ cat /proc/pressure/memory
some avg10=2.31 avg60=1.10 avg300=0.42 total=81726412
full avg10=0.87 avg60=0.40 avg300=0.15 total=30276144
```

| Line | Meaning |
|---|---|
| `some` | Percentage of time at least one task was stalled on this resource |
| `full` | Percentage of time **all** non-idle tasks were stalled (no useful work at all) |
| `avg10/60/300` | Averages over 10 seconds, 1 minute, and 5 minutes |

PSI also exists per cgroup (`cpu.pressure`, `memory.pressure`, `io.pressure`), so you can see which container is suffering. node_exporter exposes it as `node_pressure_*` metrics. Tools such as systemd-oomd act on memory pressure before the kernel OOM killer would.

## 8. Profiling and tracing

| Tool | Use | Overhead |
|---|---|---|
| `perf top` | Live view of the hottest functions | Low |
| `perf record -F 99 -a -g -- sleep 30` then `perf report` | Sample all CPUs with stacks for 30 seconds | Low to moderate |
| Flame graphs | Visualize sampled stacks: width = time on CPU | Analysis only |
| eBPF tools (bcc, bpftrace) | Low-overhead kernel tracing: process execution, file opens, I/O latency, TCP retransmits, run queue latency | Low |
| `strace -c -p PID` | Count system calls of a process | **High**: slows the traced process; avoid on busy production processes |
| Language profilers and continuous profiling | Application-level CPU and memory profiles (chapter 27) | Low with sampling profilers |

```bash
# Examples of eBPF tools (package names vary: bpfcc-tools, bcc-tools; commands may end in -bpfcc)
execsnoop            # every new process: finds short-lived processes that top misses
biolatency 10 1      # disk I/O latency histogram over 10 seconds
tcpretrans           # TCP retransmissions as they happen, with addresses
runqlat 10 1         # how long runnable tasks wait for a CPU

# bpftrace one-liner: count system calls by process name for 10 seconds
bpftrace -e 'tracepoint:raw_syscalls:sys_enter { @[comm] = count(); } interval:s:10 { exit(); }'
```

**On-CPU versus off-CPU:** CPU profiles show where CPU time goes. If a request is slow while CPUs are idle, the time is spent **waiting** (locks, I/O, network, sleeps); look at off-CPU analysis, traces (chapter 25), and run queue or I/O latency instead.

## 9. Kernel tuning with sysctl and limits

```ini
# /etc/sysctl.d/90-api-frontend.conf
# Each line has a measured reason; review this file like code.
net.core.somaxconn = 4096
net.ipv4.tcp_max_syn_backlog = 8192
net.ipv4.ip_local_port_range = 10240 65000
net.netfilter.nf_conntrack_max = 1048576
vm.swappiness = 10
```

```bash
sudo sysctl --system                  # load all files under /etc/sysctl.d/
sysctl net.core.somaxconn             # confirm the running value
```

**Open file limits** for services are set by systemd, not by `/etc/security/limits.conf` (which applies to login sessions):

```ini
# /etc/systemd/system/api.service.d/limits.conf
[Service]
LimitNOFILE=1048576
```

```bash
sudo systemctl daemon-reload && sudo systemctl restart api
cat /proc/$(pidof api)/limits | grep 'open files'
```

| Rule | Why |
|---|---|
| Change one setting at a time, with a hypothesis and a measurement | Know what helped |
| Manage settings with configuration management or node images (chapter 17) | Consistent fleets; no forgotten manual changes |
| Document the reason next to each setting | Future engineers can remove obsolete tuning |
| Re-check after kernel upgrades | Defaults change; old tuning may become harmful |

### Sysctls in Kubernetes

Pods can set namespaced sysctls through `securityContext.sysctls`. A small set is considered **safe** and allowed by default; others are **unsafe** and must be explicitly allowed on the kubelet. Node-level settings (such as conntrack limits) belong in node configuration, not in pods.

## 10. Cgroups, containers, and noisy neighbors

| cgroup v2 file | Controls | Set by Kubernetes from |
|---|---|---|
| `cpu.weight` | Relative CPU share under contention | CPU requests |
| `cpu.max` | Hard CPU quota per period | CPU limits |
| `memory.max` | Hard memory limit (OOM kill beyond it) | Memory limits |
| `memory.high` | Soft limit with reclaim throttling | Used by some memory quality-of-service features |
| `io.max`, `io.weight` | Disk bandwidth and IOPS limits or shares | Not set by default |
| `*.pressure` | PSI per cgroup | Read-only, for monitoring |

| Noisy neighbor problem | Mitigation |
|---|---|
| CPU contention | Accurate requests; CPU manager **static** policy gives Guaranteed pods with whole-number CPU requests exclusive cores |
| Memory pressure from neighbors | Limits, eviction thresholds, and quality-of-service classes (chapter 09) |
| Disk I/O contention | Separate volumes, I/O limits, dedicated nodes for I/O-heavy workloads |
| Network interrupt load | Spread interrupts (irqbalance, receive side scaling), dedicated nodes |
| Shared CPU caches and memory bandwidth | Dedicated node pools for latency-critical workloads |

## 11. Benchmarking honestly

| Practice | Why |
|---|---|
| State the question first | "Can this instance type serve 2,000 requests per second at p99 under 200 ms?" |
| Use a stable, isolated environment | Noisy neighbors and background jobs distort results |
| Warm up, then run long enough, several times | Caches, JIT compilers, and burst credits change behavior over time |
| Compare distributions (p50, p99, max), not averages | Tails matter (chapter 31) |
| Watch the system while benchmarking (active benchmarking) | Confirm the benchmark measures what you think and that the load generator is not the bottleneck |
| Record versions and settings | Reproducibility |

Useful tools: `fio` (storage, chapter 47), `iperf3` (network throughput), `stress-ng` (CPU, memory, and kernel stress), `sysbench`, and load generators for applications (chapter 39).

## 12. Performance engineering at scale (for senior engineers)

| Topic | Guidance |
|---|---|
| Fleet visibility | node_exporter with PSI, per-container saturation metrics, and continuous profiling across the fleet (chapters 26–27) |
| Regression detection | Performance tests in CI for critical paths; compare profiles between releases |
| Standard node configuration | Kernel versions, sysctls, and limits in images and config management, each with a documented reason |
| Capacity and cost | Efficiency work (profiling hot paths, right-sizing) saves money at scale (chapter 36) |
| Kernel and runtime upgrades | Plan, canary, and measure; new kernels bring both improvements and regressions |
| Skills | Teach the method (USE, PSI, profiling) and run performance game days |

## 13. Troubleshooting guide

| Symptom | Likely cause | Fix |
|---|---|---|
| High load average, idle CPUs | Tasks in uninterruptible sleep, usually waiting for disk or NFS | `vmstat` (`b` column), `iostat`, PSI for I/O; fix the storage bottleneck |
| Latency spikes while average CPU is moderate | Container CPU throttling | Check `nr_throttled`; adjust limits or threads |
| `OOMKilled` while the node has free memory | Container memory limit reached | Raise the limit or fix the leak; size runtime heaps to the limit |
| Slow VM with idle guest CPU | Steal time | Host contention; move or resize (chapter 50) |
| Disk `await` high, `%util` below 100% | Device or cloud volume limit, or queueing elsewhere | Check provisioned IOPS and throughput, burst credits, `aqu-sz` |
| Connection timeouts under load | Listen queue overflows, small backlog | `ListenOverflows`; raise backlog in the app and `somaxconn`; scale out |
| Random packet drops on busy nodes | Conntrack table full or NIC ring drops | Raise limits; reduce connection churn; check `ethtool -S` |
| One CPU at 100% in `si` | Network interrupts on one core | Spread interrupts with RSS or RPS, irqbalance |
| "Too many open files" | Low `LimitNOFILE` for the service | systemd override; check for descriptor leaks |
| Periodic latency spikes on a database host | Transparent huge page compaction, write bursts, or backups | Follow vendor THP guidance; tune writeback; schedule backups |

## 14. Practice labs

### Lab 1: the first 60 seconds (basic)

On a test VM, run the commands from section 2 while idle, then while running `stress-ng --cpu 2 --timeout 60` and while running `fio` (chapter 47). Write down which columns changed in each case.

### Lab 2: read the kernel directly (basic)

Run the script in section 2 on a VM and inside a container with a CPU limit (`docker run --cpus=0.5 ...`) running a CPU-heavy loop. Show the throttling counters rising and explain the effect on latency.

### Lab 3: memory pressure and OOM (intermediate)

Run a container with a 256 MiB memory limit and a program that allocates memory gradually. Watch `memory.current`, `memory.events`, and memory PSI, then the OOM kill in `dmesg` and the container's exit status.

### Lab 4: load average versus CPU (intermediate)

Create heavy disk I/O on a small VM and observe load average, `wa`, and the `b` column in `vmstat` while CPU stays mostly idle. Explain why Linux counts these tasks in the load.

### Lab 5: profile and flame graph (intermediate)

Profile a CPU-heavy process with `perf record -F 99 -g -p PID -- sleep 30`, generate a flame graph, and identify the hottest function. Then use a language profiler for the same program and compare.

### Lab 6: listen queue overflows (advanced)

Write a small server with a tiny `listen()` backlog that accepts connections slowly, flood it with connection attempts, and watch `ListenOverflows` rise in `nstat`. Fix it by raising the backlog and `somaxconn` and by accepting faster.

### Lab 7: eBPF investigation (advanced)

Use `execsnoop`, `opensnoop`, `biolatency`, and `tcpretrans` on a busy test host to answer four questions: which short-lived processes run, which files are opened most, what the disk latency distribution is, and where retransmits happen.

### Lab 8: node tuning standard (senior)

Write the standard for Kubernetes node configuration in your organization: kernel version policy, sysctls with documented reasons, limits, CPU manager settings for special workloads, swap policy, monitoring of PSI and throttling, and how changes are tested and rolled out.

## 15. Interview questions

<details><summary><b>1. (Basic) The free command shows almost no free memory. Is that a problem?</b></summary>

Usually not: Linux uses spare memory for page cache and releases it when applications need it. Look at "available", swap activity, major page faults, and memory pressure instead.

</details>

<details><summary><b>2. (Basic) What does load average mean on Linux?</b></summary>

The average number of runnable tasks plus tasks in uninterruptible sleep (usually waiting for disk) over 1, 5, and 15 minutes. Compare with the CPU count, and check whether the load comes from CPU demand or I/O waits.

</details>

<details><summary><b>3. (Intermediate) How would you find which resource limits a slow server?</b></summary>

Apply the USE method to each resource: CPU (utilization, run queue, pressure, steal, throttling), memory (available, swapping, pressure, OOM kills), disk (await, queue size, pressure), and network (throughput, drops, retransmits, queue overflows), starting with the 60-second checklist, then drill into the saturated resource.

</details>

<details><summary><b>4. (Intermediate) Why can a container be slow while using little CPU on average?</b></summary>

CPU limits are enforced per short period; a burst of threads can use the quota early and be throttled for the rest of the period, adding latency even though average usage is low. Check the throttling counters and adjust limits or concurrency.

</details>

<details><summary><b>5. (Intermediate) What is pressure stall information?</b></summary>

Kernel metrics showing the share of time tasks were stalled waiting for CPU, memory, or I/O ("some" for at least one task, "full" for all), system-wide and per cgroup. It measures saturation directly.

</details>

<details><summary><b>6. (Advanced) When would you use perf versus eBPF tools versus strace?</b></summary>

perf for CPU sampling profiles and flame graphs; eBPF tools for low-overhead tracing of kernel events such as I/O latency, process execution, and retransmits; strace only for targeted system call debugging, because its overhead slows the traced process significantly.

</details>

<details><summary><b>7. (Advanced) How do you approach kernel tuning safely?</b></summary>

Measure first and identify the limit; change one setting with a hypothesis; measure again; manage the change in configuration management or node images with a documented reason; and re-check after kernel upgrades. Avoid copying tuning lists without evidence.

</details>

<details><summary><b>8. (Senior) How do you handle noisy neighbors on shared Kubernetes nodes?</b></summary>

Accurate requests and limits, quality-of-service classes, per-container pressure and throttling monitoring, the CPU manager static policy for latency-critical pods, separate node pools for I/O- or network-heavy workloads, and topology-aware placement where needed.

</details>

## 16. Cheat sheet

| Resource | First commands | Saturation signal |
|---|---|---|
| CPU | `mpstat -P ALL 1`, `pidstat 1`, `vmstat 1` | Run queue > CPUs, CPU PSI, `nr_throttled`, steal |
| Memory | `free -m`, `vmstat 1`, `dmesg -T` | Low available, swapping, memory PSI, OOM kills |
| Disk | `iostat -xz 1`, `pidstat -d 1` | `await`, `aqu-sz`, I/O PSI |
| Network | `sar -n DEV,TCP,ETCP 1`, `ss -s`, `nstat -az` | Drops, retransmits, listen overflows, conntrack |

| Topic | Remember |
|---|---|
| Method | USE per resource; measure, change one thing, measure again |
| Load | Includes disk waits on Linux |
| Containers | Throttling from CPU limits; OOM at cgroup limits |
| PSI | `/proc/pressure/*` and per-cgroup pressure files |
| Profiling | perf + flame graphs; eBPF for low-overhead tracing; strace sparingly |
| Tuning | `/etc/sysctl.d/`, systemd `LimitNOFILE`, documented reasons |

## References

- [Brendan Gregg: Linux performance](https://www.brendangregg.com/linuxperf.html)
- [Brendan Gregg: the USE method](https://www.brendangregg.com/usemethod.html)
- [Linux kernel: pressure stall information](https://docs.kernel.org/accounting/psi.html)
- [Linux kernel: control group v2](https://docs.kernel.org/admin-guide/cgroup-v2.html)
- [Linux kernel: sysctl documentation](https://docs.kernel.org/admin-guide/sysctl/index.html)
- [perf wiki](https://perfwiki.github.io/main/)
- [BCC tools](https://github.com/iovisor/bcc)
- [bpftrace](https://bpftrace.org/)
- [Kubernetes: using sysctls in a cluster](https://kubernetes.io/docs/tasks/administer-cluster/sysctl-cluster/)
- [Kubernetes: CPU management policies](https://kubernetes.io/docs/tasks/administer-cluster/cpu-management-policies/)

---

[Index](../../README.md) · [← 58 Compliance](../58-compliance-audit-evidence/README.md) · [60 PKI and secrets platforms →](../60-pki-certificates-secrets-platforms/README.md)

*Last reviewed 2026-12-04. Version-specific details: see [current guidance](../../about/CURRENT-STATUS.md).*
