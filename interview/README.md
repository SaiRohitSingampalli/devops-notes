# Interview preparation

[Home](../README.md) · [Learning paths](../LEARNING-PATH.md) · [Scenario drills](scenarios.md)

This section has **160 questions with answer outlines**: 100 general questions grouped by topic, and 60 role-specific questions for DevOps engineers, SREs, and platform engineers. It also has **12 scenario drills**, and every chapter ends with its own interview questions with full answers.

The answers are outlines, not scripts. Interviewers look for clear reasoning: explain the mechanism, give an example, and name the trade-offs.

## Question sets

| Questions | Set | Most useful for |
|---|---|---|
| 001–020 | [Foundations: Linux, networking, Git, scripting, containers](01-foundations/README.md) | All roles |
| 021–040 | [Delivery and Kubernetes](02-delivery-kubernetes/README.md) | DevOps, platform; Kubernetes questions for SRE |
| 041–060 | [SRE, incidents, and data](03-sre-data/README.md) | SRE; senior DevOps and platform |
| 061–080 | [Cloud, infrastructure as code, and security](04-cloud-security/README.md) | All roles |
| 081–100 | [Platforms, architecture, leadership, and AI](05-principal-platform-ai/README.md) | Platform; senior and principal candidates |
| 101–120 | [DevOps engineer](06-devops-engineer/README.md) | DevOps engineers |
| 121–140 | [Site reliability engineer](07-sre/README.md) | SREs |
| 141–160 | [Platform engineer](08-platform-engineer/README.md) | Platform engineers |
| Drills 1–12 | [Scenario drills](scenarios.md) | Troubleshooting and incident rounds |

## Prepare by role

| | DevOps engineer | SRE | Platform engineer |
|---|---|---|---|
| Start with | [Role set 101–120](06-devops-engineer/README.md) | [Role set 121–140](07-sre/README.md) | [Role set 141–160](08-platform-engineer/README.md) |
| General sets | 001–040, 061–080 | 001–020, 027–036, 041–060, 080 | 001–040, 061–092 |
| Scenario drills | 1, 2, 3, 4, 7, 8 | 1, 2, 3, 5, 6, 9, 12 | 2, 3, 4, 7, 8, 11 |
| Chapter questions | Chapters 06, 07, 11, 12, 14, 15, 16, 17 | Chapters 25, 26, 28, 29, 30, 31, 44, 59 | Chapters 09, 22, 34, 45, 51, 52, 53, 54 |
| Learning path | [DevOps path](../LEARNING-PATH.md#devops-engineer-path) | [SRE path](../LEARNING-PATH.md#sre-path) | [Platform path](../LEARNING-PATH.md#platform-engineer-path) |

Each role set also lists the usual interview stages for that role and practical exercises that match common hands-on rounds.

## How to give a strong answer

1. **Clarify** the goal and any assumptions ("Is this a stateless service? What is the traffic?").
2. **Explain the mechanism** in plain language.
3. **Give a concrete example** or a step-by-step diagnostic sequence.
4. **Name trade-offs and failure modes**, and who owns what.
5. **Say how you would check** that your answer is right.

For questions about your experience, use real work or clearly labeled labs. Describe your own role, the evidence, your decision, the outcome, and what you learned. Never invent employers, outages, scale, or results.

## What interviewers expect at each level

| Level | Evidence expected |
|---|---|
| Junior | Correct fundamentals, safe commands, and a clear way of learning |
| Mid-level | Independent deployment, diagnosis, automation, and recovery |
| Senior | Reasoning across services, SLOs, data safety, security, and trade-offs |
| Staff or principal | Strategy across the organization, decision quality, adoption, cost, and ownership |

## A four-week revision plan

Use this after working through your learning path, not instead of it.

- **Week 1:** questions 001–020 and the first half of your role set. Rebuild Project 1 and explain networking and process behavior aloud.
- **Week 2:** the general sets listed for your role above. Do one Kubernetes or IaC lab, and write one SLI and one runbook.
- **Week 3:** the second half of your role set and its practical exercises. Run three scenario drills with a timer.
- **Week 4:** questions 081–100 if you are senior, and mock interviews with a friend. Present Project 8 or your own design in 15 minutes.

## Score yourself

| Score | Meaning |
|---|---|
| 0 | No usable explanation |
| 1 | Correct terms, but no clear mechanism |
| 2 | Clear mechanism and an example |
| 3 | All of that, plus trade-offs and how you would verify the answer |

Revisit anything below 2 through its chapter and a practical exercise. If you cannot say what evidence would change your answer, the reasoning is probably incomplete.
