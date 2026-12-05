# 43 · Principal-level leadership and technical strategy

[Index](../../README.md) · [← 42 Migration](../42-migration-modernization/README.md) · [44 Troubleshooting method →](../44-troubleshooting-method/README.md)

> **In short:** At staff and principal levels, engineers improve outcomes across many teams through judgment, clear decisions, and lasting change, rather than by personally doing all the work. This chapter covers how the role changes, finding the right problems, writing technical strategy, decision-quality proposals, decision tools, influence without authority, standards and governance, prioritizing a portfolio, measuring outcomes, leadership in incidents, communication for different audiences, growing other engineers, managing your own time, and building career evidence.

**Before you start:** Several years of hands-on engineering. Chapters 01 (culture), 28 (SLOs), 34 (platform engineering), and 35 (system design) give useful context.  
**Related topics:** [01 DevOps culture](../01-devops-culture/README.md) · [28 SLOs and error budgets](../28-sre-slos-error-budgets/README.md) · [29 Incidents and on-call](../29-incidents-oncall/README.md) · [34 Platform engineering](../34-platform-engineering/README.md) · [35 System design](../35-system-design-architecture/README.md) · [36 FinOps](../36-finops-sustainability/README.md) · [42 Migration](../42-migration-modernization/README.md) · [45 Developer experience](../45-developer-experience/README.md)

**Who needs this chapter:**

| Role | Priority | What to focus on |
|---|---|---|
| DevOps engineer | Useful | Growing into senior and staff roles |
| SRE | Useful | Leading reliability strategy |
| Platform engineer | Useful | Leading platform strategy |

## Contents

- [1. How the role changes](#1-how-the-role-changes)
- [2. Finding the right problems](#2-finding-the-right-problems)
- [3. Technical strategy](#3-technical-strategy)
- [4. Decision-quality proposals](#4-decision-quality-proposals)
- [5. Decision tools](#5-decision-tools)
- [6. Influence without authority](#6-influence-without-authority)
- [7. Standards and governance](#7-standards-and-governance)
- [8. Prioritizing a portfolio of work](#8-prioritizing-a-portfolio-of-work)
- [9. Measuring outcomes](#9-measuring-outcomes)
- [10. Technical leadership in incidents and reliability](#10-technical-leadership-in-incidents-and-reliability)
- [11. Communication for different audiences](#11-communication-for-different-audiences)
- [12. Growing other engineers](#12-growing-other-engineers)
- [13. Managing your own time and energy](#13-managing-your-own-time-and-energy)
- [14. Career evidence and interviews](#14-career-evidence-and-interviews)
- [15. Common pitfalls](#15-common-pitfalls)
- [16. Practice labs](#16-practice-labs)
- [17. Interview questions](#17-interview-questions)
- [18. Cheat sheet](#18-cheat-sheet)
- [References](#references)

---

**How to read this chapter.** Section 1 explains how the role changes. Sections 2–5 cover choosing problems, strategy, proposals, and decision tools. Sections 6–8 cover influence, standards, and prioritization. Sections 9–10 cover measurement and incidents. Sections 11–13 cover communication, growing others, and your own time. Section 14 covers career evidence. Sections 15–18 are for practice.

## 1. How the role changes

| Level (names vary by company) | Typical scope | How impact happens |
|---|---|---|
| Senior engineer | A team's systems | Delivers complex work; leads projects; mentors |
| Staff engineer | Several teams or a domain | Sets technical direction for a domain; solves cross-team problems; multiplies others |
| Principal engineer | An organization or company-wide area | Strategy, standards, and big decisions; shapes how many teams work |
| Distinguished or fellow | Company and industry | Long-term technical bets; external influence |

**What changes:** the work shifts from "solve this problem" to "find which problems matter and make sure they get solved", often by people you do not manage. Success is measured by outcomes across teams, not by your commits.

### Common shapes of the role

| Archetype (from StaffEng) | Focus |
|---|---|
| Tech lead | Guides one team or a group of teams through execution |
| Architect | Direction and quality for a technical domain |
| Solver | Goes deep on hard, high-priority problems wherever they are |
| Right hand | Extends an executive's reach across the organization |

**It is not** being the person who knows every command, fixes every incident, or approves every design. A principal who is a bottleneck limits the organization.

## 2. Finding the right problems

Good senior engineers solve problems well; great ones **choose** the right problems.

| Source of evidence | What it reveals |
|---|---|
| Incidents and postmortems | Recurring failure patterns: unsafe deployments, missing timeouts, weak recovery (chapter 29) |
| Delivery metrics | Lead time, deployment frequency, change failure rate, time to restore (chapter 01) |
| Toil and on-call load | Unsustainable work that burns people out (chapter 28) |
| Developer surveys and support tickets | Friction in builds, environments, and platforms (chapter 45) |
| Cost reports | Waste and poor unit economics (chapter 36) |
| Risk registers and audits | End-of-support software, untested restores, single points of failure |
| Roadmaps | Upcoming business needs the architecture cannot meet |

Look for **recurring constraints** that many teams hit: unclear ownership, slow and risky delivery, duplicated platform work, architecture that forces constant coordination. Write the problem down with evidence before proposing solutions.

## 3. Technical strategy

**What it is.** A strategy explains how you will deal with an important challenge. A useful structure (from Richard Rumelt's "kernel" of strategy):

| Part | Content | Example |
|---|---|---|
| Diagnosis | What is going on, with evidence | 40% of incidents follow deployments; teams deploy weekly in large batches; rollback takes 45 minutes |
| Guiding policy | The approach that addresses the diagnosis | Make small, reversible changes the default for every service |
| Coherent actions | Concrete steps that implement the policy | Canary analysis on the paved road; automated rollback; deployment SLO; pilot with two teams, then all |

**Good strategy** makes choices: it says what you will **not** do, focuses effort, and can be wrong in a testable way. "Improve reliability and velocity using best practices" is not a strategy.

### A strategy document

```text
Title:        Safer deployments for the commerce organization (2027 H1)
Problem:      Deployment-related incidents: 14 in the last two quarters (40% of all incidents),
              causing about 31 hours of checkout degradation. Evidence: incident database, deploy logs.
Goals:        Halve deployment-related customer impact by July; deployment SLO: 99% of deploys
              without rollback-worthy impact. Non-goals: changing CI tooling; rewriting services.
Policy:       Every production change is small, progressive, observable, and quickly reversible.
Actions:      1. Canary analysis and automatic rollback in the shared pipeline (platform team, Q1)
              2. Pilot with checkout and search; measure for 6 weeks
              3. Migration support for the remaining 8 teams: pairing, docs, office hours
              4. Exception process for services that cannot canary (batch, stateful)
Measures:     Deployment-related incidents and minutes of impact; rollback time; adoption per team
Risks:        Pipeline changes slow teams down; false rollbacks; teams bypass the standard path
Decision by:  Director of engineering, after review with team leads (2026-12-15)
```

## 4. Decision-quality proposals

A strong proposal (design document, RFC, or ADR, chapter 35) lets busy people make a good decision quickly.

| Section | What to include |
|---|---|
| Problem and impact | Who is affected, how much, and the evidence |
| Requirements and constraints | Must-haves versus preferences; deadlines; budget |
| Options | At least two real alternatives, plus "do nothing" or "do less" when plausible |
| Comparison | Criteria agreed in advance; costs including operations and migration |
| Recommendation | The choice and why, in a few sentences |
| Risks and mitigations | What could go wrong; how you will detect it |
| Rollout and validation | Pilot, metrics, checkpoints, rollback |
| What would change the recommendation | Shows the reasoning is honest and testable |

### Evidence and uncertainty

- Separate **observed facts**, **inferences**, and **opinions**, and label them.
- Use numbers with **provenance** ("from the incident database, Jan–Nov") and ranges ("8–12 engineer-weeks") instead of false precision.
- Distinguish **reversible decisions** (try, measure, change course: decide quickly) from **hard-to-reverse decisions** (data stores, public APIs, vendor contracts: invest in analysis).
- When uncertainty is high and the decision matters, run a **bounded experiment** with success criteria instead of debating.

## 5. Decision tools

### Weighted decision matrices, and why weights matter

```python
"""Two small decision tools: a weighted decision matrix with different stakeholder
weights, and ranking reliability investments by expected loss avoided per week of work.
All scores and numbers are invented for practice."""

OPTIONS = ["Improve VM pipeline", "Managed Kubernetes", "Serverless containers"]
SCORES = {                     # 1 (poor) to 5 (excellent), agreed with both teams
    "operational effort":   [2, 2, 5],
    "portability":          [3, 4, 2],
    "fit for batch jobs":   [3, 5, 2],
    "time to first value":  [4, 2, 4],
    "team skills today":    [4, 2, 3],
}
WEIGHTS = {                    # what each group says matters most (sums to 1.0)
    "platform team": {"operational effort": 0.15, "portability": 0.30, "fit for batch jobs": 0.30,
                      "time to first value": 0.10, "team skills today": 0.15},
    "product teams": {"operational effort": 0.35, "portability": 0.05, "fit for batch jobs": 0.10,
                      "time to first value": 0.35, "team skills today": 0.15},
}

for who, weights in WEIGHTS.items():
    totals = [sum(weights[c] * SCORES[c][i] for c in SCORES) for i in range(len(OPTIONS))]
    ranked = sorted(zip(totals, OPTIONS), reverse=True)
    print(f"{who:<14} " + ", ".join(f"{name} {total:.2f}" for total, name in ranked))
print("Different weights, different winners: agree on the criteria and weights before arguing about options.\n")

# Expected loss avoided = (incidents per year avoided) x (cost per incident); compare per week of effort.
INVESTMENTS = [  # name, incidents per year now, fraction prevented, cost per incident, engineer-weeks
    ("Automated rollback on canary failure", 10, 0.6, 20_000, 6),
    ("Restore testing for the orders database", 0.2, 0.9, 2_000_000, 4),
    ("Rewrite the reporting service", 3, 0.5, 15_000, 30),
    ("Certificate expiry automation", 1, 0.95, 120_000, 3),
]
print("Investment                                  avoided/yr  per eng-week")
for name, rate, prevented, cost, weeks in sorted(
        INVESTMENTS, key=lambda x: x[1] * x[2] * x[3] / x[4], reverse=True):
    avoided = rate * prevented * cost
    print(f"{name:<42} {avoided:>10,.0f}  {avoided / weeks:>12,.0f}")
```

With the same scores, the platform team's weights make managed Kubernetes the winner and the product teams' weights make serverless containers the winner. The disagreement is really about **priorities**, so resolve that first. Notice also that the VM pipeline option is second for both groups: sometimes the option nobody loves is the one everyone can accept, and sometimes a bounded experiment is better than either.

The second table ranks reliability work by **expected loss avoided per engineer-week**. Rare but severe risks (an untested database restore) can outrank frequent small annoyances, and a popular rewrite can rank last. The inputs are estimates, so show them and invite challenges.

## 6. Influence without authority

| Practice | How |
|---|---|
| Understand before proposing | Learn each team's goals, incentives, constraints, and history; listen more than you talk |
| Involve affected people early | Co-design with the teams who will live with the decision; their objections improve it |
| Pre-wire important decisions | Talk to key stakeholders one-on-one before a big meeting; no surprises |
| Make the right path easy | Tools, templates, and migration help beat mandates (chapter 34) |
| Build credibility | Deliver on commitments; admit mistakes; give credit generously |
| Disagree and commit | Argue your case with evidence; once decided, support the decision fully, and revisit only with new evidence |
| Escalate cleanly | Present both positions fairly with a shared problem statement and a deadline; escalation is a tool, not a failure |

## 7. Standards and governance

Standards remove repeated decisions and improve outcomes across teams, but only if teams can adopt them.

| A standard needs | Why |
|---|---|
| A clear problem and rationale | People follow rules they understand |
| An owner | Someone maintains it and answers questions |
| Supported implementation | Paved-road tooling, templates, documentation |
| Migration help and time | A mandate without help transfers cost to product teams and creates hidden bypasses |
| An exception process | With expiry dates and risk acceptance by the right person |
| A way to measure adoption and outcomes | Know whether it works |
| A deprecation path for the old way | Funded and scheduled |

**Lightweight governance** beats heavy gates: ADRs for significant decisions, architecture reviews that help rather than block, a technology radar (adopt, trial, assess, hold), and automated checks (policy as code, fitness functions) instead of manual approvals where possible (chapters 24 and 35).

## 8. Prioritizing a portfolio of work

| Investment type | Evidence of value |
|---|---|
| Reliability | Reduced user impact, risk, and recurring incidents |
| Platform capability | Faster self-service, lower support load, adoption |
| Architecture change | Reduced coupling; fewer coordinated releases; constraints removed |
| Security | Reduced exposure; controls shown to work |
| Cost efficiency | Better unit cost without hurting reliability |
| People and skills | More independent teams and better decisions |

**How to prioritize:**

- Compare by **expected impact, likelihood, cost, reversibility, and dependencies**, not by who asks loudest.
- Balance **urgent** recovery work with **structural** improvements; a roadmap of only urgent work never fixes causes.
- Use **cost of delay**: some work loses value fast (compliance deadlines, end-of-support dates), some does not.
- Keep a visible list of what you are **not** doing and why.
- Revisit quarterly with fresh evidence.

## 9. Measuring outcomes

| Area | Measures |
|---|---|
| Delivery | Deployment frequency, lead time for changes, change failure rate, failed deployment recovery time (the DORA metrics, chapter 01) |
| Reliability | SLO attainment, customer-impacting incidents and minutes, time to restore (chapter 28) |
| Developer experience | Survey results, build and test times, time to first deploy for new engineers (chapter 45) |
| Platform | Adoption, self-service success rate, support tickets (chapter 34) |
| Cost | Unit cost trends (chapter 36) |

- **Baseline before changing anything**, or you cannot show improvement.
- Use **leading indicators** (adoption, pipeline coverage) and **lagging indicators** (incidents, lead time).
- Avoid vanity metrics (lines of code, number of tickets closed) and never use team metrics to rank individuals.
- Frameworks such as SPACE remind you that productivity has several dimensions: satisfaction, performance, activity, communication, and efficiency.

## 10. Technical leadership in incidents and reliability

**During incidents:**

- Support the **incident commander**; do not take over coordination or start an untracked parallel stream of changes.
- Help structure hypotheses, find hidden dependencies, and make risks explicit ("this rollback also reverts the schema").
- Know when to step back so the team builds its own skills.

**After incidents:**

- Focus on **system conditions and incentives**, not individuals (blameless reviews, chapter 29).
- Look **across** incidents for patterns that no single postmortem shows.
- Make sure follow-up work has **owners, funding, and deadlines**; track completion.
- Spread expertise through reviews, pairing, and game days so you are not a single point of knowledge.

## 11. Communication for different audiences

| Audience | They care about | How to write |
|---|---|---|
| Executives | User impact, risk, cost, options, decisions needed | Bottom line first; one page; numbers with ranges; a clear ask |
| Engineering managers | Team impact, timelines, staffing, dependencies | Plans, milestones, what their team must do |
| Engineers | Contracts, failure modes, evidence, how it works | Design documents, diagrams, examples, trade-offs |
| Other organizations (security, finance, legal) | Their own goals and obligations | Their vocabulary; show how the proposal meets their needs |

**Writing tips:** lead with the conclusion; one idea per paragraph; tables for comparisons; define terms; show uncertainty honestly; end with the decision or action needed and by when.

```text
Subject: Decision needed by Dec 15: canary rollouts for all commerce services

Bottom line: I recommend making canary analysis with automatic rollback the default for all
commerce services in Q1. Cost: about 10 engineer-weeks of platform work plus 1-2 weeks per team.
Why: 40% of incidents in the last two quarters followed deployments (31 hours of checkout impact).
The two-team pilot cut deployment-related impact from 6 incidents to 1 over 8 weeks.
Risks: slower deploys (+8 minutes on average), occasional false rollbacks; mitigations in the doc.
Alternative considered: stricter manual approvals; rejected because it slowed delivery without
reducing incidents in 2025.
Ask: approve the Q1 plan, or tell me which concern to address first.
```

## 12. Growing other engineers

| Practice | Effect |
|---|---|
| Mentoring | Advice and perspective for someone's growth |
| Sponsorship | Putting people forward for visible, stretching work and crediting them publicly |
| Delegating real problems | People grow by owning hard work, with support |
| Teaching through reviews | Explain the reasoning, not just the fix |
| Writing things down | Guides, decision records, and examples scale beyond conversations |
| Raising the bar kindly | Clear expectations, specific feedback, psychological safety (chapter 01) |

A good test of senior leadership: **things go well when you are on vacation.**

## 13. Managing your own time and energy

| Challenge | Approach |
|---|---|
| Too many requests | Choose a few important problems per quarter; say no explicitly and explain why |
| Glue work goes unseen | Make coordination, documentation, and mentoring work visible in plans and reviews |
| Losing technical depth | Keep some hands-on work: prototypes, reviews, incident participation, deep dives |
| Meetings everywhere | Prefer written proposals and asynchronous reviews; protect focus time |
| Being the bottleneck | Delegate decisions with clear principles; build other leaders |
| Long feedback loops | Set milestones with measurable checkpoints so you know whether strategies work |

## 14. Career evidence and interviews

- Keep a running **impact log**: problem, your role, what changed, the evidence, and who else contributed. Distinguish your contribution from the team's achievements.
- For promotions, show **scope** (how many teams or systems), **impact** (measured outcomes), and **leverage** (how you multiplied others).
- In interviews, use **true examples**. A principal-level answer names stakeholders, constraints, disagreement, alternatives, how adoption happened, results, and what you would do differently. A technical diagram alone covers only part of the role.

## 15. Common pitfalls

| Pitfall | Symptom | Better approach |
|---|---|---|
| Hero mode | You fix everything yourself; nobody else learns | Teach, delegate, write it down |
| Ivory tower | Strategies that teams ignore | Co-design; pilots; migration help |
| Solution looking for a problem | Pushing a favorite technology | Start from evidence of a problem; compare options |
| Analysis paralysis | Endless documents, no decisions | Time-box; separate reversible decisions; experiments |
| Mandates without support | Hidden bypasses, resentment | Paved roads, exceptions with expiry, funded migrations |
| Only urgent work | Same incidents every quarter | Reserve capacity for structural fixes |
| Vague success | Nobody knows whether it worked | Baselines, measures, checkpoints |

## 16. Practice labs

### Lab 1: decision matrix (basic)

Run the decision tools in section 5. Add a third stakeholder group with its own weights, then find the smallest weight change that changes the platform team's winner. Write two sentences on how you would use this in a real disagreement.

### Lab 2: a problem statement (basic)

Pick a recurring problem from your work (or from the incidents in chapter 29's examples). Write a one-paragraph problem statement with evidence, affected users, cost, and what is not in scope.

### Lab 3: a strategy document (intermediate)

Write a two-page strategy to reduce deployment-related incidents across ten teams using the structure in section 3: diagnosis with a baseline, guiding policy, coherent actions with a pilot, migration support, exception handling, and a six-month success criterion.

### Lab 4: an executive summary (intermediate)

Turn the strategy from Lab 3 into a one-page decision request for a VP, with the bottom line first, costs as ranges, risks, the alternative considered, and the decision needed.

### Lab 5: a standard with adoption support (intermediate)

Write a standard for "every service has SLOs and burn-rate alerts" (chapter 28): rationale, owner, tooling support, migration plan, exception process with expiry, adoption measure, and deprecation of the old alerting style.

### Lab 6: prioritize a portfolio (advanced)

List ten candidate investments from your environment. Estimate expected loss avoided or value created, effort, reversibility, and dependencies, rank them, and write the "not doing" list with reasons.

### Lab 7: resolve a disagreement (advanced)

Two strong teams disagree about adopting Kubernetes. Write the plan to resolve it: shared problem statement, criteria and weights agreed first, options, a bounded experiment with success criteria and a date, and who makes the final decision.

### Lab 8: impact narrative (senior)

Write an impact narrative for a cross-team project you led or would lead: problem, stakeholders, constraints, disagreements, alternatives, adoption approach, measured results, your specific contribution, and lessons learned.

## 17. Interview questions

<details><summary><b>1. (Basic) How is a staff or principal engineer different from a senior engineer?</b></summary>

Scope and leverage: a senior engineer delivers complex work for a team; staff and principal engineers choose and solve problems across many teams, set direction, and multiply others' impact. Success is measured by organizational outcomes, not personal output.

</details>

<details><summary><b>2. (Basic) What makes a technical strategy good?</b></summary>

A clear diagnosis based on evidence, a guiding policy that addresses it, and coherent actions that implement it. It makes choices, states what it will not do, and has measurable checkpoints.

</details>

<details><summary><b>3. (Intermediate) What belongs in a design proposal?</b></summary>

The problem and impact with evidence, requirements and constraints, real alternatives including doing less, a comparison on agreed criteria, the recommendation, risks, rollout and validation, and what would change the recommendation.

</details>

<details><summary><b>4. (Intermediate) Two strong teams disagree about Kubernetes. What do you do?</b></summary>

Clarify workload needs and operating costs, agree on criteria and weights before comparing options, compare with shared evidence, run a bounded experiment if uncertainty matters, and make clear who owns the final decision. Then everyone commits, and the decision is revisited only with new evidence.

</details>

<details><summary><b>5. (Intermediate) How do you introduce a new standard across many teams?</b></summary>

Explain the problem and rationale, assign an owner, provide paved-road tooling and documentation, fund migration help, offer an exception process with expiry, measure adoption and outcomes, and deprecate the old way on a schedule.

</details>

<details><summary><b>6. (Advanced) How do you prioritize reliability work against feature work?</b></summary>

Use error budgets and evidence: expected loss avoided per unit of effort, incident trends, risk of rare severe events, and cost of delay. Agree on policies in advance (for example error budget exhaustion shifts priorities) and balance urgent fixes with structural improvements.

</details>

<details><summary><b>7. (Advanced) What is your role as a senior engineer during a major incident?</b></summary>

Support the incident commander, help structure hypotheses, find hidden dependencies, and make risks explicit, without taking over coordination or making untracked changes. Afterward, look for patterns across incidents and make sure follow-ups are funded and completed.

</details>

<details><summary><b>8. (Senior) How do you know your strategy is working?</b></summary>

Baseline before starting, define leading indicators (adoption, coverage) and lagging indicators (incidents, lead time, cost), review at planned checkpoints, and be willing to change course when evidence says the strategy is not working.

</details>

<details><summary><b>9. (Senior) How do you avoid becoming a bottleneck?</b></summary>

Write down principles and decisions so others can decide consistently, delegate ownership with support, grow other leaders through sponsorship and teaching, prefer asynchronous written reviews, and check that things go well when you are away.

</details>

## 18. Cheat sheet

| Activity | Remember |
|---|---|
| Choose problems | Evidence from incidents, delivery metrics, toil, cost, surveys, risks |
| Strategy | Diagnosis → guiding policy → coherent actions; say what you will not do |
| Proposals | Options incl. "do less"; agreed criteria; risks; validation; what would change your mind |
| Decisions | Fast for reversible; careful for one-way; experiments for uncertainty |
| Influence | Listen, involve early, pre-wire, make the right path easy, disagree and commit |
| Standards | Owner, tooling, migration help, exceptions with expiry, measured adoption |
| Prioritize | Impact × likelihood ÷ effort, reversibility, dependencies, cost of delay |
| Measure | Baseline first; leading and lagging indicators; no individual ranking |
| Communicate | Bottom line first; audience's vocabulary; clear ask and date |
| Grow others | Mentor, sponsor, delegate, teach through reviews, write it down |

## References

- [Google SRE workbook: organizational change management](https://sre.google/workbook/organizational-change/)
- [Google SRE book: communication and collaboration](https://sre.google/sre-book/communication-and-collaboration/)
- [DORA capabilities](https://dora.dev/capabilities/)
- [StaffEng: staff archetypes](https://staffeng.com/guides/staff-archetypes/)
- [Will Larson: writing an engineering strategy](https://lethain.com/eng-strategies/)
- [Design docs at Google](https://www.industrialempathy.com/posts/design-docs-at-google/)
- [The SPACE of developer productivity (ACM Queue)](https://queue.acm.org/detail.cfm?id=3454124)

---

[Index](../../README.md) · [← 42 Migration](../42-migration-modernization/README.md) · [44 Troubleshooting method →](../44-troubleshooting-method/README.md)

*Last reviewed 2026-12-04. Version-specific details: see [current guidance](../../about/CURRENT-STATUS.md).*
