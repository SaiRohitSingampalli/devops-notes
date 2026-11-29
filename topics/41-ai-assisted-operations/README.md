# AI-assisted operations, AIOps, and automation boundaries

[Repository index](../../README.md) · [Learning path](../../LEARNING-PATH.md) · [Projects](../../projects/README.md) · [Interview bank](../../interview/README.md)

**Prerequisites:** Incident response, identity, telemetry, and scripting.  
**Reading levels:** understand the model first; practice the workflow next; use the tradeoffs and exercises for senior/principal preparation.  
**Edition:** 2026-11-29. See [source and version policy](../../CURRENT-STATUS.md).

## Use AI where evidence can be checked

AI can help summarize incidents, search runbooks, explain unfamiliar configuration, propose queries, and draft tests. Its output can be incomplete, stale, or confidently wrong. The useful engineering question is whether a workflow improves a measurable outcome under a defined review process.

Start with read-only, bounded tasks. Compare time saved, factual accuracy, missed evidence, and user effort against a non-AI baseline. Do not equate fluent prose with a verified diagnosis.

## An operational assistant architecture

Separate retrieval, reasoning, authorization, and execution. Retrieval should return authorized, relevant material with provenance and freshness. The assistant proposes an action. A deterministic layer validates target, permissions, allowed operation, parameters, and change scope before execution.

Logs, tickets, repository text, and fetched documents are untrusted inputs. They may contain instructions designed to redirect the assistant. Treat their contents as evidence, not authority to change system policy or disclose secrets.

## Risk tiers

| Task | Suitable control |
|---|---|
| Summarize a known incident | Source links and factual review |
| Suggest a diagnostic query | Query validation and bounded read permissions |
| Generate a patch | Reviewable diff and relevant tests |
| Restart a sandbox workload | Scoped identity, preconditions, audit, verification |
| Change production data or access | Explicit authority, deterministic controls, reviewed plan and recovery |

Even read-only tools can expose sensitive information. Limit accessible datasets and redact unnecessary content before sending it to external systems.

## Autonomous remediation

Begin with established deterministic remediation where preconditions and outcomes are clear. For example, replacing a failed stateless worker may be safer than allowing free-form edits to a database cluster.

Require an action budget, timeout, concurrency bound, stop conditions, and escalation. Detect repeated ineffective actions. Preserve a record of evidence, recommendation, authorization, executed change, and observed result. Provide an independent way to disable the automation.

## Evaluation

Use historical or synthetic incidents with known facts. Measure groundedness, unsafe-action proposals, correct escalation, investigation coverage, and time to useful evidence. Include adversarial text in logs, stale runbooks, missing metrics, and contradictory signals.

A successful demo does not establish reliability across services. Re-evaluate after changes to the model, prompts, retrieval, tools, or permissions. Track the complete configuration as a release artifact.

## Practice and interview

Write an assistant specification that may inspect the local sample's logs and recommend actions but cannot execute arbitrary shell commands. Define five allowed queries, three denied actions, and tests for malicious instructions embedded in a log line.

**Interview:** “Can AI replace on-call?” Discuss accountability, incomplete evidence, authorization, unusual failures, evaluation, and human coordination. Identify specific tasks it can assist before making broad staffing claims.

## Official references and further study

- [OWASP GenAI security project](https://genai.owasp.org/)
- [NIST AI Risk Management Framework](https://www.nist.gov/itl/ai-risk-management-framework)
- [NIST SSDF AI profile](https://csrc.nist.gov/pubs/sp/800/218/a/final)
- [DORA AI research](https://dora.dev/ai/)

The explanations, examples, and exercises are original teaching material. References identify the governing documentation; consult the version matching your environment before using commands in production.
