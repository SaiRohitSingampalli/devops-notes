# Project 1 — Build and operate a local service

[All projects](../README.md) · [Containers chapter](../../topics/07-containers-docker/README.md)

**Goal:** connect source code, tests, HTTP behavior, logs, metrics, and failure injection.  
**Needs:** Python 3.12; `curl` for the examples; Docker only for the optional container step.  
**Scope:** loopback-only teaching service using Python's standard-library HTTP server. It is intentionally not a production web framework.

## 1. Run tests and start the service

```bash
python3 -m unittest discover -s projects/01-local-service/app -v
python3 projects/01-local-service/app/app.py
```

The second command runs in the foreground. In another terminal, from the repository root:

```bash
curl --fail http://127.0.0.1:8080/healthz
curl --fail http://127.0.0.1:8080/readyz
curl --fail http://127.0.0.1:8080/work
curl --fail http://127.0.0.1:8080/metrics
```

Expected: health and readiness return `{"ok": true}`; work returns a successful response and a request number; metrics include `field_guide_requests_total`. Readiness reflects only this dependency-free sample's ability to serve. It is not a database or business-correctness check.

Logs are JSON records with a bounded route label, status, and duration. Query strings and arbitrary unknown paths are not copied into metric labels. The counter records the handler's selected responses, not proof that the client received every byte.

## 2. Generate bounded traffic

```bash
python3 projects/01-local-service/load.py --requests 100 --workers 4
```

Expected: 100 status-200 responses on a healthy fresh service. The script reports elapsed time and an approximate sample p95. This is a closed-loop educational generator, not a capacity certification. It accepts only loopback HTTP URLs and caps requests and workers.

## 3. Inject and diagnose a failure

Stop the foreground service with Ctrl+C. Restart it with deterministic faults:

```bash
FAIL_EVERY=5 LATENCY_MS=100 python3 projects/01-local-service/app/app.py
```

Run the load generator again before making other `/work` requests. Of 100 work requests, 20 should return 503. Health remains 200. This demonstrates why process health is not a user-success SLI. Counter state resets on restart; production monitoring must account for counter resets.

Recover by stopping the process and restarting without the fault variables. Confirm work success, not merely a healthy probe.

## 4. Optional container

Stop the Python process to free port 8080.

```bash
docker build -t field-guide:local projects/01-local-service/app
docker run --rm -p 127.0.0.1:8080:8080 --read-only \
  --cap-drop ALL --security-opt no-new-privileges:true \
  --memory 128m --cpus 1 field-guide:local
```

The Dockerfile uses a readable lab base tag. For controlled deployment, select a maintained base, record its digest, and implement an update process. Test architecture compatibility on your machine.

## Acceptance and portfolio evidence

- Explain all five routes and why `/metrics` is excluded from its own counter.
- Show passing tests, healthy traffic, injected failures, and successful recovery.
- Explain process-local state and what changes with multiple replicas.
- Record why the chosen limits are lab values rather than measured production sizing.

**Cleanup:** Ctrl+C stops the foreground process/container; `--rm` removes the container. The built image remains for Project 2. Remove it later with `docker image rm field-guide:local` if no lab needs it.
