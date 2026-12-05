# 01 · DevOps, delivery systems, and engineering culture

[Index](../../README.md) · [02 Linux →](../02-linux-operating-systems/README.md)

> **In short:** DevOps is a way of working that lets a team change software quickly and safely: small changes, automation, shared ownership, and fast feedback from production. This chapter explains the ideas, how to measure delivery, how teams and culture affect it, and how to improve it.

**Before you start:** None. Basic familiarity with how software is built and released helps.  
**Related topics:** [11 CI/CD design](../11-ci-cd-design/README.md) · [14 Release engineering](../14-release-engineering/README.md) · [28 SLOs and error budgets](../28-sre-slos-error-budgets/README.md) · [29 Incidents and on-call](../29-incidents-oncall/README.md) · [34 Platform engineering](../34-platform-engineering/README.md) · [43 Principal engineering](../43-principal-engineering/README.md) · [45 Developer experience](../45-developer-experience/README.md)

**Who needs this chapter:**

| Role | Priority | What to focus on |
|---|---|---|
| DevOps engineer | Core | Delivery flow, DORA metrics, small batches, and team habits |
| SRE | Core | Toil, ownership, blameless culture, and balancing speed with reliability |
| Platform engineer | Core | Team Topologies, cognitive load, and the platform as a product |

## Contents

- [1. What DevOps is (and is not)](#1-what-devops-is-and-is-not)
- [2. Why DevOps appeared: a short history](#2-why-devops-appeared-a-short-history)
- [3. The core ideas: CALMS and the Three Ways](#3-the-core-ideas-calms-and-the-three-ways)
- [4. Following a change from idea to production](#4-following-a-change-from-idea-to-production)
- [5. CI, continuous delivery, and continuous deployment](#5-ci-continuous-delivery-and-continuous-deployment)
- [6. Small batches and trunk-based development](#6-small-batches-and-trunk-based-development)
- [7. Ownership: "you build it, you run it"](#7-ownership-you-build-it-you-run-it)
- [8. Toil and automation](#8-toil-and-automation)
- [9. Measuring delivery: the DORA metrics](#9-measuring-delivery-the-dora-metrics)
- [10. Beyond DORA: flow, reliability, and people](#10-beyond-dora-flow-reliability-and-people)
- [11. Culture and psychological safety](#11-culture-and-psychological-safety)
- [12. Team design: Team Topologies and Conway's law](#12-team-design-team-topologies-and-conways-law)
- [13. DevOps, SRE, and platform engineering](#13-devops-sre-and-platform-engineering)
- [14. Change approval and risk](#14-change-approval-and-risk)
- [15. Leading a DevOps transformation (for senior engineers)](#15-leading-a-devops-transformation-for-senior-engineers)
- [16. Troubleshooting guide: when delivery is struggling](#16-troubleshooting-guide-when-delivery-is-struggling)
- [17. Practice labs](#17-practice-labs)
- [18. Interview questions](#18-interview-questions)
- [19. Cheat sheet](#19-cheat-sheet)
- [References](#references)

---

**How to read this chapter.** Sections 1–9 are the core ideas every engineer should know. Sections 10–14 cover measurement, culture, and team design. Section 15 is for senior engineers and leads who drive change. Sections 16–19 are for practice and revision.

## 1. What DevOps is (and is not)

**What it is.** DevOps is a set of practices and a culture that helps an organization **deliver software changes quickly, safely, and repeatedly**, and learn from how that software behaves in production. It joins two activities that used to belong to separate teams: *building* software (development) and *running* it (operations).

**Why it matters.** A company that can ship a fix in an hour instead of a month responds faster to customers, recovers faster from incidents, and takes less risk with each change, because each change is small.

**A simple picture.** Without DevOps, delivery is a relay race with slow handoffs: developers finish code, "throw it over the wall" to testers, then to operations, and each handoff waits in a queue. With DevOps, one team owns the whole path, from idea to running software, and most handoffs are automated.

| DevOps **is** | DevOps **is not** |
|---|---|
| Shared responsibility for building and running software | A job title or a separate "DevOps team" that does all the operations work |
| Small, frequent, low-risk changes | Deploying faster while still releasing huge, risky batches |
| Automating repetitive work (build, test, deploy, infrastructure) | Buying a tool and declaring success |
| Measuring outcomes and learning from failures | Blaming people when things break |
| A continuous improvement process | A one-time project with an end date |

## 2. Why DevOps appeared: a short history

- **Before ~2008: silos.** Developers were rewarded for shipping features, operations for keeping systems stable. Those goals clashed: every release was risky, so releases became rare, which made each one bigger and riskier.
- **Agile (2001 onward)** made development faster, but releases still waited weeks for testing and operations.
- **2009: the turning point.** At the Velocity conference, engineers from Flickr described doing more than ten deployments a day through cooperation between dev and ops. The same year, Patrick Debois organized the first *DevOpsDays* in Ghent, Belgium, which gave the movement its name.
- **Key books:** *Continuous Delivery* (Humble and Farley, 2010) described the deployment pipeline. *The Phoenix Project* (2013) and *The DevOps Handbook* (2016) explained the ideas through a story and then in practice. *Accelerate* (Forsgren, Humble, Kim, 2018) presented research showing that the practices predict better business results. Google's *Site Reliability Engineering* book (2016) described how Google runs production.

## 3. The core ideas: CALMS and the Three Ways

### CALMS

A common checklist of what DevOps involves:

| Letter | Stands for | In practice |
|---|---|---|
| C | Culture | Shared goals, trust, no blame, collaboration across roles |
| A | Automation | Build, test, deploy, and infrastructure done by code, not by hand |
| L | Lean | Small batches, less waiting, less work in progress, remove waste |
| M | Measurement | Track delivery speed, stability, reliability, and customer outcomes |
| S | Sharing | Share knowledge, tools, dashboards, and lessons from incidents |

### The Three Ways

From *The DevOps Handbook*:

1. **Flow** (left to right): make work move quickly and smoothly from idea to production. Small batches, fewer handoffs, automation, limits on work in progress.
2. **Feedback** (right to left): learn fast whether a change worked. Automated tests, monitoring, alerts, user metrics, quick reviews.
3. **Continual learning and experimentation**: improve the system all the time. Blameless incident reviews, time set aside for improvements, safe experiments.

## 4. Following a change from idea to production

**What it is.** A **value stream** is every step a change goes through, from someone asking for it to customers using it. **Value stream mapping** means writing those steps down and measuring how long each one *works* and how long it *waits*.

**Why it matters.** Most delay is waiting in queues, not doing work. Speeding up the wrong step changes nothing.

**Worked example.** One small change to an online shop:

| Step | Work time | Waiting before the next step |
|---|---|---|
| Write the code | 1 day | 0 |
| Code review | 1 hour | 2 days (reviewer busy) |
| Automated build and tests | 30 minutes | 0 |
| Manual QA test | 4 hours | 3 days (shared test environment booked) |
| Change approval board | 15 minutes | 6 days (board meets weekly) |
| Deployment | 1 hour | 1 day (deploy window is Thursday) |
| **Total** | **about 2 days of work** | **12 days of waiting** |

Total lead time is about 14 days, but only about 2 days are actual work. **Flow efficiency** = work time / total time ≈ 14%.

**What this teaches.** Buying faster CI servers would save maybe 15 minutes. The big wins are removing waits: automated tests instead of a booked environment, peer review instead of a weekly board, and deploying whenever ready instead of on Thursdays.

## 5. CI, continuous delivery, and continuous deployment

Three terms that are often confused:

| Term | Meaning | Who decides to release? |
|---|---|---|
| **Continuous integration (CI)** | Everyone merges small changes into the main branch at least daily; each merge is automatically built and tested; a broken build is fixed immediately | Not about releasing |
| **Continuous delivery** | The main branch is *always* in a releasable state, and releasing is a button press | A person or business decision |
| **Continuous deployment** | Every change that passes the automated checks goes to production automatically | The pipeline |

```mermaid
flowchart LR
  A[Commit to main] --> B[Build and unit tests]
  B --> C[Package one artifact]
  C --> D[Deploy to test environment]
  D --> E[Automated acceptance tests]
  E --> F{Release}
  F -->|continuous delivery: a person approves| G[Production]
  F -->|continuous deployment: automatic| G
  G --> H[Monitor and learn]
```

**What CI really requires.** Running a build server is not CI. CI means *integrating often*: small changes merged to the shared main branch at least once a day, a fast automated test suite, and a team rule that a red build is fixed (or the change reverted) within minutes.

## 6. Small batches and trunk-based development

**Why small batches.** A release with 3 changes that breaks is easy to debug and roll back. A release with 300 changes is a detective story. Small batches give:
- Lower risk per change.
- Faster feedback (you learn within hours if something is wrong).
- Easier code reviews.
- Less merge pain.

**Trunk-based development.** Developers work on short-lived branches (hours to a day or two) and merge into the main branch ("trunk") frequently. Unfinished features are hidden behind **feature flags** instead of living on long-running branches.

| | Trunk-based development | Long-lived feature branches |
|---|---|---|
| Branch lifetime | Hours to 1–2 days | Weeks to months |
| Merge conflicts | Small and frequent | Large and painful |
| Integration testing | Continuous | At the end, when it is most expensive |
| Unfinished work | Hidden behind feature flags | Kept on the branch |

**Limit work in progress (WIP).** Starting many tasks at once makes each one finish later. A useful rule from queueing theory (Little's law): *average lead time = work in progress / throughput*. If a team finishes 5 items a week and has 20 in progress, each item takes about 4 weeks. Halve the work in progress and lead time halves too, without anyone working faster.

## 7. Ownership: "you build it, you run it"

**What it is.** The team that builds a service also operates it: they deploy it, watch its dashboards, are paged when it breaks, and fix it.

**Why it matters.** When the people who write the code feel the pain of running it, they make it easier to run: better logs, safer deployments, fewer surprises. When operations is someone else's job, those costs stay invisible to the developers.

**What a service owner is responsible for:**

| Area | What "owned" looks like |
|---|---|
| Identity | Listed in a service catalog with team name and contact |
| Health | Defined service level objectives (SLOs) and dashboards (chapter 28) |
| On-call | A rotation and escalation path (chapter 29) |
| Changes | A deployment pipeline with rollback (chapters 11 and 14) |
| Knowledge | README, architecture notes, and runbooks |
| Dependencies | Known upstream and downstream services |
| Lifecycle | A plan for upgrades and, eventually, retirement |

**A "definition of done" that includes operations.** A feature is done only when it is deployed, monitored, documented, and safe to roll back. Scale this to risk: changing button text needs less than changing a payment ledger.

## 8. Toil and automation

**What toil is.** Google's SRE book defines **toil** as operational work that is manual, repetitive, automatable, reactive (interrupt-driven), produces no lasting improvement, and grows as the service grows. Examples: manually restarting a stuck job every morning, copying config between servers by hand, resizing disks one by one.

Not all operations work is toil. Designing an alert, improving a runbook, or handling a novel incident is valuable engineering.

**Why it matters.** Toil grows with the business. A team that spends all its time on toil has no time left to make things better, and burns out. Google's SRE teams aim to keep toil under 50% of their time.

**Should you automate it?** A quick calculation:

```text
Time saved per year  = minutes per run × runs per year
Cost of automation   = time to build + time to maintain per year

Example: a 20-minute manual task done 3 times a week
  saves 20 × 156 = 3,120 minutes ≈ 52 hours per year.
  If automating it takes 2 days to build and 4 hours a year to maintain,
  it pays back within the first year.
```

Also count the risk removed (manual steps cause mistakes) and the people freed from interruptions. Some tasks are rare but dangerous; automating them is about safety, not time.

## 9. Measuring delivery: the DORA metrics

**What they are.** DORA (DevOps Research and Assessment) is a long-running research program that studies what makes software teams effective. Its key delivery metrics measure **speed** and **stability** together, so that one cannot be improved by sacrificing the other.

DORA's current guidance describes five metrics, grouped into throughput and instability:

| Metric | Question it answers | How to measure | Group |
|---|---|---|---|
| **Change lead time** | How long from a code change being committed to it running in production? | Deploy time minus commit time, per change | Throughput |
| **Deployment frequency** | How often do we deploy to production? | Count production deployments per day or week | Throughput |
| **Failed deployment recovery time** | When a deployment breaks production, how long until service is restored? | Time from the failure to recovery, for deployment-caused failures | Throughput |
| **Change fail rate** | What share of deployments cause a failure that needs fixing? | Failed deployments / total deployments | Instability |
| **Deployment rework rate** | What share of deployments are unplanned, made to fix production problems? | Unplanned deployments / total deployments | Instability |

Older material lists only four metrics and uses "time to restore service" for *all* incidents. The current recovery metric is specifically about **failed deployments**.

**Where the data comes from:**
- Version control: commit times.
- CI/CD system: deployment events (when, what version, which service).
- Incident or rollback records: which deployments failed, when service was restored.

**Rules for using them well:**
- Define each metric precisely before building a dashboard: What counts as a deployment? As a failure? When does the clock start?
- Compare a team with **its own past**, not with other teams that have different products and risks.
- Use them to find bottlenecks, never to rank individual engineers.
- Watch all of them together: doubling deployment frequency while the change fail rate triples is not an improvement.

Section 17 has a script that computes these metrics from sample data.

## 10. Beyond DORA: flow, reliability, and people

Delivery speed is one view. Combine it with others:

| Area | Example measures | Source |
|---|---|---|
| Reliability | SLO attainment, error budget remaining | Chapter 28 |
| Operational load | Pages per on-call shift, night-time pages, toil hours | Chapter 29 |
| Developer experience | Build wait time, onboarding time, survey results | Chapter 45 |
| Flow | Work in progress, flow time, flow efficiency | Value stream mapping (section 4) |
| Business outcomes | Conversion, retention, cost per transaction | Product analytics, FinOps (chapter 36) |

Two research-based frameworks for developer productivity:

- **SPACE** (2021): look at **S**atisfaction and well-being, **P**erformance (outcomes), **A**ctivity, **C**ommunication and collaboration, and **E**fficiency and flow. Never judge productivity on one dimension, especially not activity counts such as lines of code.
- **DevEx** (2023): three things shape the developer experience: **feedback loops** (how fast you learn if something works), **cognitive load** (how much you must keep in your head), and **flow state** (how often you can work without interruption).

**Beware Goodhart's law:** "when a measure becomes a target, it ceases to be a good measure". If teams are rewarded for deployment count, they will split changes artificially. Use metrics to learn, not to punish.

## 11. Culture and psychological safety

### Westrum's three kinds of organizational culture

Sociologist Ron Westrum classified organizations by how they handle information. DORA's research found the "generative" type predicts better delivery and organizational performance.

| | Pathological (power-oriented) | Bureaucratic (rule-oriented) | Generative (performance-oriented) |
|---|---|---|---|
| Cooperation | Low | Modest | High |
| Messengers of bad news | Shot | Neglected | Trained to speak up |
| Responsibilities | Avoided | Narrow | Shared |
| Bridging between teams | Discouraged | Tolerated | Encouraged |
| Failure leads to | Scapegoating | Justice | Inquiry |
| New ideas are | Crushed | Problems | Welcomed |

### Psychological safety

**What it is.** A team is psychologically safe when people can admit mistakes, ask questions, and raise concerns without fear of humiliation or punishment. Research by Amy Edmondson, and Google's internal study of team effectiveness, found it to be a key trait of effective teams.

**Why it matters for operations.** If an engineer fears blame, they hide the mistake that caused an outage, and the organization never learns. If they feel safe, they report it in minutes and help fix it.

**Behaviors that build it:**
- Leaders admit their own mistakes first.
- Incident reviews ask *how the system allowed the error*, not *who did it* (chapter 29).
- Questions are welcomed ("good catch", not "you should know that").
- Bad news travels fast and is thanked.

## 12. Team design: Team Topologies and Conway's law

### Conway's law

In 1968, Melvin Conway observed that organizations design systems that mirror their own communication structures. Three teams that do not talk will build three components with awkward interfaces between them. The **inverse Conway maneuver** uses this on purpose: design the team structure you want, and the architecture will follow.

### Team Topologies

The book *Team Topologies* (Skelton and Pais, 2019) describes four team types:

| Team type | Purpose | Example |
|---|---|---|
| **Stream-aligned** | Owns a flow of work for a product or customer journey, end to end | The checkout team |
| **Platform** | Provides self-service internal products that make stream-aligned teams faster | A team offering a deployment platform (chapter 34) |
| **Enabling** | Coaches other teams in a new skill for a limited time, then moves on | A team helping others adopt observability |
| **Complicated subsystem** | Owns a part needing deep specialist knowledge | A video encoding engine |

And three ways teams interact:

| Interaction | Meaning | When |
|---|---|---|
| **Collaboration** | Two teams work closely together | Discovering something new; temporary |
| **X-as-a-Service** | One team consumes another's service with minimal contact | Mature, stable capabilities |
| **Facilitating** | One team helps another learn | Enabling teams |

**Cognitive load** is the central idea: a team can only own as much as it can understand. If a team must master Kubernetes, three clouds, and five databases just to ship a feature, a platform team should absorb some of that load.

## 13. DevOps, SRE, and platform engineering

These overlap and are often confused:

| | DevOps | Site Reliability Engineering (SRE) | Platform engineering |
|---|---|---|---|
| What it is | A culture and set of practices across the organization | A specific way to run production, using software engineering | Building internal self-service products for developers |
| Main focus | Fast, safe flow of change | Reliability targets (SLOs), error budgets, reducing toil | Developer self-service, golden paths |
| Typical outputs | Pipelines, automation, shared ownership | SLOs, alerting, incident response, capacity plans | Internal developer platform, templates, portals |
| Typical metrics | DORA metrics | SLO attainment, error budget, toil | Adoption, time to first deploy, developer satisfaction |
| Chapter | This one | 28, 29 | 34 |

Google describes SRE as one concrete way of implementing DevOps ideas. Platform engineering grew from the need to give many teams DevOps capabilities without every team building them from scratch.

## 14. Change approval and risk

**The traditional approach.** A change advisory board (CAB) meets weekly to approve production changes. It feels safe, but the board usually lacks the context to judge a change, and the wait makes changes bigger and riskier.

**What the research shows.** The *Accelerate* research found that heavyweight external change approval was associated with slower delivery and **no improvement in stability**. Lightweight peer review plus automated testing did better.

**A better approach:**
1. Keep changes small.
2. Require peer review in the pull request (this also gives *separation of duties* for auditors, chapter 58).
3. Let automated checks enforce objective rules: tests pass, security scans clean, policies satisfied.
4. Deploy gradually with automatic rollback (chapter 14).
5. Save human approval for genuinely high-risk changes (a database migration on the payment system), and give those reviewers the right context.

Common change categories:

| Category | Example | Process |
|---|---|---|
| Standard | Routine deployment through the normal pipeline | Pre-approved by the process itself |
| Normal | A new database engine | Review by the people with context |
| Emergency | Fixing an active outage | Do it now; review afterwards |

## 15. Leading a DevOps transformation (for senior engineers)

### Start from the constraint, not the tool

Use the logic of the *theory of constraints*: a system moves only as fast as its slowest step.
1. **Find** the constraint with a value stream map and data (section 4).
2. **Exploit** it: make the constraint step work as well as it can (for example, review pull requests before starting new work).
3. **Subordinate** everything else to it (do not start more work than the constraint can absorb).
4. **Elevate** it: invest to remove it (automate the manual test step).
5. **Repeat**: the constraint moves somewhere else.

### Run improvements as experiments

Write each proposal as: *"We believe that [change] will improve [metric] from [baseline] to [target] within [time]. We will know we are wrong if [signal]."* Then pilot it with one team, measure, and decide whether to expand.

### Anti-patterns to avoid

| Anti-pattern | Why it fails | Instead |
|---|---|---|
| A "DevOps team" that takes all ops tickets | Creates a new silo between dev and ops | Product teams own their services; a platform team provides tools |
| Renaming operations to "DevOps" | Nothing changes except the title | Change ownership, practices, and incentives |
| Tool-first transformation | Tools automate a broken process | Fix the process; then automate it |
| Metrics as targets | People game them (Goodhart's law) | Use metrics to learn; review them with teams |
| Big-bang reorganization | High disruption, unclear benefit | Incremental change with measured pilots |
| Heroes who fix everything | Knowledge stays with one person; burnout | Shared on-call, runbooks, pairing |
| No time for improvement | Toil grows until it consumes the team | Reserve capacity for reliability and automation work |

### Making the case to leadership

Speak in outcomes: faster time to market, fewer customer-facing incidents, lower cost of change, better retention. Show a baseline, a small pilot result, and a plan. Fund the change properly: migrations, training, and documentation are part of the work, not extras.

## 16. Troubleshooting guide: when delivery is struggling

| Symptom | Likely causes | What to try |
|---|---|---|
| Changes take weeks to reach production | Big batches, queues for review, test environments, or approval boards | Value stream map; remove waits; smaller changes |
| Many deployments cause incidents | Weak automated tests, big releases, no gradual rollout, poor monitoring | Better tests at the risky boundaries; canary releases; smaller changes |
| People are afraid of deploy day | Rare, large, manual releases | Deploy smaller and more often; automate; practice rollback |
| Constant merge conflicts | Long-lived branches | Trunk-based development and feature flags |
| Pipeline is slow and flaky | Serialized jobs, flaky tests, no caching | Parallelize, quarantine and fix flaky tests, cache (chapter 11) |
| On-call is exhausting | Noisy alerts, toil, recurring incidents without fixes | Alert review, toil budget, fund postmortem actions (chapter 29) |
| Shared test environment is always busy | Environment coupling | Ephemeral per-change environments (chapter 45) |
| Teams wait on another team for everything | Unclear ownership, missing self-service | Clarify ownership; build self-service (chapter 34) |
| Metrics look great but customers are unhappy | Measuring activity instead of outcomes | Add SLOs and customer metrics |
| Practices adopted on paper only | Mandates without support | Pair, coach, provide tooling; measure adoption honestly |

## 17. Practice labs

### Lab 1: map a value stream (basic)

Pick a recent change in your team (or the online-shop example in section 4). List every step from request to production, with **work time** and **wait time** for each. Calculate total lead time and flow efficiency. Circle the largest wait and propose one change to remove it.

### Lab 2: calculate DORA metrics from data (intermediate)

Save this as `dora.py` and run `python3 dora.py`. It uses only the Python standard library.

```python
"""Compute DORA-style delivery metrics from a small sample of deployment records."""
from datetime import datetime
from statistics import median

# deploy id, first commit time, deploy time, caused a failure?, service restored at, unplanned fix?
DEPLOYS = [
    ("d1", "2026-11-02T09:00", "2026-11-02T15:00", False, None, False),
    ("d2", "2026-11-03T10:00", "2026-11-04T11:00", True, "2026-11-04T12:30", False),
    ("d3", "2026-11-04T12:00", "2026-11-04T13:00", False, None, True),   # hotfix for d2
    ("d4", "2026-11-05T08:30", "2026-11-06T10:00", False, None, False),
    ("d5", "2026-11-09T09:00", "2026-11-09T17:00", False, None, False),
    ("d6", "2026-11-10T14:00", "2026-11-12T09:00", True, "2026-11-12T09:40", False),
    ("d7", "2026-11-12T09:15", "2026-11-12T10:00", False, None, True),   # hotfix for d6
    ("d8", "2026-11-13T11:00", "2026-11-13T16:00", False, None, False),
]
WEEKS_OBSERVED = 2

def t(value):
    return datetime.fromisoformat(value)

lead_hours = [(t(dep) - t(commit)).total_seconds() / 3600 for _, commit, dep, *_ in DEPLOYS]
failures = [d for d in DEPLOYS if d[3]]
recovery_minutes = [(t(d[4]) - t(d[2])).total_seconds() / 60 for d in failures]
rework = [d for d in DEPLOYS if d[5]]

print(f"Deployment frequency:       {len(DEPLOYS) / WEEKS_OBSERVED:.1f} per week")
print(f"Change lead time (median):  {median(lead_hours):.1f} hours")
print(f"Change fail rate:           {len(failures) / len(DEPLOYS):.0%}")
print(f"Failed deployment recovery: {median(recovery_minutes):.0f} minutes (median)")
print(f"Deployment rework rate:     {len(rework) / len(DEPLOYS):.0%}")
```

Expected output:

```text
Deployment frequency:       4.0 per week
Change lead time (median):  7.0 hours
Change fail rate:           25%
Failed deployment recovery: 65 minutes (median)
Deployment rework rate:     25%
```

Now change the data: double the number of deployments but make half of them fail. Which metrics improve, which get worse, and what would you tell the team?

### Lab 3: build a toil inventory (intermediate)

For two weeks, log every operational task your team does: what, how long, how often, and whether it was triggered by an alert or a request. Classify each as toil or engineering (section 8). Pick the top three by total time and estimate the payback of automating each.

### Lab 4: redesign a team structure (advanced)

A company has a frontend team, a backend team, a database team, a QA team, and an operations team. Every feature needs all five. Redesign it with Team Topologies (section 12): which stream-aligned teams would you create, what would a platform team offer, and what would happen to QA and operations skills? Write down the risks of the change.

### Lab 5: write a transformation proposal (senior)

Write a one-page proposal to cut change lead time in half for one product within six months. Include the baseline, the constraint you found, two experiments with success criteria, what you would stop doing, and how you would know the proposal is wrong.

## 18. Interview questions

<details><summary><b>1. (Basic) What is DevOps?</b></summary>

A culture and set of practices that helps an organization deliver software changes quickly and safely by joining development and operations: small changes, automation of build/test/deploy, shared ownership of running services, and fast feedback from production. It is not a tool or a job title; tools support it.

</details>

<details><summary><b>2. (Basic) What is the difference between continuous integration, continuous delivery, and continuous deployment?</b></summary>

Continuous integration: developers merge small changes into the main branch at least daily, and each merge is automatically built and tested. Continuous delivery: the main branch is always releasable, and a release is a decision plus a button press. Continuous deployment: every change that passes the automated checks goes to production automatically, without a manual release decision.

</details>

<details><summary><b>3. (Basic) Why are small batches safer than big releases?</b></summary>

A small change has fewer things that can go wrong, is easier to review and test, and when it fails it is easy to find the cause and roll it back. Big releases mix many changes, so failures are harder to diagnose and rollbacks undo good work too. Small batches also give faster feedback.

</details>

<details><summary><b>4. (Basic) What is toil?</b></summary>

Operational work that is manual, repetitive, automatable, reactive, produces no lasting value, and grows with the service, such as restarting the same job every day. It matters because it crowds out improvement work and burns people out. Not all operational work is toil: designing alerts or handling new incidents is real engineering.

</details>

<details><summary><b>5. (Intermediate) What are the DORA metrics?</b></summary>

Change lead time and deployment frequency (how fast changes flow), failed deployment recovery time (how fast you recover when a deployment breaks production), change fail rate and deployment rework rate (how often deployments cause problems). They are read together, so speed cannot be gained by giving up stability. Use them to find bottlenecks and compare a team with its own past, never to rank individuals.

</details>

<details><summary><b>6. (Intermediate) Our deployment frequency doubled. Did DevOps improve?</b></summary>

Not necessarily. Check whether change fail rate and rework went up, whether recovery got slower, whether on-call load increased, and whether customers saw any benefit. Also check that "deployment" means the same thing as before. One metric improving while others worsen is not an improvement.

</details>

<details><summary><b>7. (Intermediate) What does "you build it, you run it" mean, and why does it work?</b></summary>

The team that builds a service also deploys, monitors, and supports it, including on-call. It works because the people who can fix the causes of operational pain feel that pain directly, so they invest in good logging, safe deploys, and reliability. It needs support: tools, training, sustainable on-call, and time to fix problems.

</details>

<details><summary><b>8. (Intermediate) How would you find the bottleneck in a slow delivery process?</b></summary>

Map the value stream: list every step from request to production with work time and wait time, using real data from version control, the pipeline, and tickets. The bottleneck is usually the step with the longest waiting, such as reviews, shared test environments, or approval meetings. Fix that first; speeding up other steps will not change lead time.

</details>

<details><summary><b>9. (Intermediate) What is trunk-based development?</b></summary>

Developers work on very short-lived branches, or directly on the main branch, and integrate at least daily. Unfinished features are hidden with feature flags instead of long-lived branches. It reduces merge conflicts and makes continuous integration possible, but it needs good automated tests and discipline about keeping the main branch green.

</details>

<details><summary><b>10. (Advanced) What is Conway's law, and how does it affect architecture?</b></summary>

Systems tend to mirror the communication structure of the organization that builds them. Separate teams that rarely talk produce separate components with awkward interfaces. You can use this deliberately (the "inverse Conway maneuver"): organize teams around the architecture you want, such as one team per business capability, so the system's boundaries follow.

</details>

<details><summary><b>11. (Advanced) Explain the four team types in Team Topologies.</b></summary>

Stream-aligned teams own a product or customer journey end to end. Platform teams provide self-service internal products that reduce the load on stream-aligned teams. Enabling teams coach others in new skills for a limited time. Complicated-subsystem teams own parts that need deep specialist knowledge. The goal is to keep each team's cognitive load manageable and interactions clear.

</details>

<details><summary><b>12. (Advanced) Is a change advisory board a good way to reduce risk?</b></summary>

Usually not on its own. Research in *Accelerate* found that heavyweight external approval slowed delivery without improving stability. Board members rarely have the context to judge a change, and waiting for meetings makes changes larger. Better: small changes, peer review, automated tests and policy checks, gradual rollout with automatic rollback, and human review reserved for genuinely risky changes.

</details>

<details><summary><b>13. (Senior) How do you start a DevOps transformation in an organization that deploys quarterly?</b></summary>

Measure the current value stream and DORA metrics to set a baseline. Find the biggest constraint (often manual testing, approvals, or environment queues). Pick one willing team and run a time-boxed experiment against that constraint with clear success criteria. Support it with tooling and coaching, share results, and expand. Avoid a big-bang reorganization or a tool purchase as the first step.

</details>

<details><summary><b>14. (Senior) How do you tell whether a "DevOps team" is helping or has become a new silo?</b></summary>

Warning signs: product teams file tickets for every deployment or infrastructure change, the DevOps team is overloaded, and developers cannot see or fix production problems themselves. A healthy setup has the platform team building self-service tools that product teams use on their own, with clear ownership of services by the product teams. Measure ticket volume, wait time for the platform team, and how many changes need no handoff.

</details>

## 19. Cheat sheet

| Term | One-line meaning |
|---|---|
| DevOps | Culture and practices for fast, safe delivery with shared ownership |
| CALMS | Culture, Automation, Lean, Measurement, Sharing |
| Three Ways | Flow, feedback, continual learning |
| Value stream | Every step from request to running in production |
| Flow efficiency | Work time / total lead time |
| Continuous integration | Merge small changes to main at least daily, with automated build and test |
| Continuous delivery | Main is always releasable; release is a decision |
| Continuous deployment | Every passing change goes to production automatically |
| Trunk-based development | Short-lived branches, frequent merges, feature flags |
| Little's law | Lead time = work in progress / throughput |
| Toil | Manual, repetitive, automatable work that scales with the service |
| DORA metrics | Lead time, deployment frequency, failed deployment recovery time, change fail rate, rework rate |
| SPACE | Satisfaction, Performance, Activity, Communication, Efficiency |
| DevEx | Feedback loops, cognitive load, flow state |
| Westrum generative culture | Information flows freely, failure leads to inquiry |
| Conway's law | System structure mirrors team communication structure |
| Team Topologies | Stream-aligned, platform, enabling, complicated-subsystem teams |
| Goodhart's law | A measure used as a target stops being a good measure |

| Formula | Use |
|---|---|
| Change fail rate = failed deployments / deployments | Stability |
| Rework rate = unplanned fix deployments / deployments | Stability |
| Lead time = deploy time − commit time | Speed (use the median) |
| Flow efficiency = work time / (work time + wait time) | Where time is lost |
| Automation payback = (minutes saved per run × runs) − (build + maintenance time) | Whether to automate |

## References

- [DORA: software delivery performance metrics](https://dora.dev/guides/dora-metrics/)
- [DORA capability catalog](https://dora.dev/capabilities/)
- [DORA: generative organizational culture](https://dora.dev/capabilities/generative-organizational-culture/)
- [Google SRE book: eliminating toil](https://sre.google/sre-book/eliminating-toil/)
- [Martin Fowler: Continuous Integration](https://martinfowler.com/articles/continuousIntegration.html)
- [Continuous Delivery (Jez Humble)](https://continuousdelivery.com/)
- [Trunk-based development](https://trunkbaseddevelopment.com/)
- [Team Topologies: key concepts](https://teamtopologies.com/key-concepts)
- [The SPACE of developer productivity (ACM Queue)](https://queue.acm.org/detail.cfm?id=3454124)
- [DevEx: what actually drives productivity (ACM Queue)](https://queue.acm.org/detail.cfm?id=3595878)

---

[Index](../../README.md) · [02 Linux →](../02-linux-operating-systems/README.md)

*Last reviewed 2026-12-04. Version-specific details: see [current guidance](../../about/CURRENT-STATUS.md).*
