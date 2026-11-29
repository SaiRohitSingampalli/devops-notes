# Interview preparation

[Home](../README.md) · [Learning path](../LEARNING-PATH.md) · [Scenario drills](scenarios.md)

This bank contains **100 questions with answer anchors**, plus scenario drills and one interview prompt in every topic chapter. The objective is to reason clearly under uncertainty, not memorize a vendor trivia list.

| Questions | Area |
|---|---|
| 001–020 | [Foundations](01-foundations/README.md) |
| 021–040 | [Delivery and Kubernetes](02-delivery-kubernetes/README.md) |
| 041–060 | [SRE, incidents, and data](03-sre-data/README.md) |
| 061–080 | [Cloud, infrastructure, and security](04-cloud-security/README.md) |
| 081–100 | [Principal judgment, platforms, and AI](05-principal-platform-ai/README.md) |

## A strong answer structure

1. Clarify the goal and relevant assumptions.
2. Explain the core mechanism in plain language.
3. Give a concrete example or diagnostic sequence.
4. Identify tradeoffs, failure modes, and operational ownership.
5. State how you would validate the conclusion.

For incidents, use real experience or clearly labeled labs. Explain your specific role, evidence, decision, outcome, and learning. Do not invent employers, outages, scale, or business results.

## Expectations by level

| Level | Evidence expected |
|---|---|
| Beginner | Correct foundations, safe commands, clear learning process |
| Intermediate | Independent deployment, diagnosis, automation, and recovery |
| Senior | Cross-service reasoning, SLOs, data safety, security and tradeoffs |
| Principal | Organization-wide strategy, decision quality, adoption, economics and ownership |

## Four-week revision plan

- **Week 1:** questions 1–30; local service project; explain networking and process behavior aloud.
- **Week 2:** questions 31–60; Kubernetes/IaC as available; write an SLI and a restore runbook.
- **Week 3:** questions 61–85; threat model a pipeline; complete two incident scenarios.
- **Week 4:** questions 86–100; present the capstone; rehearse tradeoff and leadership questions.

For a beginner this is revision after the longer learning path, not a promise of principal-level competence in four weeks.

## Self-scoring

Score 0 for no usable explanation, 1 for correct terminology, 2 for a coherent mechanism and example, and 3 for tradeoffs plus a validation plan. Revisit weak areas through the chapter and a practical exercise. If you cannot explain what evidence would change your answer, the reasoning is probably incomplete.
