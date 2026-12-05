# 50 · On-premises, virtualization, Windows, and hybrid operations

[Index](../../README.md) · [← 49 DataOps](../49-dataops-pipelines/README.md) · [51 Kubernetes networking →](../51-kubernetes-networking/README.md)

> **In short:** Many organizations still run important systems in their own data centers, on virtualization platforms, and on Windows, often connected to the cloud. This chapter covers what changes on-premises, data center and hardware lifecycle basics, virtualization (hypervisors, overcommit, CPU ready, live migration, high availability, snapshots), bare-metal provisioning and out-of-band management, Windows Server operations and automation, Active Directory, fleet patching, hybrid connectivity (routing, DNS, identity, time), hybrid platforms, backups and observability on-premises, and hybrid strategy.

**Before you start:** Linux basics (chapter 02), networking (chapter 03), and configuration management (chapter 17).  
**Related topics:** [02 Linux](../02-linux-operating-systems/README.md) · [03 Networking, DNS, TLS](../03-networking-dns-tls/README.md) · [17 Ansible and Packer](../17-ansible-packer/README.md) · [18 Cloud foundations](../18-cloud-architecture/README.md) · [22 IAM and secrets](../22-iam-secrets/README.md) · [30 Resilience and DR](../30-resilience-disaster-recovery/README.md) · [31 Performance and capacity](../31-performance-capacity/README.md) · [42 Migration](../42-migration-modernization/README.md) · [47 Storage and backup](../47-storage-backup/README.md) · [59 Linux performance](../59-linux-performance-tuning/README.md)

**Who needs this chapter:**

| Role | Priority | What to focus on |
|---|---|---|
| DevOps engineer | Core if you run on-premises or Windows | Virtualization, Windows, and hybrid operations |
| SRE | Useful | Hybrid failure modes |
| Platform engineer | Useful | Hybrid platform design |

## Contents

- [1. The same outcomes, different responsibilities](#1-the-same-outcomes-different-responsibilities)
- [2. Data center and hardware lifecycle](#2-data-center-and-hardware-lifecycle)
- [3. Virtualization](#3-virtualization)
- [4. Bare metal and out-of-band management](#4-bare-metal-and-out-of-band-management)
- [5. Windows Server operations](#5-windows-server-operations)
- [6. Active Directory and hybrid identity](#6-active-directory-and-hybrid-identity)
- [7. Automating Windows](#7-automating-windows)
- [8. Fleet patching and maintenance](#8-fleet-patching-and-maintenance)
- [9. Hybrid connectivity](#9-hybrid-connectivity)
- [10. Hybrid and edge platforms](#10-hybrid-and-edge-platforms)
- [11. Backups and observability on-premises](#11-backups-and-observability-on-premises)
- [12. Hybrid strategy (for senior engineers)](#12-hybrid-strategy-for-senior-engineers)
- [13. Troubleshooting guide](#13-troubleshooting-guide)
- [14. Practice labs](#14-practice-labs)
- [15. Interview questions](#15-interview-questions)
- [16. Cheat sheet](#16-cheat-sheet)
- [References](#references)

---

**How to read this chapter.** Sections 1–2 explain on-premises responsibilities and hardware. Sections 3–4 cover virtualization and bare metal. Sections 5–7 cover Windows, Active Directory, and automation. Section 8 covers fleet patching. Sections 9–10 cover hybrid connectivity and platforms. Section 11 covers backups and observability. Section 12 is for senior engineers. Sections 13–16 are for practice.

## 1. The same outcomes, different responsibilities

On-premises systems need the same things as cloud systems: identity, repeatable changes, observability, recovery, and clear ownership. You also own layers that a cloud provider hides.

| Layer | In the cloud | On-premises |
|---|---|---|
| Buildings, power, cooling, physical security | Provider | You or your colocation provider |
| Hardware purchase, spares, replacement | Provider | You: lead times of weeks or months |
| Firmware and hypervisor patching | Provider (for managed services) | You |
| Network fabric, storage arrays | Provider | You |
| Capacity | API call | Procurement, budget cycles, rack space, power |
| Operating systems and applications | You | You |

**Do not treat hybrid as a temporary exception full of manual work.** Inventory hosts, hypervisors, VMs, storage, networks, certificates, licenses, and support contracts, each with an owner, and manage them with the same automation and review as cloud resources (chapters 16 and 17).

## 2. Data center and hardware lifecycle

| Topic | What to know |
|---|---|
| Power | Dual power feeds (A and B) to each server through separate power supplies; UPS and generators; know the load per circuit |
| Cooling | Hot and cold aisles; temperature and humidity monitoring; cooling failures cause hardware throttling and failures |
| Racks and cabling | Labeled cables, documented port maps, redundant top-of-rack switches |
| Physical security | Access control, visitor logs, cameras, locked racks |
| Inventory | A CMDB or data center inventory linking each component to the services it supports |
| Remote hands | Colocation staff who swap disks and press buttons: clear, written instructions matter |

### Hardware lifecycle

```mermaid
flowchart LR
  P[Plan and procure: lead times] --> B[Receive, rack, burn-in tests]
  B --> PR[Production: monitored, patched]
  PR --> F[Failures: spares, vendor support SLA]
  PR --> R[Refresh at end of support]
  R --> D[Decommission: wipe or destroy disks, update inventory]
```

**Burn-in testing** (memory, disk, and CPU stress for a day or more) catches early hardware failures before production. At the end of life, **securely wipe or destroy storage** and keep the evidence (chapter 58).

## 3. Virtualization

**What it is.** A hypervisor runs several isolated virtual machines (VMs) on one physical host, each with virtual CPUs (vCPUs), memory, disks, and network interfaces.

| Hypervisor | Notes |
|---|---|
| VMware vSphere (ESXi + vCenter) | Long the enterprise standard; after Broadcom acquired VMware (completed in 2023) licensing moved to subscription bundles, and many organizations are evaluating alternatives |
| Microsoft Hyper-V | Built into Windows Server; clustering with failover clusters |
| KVM (with libvirt, Proxmox VE, OpenStack, oVirt) | Linux kernel hypervisor; Proxmox VE is popular for smaller clusters |
| Nutanix AHV | Hyperconverged platform |
| KubeVirt (OpenShift Virtualization) | Runs VMs as Kubernetes workloads next to containers |

### Key concepts

| Concept | Meaning | Watch out for |
|---|---|---|
| CPU overcommit | More vCPUs assigned than physical cores | Fine for idle VMs; contention shows up as **CPU ready** (VMware) or **steal time** (Linux guests: `%st` in `top` and `vmstat`) |
| Memory overcommit | More memory assigned than physical RAM | Ballooning, compression, and hypervisor swapping make VMs very slow; avoid for databases |
| NUMA | Physical CPUs have their own local memory | VMs larger than one NUMA node can suffer remote memory latency; size VMs to fit nodes |
| Virtual switches and VLANs | Networks for VMs on each host | Misconfigured VLANs break live migration and failover |
| Shared storage | SAN, NAS, or hyperconverged storage that all hosts see | Storage latency affects every VM; storage is often the real bottleneck |
| Live migration (vMotion and equivalents) | Move a running VM to another host without downtime | Needs compatible CPUs, shared storage or storage migration, and network bandwidth |
| High availability (HA) | Restart VMs on other hosts after a host failure | It is a **restart**, not zero downtime; requires spare capacity |
| Load balancing (DRS and equivalents) | Moves VMs to balance load | Can move VMs you wanted kept apart unless rules say otherwise |
| Anti-affinity rules | Keep replicas of a service on different hosts | Without them, "redundant" VMs may sit on the same host |
| Snapshots and checkpoints | Point-in-time state of a VM | **Not backups**: they live on the same storage, and long snapshot chains slow I/O and fill datastores |

### Capacity for maintenance and host failure

```python
"""Can a virtualization cluster lose (or patch) one host without overloading the rest?
And how to read CPU ready time. Numbers are examples for practice."""
HOSTS = {"esx01": 64, "esx02": 64, "esx03": 64}          # physical cores usable per host
VM_DEMAND_CORES = 120                                     # measured peak CPU demand of all VMs
TARGET_UTILIZATION = 0.75                                 # keep headroom for spikes

total = sum(HOSTS.values())
print(f"normal: {VM_DEMAND_CORES / total:.0%} utilization across {len(HOSTS)} hosts")
for host in HOSTS:
    remaining = total - HOSTS[host]
    utilization = VM_DEMAND_CORES / remaining
    verdict = "OK" if utilization <= TARGET_UTILIZATION else "OVERLOADED: add capacity or shed VMs first"
    print(f"{host} down for patching: {utilization:.0%} on the remaining hosts -> {verdict}")

# CPU ready: time a VM was ready to run but waited for a physical CPU. Hypervisors often
# report it as milliseconds summed over a sample interval, per vCPU.
interval_s, ready_ms, vcpus = 20, 3_200, 4
ready_pct = ready_ms / (interval_s * 1000) / vcpus * 100
print(f"\nCPU ready {ready_ms} ms over {interval_s} s with {vcpus} vCPUs = {ready_pct:.1f}% per vCPU "
      "(a few percent is normal; sustained values near 10% usually mean CPU contention)")
```

A three-host cluster at 62% looks comfortable, but with any host in maintenance the other two run at 94%. **With N hosts, staying under a target utilization during one host's absence means normal utilization of at most (N − 1) ÷ N × target**: 50% here. Check the same for memory, which is usually the tighter limit.

### "The VM shows low CPU, but it is slow"

Guest metrics alone miss the limiting layer. Check from the host side:

1. **CPU ready or steal time**: the VM waits for physical CPUs.
2. **Memory ballooning and hypervisor swapping**.
3. **Storage latency** on the datastore, which other VMs share.
4. **Network**: virtual switch drops, saturated uplinks.
5. **Snapshot chains** slowing disk I/O.
6. Then the application and its dependencies (chapter 44).

## 4. Bare metal and out-of-band management

| Topic | Tools and practice |
|---|---|
| Network boot and provisioning | PXE or iPXE plus automated installers; MAAS, Foreman, Tinkerbell, OpenStack Ironic, Metal3 for Kubernetes clusters on bare metal |
| Out-of-band management (BMC) | iDRAC, iLO, and similar controllers with the **Redfish** API (or older IPMI): power control, remote console, sensors, firmware updates |
| Firmware | BIOS, BMC, NIC, disk, and RAID controller firmware all need updates; vendor advisories include security fixes |
| Hardware health | Disk SMART data, ECC memory errors, fan and temperature sensors, power supply status |

```bash
# Read-only Redfish query against a server's BMC (verify the BMC certificate; never use -k in automation)
curl --cacert bmc-ca.pem -u "$BMC_USER" https://bmc01.oob.example.com/redfish/v1/Systems/
```

**The out-of-band network is a powerful administrative path**: anyone on it can power off or reinstall servers. Isolate it on its own network, require strong authentication, change default credentials, patch BMC firmware, audit access, and test the emergency procedures that depend on it.

## 5. Windows Server operations

The concepts match Linux (chapter 02); the tools differ.

| Task | Windows tool | Linux equivalent |
|---|---|---|
| Services | `Get-Service`, `Start-Service`, services console | `systemctl` |
| Logs | Event Log (`Get-WinEvent`), Event Viewer | journald, syslog |
| Scheduled work | Task Scheduler (`Get-ScheduledTask`) | cron, systemd timers |
| Permissions | NTFS ACLs (`Get-Acl`, `icacls`) | POSIX permissions, ACLs |
| Firewall | Windows Defender Firewall (`Get-NetFirewallRule`) | nftables, firewalld |
| Network connections | `Get-NetTCPConnection`, `Test-NetConnection` | `ss`, `nc` |
| Certificates | Certificate stores (`Cert:\LocalMachine\My`) | Files and trust bundles |
| Packages and features | `Install-WindowsFeature`, `winget` | Package managers |
| Remote shell | PowerShell Remoting (WinRM) or OpenSSH for Windows | SSH |

### PowerShell works with objects

PowerShell commands return **objects**, not text, so you filter and select properties instead of parsing output.

```powershell
# Running services that are set to start automatically
Get-Service | Where-Object { $_.Status -eq 'Running' -and $_.StartType -eq 'Automatic' } |
  Select-Object Name, DisplayName

# The 20 most recent errors in the System log
Get-WinEvent -FilterHashtable @{ LogName = 'System'; Level = 2 } -MaxEvents 20 |
  Select-Object TimeCreated, ProviderName, Id, Message

# What is listening, and which process owns it
Get-NetTCPConnection -State Listen |
  Select-Object LocalAddress, LocalPort, OwningProcess,
    @{ Name = 'Process'; Expression = { (Get-Process -Id $_.OwningProcess).ProcessName } }

# Can this server reach the database port?
Test-NetConnection -ComputerName db01.corp.example.com -Port 1433

# Certificates expiring within 30 days in the machine store
Get-ChildItem Cert:\LocalMachine\My |
  Where-Object { $_.NotAfter -lt (Get-Date).AddDays(30) } |
  Select-Object Subject, NotAfter, Thumbprint
```

**Scripting safety:** set `$ErrorActionPreference = 'Stop'` in scripts so errors stop execution (the default continues after many errors), use `-WhatIf` to preview changes, and never put credentials in scripts (use the SecretManagement module with a vault, or managed identities).

### Windows-specific operational points

| Topic | Notes |
|---|---|
| Updates and reboots | Many updates need reboots; plan maintenance windows and orchestrate reboots with capacity in mind |
| Windows Server lifecycle | Track support end dates for each Windows Server version; unsupported versions stop getting security updates |
| Remote administration | Use Just Enough Administration (JEA) to give limited, audited roles instead of full admin rights |
| Windows containers | Must match the host's Windows version family; Kubernetes supports Windows worker nodes for Windows workloads |
| IIS | The built-in web server; application pools, bindings, and certificates are common sources of issues |

## 6. Active Directory and hybrid identity

**Active Directory (AD)** provides users, groups, computers, Group Policy, and Kerberos authentication for Windows networks.

| Concept | Meaning |
|---|---|
| Domain controllers | Servers that hold the directory and authenticate users; run at least two per site |
| Organizational units (OUs) | Folders for organizing objects and applying policies |
| Group Policy (GPOs) | Centralized settings applied to computers and users |
| Kerberos | Ticket-based authentication; **requires clocks within a few minutes** of each other |
| DNS | AD depends on DNS records to find domain controllers |
| Service accounts | Prefer group managed service accounts (gMSA), whose passwords rotate automatically |

**Hybrid identity:** directory synchronization (Microsoft Entra Connect or Cloud Sync) links on-premises AD with Microsoft Entra ID for cloud sign-in; federation or single sign-on extends identity to other clouds and SaaS (chapter 22).

**Operational must-haves:** monitored replication between domain controllers, regular backups with a **tested forest recovery plan** (AD is often the first target in ransomware attacks), tiered administration so domain admin credentials never touch ordinary workstations, and reliable time synchronization.

## 7. Automating Windows

| Tool | Use |
|---|---|
| Ansible (WinRM, PSRP, or SSH connections) | Configuration and orchestration from the same tool as Linux (chapter 17) |
| PowerShell Desired State Configuration (DSC) | Declarative configuration in PowerShell |
| Group Policy | Domain-wide settings, especially security baselines |
| Packer with Sysprep | Golden images for VMs and cloud instances |
| Windows Update for Business, WSUS, or cloud update managers | Controlled patch deployment |

```yaml
- name: Baseline Windows web servers
  hosts: windows_web
  gather_facts: true
  tasks:
    - name: Install IIS
      ansible.windows.win_feature:
        name: Web-Server
        state: present

    - name: Ensure the web service starts automatically and is running
      ansible.windows.win_service:
        name: W3SVC
        start_mode: auto
        state: started

    - name: Install security and critical updates, rebooting if needed
      ansible.windows.win_updates:
        category_names:
          - SecurityUpdates
          - CriticalUpdates
        reboot: true
```

## 8. Fleet patching and maintenance

| Practice | Why |
|---|---|
| Maintained base images | New machines start patched and consistent (chapter 17) |
| Patch rings | Test group → small production group → everyone, with bake time between rings |
| Capacity-aware maintenance | Patch one host or one replica at a time; never all copies of a service at once (section 3) |
| Orchestrated reboots | Drain traffic, reboot, verify health, continue; stop on failures |
| Firmware and hypervisor updates in the same process | They have security fixes too |
| Verification | Services healthy, no new errors in logs, monitoring green before the next batch |
| Abort criteria | Clear rules for stopping a rollout and how to roll back |

## 9. Hybrid connectivity

| Area | Options and concerns |
|---|---|
| Network links | Site-to-site IPsec VPNs (quick, internet-based) and dedicated links (AWS Direct Connect, Azure ExpressRoute, Google Cloud Interconnect) for bandwidth and predictability; redundant links on separate paths |
| Routing | BGP over dedicated links and VPNs; avoid overlapping IP ranges between sites and clouds (plan address space early, chapter 18) |
| DNS | Conditional forwarding between on-premises DNS and cloud resolvers (for example cloud resolver inbound and outbound endpoints); split-horizon names (chapter 03) |
| Identity | Directory sync and federation (section 6); workload identity federation for automation |
| Time | Consistent NTP sources everywhere; Kerberos and TLS fail with clock skew |
| Certificates | Internal PKI trusted in both environments (chapter 60) |
| MTU | Tunnels reduce the maximum packet size; mismatched MTU causes hangs on large transfers |
| Security | Firewalls and segmentation at the boundary; do not flatten networks across sites (chapter 56) |

**Hybrid failure modes:** a WAN outage makes cloud-hosted dependencies unavailable to on-premises services (and the reverse: cloud apps depending on an on-premises directory inherit on-premises power and network risks). Map cross-boundary dependencies, test link failover, and decide what each side must do when the link is down.

## 10. Hybrid and edge platforms

| Platform | What it does |
|---|---|
| Azure Arc | Manage on-premises and other-cloud servers and Kubernetes clusters from Azure |
| Google Distributed Cloud | Google-managed infrastructure and Kubernetes on-premises or at the edge |
| AWS Outposts, EKS Anywhere | AWS hardware or EKS distributions in your data center |
| Rancher, OpenShift | Kubernetes platforms across on-premises and clouds |
| Proxmox, OpenStack | Private cloud building blocks |

These give a consistent control plane, but add dependencies (licenses, connectivity to the vendor's control plane) and their own upgrade cycles. Check what still works when the connection to the cloud control plane is down.

## 11. Backups and observability on-premises

### Backups and disaster recovery

- VM-level backups through hypervisor APIs, plus application-aware backups for databases and AD (chapter 47).
- Copies off-site or to the cloud, with at least one immutable copy and separate credentials (ransomware often targets hypervisors and backup servers directly).
- A documented and tested recovery order: network, identity (AD), DNS, storage, then applications.
- A second site or cloud as a DR target, with tested failover (chapter 30).

### Observability

| Source | How |
|---|---|
| Hosts and guests | Node exporter on Linux, `windows_exporter` on Windows, or the OpenTelemetry Collector on both (chapters 25–26) |
| Hypervisors | Hypervisor metrics (CPU ready, ballooning, datastore latency) through their APIs or exporters |
| Hardware | Redfish or IPMI sensors: temperatures, fans, power supplies, disk health |
| Network devices | SNMP, streaming telemetry, flow data |
| Logs | Syslog and Windows Event Forwarding into the central log platform (chapter 27) |

## 12. Hybrid strategy (for senior engineers)

| Topic | Guidance |
|---|---|
| Workload placement | Decide per workload on data gravity, latency to users and dependencies, regulation, cost at steady state, and skills, not ideology |
| Capacity planning | Lead times of months mean forecasting further ahead and keeping a buffer; include power and rack space (chapter 31) |
| Lifecycle budgets | Hardware refresh, software support end dates, and license renewals planned years ahead |
| Platform consistency | Same IaC, configuration management, observability, and security policies across environments |
| Virtualization strategy | Reassess licensing, features, skills, and migration effort for alternatives deliberately, with pilots (chapter 42) |
| Resilience | Map cross-boundary dependencies; avoid making on-premises services depend on cloud control planes and vice versa without fallbacks |
| Skills | Hardware, virtualization, Windows, and network skills are scarcer; document, cross-train, and automate |

## 13. Troubleshooting guide

| Symptom | Likely cause | Fix |
|---|---|---|
| VM slow with low guest CPU | CPU ready or steal time, memory ballooning or swapping, datastore latency | Check host-side metrics; rebalance, reduce overcommit, fix storage |
| Kerberos authentication failures | Clock skew, DNS problems finding domain controllers, broken trust or SPNs | Check time sync, DNS SRV records, domain controller health |
| Live migration fails | CPU compatibility, network or storage access, VLAN missing on target host | Align host configuration; check migration network |
| VMs not restarted after a host failure | No HA capacity reserved, admission control off, storage not shared | Reserve failover capacity; check HA configuration |
| Datastore full, VMs paused | Thin provisioning overcommit, forgotten snapshots | Delete or consolidate snapshots; capacity alerts with lead time |
| Patches fail or servers do not come back after reboot | Pending reboots, low disk space, update conflicts, boot issues | Pre-checks, staged rings, console access through BMC, rollback plan |
| Large transfers hang across the VPN | MTU or MSS problems on the tunnel | Path MTU checks; MSS clamping |
| On-premises apps fail when the internet link is down | Hidden cloud dependencies (identity, licensing, telemetry) | Dependency mapping; local fallbacks; redundant links |
| BMC unreachable | Out-of-band network issues, expired BMC certificates, firmware bugs | Separate monitoring of the OOB network; firmware updates |

## 14. Practice labs

### Lab 1: cluster capacity (basic)

Run the capacity script in section 3. Add a fourth host and find the maximum VM demand that still allows maintenance at 75%. Repeat the calculation for memory with your own numbers.

### Lab 2: PowerShell basics (basic)

On a Windows Server or Windows test VM, run the PowerShell examples in section 5, then write a script that reports stopped automatic services, recent System errors, and certificates expiring within 30 days, with `$ErrorActionPreference = 'Stop'`.

### Lab 3: steal time on Linux (intermediate)

On a small cloud VM or an overcommitted lab hypervisor, run a CPU-heavy workload and watch `%st` in `top` or `vmstat 1`. Explain why the guest shows idle CPU while the workload is slow.

### Lab 4: Ansible for Windows (intermediate)

Configure Ansible to manage a Windows test VM (WinRM over HTTPS or SSH), apply the playbook in section 7, run it a second time to confirm idempotency, and check the results with PowerShell.

### Lab 5: hybrid DNS (intermediate)

In a lab, set up two DNS servers representing on-premises and cloud zones, configure conditional forwarding both ways, and verify name resolution from each side. Then break forwarding and observe which applications fail.

### Lab 6: maintenance plan (advanced)

Write the maintenance plan for patching a three-host virtualization cluster that runs a replicated service: VM placement and anti-affinity, capacity check, patch order, validation after each host, abort criteria, and rollback.

### Lab 7: AD recovery planning (advanced)

In an isolated lab domain, back up a domain controller, delete an OU by mistake, and restore it (authoritative restore of the deleted objects or the AD Recycle Bin). Write down what a full forest recovery would require and how long it would take.

### Lab 8: hybrid strategy (senior)

For an organization with two data centers, a VMware estate facing a license renewal, and a growing cloud footprint, write a three-year strategy: workload placement criteria, virtualization options with a pilot plan, connectivity, identity, operations tooling, and skills.

## 15. Interview questions

<details><summary><b>1. (Basic) What responsibilities do you take on when running on-premises instead of in the cloud?</b></summary>

Hardware purchase and replacement, firmware, hypervisors, power and cooling, physical security, network and storage fabrics, capacity with long lead times, and lifecycle and license management, in addition to everything you would still own in the cloud.

</details>

<details><summary><b>2. (Basic) Why are VM snapshots not backups?</b></summary>

They live on the same storage as the VM, depend on the original disks, degrade performance as chains grow, and are lost with the datastore. Backups are independent copies in another failure domain with tested restores.

</details>

<details><summary><b>3. (Intermediate) The application VM has low CPU but is slow. What do you check?</b></summary>

Host-side contention: CPU ready or steal time, memory ballooning or swapping, datastore latency, virtual network drops, and snapshot chains, then the application and its dependencies. Guest metrics alone can miss the limiting layer.

</details>

<details><summary><b>4. (Intermediate) How do you patch a virtualization cluster without downtime?</b></summary>

Confirm the remaining hosts can carry the load, keep anti-affinity for replicated services, move VMs off one host (live migration), patch and reboot it, verify health, then continue host by host with abort criteria. The same discipline applies to firmware.

</details>

<details><summary><b>5. (Intermediate) Why does time synchronization matter in Windows environments?</b></summary>

Kerberos authentication rejects tickets when clocks differ by more than a few minutes, so clock skew breaks logons and service authentication. TLS and log correlation also depend on accurate time.

</details>

<details><summary><b>6. (Advanced) What are common hybrid connectivity failure modes?</b></summary>

WAN or VPN outages that cut off cloud or on-premises dependencies, saturated links, asymmetric routing, MTU problems across tunnels, DNS forwarding failures, overlapping IP ranges, and identity sync problems. Map cross-boundary dependencies and test failover paths.

</details>

<details><summary><b>7. (Advanced) How do you secure out-of-band management?</b></summary>

Put BMCs on an isolated network, change default credentials, use strong authentication and certificates, patch firmware, restrict and audit access, and test emergency procedures. Access to BMCs means power and reinstall control over servers.

</details>

<details><summary><b>8. (Senior) How do you decide where a workload should run in a hybrid estate?</b></summary>

Compare data gravity and latency to users and dependencies, regulation and residency, steady-state cost versus flexibility, required managed services, operational skills, and risks such as cross-boundary dependencies. Decide per workload with evidence and revisit as costs and requirements change.

</details>

## 16. Cheat sheet

| Topic | Remember |
|---|---|
| On-premises | You own hardware, firmware, facilities, capacity lead times |
| Virtualization | Watch CPU ready/steal, ballooning, datastore latency, snapshot chains |
| N+1 capacity | Normal utilization ≤ (N − 1) ÷ N × target |
| HA | Restart, not zero downtime; reserve capacity; anti-affinity for replicas |
| BMC | Isolated network, strong auth, patched firmware, audited |
| Windows | Objects in PowerShell, Event Log, `$ErrorActionPreference = 'Stop'`, JEA |
| Active Directory | Two or more DCs per site, time sync, tested forest recovery, tiered admin |
| Patching | Rings, capacity-aware, orchestrated reboots, abort criteria |
| Hybrid | Routing, DNS forwarding, identity sync, time, PKI, MTU, dependency mapping |

| Command | Purpose |
|---|---|
| `Get-Service`, `Get-WinEvent`, `Get-NetTCPConnection` | Services, events, listening ports |
| `Test-NetConnection HOST -Port N` | Connectivity test |
| `Get-ChildItem Cert:\LocalMachine\My` | Machine certificates |
| `vmstat 1` (look at `st`) | Steal time in a Linux guest |
| `curl ... /redfish/v1/Systems/` | Read server state from a BMC |

## References

- [Microsoft: Hyper-V overview](https://learn.microsoft.com/en-us/windows-server/virtualization/hyper-v/overview)
- [PowerShell documentation](https://learn.microsoft.com/en-us/powershell/)
- [Microsoft: Just Enough Administration](https://learn.microsoft.com/en-us/powershell/scripting/security/remoting/jea/overview)
- [Linux kernel: KVM documentation](https://docs.kernel.org/virt/kvm/index.html)
- [Proxmox VE documentation](https://pve.proxmox.com/pve-docs/)
- [KubeVirt user guide](https://kubevirt.io/user-guide/)
- [DMTF Redfish](https://www.dmtf.org/standards/redfish)
- [Ansible: Windows guide](https://docs.ansible.com/projects/ansible/latest/os_guide/windows_usage.html)
- [Microsoft: Active Directory forest recovery guide](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/forest-recovery-guide/ad-forest-recovery-guide)

---

[Index](../../README.md) · [← 49 DataOps](../49-dataops-pipelines/README.md) · [51 Kubernetes networking →](../51-kubernetes-networking/README.md)

*Last reviewed 2026-12-04. Version-specific details: see [current guidance](../../about/CURRENT-STATUS.md).*
