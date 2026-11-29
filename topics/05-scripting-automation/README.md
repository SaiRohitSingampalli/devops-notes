# Shell, Python, Go, and automation design

[Repository index](../../README.md) · [Learning path](../../LEARNING-PATH.md) · [Projects](../../projects/README.md) · [Interview bank](../../interview/README.md)

**Prerequisites:** Linux processes, files, and exit codes.  
**Reading levels:** understand the model first; practice the workflow next; use the tradeoffs and exercises for senior/principal preparation.  
**Edition:** 2026-11-29. See [source and version policy](../../CURRENT-STATUS.md).

## Choose the smallest maintainable tool

Shell is good at joining existing commands. Python is often better for structured data, APIs, validation, and testable workflows. Go is useful for distributed command-line tools, static binaries, concurrent services, and Kubernetes controllers. Learn one language deeply before collecting shallow syntax in several.

Automation is a software product: inputs, permissions, failure modes, observability, tests, and ownership matter. A script that succeeds once on its author's laptop is a demonstration, not an operational control.

## Shell essentials

Understand quoting, argument arrays, redirection, pipes, environment variables, command substitution, globbing, signals, and exit status. Prefer structured JSON output over parsing a human-readable table. Never construct an executable shell command by concatenating untrusted data.

```bash
#!/usr/bin/env bash
set -euo pipefail

url="${1:?usage: check-url URL}"
if ! curl --fail --silent --show-error \
    --connect-timeout 3 --max-time 10 -- "$url" >/dev/null; then
  printf 'Health check failed\n' >&2
  exit 1
fi
printf 'Health check passed\n'
```

This checks an authorized HTTP endpoint; it is not a retry loop or a full readiness test. `set -e` has exceptions in conditionals, pipelines, and substitutions. Use explicit error handling when the recovery path matters. Quote expansions and use `--` where supported to separate options from arguments.

## Reliability properties

- **Idempotency:** repeating an operation produces the same intended result, or a deduplication key prevents repeated effects.
- **Bounded execution:** every network operation has a timeout; loops have limits; cleanup is deliberate.
- **Retry discipline:** retry only transient, safe operations, using backoff, jitter, and a total deadline.
- **Concurrency control:** use a lease, lock, or compare-and-swap where overlapping jobs can corrupt shared state.
- **Resumability:** store progress where a process crash cannot make the system forget completed irreversible steps.
- **Dry runs:** show intended changes, while acknowledging that runtime checks may still differ.

## Python and API clients

Use virtual environments, declared dependencies, lockfiles where appropriate, explicit text encodings, and timezone-aware timestamps. Use `subprocess.run([...], check=True, timeout=...)` with argument lists rather than `shell=True` for ordinary subprocess calls. Validate HTTP response status and schema, handle pagination, and respect rate limits.

Separate pure decision logic from I/O so tests can exercise edge cases without a cloud account. Do not mock away every failure mode; a small integration test should prove that the real API contract is understood.

For Go, learn `context.Context` cancellation, error wrapping, deferred cleanup, race detection, modules, and bounded worker pools. Concurrency without limits can turn a cleanup script into an outage.

## Operational design example

A job removes expired preview environments. Require ownership labels, expiration timestamps, and an allowlisted sandbox account. List candidates first; re-check identity and age immediately before deletion; record each action. Skip unknown resources and emit a clear report. A broad name-prefix match is weak protection because names are mutable and conventions drift.

Keep secrets out of command-line arguments where process listings or logs could expose them. Avoid debug tracing around credentials. Store only the minimum result data needed for audit and recovery.

## Practice and interview

Write a health-check program that accepts a URL, timeout, and maximum attempts. Test success, timeout, malformed input, and permanent HTTP errors. Add machine-readable output and verify that a permanent error does not retry forever.

**Interview:** A nightly job ran twice and charged customers twice. Explain idempotency keys tied to business operations, transactional deduplication, durable job state, and why a cron lock alone is insufficient across machines.

## Official references and further study

- [GNU Bash manual](https://www.gnu.org/software/bash/manual/bash.html)
- [Python subprocess documentation](https://docs.python.org/3/library/subprocess.html)
- [Go context package](https://pkg.go.dev/context)
- [AWS Builders Library: retries and jitter](https://aws.amazon.com/builders-library/timeouts-retries-and-backoff-with-jitter/)

The explanations, examples, and exercises are original teaching material. References identify the governing documentation; consult the version matching your environment before using commands in production.
