# Interview preparation: platforms, architecture, leadership, and AI

[Interview index](../README.md) · [Home](../../README.md)

Questions 081–100: platform products, architecture decisions, leadership, migrations, ML and LLM operations, and data pipelines. Most relevant for **senior and principal** candidates in all three roles, and for **platform engineers**. Answer in your own words, add an example, and use the **Read more** links to go deeper.

### 081. What makes a platform an internal product?

It has users (developers) whose needs drive the roadmap, a product owner, documentation and onboarding, support, SLOs, and measured adoption and satisfaction. Teams use it because it helps them, not only because they are told to. Without product thinking, a platform becomes a collection of tools nobody wants.

**Read more:** [34 · Platform engineering](../../topics/34-platform-engineering/README.md)

### 082. How do you measure platform success?

Adoption, time to first deployment for a new service, change lead time, developer satisfaction, support load, the platform's own reliability, and cost per service. Question 143 has a fuller answer.

**Read more:** [34 · Platform engineering](../../topics/34-platform-engineering/README.md)

### 083. When should you avoid Kubernetes?

When the team is small, the workload is simple, and the cost of running Kubernetes would outweigh the benefit. A few services can run well on managed platforms such as serverless functions or managed container services (Cloud Run, Azure Container Apps, or Amazon ECS with Fargate). Kubernetes pays off with many services and teams that benefit from one consistent platform, and only if someone owns it.

**Read more:** [08 · Kubernetes fundamentals](../../topics/08-kubernetes-fundamentals/README.md) · [37 · Serverless](../../topics/37-serverless-event-driven/README.md) · [35 · System design](../../topics/35-system-design-architecture/README.md)

### 084. What belongs in an architecture decision record (ADR)?

The context (the problem and constraints), the decision, the alternatives considered and why they were rejected, the consequences (trade-offs, risks, costs), the status, and the date. Keep it short and write it when the decision is made. Its value is explaining later why something was done.

**Read more:** [35 · System design](../../topics/35-system-design-architecture/README.md) · [ADR template](../../templates/architecture-decision.md)

### 085. How do you handle a technical disagreement between teams?

Find each side's underlying goals and constraints, agree on how the decision will be judged, gather data or run a small experiment, and write down the options and trade-offs (an ADR works well). Let the right owner decide, commit to the decision even if you disagreed, and agree when to revisit it.

**Read more:** [43 · Principal engineering](../../topics/43-principal-engineering/README.md)

### 086. How should you roll out a new technical standard?

Explain the problem it solves, make following it easy (templates, tooling, automated checks), pilot it with a few teams, adjust, then publish it with a timeline. Measure adoption, help teams migrate, and provide an exception process. Enforce it automatically only once it has proved itself.

**Read more:** [43 · Principal engineering](../../topics/43-principal-engineering/README.md) · [24 · Policy as code](../../topics/24-policy-security-governance/README.md)

### 087. How do you prioritize reliability debt?

Make it visible and measurable: link each item to its risk (incident history, SLO burn, likelihood multiplied by impact), the cost of delay, and the effort. Use the error budget policy to justify the work. Fix items that remove whole classes of failure first, and track them in the normal backlog rather than a separate list nobody reads.

**Read more:** [28 · SLOs and error budgets](../../topics/28-sre-slos-error-budgets/README.md) · [43 · Principal engineering](../../topics/43-principal-engineering/README.md)

### 088. How should a principal engineer behave during an incident?

Support the incident commander instead of taking over: offer expertise when asked, help form and test hypotheses, keep people calm, avoid side conversations, and take on tasks the commander assigns. Afterwards, look for improvements that span teams.

**Read more:** [29 · Incidents and on-call](../../topics/29-incidents-oncall/README.md) · [43 · Principal engineering](../../topics/43-principal-engineering/README.md)

### 089. When is a monolith better than microservices?

When the team is small, the domain is still changing, and the cost of many services (deployments, network calls, distributed data, observability) would slow everyone down. A well-structured modular monolith can be split later along boundaries that have proved stable. Microservices help when many teams need to deploy independently or parts of the system need to scale differently.

**Read more:** [35 · System design](../../topics/35-system-design-architecture/README.md) · [42 · Migration and modernization](../../topics/42-migration-modernization/README.md)

### 090. What makes a migration reversible?

Running the old and new systems side by side; keeping data in sync (or keeping the old system current) until the cutover is proven; moving traffic gradually with the ability to send it back; written rollback criteria and tested rollback steps; and keeping the old system until a defined period after cutover.

**Read more:** [42 · Migration and modernization](../../topics/42-migration-modernization/README.md)

### 091. How should you explain architecture to executives?

Start with the business outcome and the decision you need from them. Describe the options in terms of cost, risk, time, and what the business gains or gives up, not technology names. Use one simple diagram, numbers where you can, and a clear recommendation with its main risk and how you will manage it.

**Read more:** [43 · Principal engineering](../../topics/43-principal-engineering/README.md)

### 092. How do you talk about experience you do not have?

Be honest. Say you have not done it in production, explain what you know and how you would approach it, and mention related experience and labs, clearly labeled as such. Never invent experience: follow-up questions expose it quickly.

**Read more:** [Interview index: strong answers](../README.md)

### 093. How does MLOps differ from ordinary application delivery?

The system's behavior depends on data and model weights, not only code. You also version data and models, track experiments, evaluate quality instead of only pass/fail tests, watch production for data drift and falling quality, often need GPUs, and retrain over time. Model releases still need gradual rollout and rollback like any other change.

**Read more:** [40 · MLOps, LLMOps, and GPUs](../../topics/40-mlops-llmops-gpu/README.md)

### 094. Why can an LLM service pass its health checks and still fail users?

A health check only proves the server responds. Answers can still be wrong or poor: a prompt or model change lowered quality, retrieval returns stale documents, context is cut off, a tool call fails, or safety filters block valid requests. Measure quality with evaluations on representative tasks, and watch user-level signals.

**Read more:** [40 · MLOps, LLMOps, and GPUs](../../topics/40-mlops-llmops-gpu/README.md)

### 095. Which metrics matter for LLM serving?

Time to first token, time between tokens, total latency, queue time, tokens per second, error rate, GPU memory and KV-cache use, batch size, and cost per request or per token, plus quality evaluation results. Read them per model and per version.

**Read more:** [40 · MLOps, LLMOps, and GPUs](../../topics/40-mlops-llmops-gpu/README.md)

### 096. Why is GPU utilization a weak signal for scaling?

The common "GPU utilization" metric only shows that some work was running on the GPU during the sample period, not how much of the GPU's capacity was used. LLM serving capacity is limited by memory (the KV cache), batch size, and sequence lengths. Scale on queue length, time to first token, or concurrent requests per replica, using limits you have measured.

**Read more:** [40 · MLOps, LLMOps, and GPUs](../../topics/40-mlops-llmops-gpu/README.md) · [53 · Autoscaling](../../topics/53-autoscaling/README.md)

### 097. What are the risks of letting AI read operational logs?

Logs can contain secrets and personal data, so access control and redaction must still apply. Logs also contain text written by outsiders (user input, request headers), which can include prompt injection: instructions that try to make the AI do something. Treat log content as data, never as instructions, and never let it authorize actions.

**Read more:** [41 · AI-assisted operations](../../topics/41-ai-assisted-operations/README.md)

### 098. How would you introduce AI-driven remediation safely?

Start read-only (summaries and suggestions). Then allow only well-understood, reversible actions, each with preconditions, narrow permissions, limits on scope and frequency, human approval for risky steps, full audit logs, and a way to switch it off. Measure accuracy before expanding what it may do.

**Read more:** [41 · AI-assisted operations](../../topics/41-ai-assisted-operations/README.md)

### 099. Why can a successful data pipeline produce a wrong report?

"Success" means the tasks ran, not that the data is right. Input may be late, incomplete, duplicated, or in a changed format, or the logic may be wrong. Add data quality checks (freshness, volume, uniqueness, valid values), data contracts with the producers, and lineage to trace problems back to their source.

**Read more:** [49 · DataOps](../../topics/49-dataops-pipelines/README.md)

### 100. What distinguishes a principal-level answer?

It starts from the goal and constraints, compares several options, explains trade-offs (cost, risk, time, people), names failure modes and how to detect them, plans adoption and ownership, says what evidence would change the decision, and connects the technology to business outcomes.

**Read more:** [43 · Principal engineering](../../topics/43-principal-engineering/README.md)
