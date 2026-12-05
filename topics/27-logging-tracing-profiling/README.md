# 27 · Logging, tracing, profiling, and eBPF

[Index](../../README.md) · [← 26 Prometheus and Grafana](../26-prometheus-grafana/README.md) · [28 SLOs and error budgets →](../28-sre-slos-error-budgets/README.md)

> **In short:** Logs record what happened, traces show where a request spent its time, profiles show where code spends CPU and memory, and eBPF lets you observe the kernel and applications without changing them. This chapter teaches structured logging, log pipelines and storage, querying logs, reading and analyzing traces, profiling and flame graphs, eBPF tools, correlating all signals during an investigation, and designing logging and tracing platforms.

**Before you start:** Observability concepts and OpenTelemetry (chapter 25), Linux basics (chapter 02), and some Python for the labs.  
**Related topics:** [02 Linux](../02-linux-operating-systems/README.md) · [25 Observability and OpenTelemetry](../25-observability-opentelemetry/README.md) · [26 Prometheus and Grafana](../26-prometheus-grafana/README.md) · [29 Incidents and on-call](../29-incidents-oncall/README.md) · [31 Performance and capacity](../31-performance-capacity/README.md) · [44 Troubleshooting method](../44-troubleshooting-method/README.md) · [57 Security operations](../57-security-operations-incident-response/README.md) · [59 Linux performance](../59-linux-performance-tuning/README.md)

**Who needs this chapter:**

| Role | Priority | What to focus on |
|---|---|---|
| DevOps engineer | Core | Structured logs and log pipelines |
| SRE | Core | Tracing and profiling to find root causes |
| Platform engineer | Useful | Logging, tracing, and profiling platforms |

## Contents

- [1. Writing useful logs](#1-writing-useful-logs)
- [2. Log pipelines](#2-log-pipelines)
- [3. Storing logs](#3-storing-logs)
- [4. Querying logs](#4-querying-logs)
- [5. Reading traces](#5-reading-traces)
- [6. Tracing asynchronous and complex flows](#6-tracing-asynchronous-and-complex-flows)
- [7. Profiling](#7-profiling)
- [8. eBPF](#8-ebpf)
- [9. Putting the signals together: an investigation](#9-putting-the-signals-together-an-investigation)
- [10. Logging and tracing platforms (for senior engineers)](#10-logging-and-tracing-platforms-for-senior-engineers)
- [11. Troubleshooting guide](#11-troubleshooting-guide)
- [12. Practice labs](#12-practice-labs)
- [13. Interview questions](#13-interview-questions)
- [14. Cheat sheet](#14-cheat-sheet)
- [References](#references)

---

**How to read this chapter.** Sections 1–4 cover logs: writing good ones, moving them through a pipeline, storing, and querying them. Sections 5–6 cover traces: how to read them and how to find the real bottleneck. Sections 7–8 cover profiling and eBPF. Section 9 puts everything together in an investigation. Section 10 is for senior engineers designing these platforms. Sections 11–14 are for practice.

## 1. Writing useful logs

### Structured logs

**What they are.** Each log line is a record with named fields, usually one JSON object per line, instead of free text.

```text
Free text:  2026-11-29 10:15:02 ERROR payment failed for order A1B2 (provider examplepay)
Structured: {"timestamp":"2026-11-29T10:15:02.120Z","level":"ERROR","event":"payment.failed","order_id":"A1B2","provider":"examplepay","trace_id":"4bf92f35...","service.name":"shop-api"}
```

**Why it matters.** Structured logs can be filtered, grouped, and counted reliably ("all `payment.failed` events for provider X in the last hour, grouped by error type"). Free text needs fragile regular expressions that break when someone rewords a message.

### Fields every log line should have

| Field | Example | Why |
|---|---|---|
| `timestamp` | `2026-11-29T10:15:02.120Z` | UTC (or explicit offset), millisecond precision, from synchronized clocks |
| `level` | `INFO`, `ERROR` | Filtering and alerting |
| `service.name`, `service.version`, environment | `shop-api`, `1.4.2`, `prod` | Which code produced it |
| `event` | `payment.failed` | A stable name to search and count, independent of the message wording |
| `message` | `payment failed` | Human-readable summary |
| `trace_id`, `span_id` | `4bf92f35...` | Jump from a log line to its trace (and back) |
| Context fields | `order_id`, `route`, `tenant`, `duration_ms` | What you will filter by |
| Error fields | `error.type`, `error.message`, `error.stack` | Group failures; keep the stack trace in **one** field |

### Log levels by operational meaning

| Level | Meaning | Example |
|---|---|---|
| `DEBUG` | Detail for developers; off in production by default | Values inside a calculation |
| `INFO` | Normal, notable events | Order accepted, job finished |
| `WARN` | Something unexpected that the system handled | A retry succeeded; a fallback was used |
| `ERROR` | An operation failed and someone may need to act | Payment failed after all retries |
| `FATAL` / `CRITICAL` | The process cannot continue | Required configuration missing at startup |

Expected conditions (a user typed a wrong password) are not errors of your service; logging them as `ERROR` drowns real problems. If something repeats thousands of times per second, **rate-limit or aggregate** it, but keep a count so suppression does not hide the scale.

### What never to log

Passwords, tokens, API keys, authorization headers, session cookies, full payment card numbers, and whole request or response bodies with customer data. Logs are copied to many systems and kept for a long time; a secret in a log is a leaked secret. Redact in the application **and** in the pipeline (section 2), and test redaction with fake sensitive values.

### Example: structured logs with the standard library

```python
"""Structured JSON logs with the standard library: consistent fields, trace correlation, and redaction."""
import json, logging, re, sys, time, traceback, uuid

SERVICE = {"service.name": "shop-api", "service.version": "1.4.2", "deployment.environment.name": "dev"}
SECRET_KEYS = {"password", "authorization", "token", "card_number"}
EMAIL = re.compile(r"[\w.+-]+@[\w-]+\.[\w.]+")

def redact(value):
    if isinstance(value, dict):
        return {k: ("[REDACTED]" if k.lower() in SECRET_KEYS else redact(v)) for k, v in value.items()}
    if isinstance(value, str):
        return EMAIL.sub("[EMAIL]", value)
    return value

class JsonFormatter(logging.Formatter):
    def format(self, record):
        entry = {
            "timestamp": time.strftime("%Y-%m-%dT%H:%M:%S", time.gmtime(record.created)) + f".{int(record.msecs):03d}Z",
            "level": record.levelname,
            "logger": record.name,
            "event": getattr(record, "event", None),
            "message": record.getMessage(),
            **SERVICE,
            "trace_id": getattr(record, "trace_id", None),
            **redact(getattr(record, "fields", {})),
        }
        if record.exc_info:
            entry["error.type"] = record.exc_info[0].__name__
            entry["error.stack"] = "".join(traceback.format_exception(*record.exc_info))  # one field, not many lines
        return json.dumps({k: v for k, v in entry.items() if v is not None})

handler = logging.StreamHandler(sys.stdout)
handler.setFormatter(JsonFormatter())
log = logging.getLogger("shop.checkout")
log.addHandler(handler)
log.setLevel(logging.INFO)

trace_id = uuid.uuid4().hex                      # in real code: the current OpenTelemetry span's trace ID
log.info("order accepted", extra={"event": "order.accepted", "trace_id": trace_id,
         "fields": {"order_id": "A1B2", "amount_cents": 4999, "customer_email": "ana@example.com",
                    "password": "hunter2"}})
try:
    1 / 0
except ZeroDivisionError:
    log.exception("payment failed", extra={"event": "payment.failed", "trace_id": trace_id,
                  "fields": {"order_id": "A1B2", "provider": "examplepay", "authorization": "Bearer abc"}})
log.debug("this line is below the configured level and is not written")
```

In real services, use your language's structured logging library (for example `structlog` for Python, `slog` for Go, Logback with a JSON encoder for Java) and the OpenTelemetry logging integration, which adds the current `trace_id` and `span_id` automatically.

### Where logs go

- **Containers**: write to **standard output and standard error**; the runtime stores them in files on the node (`/var/log/pods/...`) and the logging agent collects them. Do not write log files inside containers.
- **Hosts**: systemd services log to the journal (`journalctl -u NAME`); other software writes files (rotate them with `logrotate`).
- **Kinds of logs**: application logs (for engineers), **access logs** (one line per request from proxies and load balancers), and **audit logs** (who did what, kept tamper-resistant and longer). Treat them as different data sets with different retention and access rules.

## 2. Log pipelines

```mermaid
flowchart LR
  A[Applications: stdout, files, journal] --> B[Agent on each node: Fluent Bit, Vector, OpenTelemetry Collector, Grafana Alloy]
  B --> C[Processing: parse, enrich with Kubernetes metadata, redact, drop, sample]
  C --> D[Buffer and route]
  D --> E[(Search backend: Loki, Elasticsearch or OpenSearch, ClickHouse, cloud logging)]
  D --> F[(Archive: object storage)]
  D --> G[Security tools: SIEM]
```

| Stage | Watch out for |
|---|---|
| Collection | Log rotation races (lines lost), the container runtime's file format, permissions, duplicate collection after agent restarts |
| **Multiline** messages | A stack trace printed as many lines becomes many unrelated events. Log the stack trace inside one JSON field, or configure multiline parsing |
| Parsing | Mixed formats from one service; parse failures should be visible, not silently dropped |
| Enrichment | Kubernetes namespace, pod, and labels; cluster and region |
| Redaction | Secrets and personal data removed or masked before storage |
| Buffering and backpressure | Memory buffers lose data on crashes; file system buffers survive restarts; when the backend is slow, agents must buffer, then drop, rather than stall applications |
| Routing | Security logs to the SIEM, application logs to the search backend, everything to cheap archive storage |

### An example agent configuration (OpenTelemetry Collector)

```yaml
receivers:
  filelog:
    include: [/var/log/pods/*/*/*.log]
    start_at: end
    include_file_path: true
    operators:
      - type: container            # parse container runtime formats; add namespace, pod, container from the path
      - type: json_parser          # parse application JSON into attributes
        if: 'body matches "^\\{"'
        parse_from: body
        parse_to: attributes

processors:
  memory_limiter:
    check_interval: 1s
    limit_percentage: 80
    spike_limit_percentage: 20
  transform/redact:
    log_statements:
      - context: log
        statements:
          - delete_key(attributes, "authorization")
          - replace_pattern(body, "password=\\S+", "password=***")
  batch: {}

exporters:
  otlphttp/logs:
    endpoint: https://logs.example.internal

service:
  pipelines:
    logs:
      receivers: [filelog]
      processors: [memory_limiter, transform/redact, batch]
      exporters: [otlphttp/logs]
```

| Agent | Notes |
|---|---|
| Fluent Bit | Very lightweight, widely used on Kubernetes |
| Vector | High performance, powerful transformation language (VRL) |
| OpenTelemetry Collector | One agent for logs, metrics, and traces (chapter 25) |
| Grafana Alloy | Grafana's agent (Promtail is deprecated in its favor) |
| Cloud agents | CloudWatch agent, Azure Monitor Agent, Google Ops Agent |

## 3. Storing logs

| Backend style | How it indexes | Good for | Cost profile |
|---|---|---|---|
| Full-text search engines (Elasticsearch, OpenSearch, Splunk) | Indexes the content of every field | Fast searches on any field; security investigations | Expensive at high volume (storage and indexing) |
| Label-indexed stores (Grafana Loki) | Indexes only a few labels; scans content at query time | Cheap storage of large volumes when queries filter by labels first | Queries over huge time ranges without good labels are slow |
| Columnar stores (ClickHouse-based systems) | Columns per field, compressed | Analytics and aggregations over structured logs | Efficient for structured data; needs schema care |
| Cloud logging services | Managed | Low operations; integrated with the cloud | Per-gigabyte ingestion and retention pricing |

**Retention tiers:** keep recent logs **searchable** (days to weeks), older logs in cheap **archive** storage (months to years, restored when needed), and delete them on schedule. Archive and searchable retention are different capabilities: "we keep logs for a year" may mean "but searching them takes a day".

**Labels in Loki are like metric labels**: keep them bounded (namespace, app, level), never user IDs or request IDs, or the index explodes. High-cardinality values stay in the log content and are filtered at query time.

## 4. Querying logs

### Command line

```bash
kubectl logs deploy/shop-api -n shop --since=15m | jq -c 'select(.level=="ERROR")'
kubectl logs pod/shop-api-7d9c -n shop --previous            # the crashed container's last logs
journalctl -u nginx --since "30 min ago" -p warning
jq -r 'select(.level=="ERROR") | [.timestamp, .event, .["error.type"], .trace_id] | @tsv' app.log
```

### LogQL (Grafana Loki)

```text
# Error lines from one app, parsed as JSON, filtered by field
{namespace="shop", app="shop-api"} |= "error" | json | level="ERROR"

# Everything for one trace across services
{namespace="shop"} | json | trace_id="4bf92f3577b34da6a3ce929d0e0e4736"

# A metric from logs: 5xx responses per route per second
sum by (route) (rate({app="shop-api"} | json | status >= 500 [5m]))
```

Start queries with **label selectors** (cheap), then line filters (`|=`), then parsers (`| json`), then field filters. Similar query languages: KQL in Azure (chapter 20), CloudWatch Logs Insights (chapter 19), and the Lucene or SQL-style queries of Elasticsearch and OpenSearch.

## 5. Reading traces

A **trace** is the tree of **spans** for one request. Each span has a name, start time, duration, parent, attributes, events, status, and links (chapter 25).

```text
GET /checkout ──────────────────────────────────────────────────── 1200 ms
  auth.verify_token ──                                                50 ms
  cart.load ─────────────────────────────────────────                840 ms
    SELECT cart_items ──                                              50 ms
    SELECT price (item 1) ──                                          50 ms
    SELECT price (item 2) ──                                          50 ms
    SELECT price (item 3) ──                                          50 ms
  payment.authorize ──────────────                                   245 ms
```

### Patterns to recognize

| Pattern in the waterfall | Usually means |
|---|---|
| Many identical short calls one after another | **N+1 queries**: one query per item instead of one query for all |
| Calls one after another that could run at the same time | Missed parallelism |
| A long **gap** inside a span with no child spans | Uninstrumented work: CPU-heavy code, lock waits, garbage collection, or a library without instrumentation |
| The same call repeated with growing gaps | Retries with backoff (check whether retries amplify an outage) |
| A long span at the very start of a consumer trace | Time waiting in a queue |
| Fast server span, slow client span | Network, connection pool waits, DNS, TLS handshakes, or a proxy |

### Self time versus total time

A span's **total** time includes its children; its **self** time is the part not covered by children. The longest span is not automatically the cause: in the example, `cart.load` takes 840 ms, but only 200 ms of that is its database queries. The other 640 ms is self time: work that is not instrumented. Add spans (or profile it) before concluding anything. Missing instrumentation shifts the apparent blame.

### Finding traces

Trace backends let you search by service, operation, duration, status, and attributes. In Grafana Tempo's TraceQL, for example:

```text
{ resource.service.name = "shop-api" && span.http.response.status_code >= 500 }
{ resource.service.name = "shop-api" && duration > 2s }
```

**Get from a metric to a trace with exemplars**: a latency graph with exemplars shows dots that link to example traces from that moment. From a log line, follow its `trace_id`.

## 6. Tracing asynchronous and complex flows

- **Messaging**: the producer injects context into the message; the consumer either continues the trace (one long trace) or starts a new one **linked** to the producer's span. Long delays and batches usually call for links.
- **Fan-out**: one request calling many services in parallel; the critical path is the slowest branch, not the sum.
- **Retries**: each attempt should be its own span, with an attribute for the attempt number.
- **Batch jobs**: one span per batch with links to the traces of the items, plus metrics for throughput and failures.
- **Sampling**: traces are sampled evidence (chapter 25). A missing trace does not prove a request did not happen.

## 7. Profiling

**What it is.** Measuring where a program spends resources, by sampling its call stacks many times per second.

| Profile type | Answers | Example finding |
|---|---|---|
| CPU (on-CPU) | Which code uses CPU time? | JSON serialization takes 40% of CPU |
| Off-CPU / wall clock | Where are threads **waiting**? | Waiting on locks, I/O, or a slow DNS lookup |
| Heap / allocations | What allocates memory, and what keeps it? | A cache that never evicts; allocation churn causing garbage collection |
| Lock / mutex contention | Which locks block threads? | A global lock around a connection pool |
| Goroutines / threads | What are all threads doing right now? | Thousands of goroutines stuck on one channel |

### Flame graphs

```text
 ┌───────────────────────────────────────────── handler ─────────────────────────────────────────────┐
 ├──────────────────────── slow_dedupe ─────────────────────────┐┌─ json.dumps ─┐┌─ db.query ─┐
 │                       list.__contains__                       ││              ││            │
```

- Each box is a function; boxes above are functions it called.
- **Width** = share of samples in which the function was on the stack (how much time it accounts for).
- The x-axis is **not** time: boxes are sorted alphabetically or merged, not shown in order of execution.
- Look for **wide plateaus** at the top: functions that themselves burn the time.
- **Differential flame graphs** compare two profiles (before and after a release).

### Tools by language

| Language | Tools |
|---|---|
| Any native code on Linux | `perf record -F 99 -g -p PID -- sleep 30`, then flame graph scripts |
| Go | Built-in `pprof` (`net/http/pprof`), `go tool pprof -http=:8081 URL/debug/pprof/profile?seconds=30` |
| Java and JVM | Java Flight Recorder (`jcmd PID JFR.start duration=60s filename=rec.jfr`), async-profiler |
| Python | `py-spy record -o profile.svg --pid PID` (no code changes), `cProfile` for development |
| Node.js | `--cpu-prof`, Chrome DevTools, Clinic.js |
| .NET | `dotnet-trace`, `dotnet-counters` |

A quick start with Python's built-in profiler:

```python
"""CPU profiling with the standard library: which function uses the time?"""
import cProfile, pstats, io

def slow_dedupe(items):
    seen, out = [], []
    for item in items:
        if item not in seen:          # list membership: O(n) per check
            seen.append(item)
            out.append(item)
    return out

def fast_dedupe(items):
    return list(dict.fromkeys(items))  # keeps order, O(1) membership

def handler():
    data = [i % 3000 for i in range(30000)]
    slow_dedupe(data)
    fast_dedupe(data)

profiler = cProfile.Profile()
profiler.enable()
handler()
profiler.disable()
out = io.StringIO()
pstats.Stats(profiler, stream=out).sort_stats("cumulative").print_stats(5)
print("\n".join(line for line in out.getvalue().splitlines() if "dedupe" in line or "ncalls" in line))
```

### Continuous profiling

Profilers that run all the time at low overhead (Grafana Pyroscope, Parca, and the cloud providers' profilers) keep a history of profiles per service and version, so you can compare "before and after the deploy" without reproducing the problem. OpenTelemetry is adding profiles as a signal; check its status for your language.

### Practical issues

- **Symbols**: stripped binaries and JIT-compiled code show as unknown frames; ship symbols or use runtime-aware profilers.
- **Frame pointers**: many native stack walkers need them; several Linux distributions now build packages with frame pointers enabled, which improves profiling of system libraries.
- **Containers**: profilers on the host need access to the container's process namespace and binaries.
- **Overhead and safety**: sampling at about 100 Hz is usually cheap, but test first; heap profiling can be more expensive; profiles can contain sensitive function arguments in some tools.

## 8. eBPF

**What it is.** A Linux kernel technology for running small, verified programs inside the kernel when events happen (system calls, function entries, network packets, scheduler events). The kernel's **verifier** checks each program for safety before it runs; programs share data with user space through **maps**.

**What it gives operators:** visibility without changing or restarting applications: which processes start, which files are opened, network connections and retransmissions, disk and scheduler latency, even application-level details such as HTTP requests.

| Tool family | Examples |
|---|---|
| Ready-made command-line tools (BCC) | `execsnoop` (new processes), `opensnoop` (file opens), `biolatency` (disk I/O latency histogram), `runqlat` (time waiting for a CPU), `tcpconnect`, `tcpretrans`, `profile` |
| One-liners and scripts | `bpftrace` |
| Networking and security | Cilium and Hubble (network flows), Tetragon and Falco (runtime security) |
| Observability agents | Continuous profilers (Parca, Pyroscope eBPF agents), OpenTelemetry's eBPF-based instrumentation (donated from Grafana Beyla), Pixie |

```bash
sudo execsnoop-bpfcc                     # every new process (names vary: execsnoop, execsnoop-bpfcc)
sudo opensnoop-bpfcc -p 1234             # files opened by one process
sudo biolatency-bpfcc 10 1               # disk I/O latency histogram over 10 seconds
sudo runqlat-bpfcc 10 1                  # how long runnable threads waited for a CPU
sudo tcpretrans-bpfcc                    # TCP retransmissions as they happen
sudo bpftrace -e 'tracepoint:raw_syscalls:sys_enter { @[comm] = count(); }'   # system calls per process
```

**Requirements and risks:**
- A reasonably recent kernel with BTF (BPF Type Format) support makes tools portable across kernel versions.
- eBPF needs high privileges (`CAP_BPF`, `CAP_PERFMON`, or root). An eBPF agent is a **privileged component**: review it, limit who can deploy it, and patch it like any other critical software.
- It is low overhead, not zero overhead: probes on very hot paths can slow systems down.
- It can see sensitive data (packet contents, function arguments); control access to its output.

## 9. Putting the signals together: an investigation

**Scenario:** after a deployment, p99 latency of `/checkout` doubles while average CPU stays low.

1. **Scope it** with metrics: which route, region, version, and customers? When exactly did it start? (Compare with the deployment annotation.)
2. **Compare traces**: open exemplar traces of slow requests and of normal ones from the same route and time. Where is the extra time? A child span (a dependency), a gap (uninstrumented work), or queueing before the request started?
3. **Test the hypothesis with the right tool**: if the time is self time in the service, look at a CPU or off-CPU profile of the new version versus the old one. If it is waiting, check locks, connection pools, and dependency metrics.
4. **Check the system level** if the application view is unclear: `runqlat` for CPU contention, `biolatency` for disk, `tcpretrans` for network trouble, CPU throttling metrics for containers (chapter 26).
5. **Change one thing and compare** equivalent traffic before and after.

**"Logs show no errors, but users report failures."** Absence of evidence means something only after you validate the observation path: failures may happen before requests reach your code (DNS, TLS, load balancer, client), logs may be dropped or rate-limited, the error may be logged at a filtered level, the application may log success before the failure, sampling may hide traces, or users may see timeouts the server never noticed. Check each layer, from the client inward.

## 10. Logging and tracing platforms (for senior engineers)

| Topic | Guidance |
|---|---|
| Log schema | A small required schema (timestamp, level, service, version, environment, event, trace IDs) enforced by service templates and checked in CI or at the pipeline |
| Data governance | Classify log data; redact by default; restrict and audit access to production logs; define retention per class; support legal holds and deletion requests |
| Cost control | Budgets per team, debug logs off by default, sampling for noisy success logs, tiered retention, archive to object storage |
| Pipeline reliability | File-backed buffers, backpressure policies, end-to-end delay monitoring, alerts on dropped data |
| Tracing adoption | Auto-instrumentation everywhere through the platform, manual spans for business operations, tail sampling that keeps errors and slow traces, metrics derived before sampling |
| Profiling adoption | Continuous profiling for the most expensive and most latency-sensitive services; profile comparisons as part of release reviews |
| eBPF governance | An approved list of eBPF agents, privileged DaemonSets reviewed like kernel modules, version pinning, and staged rollout |
| Measures | Time to find the failing component in incidents, percentage of incidents where telemetry was missing or misleading, cost per gigabyte and per service |

## 11. Troubleshooting guide

| Symptom | Likely cause | Fix |
|---|---|---|
| Stack traces split into many log events | Multiline output collected line by line | Log stack traces in one JSON field, or configure multiline parsing in the agent |
| Logs missing for crashed pods | The agent had not read them before the pod was deleted, or logs rotated | `kubectl logs --previous` quickly; file-backed buffers; shorter collection delay |
| Log lines duplicated after agent restarts | Agent position (checkpoint) not persisted | Persist the agent's state on the host |
| Logs arrive minutes late | Backpressure, small batches, a slow backend | Monitor pipeline delay; scale the backend or agent; tune batching |
| Log search is slow or times out | Query scans huge volumes without label filters, or the index is overloaded | Start with label or field filters; narrow time ranges; review indexing strategy |
| Log storage costs explode | Debug logs in production, noisy success logs, high-cardinality labels | Budgets, level defaults, sampling, label hygiene, retention tiers |
| Secrets found in logs | Logging whole requests, headers, or exception messages that include them | Redact in code and pipeline; rotate the exposed secrets; add tests |
| Traces stop at a service boundary | Context not propagated (chapter 25) | Check headers on the wire and the instrumentation of the client and server |
| A trace shows a long span with no children | Uninstrumented work or waiting | Add spans, or profile that code path |
| A profile shows mostly unknown frames | Missing symbols, JIT code, or no frame pointers | Install symbols, use runtime-aware profilers, enable frame pointers |
| eBPF tool fails to load | Missing kernel features (BTF), insufficient privileges, or locked-down kernels | Check kernel version and configuration; run with the needed capabilities |

## 12. Practice labs

### Lab 1: structured logs with redaction and trace IDs (basic)

Run the logging example from section 1 and save its output (`python3 structured_logging.py > app.log`). Check that the email and secrets are redacted and that the stack trace is in one field. Use `jq` to print only `ERROR` events with their `trace_id`. Then add a `duration_ms` field to the first event and a redaction test: a short script that logs fake secrets and fails if any appears in the output.

### Lab 2: logs as data with jq (basic)

Generate a few hundred lines with a loop around the Lab 1 logging calls (vary `event`, `level`, and `order_id`). With `jq`, count events by `event`, list the five most recent errors, and find every line for one `trace_id`. Write down which query would be cheap and which would be expensive in a label-indexed store like Loki.

### Lab 3: find the real bottleneck in a trace (intermediate)

```python
"""Find where a request really spent its time: self time versus total time of each span."""
spans = [  # (span_id, parent_id, name, start_ms, end_ms) from one trace
    ("a", None, "GET /checkout",            0, 1200),
    ("b", "a",  "auth.verify_token",       10,   60),
    ("c", "a",  "cart.load",               60,  900),
    ("d", "c",  "SELECT cart_items",       70,  120),
    ("e", "c",  "SELECT price (item 1)",  125,  175),
    ("f", "c",  "SELECT price (item 2)",  180,  230),
    ("g", "c",  "SELECT price (item 3)",  235,  285),
    ("h", "a",  "payment.authorize",      905, 1150),
]

def self_time(span_id, start, end):
    """Total duration minus the time covered by direct children (children assumed not to overlap here)."""
    children = [s for s in spans if s[1] == span_id]
    return (end - start) - sum(c[4] - c[3] for c in children)

print(f"{'span':24} {'total ms':>8} {'self ms':>8}")
for span_id, parent, name, start, end in spans:
    print(f"{name:24} {end - start:8} {self_time(span_id, start, end):8}")

worst = max(spans, key=lambda s: self_time(s[0], s[3], s[4]))
print(f"\nLargest self time: {worst[2]} ({self_time(worst[0], worst[3], worst[4])} ms).")
print("cart.load spends most of its time outside its child spans: missing instrumentation or local work,")
print("and its children show an N+1 pattern (one query per item) worth fixing too.")
```

Run it and explain the two problems it reveals. Then change the spans so the three price queries overlap (parallel calls) and update `self_time` to handle overlapping children (merge the intervals before subtracting).

### Lab 4: profile and fix slow code (intermediate)

Run the `cProfile` example from section 7 and compare the two functions. Then install `py-spy`, run a script that calls `slow_dedupe` in a loop, and record a flame graph with `py-spy record -o profile.svg -- python3 script.py`. Open the SVG and find the wide box. Replace the slow function and record again.

### Lab 5: eBPF tools on a Linux machine (intermediate)

On a Linux VM (kernel 5.x or newer) with the BCC tools installed (`bpfcc-tools` on Debian or Ubuntu), run `execsnoop`, then start a build or `apt` command in another terminal and watch the processes. Run `biolatency` while copying a large file, and `runqlat` while running `stress-ng --cpu` with more workers than CPUs. Describe what each histogram tells you.

### Lab 6: a log pipeline with redaction (advanced)

Run the OpenTelemetry Collector with the `filelog` receiver from section 2 against a local directory of JSON log files (adjust `include` and remove the `container` operator), plus the `debug` exporter. Write log lines containing `authorization` attributes and `password=` strings, and confirm they are removed. Then write a multiline stack trace as plain text and see how it arrives.

### Lab 7: traces in a backend (advanced)

Send traces from the propagation lab in chapter 25 (with an OTLP exporter) to Jaeger or Grafana Tempo running in Docker. Search for traces of one service with duration over 10 ms, open one, and identify the critical path. If you use Tempo, write the TraceQL queries from section 5.

### Lab 8: a logging platform design (senior)

Design the logging platform for 200 services producing 5 TB of logs per day: schema, agents, pipeline (buffers, redaction, routing), storage tiers and retention per data class, access control and audit, cost budgets and reports, and how a team finds all logs for one request across services. Estimate the storage needed for 14 days searchable and 1 year archived, and list the biggest cost levers.

## 13. Interview questions

<details><summary><b>1. (Basic) Why use structured logs?</b></summary>

Named fields can be filtered, grouped, and counted reliably across services, and correlated with traces through `trace_id`. Free text needs fragile parsing that breaks when wording changes.

</details>

<details><summary><b>2. (Basic) What should never appear in logs?</b></summary>

Secrets (passwords, tokens, API keys, authorization headers, session cookies), full payment card numbers, and complete request or response bodies with customer data. Logs are copied widely and kept long; redact in code and in the pipeline, and test redaction.

</details>

<details><summary><b>3. (Basic) Where should containerized applications write logs?</b></summary>

To standard output and standard error, as structured lines. The container runtime stores them on the node, and a node agent collects, enriches, and ships them. Log files inside containers are lost with the container and are harder to collect.

</details>

<details><summary><b>4. (Intermediate) How do you read a flame graph?</b></summary>

Each box is a function and the boxes above it are its callees; width is the share of samples (time) in which the function was on the stack; the x-axis is not time. Look for wide boxes at the top of stacks: functions that themselves consume the time.

</details>

<details><summary><b>5. (Intermediate) A trace shows one long span. Is it the root cause?</b></summary>

Not necessarily. Check its self time versus child time: a long span with a gap and no children means uninstrumented work or waiting. Missing instrumentation shifts apparent blame; add spans or profile before concluding.

</details>

<details><summary><b>6. (Intermediate) Full-text indexed logs or label-indexed logs?</b></summary>

Full-text indexing (Elasticsearch, OpenSearch, Splunk) makes any field fast to search but is expensive at volume. Label indexing (Loki) is cheap to store and fast when queries filter by a few bounded labels first, slower for broad searches. Choose by query patterns, volume, and budget.

</details>

<details><summary><b>7. (Intermediate) What is eBPF, and what are its risks?</b></summary>

A way to run verified programs in the Linux kernel on events, giving deep visibility into processes, files, networking, and latency without changing applications. Risks: it needs high privileges, can see sensitive data, adds overhead on hot paths, and depends on kernel features. Treat eBPF agents as privileged software.

</details>

<details><summary><b>8. (Advanced) Logs show no errors, but users report failures. What do you check?</b></summary>

Whether failures happen before your code (DNS, TLS, load balancer, client), whether logs are dropped, rate-limited, or filtered by level, whether the code logs success before the failure, whether sampling hides traces, and whether users see timeouts the server never records. Validate the observation path before trusting the absence of evidence.

</details>

<details><summary><b>9. (Advanced) p99 latency doubled after a deployment, but CPU is low. How do you investigate?</b></summary>

Scope by route, version, and region with metrics; compare exemplar traces of slow and normal requests; locate the extra time (dependency, gap, queueing); test with off-CPU or lock profiles if time is spent waiting; check connection pools, locks, and system-level latency (run queue, disk, network); change one factor and compare.

</details>

<details><summary><b>10. (Advanced) How do you keep logging costs under control?</b></summary>

Per-team budgets and reports, sensible default levels, aggregation or sampling of noisy success logs, bounded labels, filtering and redaction in the pipeline, tiered retention with cheap archives, and deleting logs nobody queries.

</details>

<details><summary><b>11. (Senior) How would you design log retention and access for a regulated company?</b></summary>

Classify log data (application, access, audit, security), set retention per class based on legal and operational needs, store audit and security logs tamper-resistant in a separate account, restrict and audit access to production logs, redact personal data by default, support legal holds and deletion requests, and document it for auditors.

</details>

<details><summary><b>12. (Senior) How do you introduce continuous profiling across a company?</b></summary>

Start with the most expensive and latency-sensitive services, measure overhead in staging, roll out the agent through the platform with symbols and version labels, make profile comparisons part of release and incident reviews, control access to profiles, and track savings and incident findings to justify expansion.

</details>

## 14. Cheat sheet

| Task | Command |
|---|---|
| Errors from a deployment's logs | `kubectl logs deploy/NAME -n NS --since=15m \| jq -c 'select(.level=="ERROR")'` |
| Logs of the previous (crashed) container | `kubectl logs POD -n NS --previous` |
| Service logs on a host | `journalctl -u NAME --since "30 min ago" -p warning` |
| One trace's logs (LogQL) | `{namespace="NS"} \| json \| trace_id="ID"` |
| Profile a Python process | `py-spy record -o profile.svg --pid PID` |
| Profile native code | `perf record -F 99 -g -p PID -- sleep 30` |
| Go CPU profile | `go tool pprof -http=:8081 http://HOST/debug/pprof/profile?seconds=30` |
| New processes | `sudo execsnoop-bpfcc` |
| Disk latency | `sudo biolatency-bpfcc 10 1` |
| CPU run queue latency | `sudo runqlat-bpfcc 10 1` |

| Remember | Detail |
|---|---|
| Logs | Structured, UTC, `event` names, `trace_id`, no secrets, stack trace in one field |
| Levels | By operational meaning; expected conditions are not errors |
| Pipelines | Buffers, backpressure, redaction, multiline handling, delay monitoring |
| Labels | Bounded, in Loki just like in Prometheus |
| Traces | Self time versus total time; gaps mean missing instrumentation |
| Flame graphs | Width is time share; x-axis is not time |
| eBPF | Powerful, privileged, not free |

## References

- [OpenTelemetry logs](https://opentelemetry.io/docs/concepts/signals/logs/)
- [OpenTelemetry traces](https://opentelemetry.io/docs/concepts/signals/traces/)
- [OpenTelemetry Collector filelog receiver](https://github.com/open-telemetry/opentelemetry-collector-contrib/tree/main/receiver/filelogreceiver)
- [Fluent Bit documentation](https://docs.fluentbit.io/manual/)
- [Vector documentation](https://vector.dev/docs/)
- [Grafana Loki: LogQL](https://grafana.com/docs/loki/latest/query/)
- [Grafana Tempo: TraceQL](https://grafana.com/docs/tempo/latest/traceql/)
- [Jaeger documentation](https://www.jaegertracing.io/docs/)
- [Brendan Gregg: flame graphs](https://www.brendangregg.com/flamegraphs.html)
- [Go diagnostics and pprof](https://go.dev/doc/diagnostics)
- [py-spy](https://github.com/benfred/py-spy)
- [Linux kernel BPF documentation](https://docs.kernel.org/bpf/)
- [BCC tools](https://github.com/iovisor/bcc)
- [bpftrace](https://github.com/bpftrace/bpftrace)

---

[Index](../../README.md) · [← 26 Prometheus and Grafana](../26-prometheus-grafana/README.md) · [28 SLOs and error budgets →](../28-sre-slos-error-budgets/README.md)

*Last reviewed 2026-12-04. Version-specific details: see [current guidance](../../about/CURRENT-STATUS.md).*
