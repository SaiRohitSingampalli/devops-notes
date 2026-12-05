# Scenario drills

[Interview index](README.md) · [Home](../README.md)

Troubleshooting and incident rounds often give you a situation and ask, "What do you do?" Practice these aloud with a 10–15 minute timer. Start by asking questions and gathering evidence, then propose a mitigation that is safe and limited, and explain how you would know it worked. There is rarely one correct command; interviewers want to see a clear, careful method.

| Drill | Most useful for |
|---|---|
| [1. Latency rises after a deployment](#1-latency-rises-after-a-deployment) | DevOps, SRE |
| [2. Pods are Running but users receive 503](#2-pods-are-running-but-users-receive-503) | All roles |
| [3. A container is repeatedly OOMKilled](#3-a-container-is-repeatedly-oomkilled) | All roles |
| [4. Terraform proposes replacing a database](#4-terraform-proposes-replacing-a-database) | DevOps, platform |
| [5. Queue age grows while workers scale up](#5-queue-age-grows-while-workers-scale-up) | SRE |
| [6. A region fails during peak traffic](#6-a-region-fails-during-peak-traffic) | SRE |
| [7. A dependency in the build pipeline is compromised](#7-a-dependency-in-the-build-pipeline-is-compromised) | DevOps, platform |
| [8. Cloud cost doubles in a week](#8-cloud-cost-doubles-in-a-week) | Platform, DevOps |
| [9. A backup job is green but restoration fails](#9-a-backup-job-is-green-but-restoration-fails) | SRE |
| [10. An LLM release degrades customer answers](#10-an-llm-release-degrades-customer-answers) | SRE, platform |
| [11. A platform standard meets strong resistance](#11-a-platform-standard-meets-strong-resistance) | Platform |
| [12. A daily report is wrong despite successful jobs](#12-a-daily-report-is-wrong-despite-successful-jobs) | SRE, data-focused roles |

## 1. Latency rises after a deployment

**Situation:** after a release, p99 latency doubles. The error rate has not changed, and average CPU is low.

**Questions to ask first:** Which endpoints and users are affected? Did it start exactly at the deployment? What changed: code, configuration, dependencies?

**Investigate:** compare new and old versions side by side; look at traces for the span that grew; check connection pools, locks, CPU throttling, and single saturated cores; make sure you compare the same kind of traffic and time window.

**Mitigate:** roll back, or reduce the share of traffic on the new version. Say what improvement you expect and confirm it in the metrics. Do not add replicas before you know the bottleneck.

**Follow-up question:** why might an average across the whole fleet hide one slow region?

**Read more:** [14 · Release engineering](../topics/14-release-engineering/README.md) · [31 · Performance](../topics/31-performance-capacity/README.md) · [44 · Troubleshooting](../topics/44-troubleshooting-method/README.md)

## 2. Pods are Running but users receive 503

**Situation:** all pods show `Running`, but users get HTTP 503 errors.

**Investigate:** follow the request path from the user inward: DNS, load balancer or gateway, Service, EndpointSlices, pods. Check readiness probes, Service selectors and labels, ports (`port` and `targetPort`), gateway backend health, and application errors. `Running` only means the process is up, not that the service works.

**Mitigate:** if a recent configuration or routing change caused it, restore the last known good version. Re-test from the user's path; a `curl` from inside the pod alone is not enough.

**Follow-up question:** why can an existing `kubectl port-forward` keep working after a Service selector breaks?

**Read more:** [08 · Kubernetes fundamentals](../topics/08-kubernetes-fundamentals/README.md) · [51 · Kubernetes networking](../topics/51-kubernetes-networking/README.md) · [55 · Load balancers](../topics/55-load-balancers-proxies/README.md)

## 3. A container is repeatedly OOMKilled

**Situation:** a container keeps restarting with reason `OOMKilled`.

**Investigate:** the termination reason and exit code, the memory limit, memory use over time (a steady climb suggests a leak; a spike at startup or under heavy requests suggests a peak), request sizes and concurrency, and memory pressure on the node. Separate real application memory from page cache.

**Mitigate:** if a new release leaks memory, roll it back. Otherwise limit the work (concurrency, request size) or raise the limit with evidence, after checking the node has room. Do not simply remove limits.

**Follow-up question:** what evidence separates a memory leak from legitimate growth in workload?

**Read more:** [09 · Kubernetes production](../topics/09-kubernetes-production/README.md) · [59 · Linux performance](../topics/59-linux-performance-tuning/README.md) · [07 · Containers](../topics/07-containers-docker/README.md)

## 4. Terraform proposes replacing a database

**Situation:** a small change produces a plan that will destroy and recreate a production database.

**Investigate:** confirm the account and workspace. Find exactly which attribute forces replacement, or whether a resource address changed (a rename without a `moved` block). Check provider or engine version changes, lifecycle rules, and recent backups.

**Mitigate:** stop before `apply`. Fix the configuration, or use a supported path (a `moved` block, an import, or a planned migration). Make sure backups exist and are restorable before any risky change.

**Follow-up question:** when is a plan showing no changes still not enough evidence that a change is safe?

**Read more:** [16 · Terraform and OpenTofu](../topics/16-terraform-opentofu-iac/README.md) · [IaC state runbook](../runbooks/iac-state.md)

## 5. Queue age grows while workers scale up

**Situation:** the oldest message in a queue keeps getting older, even though the autoscaler added workers.

**Investigate:** incoming rate versus processing rate, processing time per message, partitions (more consumers than partitions do not help), poison messages that fail repeatedly, retries, and limits on shared resources such as the database.

**Mitigate:** isolate bad messages in a dead-letter queue, cut unnecessary retries, protect the downstream system, or add capacity where the real limit is. Estimate catch-up time: backlog ÷ (processing rate − incoming rate).

**Follow-up question:** why can queue depth fall while users still wait too long?

**Read more:** [33 · Messaging](../topics/33-distributed-systems-messaging/README.md) · [53 · Autoscaling](../topics/53-autoscaling/README.md)

## 6. A region fails during peak traffic

**Situation:** your primary region becomes unavailable during the busiest hour.

**Investigate:** user impact; which region is allowed to accept writes; how far replication had progressed (possible data loss); whether the standby region has the capacity, quotas, identity, and keys it needs; and which dependencies live only in the failed region.

**Mitigate:** follow the rehearsed failover procedure, including fencing so the old region cannot accept writes, and validate before sending all traffic. Communicate any possible data loss honestly. Plan failback as a separate, later step.

**Follow-up question:** which dependencies can make a supposedly independent region unusable?

**Read more:** [46 · Multi-region](../topics/46-multiregion-edge/README.md) · [30 · Resilience](../topics/30-resilience-disaster-recovery/README.md)

## 7. A dependency in the build pipeline is compromised

**Situation:** a widely used library or CI action you depend on has been taken over by an attacker.

**Investigate:** which versions or digests are affected, which pipeline runs used them and with what permissions, which artifacts were published, which credentials could have been exposed, and what is running in production. Preserve logs as evidence.

**Mitigate:** pause publishing and deployments from affected pipelines, rotate exposed credentials, pin to a known good version, rebuild affected artifacts from a trusted path, verify them, and watch for suspicious activity.

**Follow-up question:** why does re-signing an old artifact not prove it is clean?

**Read more:** [23 · Supply chain](../topics/23-devsecops-supply-chain/README.md) · [12 · GitHub Actions](../topics/12-github-actions/README.md) · [Credential exposure runbook](../runbooks/credential-exposure.md)

## 8. Cloud cost doubles in a week

**Situation:** the weekly cloud bill is twice the usual amount.

**Investigate:** break the cost down by account, service, team, and resource. Is it more usage (traffic, retries, new regions, logs, data transfer, forgotten resources) or a higher price (an expired commitment)? Compare with business volume.

**Mitigate:** remove confirmed waste and stop runaway processes without breaking critical services. Check the savings against unit costs and reliability.

**Follow-up question:** when would a higher bill be a healthy sign for the business?

**Read more:** [36 · FinOps](../topics/36-finops-sustainability/README.md)

## 9. A backup job is green but restoration fails

**Situation:** backups report success every night, but a restore attempt fails.

**Investigate:** the chosen recovery point, whether the required log chain is complete, encryption keys, version compatibility, permissions, missing metadata, available storage, and the restore procedure itself.

**Mitigate:** protect every remaining copy, try another verified recovery point, and tell stakeholders which point in time you can actually restore. Never overwrite the only good copy while experimenting.

**Follow-up question:** how should restore-test results change backup frequency and retention?

**Read more:** [47 · Storage and backup](../topics/47-storage-backup/README.md) · [Backup and restore runbook](../runbooks/backup-restore.md) · [Project 7](../projects/07-backup-restore/README.md)

## 10. An LLM release degrades customer answers

**Situation:** after an update, customers complain that an AI assistant gives worse answers. Health checks are green.

**Investigate:** which versions changed (model, prompt, retrieval index), whether retrieval returns current and permitted documents, context truncation, evaluation results by type of question, and latency and cost.

**Mitigate:** return to the last good configuration or limit exposure, and confirm both answer quality and operational health. A healthy endpoint is not enough.

**Follow-up question:** how do you stop a malicious retrieved document from triggering tool actions?

**Read more:** [40 · MLOps and LLMOps](../topics/40-mlops-llmops-gpu/README.md) · [41 · AI-assisted operations](../topics/41-ai-assisted-operations/README.md)

## 11. A platform standard meets strong resistance

**Situation:** several teams push back hard on a new platform standard.

**Investigate:** what the teams actually need to do, requirements the standard does not meet, the cost of migrating, who would own and support it, and the evidence behind the standard.

**Respond:** agree on the outcome you both want, pilot with a willing team that represents typical needs, offer migration help and an exception process, and measure results. Separate genuine constraints from differences that are only habit.

**Follow-up question:** what result would convince you to drop your original recommendation?

**Read more:** [34 · Platform engineering](../topics/34-platform-engineering/README.md) · [43 · Principal engineering](../topics/43-principal-engineering/README.md)

## 12. A daily report is wrong despite successful jobs

**Situation:** every pipeline job succeeded, but the morning report shows wrong numbers.

**Investigate:** freshness of the source data, the time range processed, late-arriving events, duplicates, schema changes, business logic changes, and reconciliation checks against the source.

**Mitigate:** stop the wrong output from spreading (mark or withdraw it), recompute the affected partitions, tell the report's users what was affected, and make sure the backfill does not repeat side effects such as emails or payments.

**Follow-up question:** how should a data SLO differ from an HTTP availability SLO?

**Read more:** [49 · DataOps](../topics/49-dataops-pipelines/README.md)
