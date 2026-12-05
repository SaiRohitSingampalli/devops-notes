# Practical projects

[Home](../README.md) · [Learning path](../LEARNING-PATH.md) · [Validation record](../about/VALIDATION.md)

Projects turn chapters into evidence you can show. For each one, keep your design notes, configuration, test output, what broke, how you recovered, and a short explanation of the trade-offs. Use synthetic data and lab environments only.

Commands assume you are in the repository root unless a step says otherwise. Python exercises use only the standard library and were tested with Python 3.12. For installing other tools, follow their official documentation.

| Project | Level | You need | You produce | Best for |
|---|---|---|---|---|
| [1. Local service and container](01-local-service/README.md) | Beginner | Python; Docker optional | Tested HTTP service, logs, metrics, controlled fault | All roles |
| [2. Kubernetes operations](02-kubernetes/README.md) | Intermediate | Docker, kind, kubectl | Deployment, probes, routing diagnosis, recovery | All roles |
| [3. GitOps reconciliation](03-gitops/README.md) | Intermediate | Project 2, own repository, Argo CD | Reviewed desired state and drift experiment | DevOps, platform |
| [4. Infrastructure as code](04-iac/README.md) | Beginner to intermediate | Terraform or OpenTofu | State and plan lifecycle without a cloud account | DevOps, platform |
| [5. Observability](05-observability/README.md) | Intermediate | Docker Compose | Metrics queries and alert design | SRE, platform; DevOps |
| [6. SLO and incident drill](06-slo-incident/README.md) | Intermediate to senior | Python; service optional | SLI specification, error budget, incident and postmortem | SRE |
| [7. Backup and restore](07-backup-restore/README.md) | Intermediate | Python with SQLite | Verified restore and recovery-gap analysis | SRE |
| [8. Platform architecture capstone](08-platform-capstone/README.md) | Senior to principal | Chapters across the guide | Architecture, ADRs, operating model, cost, and rollout plan | Platform; senior candidates in every role |

How long a project takes varies: a first attempt may take a weekend; an experienced engineer may finish one in an hour. Move on when you can explain the system and recover it from failure, not when a timer runs out.

**By role:** DevOps engineers should complete 1–5; SREs 1, 2, 5, 6, and 7, plus 8 at senior level; platform engineers 1–5 and 8. The [learning paths](../LEARNING-PATH.md) show where each project fits.

## Project rules

- Confirm the account, cluster, namespace, and repository before any mutation.
- Local service endpoints and monitoring ports bind to loopback on the host.
- Fault injection belongs in the designated lab, with a known recovery command.
- Cloud implementation is optional and can incur charges; the capstone starts as a design exercise.
- Templates with `YOUR_...` or `REPLACE_...` values require editing. They are identified explicitly.
- See [the validation record](../about/VALIDATION.md) for exactly what was executed while preparing this edition.
