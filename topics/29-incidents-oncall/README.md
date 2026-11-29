# Incident response, on-call, and postmortems

[Repository index](../../README.md) · [Learning path](../../LEARNING-PATH.md) · [Projects](../../projects/README.md) · [Interview bank](../../interview/README.md)

**Prerequisites:** Service ownership, observability, and SLOs.  
**Reading levels:** understand the model first; practice the workflow next; use the tradeoffs and exercises for senior/principal preparation.  
**Edition:** 2026-11-29. See [source and version policy](../../CURRENT-STATUS.md).

## Optimize for coordinated recovery

An incident is a situation requiring coordinated response to protect users or restore service. Declare early when impact or uncertainty warrants it. Severity should reflect user/business impact and urgency, not the seniority of the person reporting the problem.

Assign an incident commander to coordinate, an operations lead to direct technical work, and a communications role when scope warrants it. Small incidents may combine roles; large incidents need explicit delegation. Keep one shared timeline and decision log.

## First-response sequence

1. Confirm the symptom, affected users, start time, and current trend.
2. Establish ownership, severity, communication channel, and next update time.
3. Inspect recent changes and available recovery options.
4. Choose a bounded mitigation with a predicted outcome and rollback.
5. Observe whether user impact improves; adjust the hypothesis if it does not.
6. Verify recovery from the user perspective before closing.

Mitigation and root-cause investigation can proceed on different tracks. A reversible rollback may be appropriate before the precise mechanism is known. Preserve enough evidence to investigate later without delaying urgent recovery unnecessarily.

## Communication

State known impact, what is being done, uncertainty, and the next update time. Avoid speculative causes and unsupported recovery estimates. Internal technical detail and customer communication serve different audiences. Assign a communications owner so responders are not all interrupted by status requests.

Example: “Checkout requests are failing for some users in region A. The team is shifting traffic and checking database health. Next update in 15 minutes.” This is more useful than an unexplained list of host names.

## On-call sustainability

Pages should require prompt action and include a runbook, dashboard, service owner, and escalation path. Track page volume, repeated alerts, night interruptions, and time spent on recurring manual tasks. Staffing and engineering investment must support the response commitments.

Use handoffs that include active incidents, risky changes, degraded dependencies, temporary silences, and unresolved work. Rehearse escalation, including what happens if the primary responder is unavailable. Silence expiry should be deliberate and visible.

## Postmortems

A useful review explains impact, detection, timeline, contributing conditions, recovery, and prevention opportunities. Avoid reducing the analysis to “human error.” Ask why the system made the error possible and why safeguards did not limit impact.

Actions should be specific, owned, prioritized, and verifiable. “Be more careful” is not a technical control. “Add a test that rejects incompatible schema changes in the release gate” has an observable completion criterion. Track whether actions reduced recurrence or response time.

## Common traps

Changing several variables at once destroys causal evidence. Repeated restarts can erase evidence or amplify dependency load. Too many responders can create conflicting actions. A temporary mitigation becomes hidden debt unless it has an owner and expiry.

## Practice and interview

Use the [incident runbook](../../runbooks/incident-response.md) and [postmortem template](../../templates/postmortem.md) in a timed tabletop. Have one participant provide incomplete or misleading evidence and practice expressing uncertainty clearly.

**Interview:** “Tell me about a major incident.” Use context, impact, your specific role, evidence, decisions, tradeoffs, outcome, and learning. Use a clearly labeled lab example if you lack production experience; never invent one.

## Official references and further study

- [Google SRE: managing incidents](https://sre.google/sre-book/managing-incidents/)
- [SRE workbook: incident response](https://sre.google/workbook/incident-response/)
- [Google SRE: postmortem culture](https://sre.google/sre-book/postmortem-culture/)

The explanations, examples, and exercises are original teaching material. References identify the governing documentation; consult the version matching your environment before using commands in production.
