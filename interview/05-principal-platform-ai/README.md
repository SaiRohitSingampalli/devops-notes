# Interview preparation — Principal judgment, platforms, and AI operations

[Interview index](../README.md) · [Topic index](../../README.md)

These are answer anchors, not scripts to memorize. Add an example, a failure mode, and a tradeoff. Consult the linked topic chapters and their official references for depth.

### 081. What makes a platform an internal product?

A defined user, reliable supported capabilities, interfaces, ownership, feedback, and measured value. A portal alone does not establish self-service or operational quality.

### 082. How do you measure platform success?

Successful task completion, time to first deployment, support burden, user friction, adoption, reliability, and unit cost. Forced usage is weak evidence of usefulness.

### 083. When should you avoid Kubernetes?

When simpler managed execution meets requirements with less operational burden. Consider workload constraints, team capability, ecosystem needs, portability costs, and long-term ownership.

### 084. What belongs in an ADR?

Context, constraints, alternatives, decision, consequences, evidence, owner, and revisit conditions. Capture why the choice fits the situation rather than declaring it universally best.

### 085. How do you handle disagreement between teams?

Establish shared criteria and decision ownership, understand constraints, compare options fairly, and run a bounded experiment when uncertainty matters. Document the decision and migration support.

### 086. How should a technical standard be rolled out?

Pilot with users, provide tooling and documentation, measure impact, support migration, define exceptions, and maintain an owner. A mandate without implementation support creates hidden work and bypasses.

### 087. How do you prioritize reliability debt?

Compare user impact, likelihood, exposure duration, cost, reversibility, and dependency. Combine urgent mitigation with structural work and verify whether investment reduces the actual risk.

### 088. How should a principal engineer behave during an incident?

Improve hypothesis quality and make tradeoffs clear while respecting incident coordination. Avoid creating an untracked parallel change stream or making the response depend on personal heroics.

### 089. When is a monolith preferable to microservices?

When one deployment unit and clear internal modules meet the needs with lower distributed overhead. Split when domain, scaling, and team ownership justify new network and data boundaries.

### 090. What makes a migration reversible?

A defined return path for code, configuration, data, and write authority. New data and external effects can make traffic reversal insufficient; identify the point requiring reconciliation.

### 091. How should you explain architecture to executives?

Connect the decision to customer impact, business risk, cost, timing, and alternatives. State uncertainty and the evidence needed to resolve it, rather than listing infrastructure products.

### 092. How do you present experience you do not have?

Use a clearly labeled project or hypothetical design. Explain what you tested and what remains proposed. Never invent a production incident, employer, or measured business result.

### 093. How does MLOps differ from ordinary application delivery?

Data, features, training configuration, model artifacts, evaluation, and drift affect behavior alongside code. Track lineage and quality separately from endpoint availability.

### 094. Why can an LLM service pass health checks and still fail users?

Output quality, retrieval freshness, permissions, prompt changes, truncation, or tool behavior may regress while transport succeeds. Evaluate representative tasks and business outcomes.

### 095. Which metrics matter for LLM serving?

Queue time, time to first token, inter-token latency, completion success, token throughput, memory/cache pressure, quality, and cost. Interpret them with model, workload, and version context.

### 096. Why is GPU utilization alone a weak scaling signal?

Memory, KV cache, token lengths, batching, queueing, and model loading affect capacity. Admission and scaling need workload-aware constraints and measured latency behavior.

### 097. What is the risk of AI reading operational logs?

Logs can contain sensitive data and attacker-controlled instructions. Enforce access and redaction, treat content as evidence, and prevent it from authorizing privileged actions.

### 098. How would you introduce AI remediation safely?

Start with bounded read-only assistance and established deterministic actions. Add preconditions, narrow identity, validation, action limits, audit, stop conditions, and measured evaluation before expanding scope.

### 099. Why can a successful data pipeline produce a wrong report?

Success may mean tasks executed, not that inputs were fresh or outputs correct. Check partitions, duplicates, schema, business logic, lineage, and declared data-quality contracts.

### 100. What distinguishes a principal-level answer?

It combines technical correctness with requirements, uncertainty, alternatives, failure modes, ownership, cost, adoption, and evidence. It explains why a decision fits and when it should change.
