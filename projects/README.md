# Practical projects

[Home](../README.md) · [Learning path](../LEARNING-PATH.md) · [Validation record](../VALIDATION.md)

Build a portfolio of evidence, not only screenshots. For every project retain your architecture, configuration changes, test output, failure observations, recovery steps, and a short explanation of tradeoffs. Use synthetic data and dedicated lab environments.

All shell commands assume the repository root unless a step explicitly changes directories. Python-only exercises use the standard library; Python 3.12 is the tested baseline. Installation instructions for external tools belong to their current official documentation.

| Project | Level | Prerequisites | Deliverable |
|---|---|---|---|
| [1. Local service and container](01-local-service/README.md) | Beginner | Python; Docker optional | Tested HTTP service, logs, metrics, controlled fault |
| [2. Kubernetes operations](02-kubernetes/README.md) | Intermediate | Docker, kind, kubectl | Deployment, probes, routing diagnosis, recovery |
| [3. GitOps reconciliation](03-gitops/README.md) | Intermediate | Project 2, own repository, Argo CD | Reviewed desired state and drift experiment |
| [4. Infrastructure as code](04-iac/README.md) | Beginner/intermediate | Terraform or OpenTofu | Provider-free state/plan lifecycle |
| [5. Observability](05-observability/README.md) | Intermediate | Docker Compose | Metrics queries and alert design |
| [6. SLO and incident drill](06-slo-incident/README.md) | Intermediate/senior | Python; service optional | SLI specification, budget, incident/postmortem |
| [7. Backup and restore](07-backup-restore/README.md) | Intermediate | Python with SQLite | Verified restore and recovery-gap analysis |
| [8. Platform architecture capstone](08-platform-capstone/README.md) | Senior/principal | Chapters across the guide | Architecture, ADRs, operating model, cost and rollout |

Estimated effort is personal: a first attempt may take a weekend, while an experienced engineer may complete a lab in an hour. Advance when you can explain and recover the system, not when a timer expires.

## Project rules

- Confirm the account, cluster, namespace, and repository before any mutation.
- Local service endpoints and monitoring ports bind to loopback on the host.
- Fault injection belongs in the designated lab, with a known recovery command.
- Cloud implementation is optional and can incur charges; the capstone starts as a design exercise.
- Templates with `YOUR_...` or `REPLACE_...` values require editing. They are identified explicitly.
- See [VALIDATION.md](../VALIDATION.md) for exactly what was executed while preparing this edition.
