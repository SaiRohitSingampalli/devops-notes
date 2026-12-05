# 36 · FinOps, unit economics, and efficient engineering

[Index](../../README.md) · [← 35 System design](../35-system-design-architecture/README.md) · [37 Serverless →](../37-serverless-event-driven/README.md)

> **In short:** FinOps connects technology spending to ownership and business value so engineers can make cost-aware decisions. This chapter covers how cloud billing works, cost allocation and showback, Kubernetes cost allocation, unit economics, budgets and anomaly detection, usage optimization (compute, storage, network, databases, telemetry, CI), rate optimization with commitments and spot capacity, cost in the engineering workflow, AI and data costs, and sustainability measurement.

**Before you start:** Cloud foundations (chapter 18) and capacity planning (chapter 31). Kubernetes basics (chapter 08) help for section 4.  
**Related topics:** [18 Cloud foundations](../18-cloud-architecture/README.md) · [19 AWS](../19-aws/README.md) · [20 Azure](../20-azure/README.md) · [21 Google Cloud](../21-google-cloud/README.md) · [31 Performance and capacity](../31-performance-capacity/README.md) · [34 Platform engineering](../34-platform-engineering/README.md) · [35 System design](../35-system-design-architecture/README.md) · [40 MLOps and LLMOps](../40-mlops-llmops-gpu/README.md) · [53 Autoscaling](../53-autoscaling/README.md)

**Who needs this chapter:**

| Role | Priority | What to focus on |
|---|---|---|
| DevOps engineer | Useful | Cost-aware infrastructure choices |
| SRE | Useful | Efficiency and the cost of capacity |
| Platform engineer | Core | Cost visibility and efficient defaults |

## Contents

- [1. What FinOps is](#1-what-finops-is)
- [2. How cloud billing works](#2-how-cloud-billing-works)
- [3. Cost allocation](#3-cost-allocation)
- [4. Kubernetes cost allocation](#4-kubernetes-cost-allocation)
- [5. Unit economics](#5-unit-economics)
- [6. Budgets, forecasts, and anomaly detection](#6-budgets-forecasts-and-anomaly-detection)
- [7. The optimization order](#7-the-optimization-order)
- [8. Usage optimization by area](#8-usage-optimization-by-area)
- [9. Rate optimization: commitments and spot](#9-rate-optimization-commitments-and-spot)
- [10. Cost in the engineering workflow](#10-cost-in-the-engineering-workflow)
- [11. AI and data workload costs](#11-ai-and-data-workload-costs)
- [12. Sustainability and carbon awareness](#12-sustainability-and-carbon-awareness)
- [13. Running FinOps at scale (for senior engineers)](#13-running-finops-at-scale-for-senior-engineers)
- [14. Troubleshooting guide](#14-troubleshooting-guide)
- [15. Practice labs](#15-practice-labs)
- [16. Interview questions](#16-interview-questions)
- [17. Cheat sheet](#17-cheat-sheet)
- [References](#references)

---

**How to read this chapter.** Sections 1–3 explain FinOps and billing data. Sections 4–6 cover allocation, unit economics, and budgets. Sections 7–9 cover optimization. Sections 10–12 cover cost in daily engineering, AI and data costs, and sustainability. Section 13 is for senior engineers. Sections 14–17 are for practice.

## 1. What FinOps is

**What it is.** FinOps is a practice where engineering, finance, and business teams share responsibility for technology spending. Engineers see what their systems cost and make trade-offs between cost, speed, and quality; finance gets accurate forecasts; leaders see the value delivered for the money.

**Why it matters.** In the cloud, every engineer who can deploy can spend money. Without visibility and ownership, costs grow silently: idle test environments, oversized databases, debug logging left on, data transferred across regions.

**A lower bill is not automatically better.** If revenue, reliability, or delivery speed suffers, cutting costs was a mistake. A growing bill can be healthy when useful work grows faster than cost. The goal is **value per unit of spend**.

### The FinOps Framework in brief

| Element | Meaning |
|---|---|
| Phases | **Inform** (visibility and allocation), **Optimize** (find and make improvements), **Operate** (continuous governance and process). Teams cycle through them continuously; they are not one-time stages |
| Domains | Understand usage and cost; quantify business value; optimize usage and cost; manage the FinOps practice |
| Scopes | What the practice covers: public cloud, SaaS, licenses, data centers, AI. The same principles apply to all |
| Maturity | Crawl, walk, run, per capability. Do not try to be "run" everywhere at once |

### Who does what

| Persona | Responsibility |
|---|---|
| Engineers and engineering managers | Design and run efficient systems; act on recommendations; own their team's costs |
| FinOps practitioners | Data, allocation rules, reports, rate optimization, enablement |
| Finance | Budgets, forecasts, accounting treatment, invoice reconciliation |
| Procurement | Contracts, commitments, enterprise discounts |
| Leadership | Targets, trade-off decisions, accountability |
| Platform teams | Efficient defaults, cost visibility built into the platform, guardrails |

## 2. How cloud billing works

### Pricing dimensions

| Dimension | Examples |
|---|---|
| Time | Virtual machine hours or seconds, provisioned database capacity |
| Capacity provisioned | Disk size, provisioned IOPS and throughput |
| Usage | Requests, function invocations, queries, tokens, GB scanned |
| Data stored | GB-months per storage class |
| Data transferred | Internet egress, between zones, between regions, through NAT gateways or load balancers |
| Licenses and support | Operating system and database licenses, support plans, marketplace software |

Prices differ by region, instance family, storage class, and commitment. **Always check current prices** for your region; this chapter uses invented numbers for arithmetic only.

### Billing data

| Provider | Detailed billing data |
|---|---|
| AWS | Cost and Usage Reports through Data Exports (including a FOCUS export), Cost Explorer |
| Azure | Cost Management exports (including FOCUS), cost analysis |
| Google Cloud | Cloud Billing export to BigQuery, FOCUS views, reports |

**FOCUS** (FinOps Open Cost and Usage Specification) is an open standard for billing data. With it, one query works across providers and SaaS vendors that support it. Common columns include `BilledCost`, `EffectiveCost`, `ListCost`, `ChargeCategory`, `ServiceName`, `ServiceCategory`, `ResourceId`, `SubAccountId`, `Tags`, and `ChargePeriodStart`.

### Which cost number?

| Cost | Meaning | Use for |
|---|---|---|
| List cost | Public on-demand price | Measuring savings from discounts |
| Billed cost | What appears on the invoice for the period (upfront payments appear when paid) | Reconciling invoices |
| **Effective cost** (amortized) | Cost with upfront commitment payments spread over the period they cover and discounts applied | Team reports, unit economics, trends |

Use effective cost for engineering decisions; otherwise a team that bought a one-year commitment looks expensive in month one and free for the rest of the year.

```sql
-- Monthly effective cost by team and service category from a FOCUS table.
-- PostgreSQL syntax; JSON functions differ in BigQuery, Athena, or Synapse.
SELECT
  Tags ->> 'team' AS team,
  ServiceCategory,
  SUM(EffectiveCost) AS effective_cost
FROM focus_billing
WHERE ChargePeriodStart >= DATE '2026-11-01'
  AND ChargePeriodStart < DATE '2026-12-01'
  AND ChargeCategory = 'Usage'
GROUP BY 1, 2
ORDER BY effective_cost DESC;
```

## 3. Cost allocation

**What it is.** Assigning every cost to an owner: team, product, environment, or customer.

**Why it matters.** Nobody optimizes costs they cannot see or do not own. Allocation is the foundation for everything else in FinOps.

### Allocation methods, strongest first

1. **Account structure.** Separate AWS accounts, Azure subscriptions, or Google Cloud projects per team and environment (chapter 18). Everything in the account belongs to its owner; nothing depends on tags.
2. **Tags and labels.** Key-value metadata on resources (`team`, `service`, `env`, `cost-center`). Flexible but only as good as their coverage.
3. **Shared cost rules.** Split shared resources (Kubernetes clusters, networking, observability, support plans) proportionally, evenly, or by a usage driver.

### Tagging that works

| Practice | Why |
|---|---|
| A short mandatory tag set (`team`, `service`, `env`) with allowed values | Long lists are ignored; free text produces "Checkout", "checkout", and "chkout" |
| Enforce at creation: policy as code, IaC modules, and cloud tag policies (chapter 24) | Fixing tags later is slow and never complete |
| Activate tags for billing where required (AWS cost allocation tags) | Tags are not visible in billing data until activated, and apply only from then on |
| Report **untagged and unallocated cost** as a metric with an owner | What gets measured improves |
| Remember untaggable costs (some data transfer, support, taxes, marketplace) | Plan rules for them instead of leaving them unexplained |

### Showback and chargeback

| Model | Meaning | When |
|---|---|---|
| Showback | Teams see their costs; the central budget pays | Starting out; building trust in the data |
| Chargeback | Costs are charged to team or business unit budgets | Mature allocation that teams agree is fair |

Explain allocation rules openly so teams can influence the costs assigned to them. A team charged for a shared cluster split "evenly" has no incentive to use less of it.

```python
"""Allocate a month of cloud cost to teams and compute cost per order.

Rows follow a few FOCUS column names (EffectiveCost, ChargeCategory, ServiceName,
ResourceId, Tags). All numbers are invented for practice, not price quotes.
"""
import csv
import io
import json
from collections import defaultdict

BILLING_CSV = """ChargePeriodStart,ChargeCategory,ServiceName,ResourceId,EffectiveCost,Tags
2026-11-01,Usage,Compute,vm-checkout-1,4200.00,"{""team"": ""checkout"", ""env"": ""prod""}"
2026-11-01,Usage,Compute,vm-search-1,2600.00,"{""team"": ""search"", ""env"": ""prod""}"
2026-11-01,Usage,Database,db-orders,3100.00,"{""team"": ""checkout"", ""env"": ""prod""}"
2026-11-01,Usage,Storage,bucket-images,900.00,"{""team"": ""search""}"
2026-11-01,Usage,Compute,vm-old-test,750.00,"{}"
2026-11-01,Usage,Networking,nat-gateway-shared,1200.00,"{""team"": ""platform""}"
2026-11-01,Usage,Kubernetes,cluster-shared,2800.00,"{""team"": ""platform""}"
2026-11-01,Usage,Observability,logs-shared,1500.00,"{""team"": ""platform""}"
2026-11-01,Tax,Tax,,640.00,"{}"
"""

PRODUCT_TEAMS = ["checkout", "search"]
SHARED_TEAM = "platform"
ORDERS_THIS_MONTH = 3_000_000

direct = defaultdict(float)
shared = 0.0
untagged = []
not_usage = 0.0

for row in csv.DictReader(io.StringIO(BILLING_CSV)):
    cost = float(row["EffectiveCost"])
    if row["ChargeCategory"] != "Usage":
        not_usage += cost                      # taxes, credits, purchases: report separately
        continue
    team = json.loads(row["Tags"] or "{}").get("team")
    if team == SHARED_TEAM:
        shared += cost
    elif team in PRODUCT_TEAMS:
        direct[team] += cost
    else:
        untagged.append((row["ResourceId"], cost))

direct_total = sum(direct.values())
print("Team        direct     shared    total")
for team in PRODUCT_TEAMS:
    share = shared * direct[team] / direct_total   # proportional to direct spend
    print(f"{team:<10} {direct[team]:>8,.0f} {share:>10,.0f} {direct[team] + share:>8,.0f}")

untagged_total = sum(cost for _, cost in untagged)
usage_total = direct_total + shared + untagged_total
print(f"\nUntagged usage: {untagged_total:,.0f} ({untagged_total / usage_total:.1%} of usage) -> {untagged}")
print(f"Not usage (tax, credits, purchases): {not_usage:,.0f}")
checkout_total = direct["checkout"] + shared * direct["checkout"] / direct_total
print(f"Checkout cost per order: {checkout_total / ORDERS_THIS_MONTH:.5f} per order")
```

The output shows checkout at 7,300 direct plus 3,718 of shared platform cost, 750 of untagged usage (4.4%) that needs an owner, and a fully loaded checkout cost of about 0.0037 per order.

## 4. Kubernetes cost allocation

A cluster appears on the bill as virtual machines, disks, and load balancers, not as teams. Allocation needs data from inside the cluster.

| Concept | Meaning |
|---|---|
| Cost per node | From the bill: instance price plus attached disks |
| Allocation by **requests** | A pod reserves its CPU and memory requests whether it uses them or not, so most tools charge the larger of requests and actual usage |
| **Idle cost** | Node capacity not requested by any pod: shown separately and owned by the platform team, or spread across tenants |
| Shared cluster cost | Control plane, system pods (DNS, logging agents, ingress): spread by a documented rule |
| Labels | Namespaces and workloads labeled with `team` and `service` map pods to owners |

**OpenCost** (a CNCF project) computes Kubernetes costs per namespace, workload, and label using cloud prices and cluster metrics; commercial tools build on similar models.

```yaml
apiVersion: v1
kind: Namespace
metadata:
  name: checkout
  labels:
    team: checkout
    cost-center: cc-1042
    env: prod
```

**Common mistakes.** Requests far above usage (the team pays for reserved but unused capacity, and the cluster needs more nodes); no requests at all (pods cannot be charged fairly and scheduling suffers); idle cost hidden inside team numbers so nobody owns bin-packing. Chapter 53 covers right-sizing requests and node autoscaling.

## 5. Unit economics

**What it is.** Cost per unit of business value: per order, per active customer, per GB processed, per thousand API calls, per training run.

**Why it matters.** Total cost alone cannot tell you whether efficiency is improving. If the bill grows 20% while orders grow 50%, cost per order fell: good news that a total-cost chart presents as bad news.

```text
unit cost = cost attributed to the product in a period / business units delivered in that period

Example (invented numbers): 12,000 per month / 3,000,000 completed orders = 0.004 per order
```

| Decision | Guidance |
|---|---|
| Choose the unit | Something the business already tracks and that drives cost: orders, active tenants, transactions |
| Define the numerator | Direct costs only, or including shared platform, telemetry, and support? Write it down |
| Keep definitions stable | Changing what counts breaks trends; version the definition |
| Count useful work | Failed and retried work costs money without adding units; rising retries raise unit cost |
| Look at marginal cost | Cost of the next 1,000 customers may differ from the average (fixed costs, volume discounts, new capacity steps) |

Unit costs make good **engineering KPIs** and inputs to pricing: if a customer tier costs more to serve than it pays, that is a product decision, not just an engineering one.

## 6. Budgets, forecasts, and anomaly detection

| Tool | Purpose |
|---|---|
| Budgets | Expected spend per team, product, or account, with alerts on actual and forecast spend |
| Forecasts | Projected spend from trends plus planned changes (launches, migrations, commitments) |
| Anomaly detection | Alerts on unusual spend patterns per service or account, daily |

**An alert is not a spending limit.** Most cloud budgets only notify. Some can trigger actions (apply a restrictive policy, stop instances, call a function); design such actions carefully so they do not take down production. Know the difference in your provider before relying on it.

```hcl
resource "aws_budgets_budget" "checkout_monthly" {
  name         = "checkout-monthly"
  budget_type  = "COST"
  limit_amount = "15000"
  limit_unit   = "USD"
  time_unit    = "MONTHLY"

  cost_filter {
    name   = "TagKeyValue"
    values = ["user:team$checkout"]
  }

  notification {
    comparison_operator        = "GREATER_THAN"
    threshold                  = 80
    threshold_type             = "PERCENTAGE"
    notification_type          = "FORECASTED"
    subscriber_email_addresses = ["checkout-leads@example.com"]
  }
}
```

**Responding to a cost anomaly** works like an incident (chapter 29), at lower urgency: confirm the spike in billing data, find the service, account, and resource; check recent deployments and configuration changes; contain it (scale down, stop the runaway job, lower log verbosity); then fix the cause and add a guardrail. Common causes: a logging storm, a forgotten load test, a retry loop, a data transfer pattern change, an autoscaler that did not scale back down, or leaked credentials used for crypto mining (a security incident, chapter 57).

## 7. The optimization order

Work in this order. Each step makes the next one more accurate.

| Step | Action | Why this order |
|---|---|---|
| 1. Remove waste | Delete abandoned resources with owner confirmation: idle VMs, unattached disks, old snapshots, unused IP addresses and load balancers | Pure savings, no trade-off |
| 2. Right-size | Match instance, database, and container sizes to measured demand plus headroom for failures | Do not commit to waste |
| 3. Improve architecture and efficiency | Caching, storage lifecycle, data locality, efficient code and queries, better instance families | Largest long-term gains, needs engineering time |
| 4. Schedule and scale | Stop non-production environments at night, autoscale with demand | Pays only for needed hours |
| 5. Optimize rates | Commitments and spot capacity for the remaining steady and flexible demand | Discounts on what is left |

Buying commitments first makes waste cheaper but locks it in. Rate optimization comes **after** usage optimization, though the two run continuously in a mature practice.

## 8. Usage optimization by area

### Compute

| Technique | Notes |
|---|---|
| Right-size from utilization data | Use CPU, memory, and latency over representative weeks; keep headroom for zone failure (chapter 31) |
| Newer and Arm-based instance families | Often better price-performance; test the workload first |
| Autoscaling | Scale with demand; set sensible minimums (chapter 53) |
| Schedules for non-production | Stop development and test environments outside working hours |
| Ephemeral environments | Preview environments with automatic expiry |
| Serverless for spiky, low-volume workloads | Pay per use, but compare at high steady volume (chapter 37) |

### Storage

| Technique | Notes |
|---|---|
| Lifecycle rules | Move old objects to cheaper classes, expire temporary data (chapter 47) |
| Choose the right disk type | Newer general-purpose disk types often let you buy IOPS separately from size |
| Clean up snapshots and images | Keep what the backup policy requires; delete the rest |
| Delete unattached volumes | Often left behind when instances are terminated |
| Watch request and retrieval charges | Archive classes are cheap to store but costly and slow to read |

### Network

| Cost source | What to do |
|---|---|
| Cross-zone traffic | Keep chatty services and their data in the same zone where reliability allows; use topology-aware routing (chapter 51) |
| Cross-region replication | Replicate only what DR and latency require |
| NAT gateway processing | Use private endpoints for cloud services (object storage, registries) to bypass NAT |
| Internet egress | CDN caching, compression, efficient formats |
| Load balancers | Consolidate idle load balancers; one shared ingress per cluster |

### Databases

Right-size instances, remove unused read replicas, use storage auto-scaling sensibly, check backup retention, fix expensive queries (chapter 32), and consider serverless or auto-pausing options for low-use databases. Database licenses can exceed infrastructure cost; check the license model.

### Observability

Telemetry can become one of the largest bills. Control **cardinality** (chapter 26), **retention**, **log volume** (no debug logging in production by default; drop noisy logs at the collector, chapter 27), and **trace sampling** (chapter 25). Put telemetry cost per team on the same reports as infrastructure.

### CI/CD

Cache dependencies and build layers, cancel superseded pipeline runs, right-size and autoscale runners, run expensive suites only when relevant files change, and expire old artifacts (chapter 13).

## 9. Rate optimization: commitments and spot

### Commitment discounts

| Provider | Commitment options |
|---|---|
| AWS | Savings Plans (Compute and EC2 Instance), Reserved Instances (for example RDS, ElastiCache, OpenSearch) |
| Azure | Reservations, Azure savings plan for compute |
| Google Cloud | Committed use discounts (resource-based and spend-based); sustained use discounts apply automatically to some machine types |

You commit to a level of spend or capacity for one or three years in exchange for a discount. Paid every hour **whether used or not**.

**How much to commit.** If commitment costs (1 − discount) of on-demand, the cheapest commitment level is the usage level that is **exceeded in (1 − discount) of the hours**. With a 30% discount, commit to the level your usage exceeds 70% of the time, not the average and never the peak.

```python
"""Find the commitment level that minimizes cost for a month of hourly usage.

A commitment is paid every hour whether used or not, at a discount; usage above it
is paid at the on-demand rate. Prices are normalized: on-demand = 1.0 per unit-hour.
"""
import random

random.seed(7)
DISCOUNT = 0.30                    # example: commitment price = 70% of on-demand
HOURS = 30 * 24

usage = []
for hour in range(HOURS):
    business_hours = 8 <= hour % 24 < 20
    base = 60 if business_hours else 25
    usage.append(base + random.randint(0, 20))


def monthly_cost(commit):
    return sum(commit * (1 - DISCOUNT) + max(0, u - commit) for u in usage)


on_demand = monthly_cost(0)
best = min(range(0, max(usage) + 1), key=monthly_cost)
rule = sorted(usage)[int(DISCOUNT * HOURS)]      # level exceeded in (1 - DISCOUNT) of hours

print(f"usage per hour: min {min(usage)}, max {max(usage)}, average {sum(usage) / HOURS:.1f}")
print(f"all on-demand:              {on_demand:,.0f}")
print(f"best commitment (search):   {best} units -> {monthly_cost(best):,.0f} "
      f"({1 - monthly_cost(best) / on_demand:.1%} saved)")
print(f"quantile rule (30th pct):   {rule} units -> {monthly_cost(rule):,.0f}")
print(f"commit at peak ({max(usage)} units): {monthly_cost(max(usage)):,.0f}  <- pays for idle commitment")
```

In this example the best commitment is 37 units, saving 17.7%, and the quantile rule finds the same level. Committing at the peak (80 units) costs **more** than paying on-demand for everything.

| Metric | Meaning | Watch for |
|---|---|---|
| Coverage | Share of eligible usage covered by commitments | Low coverage of steady usage leaves savings unclaimed |
| Utilization | Share of purchased commitment actually used | Below 100% means paying for nothing |
| Effective savings rate | Savings versus on-demand across all eligible usage | The single best summary number |

**Risks:** usage falls after a migration or architecture change, workloads move to another region or instance family, or a team leaves the cloud service. Prefer flexible commitment types, buy in **layers** over time instead of all at once, and coordinate with migration plans (chapter 42).

### Spot and preemptible capacity

Spare capacity at a large discount that the provider can reclaim with short notice (about two minutes on AWS, about 30 seconds on Azure and Google Cloud).

| Good fit | Poor fit |
|---|---|
| Stateless web tiers with enough on-demand base capacity | Single-instance databases |
| Batch jobs that checkpoint | Long jobs that cannot resume |
| CI runners, rendering, data processing | Anything with strict capacity guarantees |
| Kubernetes node pools with diversified instance types (chapter 53) | Workloads that need one specific instance type in one zone |

Handle the interruption notice (drain the node, checkpoint), **diversify** instance types and zones, and keep a reliable base on on-demand or committed capacity. Spot is not a free substitute for reliable capacity.

## 10. Cost in the engineering workflow

| Practice | How |
|---|---|
| Cost as a design requirement | Include a cost model in design documents and ADRs (chapter 35); the [cost model template](../../templates/cost-model.md) helps |
| Cost estimates in pull requests | Tools such as Infracost comment the cost difference of Terraform changes on pull requests |
| Guardrails as policy | Mandatory tags, allowed instance families and regions, maximum disk sizes in non-production (chapter 24) |
| Efficient defaults in the platform | Templates with right-sized requests, autoscaling, lifecycle rules, and sensible log levels (chapter 34) |
| Cost on team dashboards | Next to latency and errors, per service, with unit cost trends |
| Expiring resources | Time-to-live labels on experiments and preview environments, with automated cleanup |

### Safe cleanup automation

Deleting the wrong resource causes an outage or data loss. Automated cleanup needs:

1. A clear **scope**: only non-production accounts, or only resources with an expired time-to-live tag.
2. **Owner notification** with a grace period before action.
3. **Stop or snapshot before delete** where data may matter.
4. **Exclusions** for resources marked as retained, backups, and anything under legal hold.
5. A scoped identity for the automation and an **audit log** of every action.
6. A dry-run mode and a report of what would be deleted.

## 11. AI and data workload costs

| Cost driver | Controls |
|---|---|
| Tokens for hosted models | Choose the smallest model that meets quality; cache prompts and responses; limit context size; cap retries; set per-team quotas |
| GPU instances | Measure GPU utilization (not just allocation); batch requests; share GPUs where supported; scale to zero for idle endpoints (chapter 40) |
| Training and experiments | Checkpoint and use spot capacity; stop idle notebooks; track cost per experiment |
| Data platforms | Bytes scanned per query, partitioning and clustering, materialized results, warehouse auto-suspend (chapter 49) |
| Vector stores and embeddings | Re-embedding costs on model changes; index sizes and replicas |

Track a unit cost such as **cost per thousand requests** or **cost per resolved case** for AI features, including retries and failed calls.

## 12. Sustainability and carbon awareness

**Efficiency usually helps the climate, but cost and carbon are different measures.** A cheaper region may run on a more carbon-intensive grid; a discount does not reduce energy use. Do not claim a carbon reduction from a cost reduction alone.

### Measuring

The **Software Carbon Intensity (SCI)** specification from the Green Software Foundation (also published as ISO/IEC 21031) gives a rate, not a total:

```text
SCI = ((E × I) + M) per R

E = energy used by the software (kWh)
I = carbon intensity of that electricity (gCO2e per kWh), location-based
M = embodied emissions of the hardware, the share attributed to this software
R = the functional unit (per user, per request, per job)
```

| Concept | Meaning |
|---|---|
| Location-based emissions | Uses the actual grid intensity where the energy is consumed |
| Market-based emissions | Accounts for renewable energy purchases and contracts |
| Embodied emissions | Emissions from manufacturing hardware; longer hardware use and higher utilization spread them over more work |
| Provider tools | AWS Customer Carbon Footprint Tool, Azure emissions reporting, Google Cloud Carbon Footprint; each uses its own methodology and delay |
| Kepler | A CNCF project that estimates power use of Kubernetes pods from hardware counters and models |

### Reducing

- **Use less:** right-size, raise utilization, delete waste, reduce data movement and retention.
- **Carbon-aware scheduling:** shift flexible batch work to times or regions with cleaner electricity (time shifting and location shifting), when latency, data residency, and reliability allow.
- **Efficient hardware and code:** newer instance families, efficient algorithms and data formats.
- **Report honestly:** state the method, boundaries, and estimation uncertainty of any claim.

## 13. Running FinOps at scale (for senior engineers)

| Topic | Guidance |
|---|---|
| Operating model | A small central FinOps team for data, rates, and enablement; engineering teams own their usage and unit costs |
| KPIs | Allocated cost percentage, unit cost trends, effective savings rate, commitment utilization, forecast accuracy, waste percentage, time to act on anomalies |
| Commitment portfolio | Layered purchases, central management, clear rules for who benefits from discounts |
| Planning | Forecasts tied to product plans, launches, and migrations; reviewed monthly with finance |
| Incentives | Teams that save money should see the benefit (reinvestment), not just a smaller budget next year |
| Architecture reviews | Every significant design includes a cost model and unit cost target |
| Trade-off conversations | Present cost with reliability and speed: "this saves 8% but removes zone redundancy" is a business decision |
| Beyond cloud | Apply the same allocation and unit economics to SaaS, licenses, AI services, and data centers |

## 14. Troubleshooting guide

| Symptom | Likely cause | Fix |
|---|---|---|
| Large share of cost is unallocated | Missing or inconsistent tags; untaggable charges | Enforce tags at creation; account-per-team structure; shared-cost rules |
| Sudden daily cost spike | Logging storm, runaway job, retry loop, scaling that did not scale back, compromised credentials | Find the service and resource in billing data; check recent changes; contain; add an anomaly alert |
| Data transfer cost keeps rising | Cross-zone chatter, NAT traffic to cloud services, cross-region replication | Topology-aware routing, private endpoints, review replication scope |
| Commitment utilization below 100% | Usage moved, fell, or changed instance family | Use flexible commitments; buy in layers; check before migrations |
| Kubernetes cluster cost high while pods are small | Requests far above usage; poor bin-packing; idle nodes | Right-size requests; node autoscaling and consolidation (chapter 53) |
| Observability bill exceeds infrastructure | High-cardinality metrics, verbose logs, long retention, no sampling | Cardinality limits, log filtering at the collector, tiered retention, sampling |
| Costs dropped but reliability got worse | Cuts removed redundancy or headroom | Treat headroom and redundancy as requirements; review cuts against SLOs |
| Teams ignore cost reports | Data not trusted or not actionable | Explain allocation rules; show unit costs and specific recommendations per team |

## 15. Practice labs

### Lab 1: allocate costs and find unit cost (basic)

Run the allocation script in section 3. Then change the shared-cost rule from "proportional to direct spend" to "evenly between teams" and compare the results. Which rule is fairer for a cluster where checkout uses 80% of the nodes? Add a third team and a support-plan charge, and decide how to allocate each.

### Lab 2: commitment planning (basic)

Run the commitment script in section 9. Change the discount to 20% and 50% and note how the best commitment level moves. Then add a "migration" where usage drops by 40% after day 15; recalculate and explain why buying commitments in layers reduces risk.

### Lab 3: tag coverage report (intermediate)

Write a script or query that lists resources missing the mandatory tags in a test account or a billing export, grouped by service and account, with the total untagged cost. Turn it into a weekly report with an owner for each account.

### Lab 4: right-size from metrics (intermediate)

From Prometheus (chapter 26) or cloud monitoring, export two weeks of CPU and memory usage for three services. Compare usage with requests or instance sizes. Propose new sizes that keep headroom for losing one zone and for the p99 of usage, and estimate the savings.

### Lab 5: cost estimate in pull requests (intermediate)

Add a cost estimation step to a Terraform pipeline (for example Infracost) so that pull requests show the monthly cost difference. Test it with a change that adds a database replica and another that changes an instance type.

### Lab 6: Kubernetes cost allocation (advanced)

Install OpenCost in a test cluster with Prometheus. Label namespaces with `team`, deploy workloads with different requests, and compare allocated cost by namespace with and without idle cost. Then lower requests to match usage and observe how allocation and the number of nodes change.

### Lab 7: safe cleanup automation (advanced)

Write a cleanup job for a test account that finds unattached disks and stopped instances older than 14 days with an expired `ttl` tag. It must run in dry-run mode by default, notify owners, snapshot disks before deletion, skip anything tagged `retain=true`, and log every action.

### Lab 8: a FinOps operating model (senior)

Design the FinOps operating model for an organization with 30 engineering teams and three clouds: roles, allocation rules, KPIs, the monthly review, commitment ownership, anomaly response, and how savings are reinvested. Include how you would respond to "cut infrastructure cost by 30% next quarter".

## 16. Interview questions

<details><summary><b>1. (Basic) What is FinOps?</b></summary>

A practice where engineering, finance, and business teams share responsibility for technology spending: making costs visible and allocated, optimizing usage and rates, and making trade-offs between cost, speed, and quality based on business value. It is not only cost cutting.

</details>

<details><summary><b>2. (Basic) What is unit economics, and why use it?</b></summary>

Cost per unit of business value, such as cost per order or per active customer. It shows whether efficiency is improving as the business grows; total cost alone cannot distinguish healthy growth from waste.

</details>

<details><summary><b>3. (Basic) Why is a budget alert not a spending limit?</b></summary>

Most cloud budgets only send notifications; spending continues. Some providers support budget actions, but they must be configured deliberately, and automatic shutdowns can take down production. Know which you have.

</details>

<details><summary><b>4. (Intermediate) In what order would you optimize cloud costs?</b></summary>

Remove waste, right-size, improve architecture and efficiency, schedule and autoscale, then optimize rates with commitments and spot. Buying commitments first locks in waste at a discount.

</details>

<details><summary><b>5. (Intermediate) How do you decide how much to commit?</b></summary>

Commit to steady baseline usage after right-sizing. Mathematically, the cheapest level is the usage exceeded in (1 − discount) of the hours, so with a 30% discount, the level exceeded 70% of the time. Buy in layers, prefer flexible commitment types, and track utilization and coverage.

</details>

<details><summary><b>6. (Intermediate) How do you allocate Kubernetes costs?</b></summary>

Map node costs to pods by the larger of requests and usage, label namespaces and workloads with owners, report idle capacity separately (owned by the platform team or spread by a documented rule), and spread shared system costs. Tools like OpenCost automate this.

</details>

<details><summary><b>7. (Advanced) Where do hidden cloud costs usually come from?</b></summary>

Data transfer (cross-zone, cross-region, NAT processing, egress), observability (cardinality, log volume, retention), idle and forgotten resources, snapshots, managed database extras (replicas, backups, I/O), CI infrastructure, licenses, and AI usage such as tokens, retries, and idle GPUs.

</details>

<details><summary><b>8. (Advanced) When is spot capacity a good idea?</b></summary>

For interruption-tolerant work: stateless tiers with an on-demand base, checkpointing batch jobs, CI runners, and diversified Kubernetes node pools. Handle interruption notices, diversify instance types and zones, and never use it as the only capacity for critical stateful services.

</details>

<details><summary><b>9. (Advanced) Does reducing cost reduce carbon emissions?</b></summary>

Often but not always. Using less hardware and energy helps both, but discounts reduce cost without reducing energy, and a cheaper region may have a more carbon-intensive grid. Measure carbon separately (for example with SCI), state the methodology, and do not claim reductions from cost savings alone.

</details>

<details><summary><b>10. (Senior) "Cut infrastructure cost by 30% next quarter." How do you respond?</b></summary>

Establish the baseline and allocation, owners, unit economics, and reliability constraints. Find the largest cost drivers, then propose ranked changes with expected savings, effort, risk, validation, and rollback: waste removal, right-sizing, architecture fixes, schedules, then commitments. Show which cuts would affect SLOs or delivery so leaders can decide with the trade-offs visible, and track realized savings.

</details>

<details><summary><b>11. (Senior) How do you build a cost-aware engineering culture without blame?</b></summary>

Give teams trustworthy, timely data for their own services and unit costs, explain allocation rules, build efficient defaults into the platform, add cost to design reviews and pull requests, celebrate improvements, and let teams reinvest savings. Treat cost anomalies like incidents: learn and add guardrails, without blaming individuals.

</details>

## 17. Cheat sheet

| Task | Remember |
|---|---|
| Report costs | Use effective (amortized) cost; separate tax, credits, and purchases |
| Allocate | Accounts per team, then tags, then shared-cost rules; report unallocated percentage |
| Measure efficiency | Unit cost per business unit, trended |
| Optimize | Waste → right-size → architecture → schedules → rates |
| Commit | Steady baseline only; level exceeded (1 − discount) of the time; buy in layers |
| Spot | Interruption-tolerant, diversified, with an on-demand base |
| Kubernetes | Charge max(requests, usage); show idle; label namespaces |
| Anomalies | Find the resource, check changes, contain, fix, add a guardrail |
| Carbon | SCI = ((E × I) + M) per R; cost savings are not carbon savings |

| Hidden cost | Quick check |
|---|---|
| Cross-zone traffic | Billing data by usage type; service-to-service traffic maps |
| NAT gateways | Traffic to cloud services that could use private endpoints |
| Logs and metrics | Volume per service, cardinality, retention |
| Snapshots and disks | Unattached volumes, snapshots older than policy |
| Idle environments | Non-production running at night and weekends |

## References

- [FinOps Framework](https://www.finops.org/framework/)
- [FinOps Framework phases](https://www.finops.org/framework/lifecycle/)
- [FOCUS specification](https://focus.finops.org/focus-specification/)
- [FinOps unit economics capability](https://www.finops.org/framework/capabilities/unit-economics/)
- [AWS Well-Architected Framework: cost optimization pillar](https://docs.aws.amazon.com/wellarchitected/latest/cost-optimization-pillar/welcome.html)
- [Microsoft: FinOps Framework overview](https://learn.microsoft.com/en-us/cloud-computing/finops/framework/finops-framework)
- [Google Cloud Well-Architected Framework: cost optimization pillar](https://docs.cloud.google.com/architecture/framework/cost-optimization)
- [OpenCost](https://opencost.io/docs/)
- [Software Carbon Intensity specification](https://sci.greensoftware.foundation/)
- [Green Software Foundation: carbon-aware software](https://learn.greensoftware.foundation/carbon-awareness/)
- [Kepler](https://sustainable-computing.io/)
- [Infracost](https://www.infracost.io/docs/)

---

[Index](../../README.md) · [← 35 System design](../35-system-design-architecture/README.md) · [37 Serverless →](../37-serverless-event-driven/README.md)

*Last reviewed 2026-12-04. Version-specific details: see [current guidance](../../about/CURRENT-STATUS.md).*
