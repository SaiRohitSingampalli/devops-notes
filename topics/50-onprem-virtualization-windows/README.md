# On-premises, virtualization, Windows, and hybrid operations

[Repository index](../../README.md) · [Learning path](../../LEARNING-PATH.md) · [Projects](../../projects/README.md) · [Interview bank](../../interview/README.md)

**Prerequisites:** Operating systems, networking, storage, and recovery.  
**Reading levels:** understand the model first; practice the workflow next; use the tradeoffs and exercises for senior/principal preparation.  
**Edition:** 2026-11-29. See [source and version policy](../../CURRENT-STATUS.md).

## The same outcomes require different controls

On-premises and hybrid systems still need identity, repeatable changes, observability, recovery, and ownership. They also expose responsibilities that a cloud service may hide: hardware lifecycle, firmware, power, cooling, physical access, storage fabrics, and replacement lead times.

Do not treat hybrid as a temporary exception with undocumented manual work. Inventory hosts, hypervisors, VMs, storage, networks, certificates, licenses, and support lifecycle with clear owners.

## Virtualization fundamentals

A hypervisor runs isolated virtual machines with virtual CPU, memory, storage, and networking. Understand overcommit, ballooning, NUMA, CPU scheduling contention, virtual switches, live migration, and storage dependencies. Several VMs on one host do not provide host-failure independence.

VM snapshots/checkpoints are useful for specific workflows but are not a complete backup strategy. Long-lived chains can affect capacity and operations. Application consistency and supported restore behavior must be verified for databases and identity systems.

## Windows operations

Learn services, Event Log, PowerShell, scheduled tasks, NTFS permissions, Windows Firewall, certificate stores, update/reboot behavior, and domain identity. Use structured PowerShell objects rather than parsing display text when possible.

```powershell
Get-Service | Where-Object Status -eq 'Running'
Get-WinEvent -FilterHashtable @{LogName='System'; Level=2} -MaxEvents 20
Get-NetTCPConnection -State Listen
```

These are observational examples requiring appropriate local permissions. Understand PowerShell error behavior, remoting security, constrained administration, and credential handling before building automation.

## Fleet and hardware lifecycle

Use maintained machine images, configuration management, staged patching, and controlled reboots. Include firmware and hypervisor advisories in the update process. Reserve capacity so maintenance or host loss does not overload remaining nodes.

Out-of-band management is a powerful administrative path: isolate it, authenticate access, audit changes, and test emergency procedures. Hardware inventory should connect a failed component to affected services and replacement options.

## Hybrid connectivity

Model routing, DNS, identity, time synchronization, certificates, and data transfer across the boundary. Private connectivity can still fail or saturate. Test alternate paths and ensure failover does not violate expected security or performance behavior.

A cloud-hosted dependency can make an on-premises service unavailable during a WAN outage. Conversely, a cloud application relying on an on-premises directory or database may inherit local power or network risk.

## Practice and interview

Design maintenance for a three-host virtualization cluster while preserving a service's availability. Include VM placement, storage, capacity, patch order, validation, and abort criteria.

**Interview:** “The application VM has low CPU, but is slow.” Examine host contention, CPU ready/scheduling delay where available, storage latency, memory pressure, virtual networking, and application dependencies. Guest metrics alone may miss the limiting layer.

## Official references and further study

- [Microsoft Hyper-V overview](https://learn.microsoft.com/en-us/windows-server/virtualization/hyper-v/overview)
- [PowerShell documentation](https://learn.microsoft.com/en-us/powershell/)
- [Linux KVM documentation](https://docs.kernel.org/virt/kvm/index.html)
- [Ansible Windows guide](https://docs.ansible.com/ansible/latest/os_guide/windows_usage.html)

The explanations, examples, and exercises are original teaching material. References identify the governing documentation; consult the version matching your environment before using commands in production.
