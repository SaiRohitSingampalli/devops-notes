# Cheat sheets

[Home](../README.md) · [Glossary](../GLOSSARY.md)

Every chapter ends with a cheat sheet. This page links to all of them by topic and collects the commands and formulas used most often. Commands are memory aids: check the target (account, cluster, namespace) before running anything that changes state.

## Chapter cheat sheets

- **Foundations:** [01 DevOps culture](../topics/01-devops-culture/README.md#19-cheat-sheet) · [02 Linux](../topics/02-linux-operating-systems/README.md#28-cheat-sheet) · [03 Networking, DNS, TLS](../topics/03-networking-dns-tls/README.md#26-cheat-sheet) · [04 Git](../topics/04-git-collaboration/README.md#24-cheat-sheet) · [05 Scripting and automation](../topics/05-scripting-automation/README.md#22-cheat-sheet) · [44 Troubleshooting method](../topics/44-troubleshooting-method/README.md#15-cheat-sheet)
- **Build and deliver software:** [06 Builds and artifacts](../topics/06-builds-artifacts-dependencies/README.md#20-cheat-sheet) · [07 Containers](../topics/07-containers-docker/README.md#22-cheat-sheet) · [11 CI/CD design](../topics/11-ci-cd-design/README.md#20-cheat-sheet) · [12 GitHub Actions](../topics/12-github-actions/README.md#21-cheat-sheet) · [13 GitLab CI and Jenkins](../topics/13-gitlab-jenkins/README.md#19-cheat-sheet) · [14 Release engineering](../topics/14-release-engineering/README.md#19-cheat-sheet) · [15 GitOps](../topics/15-gitops/README.md#21-cheat-sheet) · [39 Testing](../topics/39-testing-quality/README.md#18-cheat-sheet) · [45 Developer experience](../topics/45-developer-experience/README.md#16-cheat-sheet)
- **Kubernetes:** [08 Kubernetes fundamentals](../topics/08-kubernetes-fundamentals/README.md#24-cheat-sheet) · [09 Kubernetes production](../topics/09-kubernetes-production/README.md#20-cheat-sheet) · [10 Helm and Kustomize](../topics/10-helm-kustomize/README.md#20-cheat-sheet) · [51 Kubernetes networking](../topics/51-kubernetes-networking/README.md#16-cheat-sheet) · [52 Kubernetes security](../topics/52-kubernetes-security-multitenancy/README.md#17-cheat-sheet) · [53 Autoscaling](../topics/53-autoscaling/README.md#16-cheat-sheet) · [54 Operators and CRDs](../topics/54-kubernetes-operators-crds/README.md#13-cheat-sheet)
- **Infrastructure and cloud:** [16 Terraform and OpenTofu](../topics/16-terraform-opentofu-iac/README.md#23-cheat-sheet) · [17 Ansible and Packer](../topics/17-ansible-packer/README.md#25-cheat-sheet) · [18 Cloud foundations](../topics/18-cloud-architecture/README.md#21-cheat-sheet) · [19 AWS](../topics/19-aws/README.md#20-cheat-sheet) · [20 Azure](../topics/20-azure/README.md#21-cheat-sheet) · [21 Google Cloud](../topics/21-google-cloud/README.md#21-cheat-sheet) · [46 Multi-region and edge](../topics/46-multiregion-edge/README.md#16-cheat-sheet) · [47 Storage and backup](../topics/47-storage-backup/README.md#17-cheat-sheet) · [50 On-prem, virtualization, Windows](../topics/50-onprem-virtualization-windows/README.md#16-cheat-sheet)
- **Networking and traffic:** [38 Gateway API and service mesh](../topics/38-gateway-service-mesh/README.md#15-cheat-sheet) · [48 HTTP and APIs](../topics/48-http-api-reliability/README.md#17-cheat-sheet) · [55 Load balancers and proxies](../topics/55-load-balancers-proxies/README.md#16-cheat-sheet)
- **Security and compliance:** [22 IAM and secrets](../topics/22-iam-secrets/README.md#18-cheat-sheet) · [23 Supply-chain security](../topics/23-devsecops-supply-chain/README.md#18-cheat-sheet) · [24 Policy and governance](../topics/24-policy-security-governance/README.md#17-cheat-sheet) · [56 Network security](../topics/56-network-security-zero-trust/README.md#15-cheat-sheet) · [57 Security operations](../topics/57-security-operations-incident-response/README.md#16-cheat-sheet) · [58 Compliance](../topics/58-compliance-audit-evidence/README.md#15-cheat-sheet) · [60 PKI and secrets platforms](../topics/60-pki-certificates-secrets-platforms/README.md#16-cheat-sheet)
- **Observability and reliability:** [25 Observability and OpenTelemetry](../topics/25-observability-opentelemetry/README.md#19-cheat-sheet) · [26 Prometheus and Grafana](../topics/26-prometheus-grafana/README.md#19-cheat-sheet) · [27 Logging, tracing, profiling](../topics/27-logging-tracing-profiling/README.md#14-cheat-sheet) · [28 SLOs and error budgets](../topics/28-sre-slos-error-budgets/README.md#17-cheat-sheet) · [29 Incidents and on-call](../topics/29-incidents-oncall/README.md#18-cheat-sheet) · [30 Resilience and DR](../topics/30-resilience-disaster-recovery/README.md#17-cheat-sheet) · [31 Performance and capacity](../topics/31-performance-capacity/README.md#15-cheat-sheet) · [59 Linux performance](../topics/59-linux-performance-tuning/README.md#16-cheat-sheet)
- **Data and distributed systems:** [32 Databases and caching](../topics/32-databases-data-reliability/README.md#15-cheat-sheet) · [33 Distributed systems and messaging](../topics/33-distributed-systems-messaging/README.md#17-cheat-sheet) · [49 DataOps](../topics/49-dataops-pipelines/README.md#16-cheat-sheet)
- **Architecture, platforms, and leadership:** [34 Platform engineering](../topics/34-platform-engineering/README.md#18-cheat-sheet) · [35 System design](../topics/35-system-design-architecture/README.md#17-cheat-sheet) · [36 FinOps](../topics/36-finops-sustainability/README.md#17-cheat-sheet) · [37 Serverless](../topics/37-serverless-event-driven/README.md#17-cheat-sheet) · [40 MLOps and LLMOps](../topics/40-mlops-llmops-gpu/README.md#19-cheat-sheet) · [41 AI-assisted operations](../topics/41-ai-assisted-operations/README.md#16-cheat-sheet) · [42 Migration](../topics/42-migration-modernization/README.md#16-cheat-sheet) · [43 Principal engineering](../topics/43-principal-engineering/README.md#18-cheat-sheet)

## Diagnostic commands

| Need | Command | Notes |
|---|---|---|
| What changed in Git | `git status --short`, `git log --oneline --graph -15` | Staged, unstaged, and recent history |
| Busy processes | `top`, `pidstat 1` | Press `M` in top to sort by memory |
| CPU, memory, I/O pressure | `vmstat 1`, `cat /proc/pressure/{cpu,memory,io}` | Run queue, swapping, stalls (chapter 59) |
| Disk space and inodes | `df -h`, `df -i`, `lsof +L1` | Deleted files still open use space |
| Disk latency | `iostat -xz 1` | Look at `await` and `aqu-sz` |
| Listening sockets | `ss -tlnp` | Which process owns which port |
| Connections and retransmits | `ss -s`, `nstat -az` | TCP health (chapter 59) |
| DNS answer | `dig NAME`, `dig @SERVER NAME` | Compare resolvers (chapter 03) |
| HTTP timing | `curl -so /dev/null -w '%{time_connect} %{time_starttransfer} %{time_total}\n' URL` | Where time goes (chapter 48) |
| TLS certificate | `openssl s_client -connect HOST:443 -servername HOST` | Chain, names, expiry (chapter 60) |
| Kubernetes context | `kubectl config current-context` | Check before changing anything |
| Workload state | `kubectl get pods,svc,endpointslices -n NS -o wide` | Pods, Services, endpoints |
| Why a pod fails | `kubectl describe pod POD -n NS`, `kubectl logs POD -n NS --previous` | Events and last crash |
| Network debugging pod | `kubectl run -it --rm netdebug --image=nicolaka/netshoot --restart=Never -- bash` | Tools inside the cluster (chapter 51) |
| Permissions | `kubectl auth can-i VERB RESOURCE -n NS --as USER` | RBAC checks (chapter 52) |
| Autoscaling | `kubectl get hpa -A`, `kubectl describe hpa NAME -n NS` | Targets and conditions (chapter 53) |
| IaC checks | `terraform fmt -check -recursive`, `terraform validate`, `terraform plan` | Format, validate, review changes |

## Formulas

| Quantity | Formula | Chapter |
|---|---|---|
| Availability SLI | Good events ÷ valid events | 28 |
| Error budget | Valid events × (1 − SLO) | 28 |
| Burn rate | Observed bad fraction ÷ (1 − SLO) | 28 |
| Allowed downtime | Window × (1 − SLO); 99.9% of 30 days ≈ 43 minutes | 28 |
| Serial availability | A₁ × A₂ × … (dependencies multiply) | 18 |
| Parallel availability | 1 − (1 − A)ⁿ for independent copies | 18 |
| Little's law | Concurrency = arrival rate × time in system | 31 |
| Utilization | Arrival rate ÷ capacity; queues grow sharply near 100% | 31 |
| Fan-out tail | 1 − (1 − p)ⁿ: chance that n parallel calls hit at least one slow call | 31 |
| N+1 headroom | Normal utilization ≤ (N − 1) ÷ N × target | 50 |
| HPA replicas | ceil(current × metric ÷ target) | 53 |
| Disk throughput | IOPS × I/O size; IOPS ≈ queue depth ÷ latency | 47 |
| Unit cost | Allocated cost ÷ business units | 36 |
| Commitment level | Usage exceeded in (1 − discount) of hours | 36 |
| Retry amplification | Attempts per layer multiplied across layers | 38 |
| Fiber latency | ≈ 10 ms round trip per 1,000 km, plus routing | 46 |
| Backlog catch-up time | Backlog ÷ (processing rate − arrival rate) | 33 |

## Common mistakes in one line each

- A passing health check is not proof that users succeed.
- Replication is not a backup; snapshots are not instant recovery.
- A signature proves who built something, not that it is safe.
- A clean plan is not proof of a safe migration.
- A namespace alone is not a tenant boundary.
- An empty dashboard is not evidence of zero errors.
- A budget alert is not a spending limit.
- Retries at every layer multiply load during outages.
- Average latency hides the users who suffer.
- A lab result is not a production capacity or recovery guarantee.
