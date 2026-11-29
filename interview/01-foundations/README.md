# Interview preparation — Foundations

[Interview index](../README.md) · [Topic index](../../README.md)

These are answer anchors, not scripts to memorize. Add an example, a failure mode, and a tradeoff. Consult the linked topic chapters and their official references for depth.

### 001. What is DevOps?

A way of improving software delivery and operation through shared ownership, small changes, automation, and feedback. Explain the business outcome and the delivery constraint before naming tools.

### 002. How do CI, continuous delivery, and continuous deployment differ?

CI integrates changes frequently with feedback. Continuous delivery maintains releasable software with a possible release decision. Continuous deployment automatically releases eligible changes after the agreed checks.

### 003. What do current DORA delivery metrics measure?

Change lead time, deployment frequency, failed deployment recovery time, change fail rate, and deployment rework rate. Define boundaries and compare services in context; do not use them to rank individuals.

### 004. What happens when a browser requests an HTTPS URL?

Resolution, routing, transport setup, TLS, HTTP, intermediary processing, application work, and response handling. Mention caches and connection reuse, which can skip or move steps.

### 005. Why can DNS changes take longer than the TTL to appear?

Resolvers, client caches, negative caching, application behavior, and existing connections affect observed traffic. The authoritative TTL is only one part of the path.

### 006. What is the difference between a process and a thread?

A process has an execution and resource context; threads share much of that context. Explain scheduling, shared memory, synchronization, and why one blocked thread does not necessarily stop every thread.

### 007. Does high load average prove CPU saturation?

No. Inspect runnable work, uninterruptible waits, core count, actual CPU use, I/O, and cgroup limits. Load average and utilization measure different properties.

### 008. Why can a filesystem remain full after deleting a large log?

A process may hold the deleted file open. Also check the actual mount, inodes, snapshots, and other growth. Avoid truncating unrelated files without identifying ownership.

### 009. What is the difference between SIGTERM and SIGKILL?

SIGTERM permits application cleanup if handled; SIGKILL cannot be caught. Prefer bounded graceful termination, while recognizing that a stuck process may eventually require forced termination.

### 010. How do namespaces and cgroups differ?

Namespaces isolate views of resources; cgroups account for and constrain resource use. Container behavior depends on both plus capabilities, security policy, filesystem, and runtime configuration.

### 011. Why does TCP success not prove application health?

A listener can accept a connection while requests fail, authorization is wrong, dependencies are unavailable, or responses are incorrect. Verify the intended user operation.

### 012. What does TLS verify?

With correct validation, TLS authenticates the endpoint identity and protects transport confidentiality/integrity. It does not authorize a business action or guarantee the backend application is trustworthy.

### 013. When would you choose Python over shell?

For structured data, complex branching, API clients, validation, and testable logic. Shell is useful for bounded command orchestration; avoid constructing commands from untrusted strings.

### 014. What makes automation idempotent?

Repeated execution preserves the intended result or recognizes an already completed business operation. Discuss durable keys, transactions, partial failure, and concurrency rather than merely checking whether a file exists.

### 015. Why should retries have jitter and a deadline?

Jitter reduces synchronized retry bursts; deadlines bound total work and user waiting. Retry only suitable transient failures and operations whose repeated effects are controlled.

### 016. What is the difference between merge and rebase?

Merge integrates histories; rebase replays commits and changes their identities. Rebase can clarify private work, but rewriting shared history requires coordination.

### 017. When is revert preferable to reset?

Revert records a compensating change in shared history. Reset changes references and may alter local files depending on flags. Choose based on publication, recovery, and collaboration needs.

### 018. What should you do after committing a secret?

Revoke or rotate it first, investigate exposure, then coordinate removal from history and copies where appropriate. Deleting the latest file alone does not contain the credential.

### 019. Why are dependency lockfiles useful but insufficient?

They constrain resolution and improve reviewability. They do not prove dependencies are safe, cover every build input, or replace an update and vulnerability-response process.

### 020. What is the difference between an image and a container?

An image packages filesystem/configuration; a container runs a process from that package with runtime isolation. Explain persistent storage and why container state may disappear on replacement.
