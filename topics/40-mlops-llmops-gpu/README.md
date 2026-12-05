# 40 · MLOps, LLMOps, model serving, and GPU operations

[Index](../../README.md) · [← 39 Testing](../39-testing-quality/README.md) · [41 AI-assisted operations →](../41-ai-assisted-operations/README.md)

> **In short:** Machine learning systems change behavior through data, models, and prompts as well as code, so they need extra practices to ship and run safely. This chapter covers the ML lifecycle and MLOps maturity, data and feature management, training infrastructure, model registries and deployment patterns, monitoring model quality and drift, LLM applications (hosted versus self-hosted models, gateways, RAG, evaluation), LLM serving and GPU memory, GPUs on Kubernetes, cost, and security for models and AI features.

**Before you start:** Kubernetes (chapter 08), CI/CD (chapter 13), and observability basics (chapters 25–26). No machine learning background is assumed.  
**Related topics:** [08 Kubernetes fundamentals](../08-kubernetes-fundamentals/README.md) · [13 GitLab CI and Jenkins](../13-gitlab-jenkins/README.md) · [23 Supply-chain security](../23-devsecops-supply-chain/README.md) · [26 Prometheus and Grafana](../26-prometheus-grafana/README.md) · [31 Performance and capacity](../31-performance-capacity/README.md) · [36 FinOps](../36-finops-sustainability/README.md) · [41 AI-assisted operations](../41-ai-assisted-operations/README.md) · [49 DataOps](../49-dataops-pipelines/README.md) · [53 Autoscaling](../53-autoscaling/README.md)

**Who needs this chapter:**

| Role | Priority | What to focus on |
|---|---|---|
| DevOps engineer | Optional | Pipelines for models |
| SRE | Optional | Reliability of model serving |
| Platform engineer | Useful | GPU and model-serving platforms |

## Contents

- [1. What is different about ML systems](#1-what-is-different-about-ml-systems)
- [2. The ML lifecycle and MLOps maturity](#2-the-ml-lifecycle-and-mlops-maturity)
- [3. Data and features](#3-data-and-features)
- [4. Training infrastructure](#4-training-infrastructure)
- [5. Model registry and deployment](#5-model-registry-and-deployment)
- [6. Monitoring models in production](#6-monitoring-models-in-production)
- [7. LLM applications](#7-llm-applications)
- [8. Retrieval-augmented generation (RAG)](#8-retrieval-augmented-generation-rag)
- [9. Evaluating LLM applications](#9-evaluating-llm-applications)
- [10. LLM serving: how it uses the GPU](#10-llm-serving-how-it-uses-the-gpu)
- [11. GPUs on Kubernetes](#11-gpus-on-kubernetes)
- [12. Training and batch jobs on shared GPU clusters](#12-training-and-batch-jobs-on-shared-gpu-clusters)
- [13. Cost](#13-cost)
- [14. Security for models and AI features](#14-security-for-models-and-ai-features)
- [15. Running AI platforms (for senior engineers)](#15-running-ai-platforms-for-senior-engineers)
- [16. Troubleshooting guide](#16-troubleshooting-guide)
- [17. Practice labs](#17-practice-labs)
- [18. Interview questions](#18-interview-questions)
- [19. Cheat sheet](#19-cheat-sheet)
- [References](#references)

---

**How to read this chapter.** Sections 1–2 explain what is different about ML systems and the lifecycle. Sections 3–6 cover data, training, deployment, and monitoring for classic ML. Sections 7–9 cover LLM applications, retrieval, and evaluation. Sections 10–12 cover LLM serving, GPU memory, and GPUs on Kubernetes. Sections 13–14 cover cost and security. Section 15 is for senior engineers. Sections 16–19 are for practice.

## 1. What is different about ML systems

**The release includes more than code.** A traditional service changes when its code or configuration changes. An ML system also changes when any of these change:

| Component | Example change that alters behavior |
|---|---|
| Training data | New data with a different distribution |
| Features | A feature computed differently in training and serving |
| Model | Retrained weights, a new architecture, a new version from a provider |
| Prompts and templates | One sentence added to a system prompt |
| Retrieval index | Documents added, removed, re-chunked, or re-embedded |
| Tools and permissions | A new tool an agent can call |
| Serving runtime | A new inference engine version, different quantization or batching |

**Two kinds of health.** Separate **service reliability** (is it up, fast, and within cost?) from **model quality** (are its answers or predictions good?). A fast, available endpoint can give poor answers; a great model can fail operationally through latency, memory, or dependency problems. You need signals for both.

| Term | Meaning |
|---|---|
| MLOps | Practices for building, deploying, and operating ML models reliably |
| LLMOps | MLOps practices adapted to large language model applications: prompts, retrieval, evaluation, tokens, GPU serving |
| Model serving (inference) | Running a trained model to produce predictions or text |
| Training | Producing model weights from data |
| Fine-tuning | Further training an existing model on specific data |

## 2. The ML lifecycle and MLOps maturity

```mermaid
flowchart LR
  D[Data collection and validation] --> F[Feature engineering]
  F --> T[Training and experiment tracking]
  T --> E[Evaluation against held-out data]
  E --> R[Model registry: versioned, approved]
  R --> S[Deployment: shadow, canary]
  S --> M[Monitoring: service and quality]
  M -->|drift, new data, feedback| D
```

| Maturity level (Google's model) | What it looks like |
|---|---|
| 0: manual | Notebooks, manual training, models handed over as files; rare releases |
| 1: pipeline automation | Training pipelines run automatically on new data; continuous training; model registry |
| 2: CI/CD for pipelines | The pipelines themselves are tested and deployed with CI/CD; fast, safe iteration |

Most of this maps to what you already know: versioned artifacts, pipelines, tests, progressive delivery, and monitoring (chapters 13–14). The new parts are **data** and **quality**.

## 3. Data and features

| Practice | Why |
|---|---|
| Validate data on arrival | Schema, ranges, missing values, and volume checks stop bad data before it trains a bad model (chapter 49) |
| Version datasets | Know exactly which data trained which model: dataset snapshots, table time travel (Delta Lake, Apache Iceberg), DVC, lakeFS |
| Record lineage | Data → features → model → deployment, for debugging and audits |
| Feature stores (for example Feast) | Compute features once and serve the same definitions to training and online serving |
| Avoid training-serving skew | The same feature code in training and serving; test that both produce identical values for the same input |
| Privacy | Data minimization, access controls, and retention rules apply to training data too |

**Training-serving skew** is a classic silent failure: the model was trained with "average order value over 30 days" computed in a batch job, while the online service computes it over 7 days. Everything is up; predictions are worse.

## 4. Training infrastructure

| Area | Practice |
|---|---|
| Experiment tracking | Record code version, data version, parameters, metrics, and artifacts for every run (MLflow, Weights & Biases, cloud equivalents) |
| Reproducibility | Pin environments (container images), record random seeds; GPU operations may be nondeterministic, so do not promise bit-identical results without testing |
| Pipelines | Kubeflow Pipelines, Argo Workflows, Airflow, Ray, or managed services (SageMaker, Vertex AI, Azure Machine Learning) |
| Scheduling on Kubernetes | Batch queues with quotas and fair sharing (Kueue), gang scheduling for distributed jobs (all workers start together) |
| Distributed training | Data parallelism (copies of the model on different data), tensor and pipeline parallelism (split the model); fast networking between GPUs matters |
| Checkpointing | Save progress regularly so a failed node or reclaimed spot instance loses minutes, not days |
| Cost | Spot capacity with checkpoints, stopping idle notebooks, tracking cost per experiment (chapter 36) |

## 5. Model registry and deployment

### Packaging and the registry

A **model registry** stores versioned models with metadata: training data version, metrics, evaluation results, approvals, and stage (candidate, approved, production, archived). Treat models as **artifacts** like container images: immutable, versioned, scanned, and promoted rather than rebuilt (chapter 13).

Prefer safe formats such as **safetensors** or ONNX. Some formats (Python pickle files) can execute code when loaded (section 14).

### Serving patterns

| Pattern | Use when | Example |
|---|---|---|
| Online (real-time) | A user or service waits for the prediction | Fraud score during checkout |
| Batch | Predictions for many items on a schedule | Nightly recommendations |
| Streaming | Predictions on events as they arrive | Anomaly detection on telemetry |
| Edge or on-device | Low latency, offline use, or privacy | Mobile keyboard suggestions |

### Serving software

| Option | Notes |
|---|---|
| KServe | Kubernetes custom resources for model serving, autoscaling, and canaries |
| NVIDIA Triton Inference Server | Many frameworks, dynamic batching, GPU-optimized |
| Ray Serve, BentoML | Python-friendly serving and composition |
| vLLM, SGLang | High-throughput LLM serving engines (continuous batching, paged KV cache) |
| Managed endpoints | SageMaker, Vertex AI, Azure AI Foundry |

Check project health before adopting: TorchServe is in limited maintenance (its repository was archived in 2025), and Hugging Face put Text Generation Inference into maintenance mode and recommends vLLM or SGLang for new deployments.

### Release strategies for models

| Strategy | How it works |
|---|---|
| Shadow | The new model receives copies of real requests; its outputs are logged and compared, not used |
| Canary | A small share of traffic uses the new model; watch service and quality metrics |
| A/B test | Split users to measure business impact with statistics |
| Champion/challenger | The current model stays primary while challengers are evaluated continuously |

Always keep a **fallback**: the previous model version, a simpler model, a rules-based default, or a graceful "not available" path.

## 6. Monitoring models in production

| Signal | Examples |
|---|---|
| Service health | Request rate, errors, latency, saturation (chapter 26) |
| Input data drift | Feature distributions change from training (new customer segment, broken upstream field) |
| Prediction drift | Output distribution changes (suddenly approving 40% more loans) |
| Concept drift | The relationship between inputs and the right answer changes (fraud patterns evolve) |
| Quality against ground truth | Accuracy, precision, recall once true labels arrive, often days or weeks later |
| Business outcomes | Conversion, losses, complaints, escalations |

**Drift is a signal, not a diagnosis.** It may come from a real-world change, a bug in a data pipeline, or a change in how something is measured. Investigate before retraining; retraining on broken data makes things worse. Plan for **delayed ground truth** (labels arrive late) and **feedback loops** (a model's decisions change the data it later trains on).

## 7. LLM applications

```mermaid
flowchart LR
  U[User] --> APP[Application]
  APP --> GW[LLM gateway: auth, quotas, routing, logging]
  GW --> M1[Hosted model API]
  GW --> M2[Self-hosted model]
  APP --> RET[Retrieval: search, vector index]
  APP --> TOOLS[Tools and APIs with scoped permissions]
  APP --> EVAL[Evaluation and telemetry]
```

### Hosted API or self-hosted model?

| Factor | Hosted API | Self-hosted model |
|---|---|---|
| Quality | Usually access to the most capable models | Open-weight models; quality varies by task |
| Operations | Provider runs it; you manage quotas and outages | You run GPUs, serving engines, scaling, and upgrades |
| Cost model | Per token; scales linearly with use | GPU capacity; cheaper only at high, steady utilization |
| Data control | Check data handling terms, regions, retention | Data stays in your environment |
| Latency | Network to provider; shared capacity | Under your control, if well provisioned |
| Change control | Provider may update models; pin versions where possible | You decide when versions change |

Many organizations use both, behind one **LLM gateway** that handles authentication, per-team quotas, routing and fallback between models, caching, logging of usage and cost, and data-loss controls (for example LiteLLM, Envoy AI Gateway, or API-management products with AI features).

### Version the whole behavior

Store prompts, model identifiers and parameters (temperature, maximum tokens), retrieval settings, tool definitions, and safety settings in version control. Deploy them through the same review and progressive rollout as code, and record the exact versions in each trace.

## 8. Retrieval-augmented generation (RAG)

**What it is.** Instead of relying only on what the model learned in training, the application searches your documents and puts the relevant passages into the prompt.

| Stage | Operational concerns |
|---|---|
| Ingestion | Connectors, parsing PDFs and HTML, change detection |
| Chunking | Chunk size and overlap affect answer quality; keep source and section metadata |
| Embedding | Model version must match for queries and documents; changing it means re-embedding everything |
| Indexing | Vector databases or search engines (often hybrid keyword plus vector search); replicas and backups |
| **Permission filtering** | Users must only retrieve documents they are allowed to see |
| Freshness and deletion | Updated and deleted documents must propagate to the index within a defined time (deletions are a privacy obligation) |
| Retrieved text is untrusted | Documents can contain prompt-injection attempts; treat them as data, never as instructions |

**Apply access control inside retrieval.** If you pick the top results first and then remove the ones the user may not see, you return fewer or worse results; if you forget the filter, you leak documents. The lab compares the approaches on synthetic documents:

```python
"""Offline evaluation of a toy retriever with permission filtering. No model needed.

Shows why access control must be applied inside retrieval (pre-filter) rather than
after picking the top results (post-filter), and how to score retrieval with an
evaluation set. Documents are synthetic.
"""
import re

DOCS = [
    {"id": "hr-1", "groups": {"hr"}, "text": "salary bands and pay review process for 2027"},
    {"id": "hr-2", "groups": {"hr"}, "text": "parental leave policy and pay during leave"},
    {"id": "eng-1", "groups": {"eng", "hr"}, "text": "on-call pay and compensation for weekend pages"},
    {"id": "eng-2", "groups": {"eng"}, "text": "how to rotate database credentials safely"},
    {"id": "eng-3", "groups": {"eng"}, "text": "runbook for database failover and replica lag"},
    {"id": "all-1", "groups": {"all"}, "text": "office opening hours and holiday calendar"},
]

EVAL_SET = [  # (question, user's groups, the document that should be found)
    ("what is the pay for on-call weekend pages", {"eng", "all"}, "eng-1"),
    ("how do I rotate database credentials", {"eng", "all"}, "eng-2"),
    ("database failover runbook", {"eng", "all"}, "eng-3"),
    ("when is the office open on holidays", {"eng", "all"}, "all-1"),
    ("pay during weekend leave", {"eng", "all"}, "eng-1"),
]


def tokens(text):
    return set(re.findall(r"[a-z0-9-]+", text.lower()))


def score(question, doc):
    return len(tokens(question) & tokens(doc["text"]))


def allowed(doc, groups):
    return bool(doc["groups"] & groups)


def retrieve_nofilter(question, groups, k):
    return sorted(DOCS, key=lambda d: score(question, d), reverse=True)[:k]   # ignores access


def retrieve_prefilter(question, groups, k):
    candidates = [d for d in DOCS if allowed(d, groups)]
    return sorted(candidates, key=lambda d: score(question, d), reverse=True)[:k]


def retrieve_postfilter(question, groups, k):
    top = sorted(DOCS, key=lambda d: score(question, d), reverse=True)[:k]
    return [d for d in top if allowed(d, groups)]       # may return fewer than k


for name, retrieve in (("no filter", retrieve_nofilter), ("post-filter", retrieve_postfilter),
                       ("pre-filter", retrieve_prefilter)):
    hits = leaks = 0
    for question, groups, expected in EVAL_SET:
        results = retrieve(question, groups, k=1)
        hits += any(d["id"] == expected for d in results)
        leaks += sum(not allowed(d, groups) for d in results)
    print(f"{name:<12} hit rate@1 = {hits}/{len(EVAL_SET)}, documents leaked = {leaks}")
```

Output: with no filter, one HR document leaks to an engineer; post-filtering stops the leak but misses a result (4 of 5); pre-filtering finds all 5 with no leaks.

## 9. Evaluating LLM applications

Without evaluation, every prompt or model change is a guess.

| Evaluation | How |
|---|---|
| Evaluation set | Representative questions or tasks with expected behavior and scoring criteria, including edge cases, refusals, and adversarial inputs; version it like code |
| Retrieval metrics | Did the right documents come back? (hit rate, recall at k) |
| Answer quality | Correctness, groundedness in sources, completeness, format |
| Automated graders | Code checks where possible (JSON valid, citation present); model-based graders ("LLM as judge") calibrated against human ratings and spot-checked |
| Safety tests | Prompt injection, data leakage, harmful content, tool misuse |
| Regression in CI | Run the evaluation set on every prompt, model, retrieval, or tool change; block releases on significant drops |
| Online signals | Task success, user feedback, escalation to humans, retries, abandonment |
| Cost and latency | Tokens per request, time to first token, total latency, per feature |

LLM outputs vary between runs, so evaluate on enough cases and repeat runs to separate real changes from noise.

## 10. LLM serving: how it uses the GPU

| Concept | Meaning |
|---|---|
| Prefill | Processing the input prompt; compute-heavy; determines **time to first token (TTFT)** |
| Decode | Generating output tokens one at a time; memory-bandwidth-heavy; determines **inter-token latency (ITL)** |
| KV cache | Stored attention keys and values for every token in flight; grows with context length × concurrent requests |
| Continuous batching | The engine adds and removes requests from the running batch at every step, keeping the GPU busy |
| Paged attention | KV cache stored in blocks to reduce fragmentation (vLLM) |
| Quantization | Smaller number formats (FP8, INT8, 4-bit) for weights and cache: less memory, often faster, possibly lower quality; evaluate |
| Tensor and pipeline parallelism | Splitting a model across several GPUs when it does not fit on one |
| Prefix caching | Reusing KV cache for shared prompt prefixes such as long system prompts |

### GPU memory: weights plus KV cache

```python
"""Estimate GPU memory for serving a large language model: weights plus KV cache.

The architecture numbers describe an 8-billion-parameter model with grouped-query
attention (32 layers, 8 key-value heads, head dimension 128). Use the numbers from
your model's configuration file; real servers also need memory for activations,
CUDA graphs, and fragmentation, so keep headroom.
"""
GIB = 1024 ** 3

params = 8.0e9
layers, kv_heads, head_dim = 32, 8, 128
gpu_memory_gib = 80
usable_fraction = 0.90                 # leave room for the runtime and activations

for name, bytes_per_param, kv_bytes in (("BF16 weights, BF16 cache", 2, 2),
                                        ("FP8 weights, FP8 cache", 1, 1),
                                        ("4-bit weights, BF16 cache", 0.5, 2)):
    weights_gib = params * bytes_per_param / GIB
    kv_per_token = 2 * layers * kv_heads * head_dim * kv_bytes      # keys and values
    free_gib = gpu_memory_gib * usable_fraction - weights_gib
    tokens = int(free_gib * GIB / kv_per_token)
    print(f"{name}:")
    print(f"  weights {weights_gib:5.1f} GiB, KV cache {kv_per_token / 1024:.0f} KiB per token")
    print(f"  room for about {tokens:,} cached tokens "
          f"= {tokens // 8192} concurrent requests at 8,192 tokens each")
```

In BF16 the weights take about 15 GiB and each token in flight 128 KiB of KV cache, leaving room for about 57 concurrent requests at 8,192 tokens each on an 80 GiB GPU. FP8 roughly doubles that. **Context length and concurrency, not request count, decide capacity.**

### Serving metrics and autoscaling

| Metric | Why |
|---|---|
| Time to first token (p50, p95) | Perceived responsiveness for streaming |
| Inter-token latency | Smoothness of streaming output |
| End-to-end latency | Total time per request |
| Requests running and waiting | Queueing: the best autoscaling signal |
| KV cache usage | Near 100% means preemption or rejection is coming |
| Tokens per second (input and output) | Throughput and cost per token |
| Errors, timeouts, rejected requests | Reliability |

```promql
# p95 time to first token. vLLM metric names change between versions: check its /metrics endpoint.
histogram_quantile(0.95, sum by (le) (rate(vllm:time_to_first_token_seconds_bucket[5m])))

# Requests waiting for a slot: scale out when this stays above zero
sum(vllm:num_requests_waiting)
```

**Scale on queue depth or concurrency, not CPU**: CPU is idle while the GPU is saturated. Scaling up is slow: a new GPU node may take minutes, and loading model weights more. Keep warm capacity for expected peaks, cache weights near the nodes (pre-pulled images or shared volumes), and use admission control to reject excess load quickly instead of queueing forever.

## 11. GPUs on Kubernetes

| Component | Role |
|---|---|
| NVIDIA GPU Operator | Installs and manages drivers, the container toolkit, the device plugin, and monitoring on GPU nodes |
| Device plugin | Advertises GPUs as a schedulable resource (`nvidia.com/gpu`) |
| DCGM exporter | GPU metrics for Prometheus: utilization, memory, temperature, errors |
| Dynamic Resource Allocation (DRA) | A newer Kubernetes API (GA in 1.34) for requesting devices with specific attributes and sharing them flexibly |
| Node pools, taints, and tolerations | Keep ordinary pods off expensive GPU nodes |

```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: llm-server
spec:
  replicas: 2
  selector:
    matchLabels:
      app: llm-server
  template:
    metadata:
      labels:
        app: llm-server
    spec:
      nodeSelector:
        gpu-type: example-80gb
      tolerations:
        - key: nvidia.com/gpu
          operator: Exists
          effect: NoSchedule
      containers:
        - name: vllm
          image: vllm/vllm-openai:PINNED_VERSION   # pin a reviewed version
          args: ["--model", "/models/example-8b-instruct", "--max-model-len", "8192",
                 "--gpu-memory-utilization", "0.90"]
          ports:
            - containerPort: 8000
          resources:
            limits:
              nvidia.com/gpu: 1
          startupProbe:
            httpGet:
              path: /health
              port: 8000
            periodSeconds: 10
            failureThreshold: 60   # allow up to 10 minutes to load weights
          readinessProbe:
            httpGet:
              path: /health
              port: 8000
          volumeMounts:
            - name: models
              mountPath: /models
              readOnly: true
            - name: shm
              mountPath: /dev/shm
      volumes:
        - name: models
          persistentVolumeClaim:
            claimName: model-weights
        - name: shm
          emptyDir:
            medium: Memory
            sizeLimit: 8Gi
```

### Sharing GPUs

| Method | Isolation | Use for |
|---|---|---|
| Whole GPU per pod | Full | Large models, production serving |
| MIG (Multi-Instance GPU, on supported data-center GPUs) | Hardware partitions with separate memory and compute | Several small models or tenants with isolation |
| Time-slicing | None for memory; pods take turns | Development, light inference, notebooks |
| MPS (Multi-Process Service) | Limited | Several cooperative processes sharing compute |

### GPU monitoring and failures

```promql
# GPU memory used as a fraction of total, per GPU (DCGM exporter, values in MiB)
DCGM_FI_DEV_FB_USED / (DCGM_FI_DEV_FB_USED + DCGM_FI_DEV_FB_FREE)
```

- **"GPU utilization" is misleading**: it reports the share of time any kernel was running, not how much of the GPU was used. Use profiling metrics (streaming multiprocessor activity) and tokens per second per GPU for efficiency.
- **Driver and CUDA compatibility**: container images need a CUDA version supported by the node's driver; upgrade drivers deliberately with the GPU Operator.
- **Hardware faults**: NVIDIA Xid errors in kernel logs (`dmesg`), ECC errors, and thermal throttling. Drain and replace faulty nodes automatically (health checks plus node problem detection).

## 12. Training and batch jobs on shared GPU clusters

| Need | Tool or practice |
|---|---|
| Fair sharing between teams | Queues with quotas and borrowing (Kueue), priorities and preemption |
| Distributed jobs that need all workers at once | Gang scheduling (Kueue, Volcano) to avoid partial starts that waste GPUs |
| Topology | Place workers close together for fast GPU-to-GPU networking |
| Interruption | Checkpoint frequently; resume automatically |
| Idle detection | Stop idle notebooks and abandoned jobs |

## 13. Cost

GPU capacity and tokens dominate AI costs (chapter 36).

| Lever | Effect |
|---|---|
| Choose the smallest model that meets the quality bar | Often a large reduction; evaluate to prove it |
| Batching and high utilization | More tokens per GPU-hour |
| Quantization | More concurrency per GPU, sometimes fewer GPUs |
| Prompt and prefix caching | Fewer tokens processed |
| Shorter prompts and outputs | Fewer tokens; set maximum output tokens |
| Retry and loop limits | Agents and retries can multiply tokens; cap steps and spending per request |
| Scale to zero for development | No idle GPUs at night |
| Spot capacity for training with checkpoints | Discounted compute |

Track **cost per successful task** (per resolved ticket, per generated report), not just cost per token: a cheaper model that needs three attempts may cost more.

## 14. Security for models and AI features

### Model supply chain

- Download models only from trusted sources; record their origin, version, and hash; sign and verify where possible (model signing with Sigstore is emerging).
- Prefer formats that cannot execute code on load (**safetensors**) over pickle-based files; scan model files.
- Avoid options that run code shipped with a model (for example `trust_remote_code`) unless that code is reviewed and pinned.
- Treat serving engines, CUDA images, and libraries as dependencies to patch (chapter 23).

### Risks in LLM applications

| Risk (from the OWASP Top 10 for LLM applications) | Controls |
|---|---|
| Prompt injection (direct, or hidden in retrieved documents and tool output) | Treat all retrieved and tool content as untrusted data; separate instructions from data; restrict what the model can do |
| Sensitive information disclosure | Permission-aware retrieval, data minimization, redaction in logs and traces |
| Excessive agency | Least-privilege tools, allow-lists, human approval for high-impact actions, deterministic validation of tool arguments |
| Improper output handling | Never execute or render model output without validation and escaping (SQL, shell, HTML) |
| Unbounded consumption | Rate limits, token budgets, timeouts, maximum agent steps |
| Supply chain and poisoning | Trusted models and data sources, provenance, evaluation after every change |
| Vector and embedding weaknesses | Access control and tenant isolation in vector stores |

**Prompt text is not an authorization mechanism.** "Never reveal salaries" in a system prompt does not protect data; access control in retrieval and tools does. Regulations (for example the EU AI Act) add obligations depending on the use case: involve legal and compliance teams early.

## 15. Running AI platforms (for senior engineers)

| Topic | Guidance |
|---|---|
| Platform capabilities | Shared GPU pools with quotas, model gateway, model registry, evaluation service, vector stores, and paved-road templates for AI features (chapter 34) |
| SLOs for AI features | Include quality (evaluation scores, task success) alongside availability and latency; define error budgets for both |
| Change management | Prompts, models, retrieval, and tools all go through review, evaluation gates, and progressive rollout |
| Incident response | Model quality regressions are incidents: detect with online signals, roll back model or prompt versions, and run postmortems (chapter 29) |
| Build versus buy | Hosted APIs for speed and quality; self-hosting for data control or steady high volume; revisit as prices and models change |
| Capacity planning | GPU supply is constrained: reservations, multiple regions or providers, and admission control |
| Governance | Inventory of AI features and models with owners, data used, risk level, evaluation evidence, and approvals |

## 16. Troubleshooting guide

| Symptom | Likely cause | Fix |
|---|---|---|
| Endpoint healthy but users complain about answers | Quality regression: prompt or model change, stale or broken retrieval, permission filter too strict, truncated context | Compare evaluation runs across versions; inspect traces with retrieved documents; roll back the change |
| Time to first token rising | Queueing (requests waiting), long prompts, prefill contention | Scale out on waiting requests; limit prompt length; prefix caching |
| Out-of-memory errors or preempted requests | KV cache exhausted by long contexts and high concurrency | Lower maximum context or concurrency, quantize the cache, add GPUs |
| Pods stuck Pending | No GPU nodes free, missing toleration, quota exhausted | Check node pools and autoscaler events, tolerations, and queue quotas |
| Pods restart during startup | Model load slower than probes allow | Startup probe with a longer threshold; faster weight loading |
| CUDA errors at container start | Image CUDA version not supported by the node driver | Align image and driver versions; GPU Operator upgrade plan |
| Model accuracy dropping slowly | Data or concept drift; upstream pipeline bug | Drift monitoring; check data pipelines; retrain on validated data |
| Different predictions offline and online | Training-serving skew | Shared feature definitions; parity tests |
| Token bill spiked | Agent loops, retries, longer prompts, a new feature without quotas | Per-feature cost metrics, step and token limits, gateway quotas |
| Leaked document in an answer | Retrieval not permission-aware, or the index missed a permission change | Pre-filter by permissions; propagate access changes and deletions |

## 17. Practice labs

### Lab 1: GPU memory estimation (basic)

Run the estimator in section 10. Change the context length to 32,768 tokens and the concurrency target to 20 requests; how many GPUs do you need? Read the configuration file of an open model you know and plug in its real layer count, KV heads, and head dimension.

### Lab 2: permission-aware retrieval (basic)

Run the retrieval lab in section 8. Add a user in the `hr` group and three evaluation questions for them. Then add a deleted document that is still in the index, and design the process that guarantees deletions reach the index within one hour.

### Lab 3: an evaluation set (intermediate)

Write 30 evaluation cases for a document-answering assistant over synthetic documents: normal questions, questions with no answer in the documents, questions the user is not allowed to ask about, and prompt-injection text placed inside a document. Define how each is scored and which scores block a release.

### Lab 4: serve a small model on CPU (intermediate)

Run a small open model with an OpenAI-compatible server on CPU (for example vLLM's CPU backend or llama.cpp's server). Send concurrent requests, scrape the metrics endpoint, and build a dashboard with time to first token, waiting requests, and tokens per second.

### Lab 5: an LLM gateway (intermediate)

Put a gateway (for example LiteLLM) in front of two model endpoints. Configure per-team API keys with token quotas, a fallback model when the primary fails, and usage logging. Test the quota and the fallback.

### Lab 6: GPU scheduling (advanced)

In a cluster with a GPU node pool (cloud test account), install the GPU Operator, deploy the vLLM Deployment from section 11 with a small model, and check DCGM metrics. Then add Kueue with two queues and quotas and submit batch jobs from two teams.

### Lab 7: model release pipeline (advanced)

Build a pipeline that trains a small scikit-learn model on synthetic data, records the run in MLflow, evaluates it against the current production model, registers it only if it is better, and deploys it as a shadow, then as a canary, with a one-command rollback.

### Lab 8: AI platform design (senior)

Design the platform for 15 teams building AI features: model access (hosted and self-hosted), gateway, quotas and cost reporting, evaluation service and release gates, retrieval and permission model, security controls, GPU capacity strategy, and incident response for quality regressions.

## 18. Interview questions

<details><summary><b>1. (Basic) How is deploying a model different from deploying code?</b></summary>

Behavior depends on data, features, model weights, prompts, retrieval indexes, and runtime settings as well as code. You must version and evaluate all of them, monitor quality as well as service health, and keep a fallback model or behavior.

</details>

<details><summary><b>2. (Basic) What is data drift, and does it mean you must retrain?</b></summary>

Data drift is a change in input distributions compared with training data. It is a signal to investigate, not an automatic retrain: the cause may be a broken pipeline or a measurement change, and retraining on bad data makes things worse.

</details>

<details><summary><b>3. (Basic) What is training-serving skew?</b></summary>

When features are computed differently in training and in serving, so the model sees different inputs in production than it learned from. Prevent it with shared feature definitions (feature stores) and parity tests.

</details>

<details><summary><b>4. (Intermediate) What limits how many concurrent requests an LLM server can handle?</b></summary>

Mostly GPU memory for the KV cache, which grows with context length times concurrent requests, after the model weights are loaded. Quantization, shorter contexts, prefix caching, and more GPUs raise the limit; continuous batching keeps the GPU busy.

</details>

<details><summary><b>5. (Intermediate) Which metrics would you use to autoscale an LLM service?</b></summary>

Queue depth (requests waiting) or concurrency per replica, informed by time to first token and KV cache usage. CPU is a poor signal because the GPU is the bottleneck. Account for slow scale-up (node provisioning and model loading) with warm capacity.

</details>

<details><summary><b>6. (Intermediate) How should access control work in a RAG system?</b></summary>

Enforce permissions inside retrieval, filtering candidates by the user's rights before ranking, and propagate permission changes and deletions to the index quickly. Never rely on the prompt to hide data, and treat retrieved text as untrusted.

</details>

<details><summary><b>7. (Advanced) The model endpoint is healthy, but customers complain. How do you investigate?</b></summary>

Check what changed: model version, prompt, retrieval index or embeddings, permission filters, tools, serving settings such as truncation or quantization. Compare evaluation results across versions, inspect traces with retrieved context, look at latency distributions and timeouts, and check for evaluation blind spots. Roll back the suspected change.

</details>

<details><summary><b>8. (Advanced) What are the main security risks of an LLM agent with tools?</b></summary>

Prompt injection through user input, documents, or tool output; excessive permissions on tools; unvalidated outputs used as commands or queries; data leakage; and runaway consumption. Mitigate with least-privilege tools, argument validation, human approval for high-impact actions, budgets, and treating all retrieved content as data.

</details>

<details><summary><b>9. (Senior) Hosted model API or self-hosted model?</b></summary>

Compare quality on your evaluation set, data handling requirements, latency, cost at expected volume and utilization, operational capability (GPUs, engines, upgrades), and change control. Hosted APIs are usually faster to adopt; self-hosting pays off with data constraints or steady, high volume. Many organizations use both behind a gateway.

</details>

<details><summary><b>10. (Senior) How would you define SLOs for an AI feature?</b></summary>

Combine service SLOs (availability, time to first token, end-to-end latency) with quality SLOs (evaluation scores on a fixed set, online task success or escalation rates), and cost guardrails. Quality regressions consume a quality error budget and trigger rollbacks like outages.

</details>

## 19. Cheat sheet

| Topic | Remember |
|---|---|
| Versions | Code, data, features, model, prompts, retrieval, tools, runtime |
| Two healths | Service reliability and model quality |
| Release | Registry → shadow → canary → full, with fallback |
| Monitoring | Drift (input, prediction, concept), ground truth, business outcomes |
| RAG | Permission filter inside retrieval; freshness and deletion; retrieved text is untrusted |
| Evaluation | Versioned eval set, gates in CI, calibrated graders, online signals |
| GPU memory | Weights + KV cache (context × concurrency) + headroom |
| Serving metrics | TTFT, inter-token latency, waiting requests, KV cache usage, tokens/s |
| Autoscaling | On queue depth or concurrency, not CPU; warm capacity |
| Security | Safe model formats, least-privilege tools, budgets, output validation |

| Command | Purpose |
|---|---|
| `nvidia-smi` | GPU memory, utilization, processes on a node |
| `kubectl describe node NODE` | Allocatable `nvidia.com/gpu` and taints |
| `curl -s localhost:8000/metrics` | Serving engine metrics (vLLM) |
| `dmesg \| grep -i xid` | GPU fault messages in kernel logs |

## References

- [Google Cloud: MLOps continuous delivery and automation pipelines](https://docs.cloud.google.com/architecture/mlops-continuous-delivery-and-automation-pipelines-in-machine-learning)
- [MLflow documentation](https://mlflow.org/docs/latest/)
- [KServe documentation](https://kserve.github.io/website/)
- [vLLM documentation: production metrics](https://docs.vllm.ai/en/latest/usage/metrics/)
- [NVIDIA GPU Operator](https://docs.nvidia.com/datacenter/cloud-native/gpu-operator/latest/)
- [Kubernetes: Dynamic Resource Allocation](https://kubernetes.io/docs/concepts/scheduling-eviction/dynamic-resource-allocation/)
- [Kueue documentation](https://kueue.sigs.k8s.io/docs/)
- [OWASP Top 10 for LLM applications](https://genai.owasp.org/llm-top-10/)
- [Hugging Face: safetensors](https://huggingface.co/docs/safetensors/)
- [Feast feature store](https://docs.feast.dev/)

---

[Index](../../README.md) · [← 39 Testing](../39-testing-quality/README.md) · [41 AI-assisted operations →](../41-ai-assisted-operations/README.md)

*Last reviewed 2026-12-04. Version-specific details: see [current guidance](../../about/CURRENT-STATUS.md).*
