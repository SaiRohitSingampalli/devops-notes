# Reusable engineering templates

[Home](../README.md) · [Runbooks](../runbooks/README.md)

Copy a template into your service's repository and replace each prompt with real details and evidence. Delete sections that truly do not apply, and explain any important exceptions. A filled-in template is only useful if it describes the system you actually run.

| Template | Use it to | Related chapters |
|---|---|---|
| [Architecture decision](architecture-decision.md) | Record a significant technical decision, the options, and the trade-offs | [35](../topics/35-system-design-architecture/README.md), [43](../topics/43-principal-engineering/README.md) |
| [Service level objective](slo.md) | Define SLIs, SLOs, alerting, and an error budget policy for a service | [28](../topics/28-sre-slos-error-budgets/README.md) |
| [Postmortem](postmortem.md) | Write a blameless review of an incident with owned actions | [29](../topics/29-incidents-oncall/README.md) |
| [Production readiness](production-readiness.md) | Check a service is ready to run in production before launch | [28](../topics/28-sre-slos-error-budgets/README.md), [35](../topics/35-system-design-architecture/README.md) |
| [Change and recovery plan](change-plan.md) | Plan a risky change with checks, a rollback path, and communication | [14](../topics/14-release-engineering/README.md), [42](../topics/42-migration-modernization/README.md) |
| [Service README](service-readme.md) | Document what a service does, who owns it, and how to operate it | [45](../topics/45-developer-experience/README.md), [34](../topics/34-platform-engineering/README.md) |
| [Cost model](cost-model.md) | Estimate and track what a service costs, including unit costs | [36](../topics/36-finops-sustainability/README.md) |
