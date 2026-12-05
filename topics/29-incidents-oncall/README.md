# 29 · Incident response, on-call, and postmortems

[Index](../../README.md) · [← 28 SLOs and error budgets](../28-sre-slos-error-budgets/README.md) · [30 Resilience and DR →](../30-resilience-disaster-recovery/README.md)

> **In short:** When production breaks, a calm, practiced response limits the damage, and good reviews make the same failure less likely. This chapter teaches what counts as an incident and how severities work, incident roles, the first minutes of response, mitigation before root cause, communication, coordination and handoffs, verifying recovery, sustainable on-call, runbooks, blameless postmortems with useful actions, practice drills, and running an incident management program.

**Before you start:** Monitoring and alerting basics (chapters 26 and 28). No special tools are needed; the labs use a text editor, Python, and the sample service.  
**Related topics:** [01 DevOps culture](../01-devops-culture/README.md) · [26 Prometheus and Grafana](../26-prometheus-grafana/README.md) · [28 SLOs and error budgets](../28-sre-slos-error-budgets/README.md) · [30 Resilience and DR](../30-resilience-disaster-recovery/README.md) · [44 Troubleshooting method](../44-troubleshooting-method/README.md) · [57 Security operations](../57-security-operations-incident-response/README.md)

**Who needs this chapter:**

| Role | Priority | What to focus on |
|---|---|---|
| DevOps engineer | Core | Being on call for what you build |
| SRE | Core | Leading incidents, communication, and postmortems |
| Platform engineer | Core | On-call for shared platforms with many customers |

## Contents

- [1. What an incident is](#1-what-an-incident-is)
- [2. Severity levels](#2-severity-levels)
- [3. Incident roles](#3-incident-roles)
- [4. The first minutes](#4-the-first-minutes)
- [5. Mitigate first, find the root cause later](#5-mitigate-first-find-the-root-cause-later)
- [6. Communication](#6-communication)
- [7. Coordination during the incident](#7-coordination-during-the-incident)
- [8. Resolving and closing](#8-resolving-and-closing)
- [9. On-call](#9-on-call)
- [10. Runbooks](#10-runbooks)
- [11. Postmortems](#11-postmortems)
- [12. Practicing](#12-practicing)
- [13. Security incidents and outside obligations](#13-security-incidents-and-outside-obligations)
- [14. Running an incident program (for senior engineers)](#14-running-an-incident-program-for-senior-engineers)
- [15. Troubleshooting the response (anti-patterns)](#15-troubleshooting-the-response-anti-patterns)
- [16. Practice labs](#16-practice-labs)
- [17. Interview questions](#17-interview-questions)
- [18. Cheat sheet](#18-cheat-sheet)
- [References](#references)

---

**How to read this chapter.** Sections 1–2 define incidents and severities. Sections 3–8 walk through a response in order: roles, the first minutes, mitigation, communication, coordination, and closing. Sections 9–10 cover on-call and runbooks. Sections 11–12 cover postmortems and practice. Section 13 covers security incidents and outside obligations. Section 14 is for senior engineers running an incident program. Sections 15–18 are for practice.

## 1. What an incident is

**An incident** is an unplanned event that harms (or seriously threatens) users or the business and needs a **coordinated** response: checkout failing, data being lost, a security breach, a dependency outage affecting customers.

| Term | Meaning |
|---|---|
| Alert | An automated signal that something may be wrong |
| Incident | A situation that needs coordinated response now |
| Problem | The underlying cause of one or more incidents, handled after recovery |
| Near miss | Something that almost caused an incident; worth reviewing too |

**Declare early.** Declaring is cheap: it opens a channel, assigns roles, and starts the clock. Waiting until you are sure costs response time. If you are unsure, declare at a low severity and adjust.

### The lifecycle

```mermaid
flowchart LR
  D[Detect: alert, customer report, colleague] --> T[Triage: impact and urgency]
  T --> X[Declare: severity, channel, commander]
  X --> M[Mitigate: stop the user impact]
  M --> R[Resolve: verify recovery for users]
  R --> P[Review: postmortem and actions]
  P --> L[Learn: fixes, better detection, practice]
```

**Useful timestamps:** when the impact started, when it was detected, when the incident was declared, when it was mitigated, and when it was resolved. The gaps (time to detect, time to mitigate) show where to improve. Averages such as "mean time to recovery" across very different incidents can mislead; look at individual incidents and distributions.

## 2. Severity levels

Severity reflects **impact and urgency**, not who noticed or how embarrassed anyone is.

| Severity | Typical meaning | Example | Expected response |
|---|---|---|---|
| SEV1 (critical) | Major user or business impact; core function down; data loss or security breach | Checkout failing for most users | Page immediately; commander assigned; updates every 15–30 minutes; executives informed |
| SEV2 (major) | Significant degradation or impact on a subset of users | One region slow; a major feature broken | Page; commander; regular updates |
| SEV3 (minor) | Limited impact, workaround exists | An internal tool is down; a minor feature degraded | Handled in working hours by the owning team |
| SEV4 (low) | No user impact yet; risk to watch | A certificate expiring in 10 days | A ticket |

Write the definitions down with concrete examples for your products, so people do not argue about severity during an incident. Severity can change as you learn more; say so in the channel when it does.

## 3. Incident roles

Borrowed from emergency services' incident command systems: one person coordinates, others do the hands-on work.

| Role | Responsibilities | Not their job |
|---|---|---|
| **Incident commander (IC)** | Owns the response: sets priorities, assigns tasks, makes decisions when needed, keeps the timeline of decisions, decides when it is over | Debugging. The IC stays above the details |
| **Operations or technical lead** | Directs the technical investigation and mitigation; coordinates responders | Talking to customers and executives |
| **Communications lead** | Writes internal updates, status page posts, and messages to stakeholders on a schedule | Making technical decisions |
| **Scribe** | Records the timeline: what was observed, decided, and done, with timestamps | (Often combined with another role in small incidents) |
| **Subject-matter experts** | Investigate and act on their systems when asked | Making changes without telling the operations lead |

Small incidents may combine roles in one or two people; large ones need all of them. **Hand off command explicitly** ("I am handing incident command to Ana; Ana, please confirm"), and announce it in the channel.

## 4. The first minutes

```text
1. Acknowledge the page. Say in the team channel that you are looking.
2. Confirm the symptom: is it real, who is affected, since when, getting worse or better?
3. Decide: is this an incident? Declare it with a severity, open the incident channel or call.
4. Assign roles (at least: commander and technical lead). State the next update time.
5. Check what changed: deployments, feature flags, configuration, infrastructure, traffic, dependencies.
6. Choose a first mitigation, predict its effect, announce it, apply it, and watch the result.
```

**The best first question is "what changed?"** Most incidents follow a change: a deployment, a configuration edit, a feature-flag flip, a certificate expiry, a traffic spike, a dependency's change. Deployment and change annotations on dashboards (chapter 26) make this fast.

## 5. Mitigate first, find the root cause later

The priority is to **stop user impact**. Understanding exactly why can wait until users are safe; a reversible rollback is often right before the mechanism is known.

| Mitigation | When | Watch out for |
|---|---|---|
| **Roll back** the last change | Impact started after a deploy or config change | Database migrations that cannot be reversed (chapter 14) |
| Turn off a feature flag | The failing path is behind a flag | Flags that other features depend on |
| Shift traffic (another region, zone, or version) | Failure is localized | Capacity in the target; data consistency |
| Scale out | Saturation from load | Dependencies (databases) may be the real bottleneck |
| Shed load, rate limit, block abusive traffic | Overload or attack | Shedding the wrong traffic (prioritize important requests) |
| Fail over a database or service | The primary is broken | Replication lag and data loss (chapters 30 and 32) |
| Drain or replace bad nodes | One host or zone misbehaves | Remaining capacity |
| Restart | A process is stuck or leaking | Destroys evidence; may cause a thundering herd; repeated restarts hide the cause |

**Good decisions under uncertainty:**
- Prefer **reversible** actions; know how to undo each one.
- **Predict** the effect before acting ("if it is the deploy, errors should drop within 5 minutes of rollback"), then check whether it happened.
- Change **one thing at a time**, and announce every change in the channel with a timestamp. Several simultaneous changes destroy the evidence of what worked.
- **Timebox** investigations: if a hypothesis is not confirmed in 15 minutes, step back.
- **Preserve evidence** when it is cheap: capture logs, take a heap or thread dump, snapshot a disk, before restarting or deleting.

## 6. Communication

### Who needs what

| Audience | Wants | Channel |
|---|---|---|
| Responders | Facts, hypotheses, who is doing what | Incident channel or call |
| Internal stakeholders (support, leadership, other teams) | Impact, what is being done, when the next update comes | Stakeholder channel, email |
| Customers | Whether they are affected, what to do, when it will be fixed (only if known) | Status page, support responses |

### What a good update looks like

```text
[SEV1] Checkout errors - update 3 - 10:45 UTC
Impact: About 30% of checkout attempts in the EU region are failing since 10:12 UTC.
Current action: We rolled back the 10:05 release at 10:38; error rates are falling.
Uncertainty: The cause is not confirmed yet.
Next update: 11:00 UTC, or earlier if the situation changes.
```

**Rules:** state what is known and what is not; never speculate about causes in public; do not promise a recovery time you cannot back up; keep the update rhythm even when nothing changed ("no change, still working on X"). A communications owner protects responders from constant "any news?" interruptions.

**Status page wording for customers:** plain language, impact-first, no internal host names or blame on vendors: "Some customers may be unable to complete purchases. We are working on a fix and will update by 11:00 UTC."

## 7. Coordination during the incident

- **One channel, one timeline.** Everything important goes into the incident channel with timestamps (UTC): observations, decisions, actions. Incident bots can create the channel, invite roles, pin dashboards, and record the timeline automatically.
- **Avoid too many responders.** Twenty people in a call slows everything. The IC invites who is needed and releases people when done.
- **Track work explicitly**: "Ben is checking the database; Chen is preparing a rollback; next check-in in 10 minutes."
- **Manage fatigue.** Long incidents need shift changes. Hand off with a written summary: current state, hypotheses ruled in and out, actions in progress, risks, and next steps.
- **Escalate early** when you need another team or a vendor; open the vendor support case with the right severity and evidence.

## 8. Resolving and closing

1. **Verify recovery from the user's point of view**: the SLI is back to normal, synthetic checks pass, support tickets stop.
2. **Watch** for recurrence for a while before standing everyone down.
3. **List temporary mitigations** (disabled features, manual scaling, silenced alerts, traffic shifts), each with an owner and an expiry, so they do not become hidden debt.
4. **Post a final update** internally and on the status page.
5. **Schedule the postmortem** and collect evidence (timeline, graphs, logs) while memories are fresh.

## 9. On-call

### Designing a rotation

| Topic | Guidance |
|---|---|
| Coverage | Primary and secondary responders; an escalation path to the team lead and other teams |
| Team size | A 24/7 rotation needs enough people for rest (often six to eight per rotation); follow-the-sun across time zones avoids night pages |
| Shift length | One week is common; avoid back-to-back shifts |
| Response expectations | Written per severity (for example acknowledge SEV1 within 5 minutes) |
| Compensation | Paid on-call and time off after night pages; a sign of whether the organization values the work |
| Training | Shadowing, reverse shadowing (the newcomer leads with support), "wheel of misfortune" role-plays |

### Paging hygiene

**Every page must be actionable, urgent, and real.** A page that needs no action trains people to ignore pages.

- Every alert that pages has a **runbook**, a dashboard link, and an owner.
- Review pages **weekly**: for each, was it real? Was it actionable? Could it be a ticket? Could the cause be fixed?
- Track on-call load: pages per shift, night pages, share of non-actionable pages, time spent on interrupts. A common target is no more than a couple of incidents per shift.
- Prefer SLO burn-rate alerts (chapter 28) over many cause-based alerts.

### Handoffs

A good on-call handoff covers: active and recent incidents, risky changes in flight, degraded dependencies, **active silences and when they expire**, temporary mitigations, and open follow-ups. Silences that expire silently, or never expire, are both dangerous.

### Escalation policies

| Step | After | Who |
|---|---|---|
| 1 | Immediately | Primary on-call |
| 2 | 10 minutes without acknowledgment | Secondary on-call |
| 3 | 20 minutes | Team lead or engineering manager |
| 4 | SEV1 declared | Incident commander rotation and leadership notification |

Test escalation regularly: what happens if the primary's phone is dead?

## 10. Runbooks

**A good runbook** turns an alert into the first useful actions, for someone woken at 3 a.m.:

```text
Runbook: CheckoutErrorBudgetBurnFast

What it means:  Checkout is failing for many users; 2% of the monthly error budget burned in an hour.
Impact:         Customers cannot buy. Usually SEV1 or SEV2.
First checks:
  1. Dashboard: "Checkout overview" -> which status codes, regions, versions?
  2. Recent changes: deployments in the last hour (deploy annotations), feature flags, config.
  3. Dependencies: payment provider status page, database latency panel.
Mitigations:
  - If a deploy preceded it: roll back with `kubectl argo rollouts undo shop-api -n shop` (safe; no schema changes in this service).
  - If the payment provider is down: enable the "queue payments" flag (orders are completed later).
Escalate:       Payments team (#payments-oncall) for provider issues; database on-call for DB errors.
Verify:         Error ratio below 0.1% for 15 minutes on the dashboard; synthetic checkout passing.
```

Keep runbooks next to the alert (a link in the alert annotation), test them in drills, and update them after every incident in which they were wrong or missing. Turn repeated runbook steps into scripts and then into automation. The repository's [incident response runbook](../../runbooks/incident-response.md) is a starting template.

## 11. Postmortems

### When to write one

After every SEV1 and SEV2, any incident that burned a large part of an error budget, any data loss or security incident, and interesting near misses. Hold the review within a few days.

### Blameless does not mean without accountability

A **blameless** postmortem assumes people acted reasonably given what they knew at the time. It asks **why the system allowed** the mistake and why safeguards did not limit the damage. "Human error" is where the investigation starts, not where it ends: if one typed command could take down production, the design of that command, its permissions, and its review process are the problem. People who fear blame hide information, and the organization stops learning.

### Structure

| Section | Content |
|---|---|
| Summary | Two or three sentences: what happened, impact, duration |
| Impact | Users affected, failed requests, money, SLO budget used, data affected |
| Timeline | Timestamped facts from detection to resolution (UTC) |
| Detection | How and when we found out; could we have found out sooner? |
| Response | What helped and what slowed us down |
| Contributing factors | The conditions that together made the incident possible (usually several, not one "root cause") |
| What went well, where we got lucky | Strengths to keep; luck to replace with design |
| Action items | Specific, owned, prioritized, with a due date and a way to verify |

Use the [postmortem template](../../templates/postmortem.md).

### Analysis techniques

- **Contributing factors** rather than a single root cause: complex failures usually need several conditions at once (the "Swiss cheese" model: holes in several layers line up).
- **"How" questions** ("How did the change reach production without the test catching it?") instead of "why did you…", which sounds like blame.
- **Five whys** can help as a prompt, but it tends to follow one chain to one cause; check for other contributing factors.
- **Look at the safeguards**: which detection, review, rollout, or limit should have caught or contained this, and why did it not?

### Action items that work

| Weak | Strong |
|---|---|
| "Be more careful with config changes" | "Validate the routing config schema in CI; reject unknown keys (owner: Ana, due: 2026-12-15)" |
| "Improve monitoring" | "Add a burn-rate alert for the export job's freshness SLO, with a runbook" |
| "Fix the bug" | "Add a regression test for empty carts and the null-price case; fix the parser" |
| "Train the team" | "Run a game day on database failover with the payments team by January" |

Group actions by **prevent**, **detect faster**, and **mitigate faster**; include at least one improvement to detection or response, not only a code fix. Limit the list to what will actually be done, track completion, and check later whether the actions reduced recurrence or response time.

### Sharing the learning

Publish postmortems widely (internally), discuss interesting ones in a regular review meeting, keep a searchable incident archive, and look for **themes across incidents** (the same dependency, the same kind of change), which point to the investments that matter most.

## 12. Practicing

| Practice | What it is |
|---|---|
| Tabletop exercise | Talk through a scenario with injected events; no systems touched ([Project 6](../../projects/06-slo-incident/README.md) has a 30-minute version) |
| Wheel of misfortune | A facilitator replays a past incident; a responder "debugs" it by asking for data |
| Game day | Real failures injected into staging or production in a controlled way (chapter 30) |
| Incident commander training | Practice running incidents, handoffs, and communication |

Practice the rare things: regional failover, restoring from backup, the incident commander being unreachable, the chat tool being down.

## 13. Security incidents and outside obligations

Security incidents (chapter 57) follow the same coordination ideas but differ:
- **Preserve evidence** more carefully (do not wipe or rebuild before forensic capture when it matters).
- **Need-to-know communication**: the attacker may be watching normal channels; use a separate, restricted channel.
- **Legal, privacy, and compliance** people join early; there may be **notification deadlines** (for example, personal data breach notification under GDPR within 72 hours of becoming aware, and incident reporting rules for EU financial entities under DORA). Know your obligations before an incident.

An operational incident can turn into a security incident (an outage caused by an attacker, or data exposed by a bug). Re-classify as soon as you suspect it.

**Third-party incidents** (your cloud provider or payment processor is down): watch their status pages, open a support case, communicate the impact to your users honestly, and activate your own mitigations (fallbacks, queues, failover).

## 14. Running an incident program (for senior engineers)

| Topic | Guidance |
|---|---|
| Policy | Written severity definitions, declaration criteria, roles, update cadences, and postmortem requirements |
| Incident commanders | A trained IC rotation for SEV1/SEV2 across teams, with shadowing and practice |
| Tooling | Paging and escalation (PagerDuty, incident.io, Rootly, FireHydrant, Jira Service Management, Grafana IRM, and others), automatic incident channels, timelines, status page integration |
| Metrics | Incidents by severity and service, time to detect and mitigate, customer impact, postmortem completion, action completion, repeat incidents, on-call load |
| Learning | A regular incident review forum; cross-incident theme analysis feeding the reliability roadmap |
| Culture | Leaders model blamelessness; nobody is punished for declaring incidents or reporting their own mistakes |
| Obligations | Regulatory reporting procedures, customer contract terms (SLAs and notifications), vendor escalation paths |
| Sustainability | On-call load reviews with management; headcount and engineering time tied to the response commitments promised |

## 15. Troubleshooting the response (anti-patterns)

| Symptom | Likely cause | Fix |
|---|---|---|
| Everyone debugs, nobody coordinates | No incident commander | Assign an IC in the first minutes, even for small incidents |
| Many people make changes at once | No technical lead or change announcements | Announce every change in the channel; one change at a time |
| Long debugging while users suffer | Root-cause hunting before mitigation | Mitigate first (roll back, shift traffic, disable the feature) |
| The problem returns after a restart | Symptom treated, cause untouched; evidence lost | Capture evidence first; find what changed |
| Stakeholders flood responders with questions | No communications role or update cadence | Assign communications; publish next-update times |
| Premature "all clear" followed by recurrence | Recovery not verified from the user side | Check SLIs and synthetic checks; watch before closing |
| Postmortems blame individuals | Culture or template focused on who | Blameless facilitation; questions about systems and safeguards |
| The same incident keeps happening | Action items not done or not effective | Track actions to completion; review recurrence |
| On-call burnout and attrition | Noisy alerts, too few people, unpaid nights | Paging hygiene, larger rotations, compensation, follow-the-sun |

## 16. Practice labs

### Lab 1: classify severities (basic)

For your product (or a fictional online shop), write SEV1–SEV4 definitions with two concrete examples each. Then classify: the admin panel is down; search is 3× slower for everyone; 2% of payments fail; a TLS certificate expires tomorrow; an engineer accidentally deleted a staging database; one customer reports seeing another customer's order.

### Lab 2: a 30-minute tabletop (basic)

Run the tabletop in [Project 6](../../projects/06-slo-incident/README.md) with three roles (commander, technical lead, communications); one person can play all roles by writing each perspective. Record a timeline, decisions, and updates. Afterward, list what slowed you down.

### Lab 3: write the updates (intermediate)

Scenario: 10:12 UTC, checkout errors rise to 30% in the EU after a 10:05 release; 10:38 rollback; 11:02 errors back to normal; 11:20 a backlog of delayed orders is still processing. Write three internal updates, two status page posts, and the final all-clear, following section 6.

### Lab 4: a runbook for the sample service (intermediate)

Write a runbook for an alert on the sample service's `/work` error ratio, using the format in section 10. Test it: run the service with `FAIL_EVERY=5`, follow the runbook exactly, and fix every step that was unclear, wrong, or missing.

### Lab 5: write a postmortem (intermediate)

Using the scenario from Lab 3 (add details: the release changed a timeout from 30 seconds to 3 seconds; the payment provider's p99 is 4 seconds; the canary stage was skipped "to save time"), write a blameless postmortem with the template: impact, timeline, detection, contributing factors, what went well, where you got lucky, and five strong action items.

### Lab 6: measure on-call health (advanced)

Save this page export as `pages.csv` and review it with the script:

```text
timestamp,alert,service,actionable
2026-11-02T03:12:00Z,DiskAlmostFull,db,yes
2026-11-02T03:40:00Z,DiskAlmostFull,db,no
2026-11-03T14:05:00Z,CheckoutErrorBudgetBurnFast,shop,yes
2026-11-04T23:30:00Z,HighCPU,batch,no
2026-11-05T00:10:00Z,HighCPU,batch,no
2026-11-06T01:15:00Z,HighCPU,batch,no
2026-11-07T10:00:00Z,CertificateExpiringSoon,edge,yes
2026-11-09T02:20:00Z,HighCPU,batch,no
2026-11-10T16:45:00Z,CheckoutErrorBudgetBurnMedium,shop,yes
2026-11-12T04:05:00Z,PodCrashLooping,search,yes
2026-11-12T04:35:00Z,PodCrashLooping,search,no
2026-11-13T22:50:00Z,HighCPU,batch,no
```

```python
"""Review on-call load from a page export: volume, night pages, noise, and the worst offenders."""
import csv
from collections import Counter
from datetime import datetime

with open("pages.csv", newline="") as f:
    pages = list(csv.DictReader(f))

def is_night(ts):                       # 22:00-07:00 in the responders' time zone (UTC here for simplicity)
    hour = datetime.fromisoformat(ts.replace("Z", "+00:00")).hour
    return hour >= 22 or hour < 7

weeks = {datetime.fromisoformat(p["timestamp"].replace("Z", "+00:00")).isocalendar()[1] for p in pages}
night = [p for p in pages if is_night(p["timestamp"])]
noise = [p for p in pages if p["actionable"] == "no"]

print(f"pages: {len(pages)} over {len(weeks)} weeks ({len(pages) / len(weeks):.1f} per week)")
print(f"night pages: {len(night)} ({len(night) / len(pages):.0%})")
print(f"not actionable: {len(noise)} ({len(noise) / len(pages):.0%})")
print("\nnoisiest alerts (not actionable):")
for alert, count in Counter(p["alert"] for p in noise).most_common(3):
    print(f"  {alert:32} {count}")
```

Expected: 6 pages per week, 75% at night, 58% not actionable, with `HighCPU` on the batch service the worst offender. Propose a change for each noisy alert (delete it, turn it into a ticket, fix the cause, or replace it with an SLO alert) and estimate the new numbers.

### Lab 7: wheel of misfortune (advanced)

With a colleague, replay a past incident (or the Lab 5 scenario): the facilitator knows what happened and answers questions with data ("the error graph shows…"); the responder must ask for evidence, form hypotheses, and choose mitigations. Swap roles. Note which questions found the answer fastest.

### Lab 8: design an incident program (senior)

For an organization of 300 engineers with 40 services, write the incident policy: severities with examples, roles and IC rotation, tooling, communication cadences and templates, postmortem requirements and review forum, metrics, on-call standards (load, compensation, rotation size), and regulatory and customer obligations. Include how you would introduce it without overwhelming teams.

## 17. Interview questions

<details><summary><b>1. (Basic) What is the difference between an alert, an incident, and a problem?</b></summary>

An alert is an automated signal that something may be wrong. An incident is a situation that harms users or the business and needs coordinated response now. A problem is the underlying cause of one or more incidents, addressed after recovery.

</details>

<details><summary><b>2. (Basic) What does an incident commander do?</b></summary>

Coordinates the response: sets priorities, assigns roles and tasks, makes decisions when needed, keeps the decision timeline, manages communication cadence, and decides when the incident is over. The commander does not debug; they keep the overall picture.

</details>

<details><summary><b>3. (Basic) Why mitigate before finding the root cause?</b></summary>

Users are suffering now. A reversible mitigation (rollback, feature flag, traffic shift) often restores service before the exact mechanism is understood, and investigation can continue afterward with less pressure, provided evidence is preserved.

</details>

<details><summary><b>4. (Intermediate) What makes a good incident update?</b></summary>

Impact in user terms, what is being done, what is still uncertain, and the time of the next update, without speculation about causes or unsupported recovery estimates. Updates arrive on a predictable rhythm, even when nothing has changed.

</details>

<details><summary><b>5. (Intermediate) What does blameless mean in a postmortem?</b></summary>

Assuming people acted reasonably with the information they had, and asking why the system made the error possible and why safeguards did not contain it. It is not a lack of accountability; it creates the safety people need to share what really happened, which is how the organization learns.

</details>

<details><summary><b>6. (Intermediate) What makes a good action item?</b></summary>

Specific, owned, prioritized, with a due date and a verifiable completion criterion, addressing prevention, detection, or mitigation. "Be more careful" is not an action; "reject invalid routing configs in CI" is.

</details>

<details><summary><b>7. (Intermediate) How do you keep on-call sustainable?</b></summary>

Only actionable, urgent pages, each with a runbook; weekly review of pages; SLO-based alerting; enough people per rotation and follow-the-sun where possible; compensation and rest after night pages; training; and management attention to on-call load metrics.

</details>

<details><summary><b>8. (Advanced) Repeated restarts "fixed" an issue three times this week. What do you do?</b></summary>

Treat it as an unresolved problem: capture evidence (logs, dumps, metrics) before the next restart, look at what changed when it began, check for leaks, saturation, or dependency issues, add monitoring for the precursor, and plan a real fix. Restarts hide the cause and can create load spikes on dependencies.

</details>

<details><summary><b>9. (Advanced) How do you handle an incident caused by a third-party provider?</b></summary>

Confirm it with evidence and their status page, open a support case with the right severity, activate your own mitigations (fallbacks, queues, failover, feature degradation), communicate impact honestly to your users without blaming, and review afterward how to reduce dependence or impact.

</details>

<details><summary><b>10. (Advanced) How is a security incident handled differently?</b></summary>

Evidence preservation and forensics matter more, communication is restricted to need-to-know channels in case the attacker is watching, legal and privacy teams join early, regulatory notification deadlines may apply, and containment must avoid tipping off the attacker before scope is understood.

</details>

<details><summary><b>11. (Advanced) Tell me about a major incident you handled.</b></summary>

Structure the answer: context and impact, your specific role, the evidence you saw, the decisions and trade-offs you made, the outcome, and what changed afterward (actions and learning). Be honest about mistakes and uncertainty. If you lack production experience, describe a clearly labeled lab or exercise; never invent one.

</details>

<details><summary><b>12. (Senior) How would you measure and improve incident management across an organization?</b></summary>

Track incidents by severity and service, time to detect and mitigate, customer impact, postmortem and action completion, repeat incidents, and on-call load. Improve through IC training, better detection (SLO alerts), safer releases, cross-incident theme analysis feeding the roadmap, and leadership support for blameless culture.

</details>

## 18. Cheat sheet

| First five minutes | |
|---|---|
| 1 | Acknowledge and confirm the symptom and impact |
| 2 | Declare with a severity; open the channel |
| 3 | Assign commander and technical lead; set the next update time |
| 4 | Ask "what changed?" |
| 5 | Apply a reversible mitigation, announced, with a predicted effect |

| Update template | |
|---|---|
| Impact | Who is affected, since when |
| Action | What is being done now |
| Uncertainty | What is not known yet |
| Next update | A specific time |

| Postmortem sections | Summary, impact, timeline, detection, response, contributing factors, went well, got lucky, actions |
|---|---|

| Remember | Detail |
|---|---|
| Declare early | Cheap to declare, expensive to wait |
| One change at a time | Announced in the channel with a timestamp |
| Evidence | Capture before restarting |
| Close carefully | Verify with user-facing signals; list temporary mitigations |
| Pages | Actionable, urgent, real, with a runbook |
| Blameless | Systems and safeguards, not people |

## References

- [Google SRE book: managing incidents](https://sre.google/sre-book/managing-incidents/)
- [Google SRE book: postmortem culture](https://sre.google/sre-book/postmortem-culture/)
- [Google SRE book: being on-call](https://sre.google/sre-book/being-on-call/)
- [SRE workbook: incident response](https://sre.google/workbook/incident-response/)
- [SRE workbook: on-call](https://sre.google/workbook/on-call/)
- [SRE workbook: postmortem culture](https://sre.google/workbook/postmortem-culture/)
- [PagerDuty incident response documentation](https://response.pagerduty.com/)
- [Atlassian incident management handbook](https://www.atlassian.com/incident-management/handbook)
- [NIST SP 800-61 Rev. 3: incident response recommendations](https://csrc.nist.gov/pubs/sp/800/61/r3/final)
- [Learning from Incidents community](https://www.learningfromincidents.io/)

---

[Index](../../README.md) · [← 28 SLOs and error budgets](../28-sre-slos-error-budgets/README.md) · [30 Resilience and DR →](../30-resilience-disaster-recovery/README.md)

*Last reviewed 2026-12-04. Version-specific details: see [current guidance](../../about/CURRENT-STATUS.md).*
