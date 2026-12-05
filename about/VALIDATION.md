# Validation record

[Home](../README.md) · [Projects](../projects/README.md) · [Current guidance](CURRENT-STATUS.md)

**Edition:** 2026-12-04. **Environment:** Linux, Python 3.12.

This page says exactly what was checked while preparing this edition, and what was not. Passing checks show that examples are syntactically valid and that local labs behave as described. They do not certify production security, scale, or recovery.

## Repository checks (run them yourself)

```bash
python3 scripts/check_docs.py
python3 -m unittest discover -s projects/01-local-service/app -v
python3 -m unittest discover -s projects/06-slo-incident -v
python3 projects/07-backup-restore/restore_lab.py
```

| Check | Result |
|---|---|
| `check_docs.py`: one H1 per file, closed code fences, local link targets exist, topic manifest matches, 60 chapters each with a role table and a cheat sheet, every chapter linked from the README and the learning paths, questions 001–160 each present once, Python and JSON files parse | Passed: 105 Markdown files, 3,915 local links |
| Link fragments (`#section` anchors) checked against GitHub-style heading anchors | 1,273 fragments, none broken |
| Project 1: HTTP service tests (health, readiness, faults, routing, metrics, label bounds, concurrency, invalid configuration) | 8 tests passed |
| Project 6: SLO calculator tests | 3 tests passed |
| Project 7: SQLite backup and restore after a deliberate deletion, with an integrity check | Passed |

## Code examples in the chapters

There are 735 fenced code blocks across the 60 chapters. These were checked automatically:

| Kind | How it was checked | Count |
|---|---|---|
| YAML (Kubernetes, CI, Compose, Ansible, policies) | Parsed with PyYAML; Prometheus rule expressions also parsed as PromQL. Five Helm templates are not plain YAML and were reviewed by hand. | 144 parsed |
| Python | Parsed; runnable lab scripts were also executed (below) | 72 |
| Mermaid diagrams | Parsed with Mermaid 11.17.2 (flowchart, sequence, state, and git graph diagrams) | 70 |
| HCL (Terraform and OpenTofu) | Syntax only, with python-hcl2. Not planned or applied: provider schemas were not checked. | 32 |
| PromQL | Parsed with a PromQL parser | 25 blocks, plus rule expressions |
| JSON | Parsed | 15 |
| SQL | Parsed with sqlglot (PostgreSQL dialect) | 11 |
| Bash scripts with a shebang | `bash -n` | 2 |
| JavaScript modules | `node --check` | 2 |
| Go (chapter 05 URL checker) | `go vet`, built, and run against a local HTTP server | 1 |
| NGINX and HAProxy configurations (chapter 55) | `nginx -t` (NGINX 1.24, which needs the older `listen ... http2` form; the chapter shows the current `http2 on;` directive) and `haproxy -c` (HAProxy 2.8) | 2 |
| systemd units (chapter 02) | `systemd-analyze verify`; only the example program paths were reported missing, as expected | 3 units |
| sysctl settings (chapter 59) | Every key confirmed to exist in a 6.x Linux kernel | 5 keys |
| Ansible playbooks (chapters 17 and 50) | `ansible-playbook --syntax-check` with ansible-core 2.22; the Windows playbook with the `ansible.windows` collection | All passed |
| Rego policy (chapter 24) | Evaluated with regopy against 8 input cases (allowed, missing owner, privileged, valid and expired exceptions, tag instead of digest, CronJob init container, malformed input) | 8 cases passed |
| CEL expressions (chapter 52) | Evaluated with cel-python | Passed |

Shell command blocks (242), Dockerfiles (11), and other configuration snippets were reviewed but not executed.

## Lab scripts executed

Every runnable lab script was taken from the current chapter text and executed. Each copy was compared with the chapter to make sure they match.

| Chapters | Scripts |
|---|---|
| 01, 05, 11, 14, 38 | DORA metrics, disk report tool, paginating API client against a local fake API, flaky-test report, expand/contract migration on SQLite, retry amplification |
| 18, 19, 22, 23 | Availability math, subnet planning, IAM policy evaluation, envelope encryption, JWT validation, vulnerability triage |
| 25–33 | Trace propagation, metrics, structured logging, profiling, trace self-time, burn rates, page review, resilience patterns, queueing and capacity, cache stampede, index lab, idempotent consumer with outbox |
| 35–37, 39–43 | Estimation, cost allocation, commitment planning, serverless cost and queue consumer, property-based and contract tests (pytest and Hypothesis), GPU memory, RAG evaluation, anomaly detection, action gate, migration reconciliation, transfer time, decision tools |
| 44 | `git bisect` lab: found the bad commit among 40 in 5 checks |
| 45–50 | CI feedback analysis, failover budget, storage math, stale connections, token bucket, idempotent partitions, late events, cluster capacity |
| 51–60 | DNS search paths, NetworkPolicy evaluation, RBAC risk, CEL checks, HPA simulation, reconcile loop, load-balancing algorithms, firewall audit, detections, vulnerability priority, change evidence, saturation check, certificate audit, rotation simulation |

In total: 63 Python scripts from the chapters, 1 Bash lab, and 1 Go program, all passing.

## Not executed

- Docker builds, kind or other Kubernetes clusters, Helm and Kustomize rendering, Argo CD and Flux, Terraform or OpenTofu plans, Prometheus and Grafana, cloud provisioning, GitHub-hosted workflows, and load or disaster-recovery tests on real infrastructure. These tools or environments were not available. Their labs list prerequisites, expected results, and how to verify them yourself.
- Remote links were checked for a subset of references during writing, not exhaustively. The link checker confirms local targets and anchors, not that every explanation is correct.
- The pinned `actions/checkout` commit was matched to its official release tag. No security audit of the action's code is claimed.

## How to read these results

A passing local test shows the local behavior described. It does not prove production security, scalability, compatibility, availability, or recovery objectives. When you adapt a lab, record your own versions and results.
