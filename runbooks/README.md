# Operational runbooks

[Home](../README.md) · [Templates](../templates/README.md)

A runbook is a step-by-step procedure for a known situation. These are starting points: before you rely on one, add your service names, owners, dashboards, permissions, and exact commands, then rehearse it and review it whenever the system changes.

| Runbook | Use it when | Related chapters |
|---|---|---|
| [Incident response](incident-response.md) | Users are affected and you need to coordinate the response | [29](../topics/29-incidents-oncall/README.md), [44](../topics/44-troubleshooting-method/README.md) |
| [Kubernetes workload failure](kubernetes-workload.md) | Pods are pending, crashing, not ready, or not receiving traffic | [08](../topics/08-kubernetes-fundamentals/README.md), [09](../topics/09-kubernetes-production/README.md), [51](../topics/51-kubernetes-networking/README.md) |
| [Backup and restore](backup-restore.md) | You need to restore data, or prove that you can | [47](../topics/47-storage-backup/README.md), [30](../topics/30-resilience-disaster-recovery/README.md) |
| [Deployment recovery](deployment-recovery.md) | A release went wrong and you need to roll back or fix forward | [14](../topics/14-release-engineering/README.md), [15](../topics/15-gitops/README.md) |
| [IaC lock or drift](iac-state.md) | Terraform or OpenTofu state is locked, or reality no longer matches the code | [16](../topics/16-terraform-opentofu-iac/README.md) |
| [Credential exposure](credential-exposure.md) | A secret, key, or token may have leaked | [22](../topics/22-iam-secrets/README.md), [57](../topics/57-security-operations-incident-response/README.md) |
