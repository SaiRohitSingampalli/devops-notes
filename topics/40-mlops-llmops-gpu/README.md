# MLOps, LLMOps, model serving, and GPU operations

[Repository index](../../README.md) · [Learning path](../../LEARNING-PATH.md) · [Projects](../../projects/README.md) · [Interview bank](../../interview/README.md)

**Prerequisites:** CI/CD, data pipelines, observability, and capacity.  
**Reading levels:** understand the model first; practice the workflow next; use the tradeoffs and exercises for senior/principal preparation.  
**Edition:** 2026-11-29. See [source and version policy](../../CURRENT-STATUS.md).

## The release includes more than code

An ML system depends on code, data, features, training configuration, model artifacts, evaluation, and serving runtime. An LLM application may also depend on prompts, retrieval indexes, tool permissions, and a remote model version. Version the complete behavioral configuration that can change user outcomes.

Separate model-quality evaluation from service reliability. A fast, available endpoint can produce poor answers; a high-quality model can fail operationally through latency, memory, or dependency issues.

## MLOps lifecycle

Validate input data and schemas, track experiments, record lineage, train reproducibly where feasible, evaluate against held-out data, register approved artifacts, deploy gradually, and monitor quality and drift. Reproducibility can be affected by nondeterministic hardware/software behavior; record seeds and environment but do not promise bitwise equivalence without testing.

Distinguish data drift from concept drift and from changes in measurement. Retraining is a hypothesis for improvement, not an automatic cure. Maintain a fallback and a process for delayed ground truth.

## LLM application evaluation

Create a representative evaluation set with expected behavior, scoring criteria, and known limitations. Include retrieval quality, groundedness, refusal/authorization behavior, tool correctness, latency, and cost. A model-based evaluator needs calibration and independent checks; it is not an unquestionable judge.

Retrieval-augmented generation adds ingestion, chunking, embeddings, indexing, permission filtering, freshness, and deletion propagation. Enforce access before retrieved content reaches the model. Retrieved text and tool output are untrusted data and can contain prompt-injection attempts.

## GPU and serving operations

Understand accelerator memory, driver/runtime compatibility, model weights, KV cache, batching, parallelism, and scheduling. Admission should account for input/output lengths and memory, not only request count. Model loading and GPU allocation can make scale-up slow.

Monitor queue time, time to first token, inter-token latency, completed requests, token throughput, errors, memory pressure, and accelerator utilization. vLLM exposes production metrics, but names and behavior depend on the installed version. Pin the serving stack and validate dashboard queries against its actual endpoint.

## Cost and security

Set token, time, concurrency, and tool-use budgets. Protect prompts and traces containing sensitive data. Treat model files and remote loading code as supply-chain inputs; verify origin and loading behavior. Decide whether hosted APIs or self-hosted models better fit quality, data, cost, and operational constraints.

A model allowed to operate tools needs the same least-privilege boundaries as any automation. Prompt text is not an authorization mechanism. High-impact changes should pass deterministic validation and appropriate human review.

## Practice and interview

Design a document-answering service without buying GPUs: specify data access, retrieval freshness, evaluation cases, model fallback, telemetry, budget, and failure handling. Use synthetic documents for experiments.

**Interview:** “The model endpoint is healthy but customers complain.” Investigate quality regression, retrieval staleness, permission filtering, prompt changes, truncation, latency distribution, and evaluation blind spots.

## Official references and further study

- [Google MLOps architecture](https://docs.cloud.google.com/architecture/mlops-continuous-delivery-and-automation-pipelines-in-machine-learning/)
- [MLflow documentation](https://mlflow.org/docs/latest/)
- [vLLM production metrics](https://docs.vllm.ai/en/latest/usage/metrics/)
- [OWASP GenAI security](https://genai.owasp.org/)
- [NVIDIA GPU Operator](https://docs.nvidia.com/datacenter/cloud-native/gpu-operator/latest/)

The explanations, examples, and exercises are original teaching material. References identify the governing documentation; consult the version matching your environment before using commands in production.
