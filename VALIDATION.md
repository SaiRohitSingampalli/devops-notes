# Validation record

[Home](README.md) · [Project index](projects/README.md)

**Edition:** 2026-11-29. **Local runtime:** Python 3.12.14 on Linux.

## Executed checks

- Eight HTTP-service tests: health/readiness, identification, deterministic faults, query routing, metrics behavior, bounded unknown-path labels, concurrent counting, and invalid configuration.
- Three SLO-calculator tests: budget exhaustion, zero errors, and invalid measurements.
- SQLite restore exercise: restored three synthetic orders totaling 1,250 cents after a deliberate source deletion; integrity check returned `ok`.
- Offline documentation validation: 92 Markdown files and 597 local link targets checked, including code-fence closure, one H1 per file, topic manifest consistency, 100 interview questions, seven Python files parsed, and JSON parsing.
- YAML parsing for nine supplied files and four Markdown YAML examples. Parsing checks syntax, not Kubernetes/CI/Compose schema or runtime behavior.
- CLI smoke check: 40 work requests produced 32 successes and eight intentional 503 responses; metrics agreed, and SIGTERM ended the service with exit code zero.

## Reproduce

```bash
python3 scripts/check_docs.py
python3 -m unittest discover -s projects/01-local-service/app -v
python3 -m unittest discover -s projects/06-slo-incident -v
python3 projects/07-backup-restore/restore_lab.py
```

The Python tests use only the standard library. The additional authoring-time YAML parser is not needed for these commands.

## Not executed here

Docker builds/runs, kind/Kubernetes operations, Helm/Kustomize rendering, Argo CD reconciliation, Terraform/OpenTofu planning, Prometheus/Compose operation, cloud provisioning, GitHub-hosted Actions, and load/capacity or disaster-recovery tests on production infrastructure were not executed. Required tools or external environments were unavailable. Their examples include prerequisites, expected behavior, and validation steps for the reader.

The checkout release origin was verified against its official release/commit; no independent source-code security audit is claimed. The source review was targeted, not an exhaustive remote-link or standards audit. Markdown fragments and Mermaid rendering were not browser-tested. Local link validation establishes target existence, not correctness of every explanation.

## Interpretation

Passing local tests demonstrates the specified local behavior. It does not certify production security, scalability, compatibility, availability, or recovery objectives. Record your own selected versions and observed results when adapting a lab.
