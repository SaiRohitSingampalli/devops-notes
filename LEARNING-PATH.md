# Learning path: beginner to principal-level practice

[Home](README.md) · [Projects](projects/README.md) · [Interview bank](interview/README.md)

Use milestones rather than collecting certificates or rushing through tool names. The schedule below is an optional 24-week study structure, not a promise of principal-level experience in six months. Senior judgment develops through repeated ownership, incidents, design decisions, and collaboration.

## Stage 1 — Build a foundation

**Suggested weeks 1–6. Topics 01–08, 45, 48.** Learn terminal use, processes, files, networking, DNS/TLS, Git, one scripting language, dependencies, containers, and basic Kubernetes concepts.

**Do:** Project 1; explain every request hop; write a small bounded automation script; resolve a Git conflict.

**Exit evidence:** start a service from a clean checkout, run tests, interpret logs, explain a failed connection, inject an error, and recover. You should know which commands only observe and which change state.

## Stage 2 — Deliver changes safely

**Suggested weeks 7–12. Topics 09–24, 39.** Learn pipelines, artifacts, release strategies, GitOps, IaC, configuration management, cloud boundaries, identity, secrets, supply chain, and policy.

Choose one cloud for practical depth while studying the mapping chapters for vocabulary. You do not need three cloud accounts. Select Kubernetes when the lab or learning objective needs it, not as a prerequisite for every useful project.

**Do:** Projects 2–4 as tools permit; design a pipeline trust map; write an ADR comparing deployment options.

**Exit evidence:** review a plan, explain state, trace an artifact into an environment, diagnose a failed rollout, and show how credentials are scoped. Explain data compatibility before proposing rollback.

## Stage 3 — Operate for reliability

**Suggested weeks 13–18. Topics 25–33, 44, 47.** Learn telemetry, SLOs, incidents, recovery, performance, databases, messaging, and diagnostic reasoning.

**Do:** Projects 5–7; write one service SLO; conduct a tabletop; restore data; compare hypotheses during a fault.

**Exit evidence:** distinguish user health from process health, calculate a budget, design an actionable alert, coordinate recovery, and state what a restore test actually proves. Explain partial failure and duplicate business effects.

## Stage 4 — Design and improve across teams

**Suggested weeks 19–24. Topics 34–38, 40–43, 46, 49–50.** Study platform products, architecture, FinOps, serverless, traffic management, AI/ML operations, migrations, hybrid systems, and technical leadership.

**Do:** Project 8; three ADRs; a cost model; a migration proposal; an interview presentation. Review the proposal from product, security, finance, and operations perspectives.

**Exit evidence:** compare alternatives fairly, state uncertainty, identify common failure domains, plan adoption, and connect the technical decision to measurable outcomes.

## Depth expectations

| Level | Can explain | Can demonstrate |
|---|---|---|
| Beginner | Core mechanisms and terminology | A working local service and safe diagnosis |
| Intermediate | Tool behavior and operational boundaries | Repeatable delivery, scoped access, recovery |
| Senior | Cross-service failure and design tradeoffs | Reliable ownership, capacity, data and security decisions |
| Principal | Organizational constraints and long-term strategy | Cross-team adoption, measurable improvement, decision quality |

## Weekly study loop

1. Read one or two chapters and follow a primary reference.
2. Write a short explanation without looking at the notes.
3. Run a relevant exercise and predict its result first.
4. Introduce one bounded fault and collect evidence.
5. Record the recovery and one design tradeoff.
6. Answer five interview questions aloud and revise weak explanations.

## Specialization paths

| Goal | Emphasis |
|---|---|
| DevOps/delivery engineer | 01–17, 22–24, 39, 45 |
| SRE | 02–03, 08–09, 25–33, 44, 46–48 |
| Cloud engineer | 16–24, 30–32, 36–38, 46–47, 50 |
| Platform engineer | 09–17, 22–26, 34–36, 39, 43, 45 |
| DevSecOps engineer | 04–07, 11–13, 16, 22–24, 38, 41 |
| ML/AI platform engineer | 06–09, 22–27, 31–34, 36, 40–41, 49 |

Track evidence in a learning journal: date, hypothesis, command/change, observation, explanation, and follow-up. Clearly label labs and hypothetical designs in your portfolio.
