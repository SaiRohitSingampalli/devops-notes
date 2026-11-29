# Quick reference

[Home](../README.md)

Commands are memory aids, not a substitute for target verification. Replace uppercase names deliberately; read the detailed chapters before running mutations.

## Diagnostic commands

| Need | Starting command | Interpretation |
|---|---|---|
| Working-tree changes | `git status --short` | Distinguish staged, unstaged, untracked |
| Recent history | `git log --oneline --graph -15` | Understand integration path |
| CPU/process view | `ps -eo pid,stat,%cpu,%mem,comm --sort=-%cpu` | A sample, not a full profile |
| Disk space/inodes | `df -h` and `df -i` | Different exhaustion modes |
| Listening sockets | `ss -lntp` | Permissions may hide process detail |
| HTTP bounded check | `curl --connect-timeout 3 --max-time 10 -v URL` | Inspect the actual layer failing |
| Kubernetes target | `kubectl config current-context` | Verify before any mutation |
| Workload state | `kubectl -n NS get pods,svc,endpointslices` | Process, service and routing evidence |
| Previous failure | `kubectl -n NS logs POD --previous` | Requires a prior terminated container |
| IaC formatting | `terraform fmt -check -recursive` | Formatting only |
| IaC validation | `terraform validate` | Configuration validation, not production proof |

## Formulas

| Quantity | Formula / caveat |
|---|---|
| Request success SLI | Good eligible requests / eligible requests |
| Allowed bad fraction | `1 - SLO` |
| Request error budget | Eligible requests × allowed bad fraction |
| Burn rate | Observed bad fraction / allowed bad fraction |
| Time budget | Window duration × allowed bad fraction; only for a time-based SLI |
| Average concurrency | Arrival rate × average time in system, under stable conditions |
| Unit cost | Allocated cost / useful business units |
| Backlog catch-up | Backlog / (sustainable processing rate - arrival rate), if the net rate is positive |

## Common category errors

- A green health probe is not proof of business success.
- Replication is not retained recovery history.
- A valid signature is not proof of safe code.
- A successful plan is not proof of a safe migration.
- A namespace is not a complete tenant boundary.
- A dashboard with no data is not evidence of no errors.
- A cloud budget alert is not inherently a spending cap.
- A local lab result is not a production capacity or recovery guarantee.
