# Runbook — Kubernetes workload failure

**Trigger:** unavailable workload, failed rollout, unexpected restarts, or missing endpoints.

Confirm context and namespace before acting. Use the exact Pod/container names from discovery; do not copy a name from an old incident.

```bash
kubectl config current-context
kubectl -n YOUR_NAMESPACE get pods,deploy,svc,endpointslices
kubectl -n YOUR_NAMESPACE get events --sort-by=.metadata.creationTimestamp
kubectl -n YOUR_NAMESPACE describe pod YOUR_POD
kubectl -n YOUR_NAMESPACE logs YOUR_POD -c YOUR_CONTAINER --previous
```

`--previous` is useful only when a prior container instance exists. Logs can contain sensitive data; share only the necessary evidence.

| State | Investigate |
|---|---|
| Pending | Capacity, constraints, quotas, taints, PVC binding |
| Image pull failure | Image identity, registry access, architecture, policy |
| Restart loop | Exit reason, logs, config, probes, resources |
| Not Ready | Probe path/timing, startup, dependency behavior |
| No traffic | Selectors, endpoints, ports, gateway, DNS, network policy |

**Mitigation:** restore a known configuration or release where compatible; adjust capacity only with evidence. Identify GitOps or other controllers that may undo a live change.

**Stop/escalate:** data integrity is at risk, a privileged change is required, or the proposed fix affects shared cluster infrastructure.

**Verify:** user path, rollout health, restart trend, capacity, and reconciliation state. Preserve the evidence and update the authoritative configuration.
