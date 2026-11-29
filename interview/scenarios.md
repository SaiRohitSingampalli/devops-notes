# Scenario drills

[Interview index](README.md)

Spend 10–15 minutes on each case. Start with questions and evidence, then propose a bounded mitigation. The answer anchors describe a direction, not a single mandatory command.

## 1. Latency rises after a deployment

**Situation:** p99 doubles, error rate is unchanged, and CPU averages remain low.

**Investigate:** affected routes/cohorts, timing, artifact/config changes, dependency spans, connection pools, locks, limits, and single-core saturation. Verify the telemetry window and compare equivalent traffic.

**Mitigate:** consider a compatible rollback or exposure reduction. State expected improvement and observe it. Do not add replicas until the bottleneck is understood.

**Follow-up:** why might a fleet average hide one slow region?

## 2. Pods are Running but users receive 503

**Investigate:** readiness, Service selectors, EndpointSlices, gateway/backend health, ports, application errors, and actual request path. Running describes process state, not service correctness.

**Mitigate:** restore a known configuration or routing change when evidence supports it. Re-test from the client path; a Pod-local curl alone is insufficient.

**Follow-up:** why can an existing port-forward keep working after a selector breaks?

## 3. A container is repeatedly OOMKilled

**Investigate:** termination evidence, cgroup memory events, configured limits, startup peaks, leak trends, request size, concurrency, and node pressure. Distinguish memory use from cache and allocation churn.

**Mitigate:** bound workload or adjust a justified limit with capacity checks; revert a leaking release where compatible. Do not remove all limits without assessing node impact.

**Follow-up:** what evidence distinguishes a leak from legitimate workload growth?

## 4. Terraform proposes replacing a database

**Investigate:** target account, exact changed attribute/address, provider/engine change, lifecycle rules, state mapping, and current backups. Establish whether replacement is intentional.

**Mitigate:** stop before apply, correct configuration or use a supported migration/import/move procedure. Preserve state and independently verify the data plan.

**Follow-up:** when is a no-change plan still insufficient evidence of safety?

## 5. Queue age grows while workers scale up

**Investigate:** incoming work rate, processing duration, partitions, poison messages, retries, shared database limits, and useful consumer parallelism.

**Mitigate:** protect downstream capacity, isolate bad messages, reduce unnecessary retries, or add the actual limiting capacity. Estimate catch-up time from sustainable net processing rate.

**Follow-up:** why can queue depth fall while users still experience unacceptable delay?

## 6. A region fails during peak traffic

**Investigate:** user impact, write authority, replication position, failover readiness, receiving-region capacity, quotas, identity/keys, and dependency placement.

**Mitigate:** follow the rehearsed authority-switch procedure with fencing and validation. Communicate potential data-loss uncertainty. Plan failback separately.

**Follow-up:** which dependencies can make a nominally independent region unusable?

## 7. A dependency in the build pipeline is compromised

**Investigate:** affected versions/digests, privileged executions, published artifacts, exposed credentials, and running deployments. Preserve audit evidence.

**Mitigate:** contain publishing/deployment, revoke exposed authority where indicated, restore a trusted build path, rebuild and verify affected artifacts, and monitor recovery.

**Follow-up:** why does re-signing an old artifact not establish it is clean?

## 8. Cloud cost doubles in a week

**Investigate:** allocation, traffic and useful work, new regions/services, logs, data transfer, idle resources, retries, and commitment changes. Separate rate changes from usage changes.

**Mitigate:** remove confirmed waste and constrain runaway work without breaking critical service. Verify savings against unit economics and reliability.

**Follow-up:** what would make the higher bill a healthy business outcome?

## 9. A backup job is green but restoration fails

**Investigate:** selected recovery point, required log chain, keys, engine compatibility, permissions, missing metadata, storage capacity, and restore procedure.

**Mitigate:** preserve all remaining copies, choose a verified alternative recovery point, and communicate the achieved data point. Do not overwrite the only good source while experimenting.

**Follow-up:** how should recovery tests influence retention and backup frequency?

## 10. An LLM release degrades customer answers

**Investigate:** model/prompt/index versions, retrieval permissions and freshness, truncation, evaluation set, output quality by cohort, and serving latency/cost.

**Mitigate:** restore a known compatible configuration or reduce exposure; verify both quality and operational behavior. A healthy endpoint is insufficient.

**Follow-up:** how do you prevent a malicious retrieved document from authorizing tool actions?

## 11. A platform standard meets strong resistance

**Investigate:** actual user tasks, unmet requirements, migration burden, ownership, support, and the evidence behind the proposed standard.

**Respond:** agree on outcomes, pilot with a willing representative team, provide migration help and exceptions, and measure results. Distinguish legitimate constraints from avoidable divergence.

**Follow-up:** what result would convince you to abandon your original recommendation?

## 12. A daily report is wrong despite successful jobs

**Investigate:** source freshness, data intervals, late events, duplicates, schema evolution, business logic, and reconciliation checks.

**Mitigate:** quarantine incorrect output, restore or recompute a verified partition, notify consumers of impact, and prevent duplicate side effects during backfill.

**Follow-up:** how should a data SLO differ from an HTTP availability SLO?
