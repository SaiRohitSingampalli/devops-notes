# Interview preparation: foundations

[Interview index](../README.md) · [Home](../../README.md)

Questions 001–020: Linux, networking, Git, scripting, and containers. These come up in interviews for **all three roles**. Answer in your own words, add an example, and use the **Read more** links to study a topic properly.

### 001. What is DevOps?

DevOps is a way of working in which the people who build software and the people who run it share responsibility for delivering it quickly and reliably. In practice that means small, frequent changes; automated building, testing, and deployment; and fast feedback from production back to developers. A good answer starts with the outcome (faster and safer delivery), then the practices, and only then the tools.

**Read more:** [01 · DevOps culture](../../topics/01-devops-culture/README.md)

### 002. How do CI, continuous delivery, and continuous deployment differ?

- **Continuous integration (CI):** developers merge small changes into the main branch often, at least daily, and every merge is built and tested automatically.
- **Continuous delivery:** the main branch is always releasable. Every change that passes the pipeline *could* go to production, but a person decides when.
- **Continuous deployment:** every change that passes the pipeline goes to production automatically, with no manual step.

**Read more:** [11 · CI/CD design](../../topics/11-ci-cd-design/README.md) · [14 · Release engineering](../../topics/14-release-engineering/README.md)

### 003. What do the DORA delivery metrics measure?

DORA's current model has five metrics in two groups:

| Group | Metric | Question it answers |
|---|---|---|
| Throughput | Change lead time | How long from commit to running in production? |
| Throughput | Deployment frequency | How often do we deploy to production? |
| Throughput | Failed deployment recovery time | When a deployment breaks production, how fast is service restored? |
| Instability | Change fail rate | What share of deployments need immediate fixing? |
| Instability | Deployment rework rate | What share of deployments are unplanned fixes for production problems? |

They describe a team's delivery process. Compare a team with its own past, never rank individuals with them.

**Read more:** [01 · DevOps culture](../../topics/01-devops-culture/README.md)

### 004. What happens when a browser requests an HTTPS URL?

1. **DNS:** the browser checks its caches, then asks a resolver, which finds the IP address from the authoritative servers.
2. **Connection:** a TCP three-way handshake to that IP on port 443 (or QUIC over UDP for HTTP/3).
3. **TLS handshake:** client and server agree on keys; the server presents its certificate, and the browser checks that a trusted CA issued it for this hostname and that it has not expired.
4. **HTTP request:** sent over the encrypted connection, often through a CDN, load balancer, or reverse proxy before reaching the application.
5. **Response:** the application does its work (perhaps calling databases and other services) and responds. The browser renders the page and fetches more resources, reusing the connection.

Mention that caches and connection reuse can skip some steps.

**Read more:** [03 · Networking, DNS, and TLS](../../topics/03-networking-dns-tls/README.md) · [48 · HTTP and API reliability](../../topics/48-http-api-reliability/README.md)

### 005. Why can a DNS change take longer than the TTL to appear?

- Caches keep the **old** record for the **old** TTL. Lowering the TTL at the moment of the change does not help; lower it well in advance.
- Some resolvers, applications, and runtimes cache longer than the TTL or keep their own cache.
- **Negative caching:** an earlier "this name does not exist" answer is also cached.
- Existing connections stay open to the old IP address whatever DNS now says.

**Read more:** [03 · Networking, DNS, and TLS](../../topics/03-networking-dns-tls/README.md)

### 006. What is the difference between a process and a thread?

A **process** is a running program with its own memory, open files, and other resources, isolated from other processes. **Threads** run inside a process and share its memory and resources; each has its own stack. Threads communicate cheaply through shared memory but need locks to avoid conflicting updates, and a crash in one thread usually ends the whole process.

**Read more:** [02 · Linux](../../topics/02-linux-operating-systems/README.md)

### 007. Does a high load average prove the CPU is saturated?

No. On Linux, load average counts tasks that are running or waiting for a CPU **and** tasks in uninterruptible sleep, usually waiting for disk or network storage. Compare it with the number of CPUs, then check actual CPU use and run queue (`vmstat 1`, `mpstat`), I/O wait, and pressure stall information (`/proc/pressure/cpu` and `/proc/pressure/io`). In containers, also check CPU throttling.

**Read more:** [59 · Linux performance](../../topics/59-linux-performance-tuning/README.md) · [02 · Linux](../../topics/02-linux-operating-systems/README.md)

### 008. Why can a filesystem stay full after you delete a large log file?

A process still has the file open. Deleting removes the name, but the space is only freed when the last open handle closes. Find such files with `lsof +L1`, then make the process reopen its logs (restart or signal it). Also check that you deleted on the right mount, that inodes are not exhausted (`df -i`), and that snapshots are not holding the blocks.

**Read more:** [02 · Linux](../../topics/02-linux-operating-systems/README.md)

### 009. What is the difference between SIGTERM and SIGKILL?

**SIGTERM** asks a process to stop. The process can catch it, finish in-flight work, close connections, and exit cleanly. **SIGKILL** cannot be caught: the kernel ends the process immediately, with no cleanup. Kubernetes sends SIGTERM, waits for `terminationGracePeriodSeconds` (30 seconds by default), then sends SIGKILL. Applications should handle SIGTERM; in containers, the process running as PID 1 gets no default signal handling, so it must handle signals itself or run under a small init.

**Read more:** [02 · Linux](../../topics/02-linux-operating-systems/README.md) · [07 · Containers](../../topics/07-containers-docker/README.md) · [08 · Kubernetes fundamentals](../../topics/08-kubernetes-fundamentals/README.md)

### 010. How do namespaces and cgroups differ?

**Namespaces** control what a process can **see**: its own process IDs, network interfaces, mounts, hostname, and users. **Cgroups** control how much it can **use**: CPU, memory, I/O, and number of processes, and they measure that use. Containers combine both, plus capabilities, seccomp, and AppArmor or SELinux. Containers share the host kernel, so they are weaker isolation than virtual machines.

**Read more:** [07 · Containers](../../topics/07-containers-docker/README.md) · [02 · Linux](../../topics/02-linux-operating-systems/README.md)

### 011. Why does a successful TCP connection not prove the application is healthy?

The handshake only proves something accepts connections on that port, and that can be the kernel, a proxy, or a load balancer. The application may still return errors, hang, depend on a broken database, or run the wrong version. Health checks should use the real protocol (for example, an HTTP request to a health endpoint), and user experience should be measured with SLIs.

**Read more:** [03 · Networking, DNS, and TLS](../../topics/03-networking-dns-tls/README.md) · [48 · HTTP and API reliability](../../topics/48-http-api-reliability/README.md)

### 012. What does TLS verify?

With verification turned on, TLS proves that the server holds the private key for a certificate that a trusted CA issued for that hostname, and that the certificate is valid. It then encrypts the traffic and detects tampering. It does **not** prove the server is honest or safe, and it does not identify the client unless mutual TLS is used. Disabling verification (for example, `curl -k`) removes the identity guarantee.

**Read more:** [03 · Networking, DNS, and TLS](../../topics/03-networking-dns-tls/README.md) · [60 · PKI and certificates](../../topics/60-pki-certificates-secrets-platforms/README.md)

### 013. When would you choose Python over shell?

Shell is good for short scripts that run commands and pass text between them. Choose Python when the script needs data structures, JSON or YAML parsing, API calls with proper error handling, complex logic, or tests, or when it will grow and others will maintain it. Choose Go for tools you distribute as a single binary or that need heavy concurrency.

**Read more:** [05 · Scripting and automation](../../topics/05-scripting-automation/README.md)

### 014. What makes automation idempotent?

Running it once or many times leaves the system in the same final state. It checks the current state and changes only what differs (create if missing, update if different, otherwise do nothing) instead of blindly appending or creating. This matters because automation gets rerun after partial failures. Examples: Ansible modules, Terraform, `mkdir -p`, and database upserts.

**Read more:** [05 · Scripting and automation](../../topics/05-scripting-automation/README.md) · [17 · Ansible and Packer](../../topics/17-ansible-packer/README.md)

### 015. Why should retries use jitter and a deadline?

Without jitter, clients that failed together retry together, hitting the recovering service in synchronized waves. Random jitter spreads the retries out. A deadline (a total time budget) stops retrying once the answer is no longer useful and limits the extra load. Also cap the number of attempts and retry only transient errors on idempotent operations.

**Read more:** [05 · Scripting and automation](../../topics/05-scripting-automation/README.md) · [30 · Resilience](../../topics/30-resilience-disaster-recovery/README.md)

### 016. What is the difference between merge and rebase?

**Merge** joins two branches with a merge commit and keeps the real history. **Rebase** replays your commits on top of another branch, creating new commits and a straight-line history. Because rebase rewrites commit IDs, use it only on branches nobody else has built on, such as your own feature branch before merging.

**Read more:** [04 · Git](../../topics/04-git-collaboration/README.md)

### 017. When is `git revert` better than `git reset`?

`git revert` adds a new commit that undoes an earlier one. History is not rewritten, so it is safe on shared branches such as `main`. `git reset` moves the branch pointer and can throw commits away; that is fine for local work you have not pushed, but on a shared branch it forces everyone else to repair their copies.

**Read more:** [04 · Git](../../topics/04-git-collaboration/README.md)

### 018. What should you do after committing a secret?

Treat it as exposed, even if you removed it a minute later: clones, forks, CI logs, and caches may already have it.

1. **Revoke or rotate it first.**
2. Check logs for any use of it.
3. Remove it from history if needed (for example, with `git filter-repo`) and ask the hosting provider to clear cached views.
4. Prevent repeats with secret scanning and push protection.

**Read more:** [04 · Git](../../topics/04-git-collaboration/README.md) · [22 · IAM and secrets](../../topics/22-iam-secrets/README.md) · [Credential exposure runbook](../../runbooks/credential-exposure.md)

### 019. Why are dependency lockfiles useful but not enough?

A lockfile records the exact versions (often with hashes) of all direct and indirect dependencies, so builds are repeatable. It does not make those versions safe. You still need vulnerability scanning, regular updates, trusted registries, and hash verification. It also does not cover the base image, operating-system packages, or build tools.

**Read more:** [06 · Builds and artifacts](../../topics/06-builds-artifacts-dependencies/README.md) · [23 · Supply chain](../../topics/23-devsecops-supply-chain/README.md)

### 020. What is the difference between an image and a container?

An **image** is a read-only template: layered files plus configuration (entrypoint, environment), identified by a digest. A **container** is a running (or stopped) instance of an image, with its own writable layer, processes, namespaces, and resource limits. Many containers can run from one image. Changes made inside a container are lost when it is removed unless they are written to a volume.

**Read more:** [07 · Containers](../../topics/07-containers-docker/README.md)
