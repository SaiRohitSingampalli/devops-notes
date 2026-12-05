# 45 · Developer experience and reproducible environments

[Index](../../README.md) · [← 44 Troubleshooting method](../44-troubleshooting-method/README.md) · [46 Multi-region and edge →](../46-multiregion-edge/README.md)

> **In short:** Developer experience (DevEx) is how easy it is for engineers to make a safe, useful change and see its effect. This chapter covers what DevEx is and how to measure it, onboarding and the golden path, reproducible environments (pinned toolchains, dev containers, local dependencies), the Kubernetes inner loop, fast feedback (caching, hooks, CI parity), preview environments, remote development, documentation as a product, self-service portals, security for developer environments, and running DevEx as a platform priority.

**Before you start:** Git and CI/CD (chapters 04 and 13) and containers (chapter 07). Platform engineering (chapter 34) gives the bigger picture.  
**Related topics:** [04 Git](../04-git-collaboration/README.md) · [05 Scripting and automation](../05-scripting-automation/README.md) · [07 Containers](../07-containers-docker/README.md) · [13 GitLab CI and Jenkins](../13-gitlab-jenkins/README.md) · [34 Platform engineering](../34-platform-engineering/README.md) · [39 Testing](../39-testing-quality/README.md) · [41 AI-assisted operations](../41-ai-assisted-operations/README.md) · [43 Principal engineering](../43-principal-engineering/README.md)

**Who needs this chapter:**

| Role | Priority | What to focus on |
|---|---|---|
| DevOps engineer | Useful | Reproducible local environments |
| SRE | Optional | Developer workflows that affect reliability |
| Platform engineer | Core | Developer experience as the platform's main outcome |

## Contents

- [1. What developer experience is](#1-what-developer-experience-is)
- [2. Measuring developer experience](#2-measuring-developer-experience)
- [3. Onboarding and the golden path](#3-onboarding-and-the-golden-path)
- [4. Reproducible environments](#4-reproducible-environments)
- [5. The Kubernetes inner loop](#5-the-kubernetes-inner-loop)
- [6. Fast feedback](#6-fast-feedback)
- [7. Preview environments](#7-preview-environments)
- [8. Remote development environments](#8-remote-development-environments)
- [9. Documentation as a product](#9-documentation-as-a-product)
- [10. Self-service and developer portals](#10-self-service-and-developer-portals)
- [11. Security for developer environments](#11-security-for-developer-environments)
- [12. Running developer experience as a priority (for senior engineers)](#12-running-developer-experience-as-a-priority-for-senior-engineers)
- [13. Troubleshooting guide](#13-troubleshooting-guide)
- [14. Practice labs](#14-practice-labs)
- [15. Interview questions](#15-interview-questions)
- [16. Cheat sheet](#16-cheat-sheet)
- [References](#references)

---

**How to read this chapter.** Sections 1–2 explain DevEx and how to measure it. Sections 3–5 cover onboarding, reproducible environments, and the Kubernetes inner loop. Sections 6–8 cover fast feedback, preview environments, and remote development. Sections 9–11 cover documentation, self-service, and security. Section 12 is for senior engineers. Sections 13–16 are for practice.

## 1. What developer experience is

**What it is.** Developer experience covers everything between an engineer's idea and seeing it work in production: setting up, writing code, building, testing, reviewing, deploying, and understanding production behavior.

**Why it matters.** Slow feedback and confusing tools waste time, but the bigger cost is lost focus and quality: people batch changes to avoid slow pipelines, skip tests that take too long, and make mistakes with tools they do not understand. Good DevEx makes the **safe path the easy path**.

The DevEx framework (Noda, Storey, Forsgren, and Greiler) describes three dimensions:

| Dimension | Meaning | Examples of friction |
|---|---|---|
| **Feedback loops** | How quickly you learn whether a change works | 40-minute CI runs, slow code review, deployments only weekly |
| **Cognitive load** | How much you must know and keep in mind to do the work | Undocumented systems, YAML sprawl, ten tools to deploy one service |
| **Flow state** | How often you can work without interruption | Constant pages, meetings, waiting for environments or approvals |

## 2. Measuring developer experience

Use **both** perceptions and system data. Surveys show where people struggle; system data shows how often and how much.

| Signal | How to measure |
|---|---|
| Developer satisfaction and friction | Regular short surveys ("How easy is it to ... ?"), with free-text comments |
| Time to first useful change for new engineers | Onboarding tracking: days until the first merged and deployed change |
| Local setup success | Fraction of setups that work from the README without help |
| CI time to feedback | Queue plus run time, p50 and p90 |
| Flaky test rate | Reruns of the same commit that pass |
| Code review wait | Time from pull request opened to first review and to merge |
| Deployment lead time and frequency | DORA metrics (chapter 01) |
| Environment failures | Broken dev and preview environments per week |
| Interruptions | Pages, support requests to platform teams |

```python
"""Measure the feedback loop developers actually experience in CI.

Synthetic pipeline runs: queue time (waiting for a runner), run time, result, and
whether the run was a retry of the same commit. Numbers are invented for practice.
"""
import random
import statistics

random.seed(3)
runs = []
for i in range(400):
    queue_s = random.choice([5, 10, 20, 30, 60, 240, 600])      # busy runners at peak hours
    duration_s = random.gauss(14 * 60, 3 * 60)
    retried = random.random() < 0.12                               # same commit run again
    passed = random.random() < (0.85 if not retried else 0.95)
    runs.append({"queue": queue_s, "duration": max(duration_s, 120), "retried": retried, "passed": passed})


def pct(values, p):
    values = sorted(values)
    return values[min(len(values) - 1, int(p / 100 * len(values)))]


total = [r["queue"] + r["duration"] for r in runs]
print(f"time to feedback   p50 {pct(total, 50) / 60:5.1f} min   p90 {pct(total, 90) / 60:5.1f} min")
print(f"queue time         p50 {pct([r['queue'] for r in runs], 50) / 60:5.1f} min   "
      f"p90 {pct([r['queue'] for r in runs], 90) / 60:5.1f} min")
retries = [r for r in runs if r["retried"]]
print(f"retried runs       {len(retries) / len(runs):.0%} (often flaky tests: track and fix them)")
print(f"retries that passed {sum(r['passed'] for r in retries) / len(retries):.0%} "
      f"-> evidence the failures were not caused by the change")
engineers, runs_per_engineer_per_day = 40, 4
wait_hours_week = statistics.mean(total) / 3600 * runs_per_engineer_per_day * 5 * engineers
print(f"waiting for CI: about {wait_hours_week:,.0f} engineer-hours per week for {engineers} engineers")
```

The output shows a p90 time to feedback of about 23 minutes, a p90 queue time of 10 minutes (more runners at peak would fix that cheaply), 14% of runs retried with 95% of retries passing (flaky tests), and about 220 engineer-hours per week spent waiting. Not all waiting is lost, but every wait invites a context switch.

**Never use these metrics to rank individuals.** Use them to find and fix friction.

## 3. Onboarding and the golden path

**Goal:** a new engineer makes a safe, useful change on day one or two.

### What every repository should answer

| Question | Where |
|---|---|
| What is this and who owns it? | README top section; service catalog entry |
| How do I set it up? | One command, documented, tested from a clean machine |
| How do I run it and its tests? | `make run`, `make test` (or the equivalent task runner) |
| How does it get deployed? | Link to the pipeline and environments |
| How do I debug it locally and in production? | Debugging section, dashboards, runbooks |
| Where do I ask for help? | Team channel, on-call, office hours |

### One entry point for common tasks

A task runner (Make, `just`, Taskfile, or package scripts) gives every repository the same verbs, used **both locally and in CI**, so CI never does something developers cannot reproduce.

```makefile
# Same commands locally and in CI. Run `make help` to list them.
.PHONY: help setup run test lint check clean

help:            ## Show available commands
	@grep -E '^[a-z]+:.*##' $(MAKEFILE_LIST) | awk -F':.*## ' '{printf "  %-8s %s\n", $$1, $$2}'

setup:           ## Install pinned tools and dependencies
	mise install
	python3 -m venv .venv && .venv/bin/pip install -r requirements-dev.txt

run:             ## Start dependencies and the service
	docker compose up --build

test:            ## Fast unit tests
	.venv/bin/python -m pytest -q

lint:            ## Formatting and static checks
	.venv/bin/pre-commit run --all-files

check: lint test ## Everything CI runs before integration tests

clean:           ## Stop containers and remove local state
	docker compose down --volumes
```

**Test the onboarding path.** Run the documented setup from a clean container or VM in CI on a schedule, so the README cannot silently rot. Better still, watch a new person follow it without help, write down every hidden prerequisite, and fix them.

## 4. Reproducible environments

"Works on my machine" usually means different versions of tools, dependencies, or services.

| Approach | Strength | Limitation |
|---|---|---|
| Native tools with version pinning (mise, asdf, language version files) | Fast, familiar debugging | Host differences remain (OS, architecture) |
| Lock files for dependencies | Exact dependency versions everywhere | Must be updated deliberately (chapter 23) |
| Dev containers | Whole toolchain defined in the repository | Host integration, file system speed on some platforms, architecture differences |
| Local dependency containers (Docker Compose) | Real databases and caches locally | Differ from managed production services |
| Nix and similar | Highly reproducible toolchains | Learning curve |
| Remote development environments | Central compute, consistent setup | Network dependence, cost (section 8) |
| Preview environments | Real integration per change | Lifecycle, cost, data, and identity complexity (section 7) |

### Pinning tool versions

```toml
# mise.toml: tool versions for this repository (mise reads it on `cd`)
[tools]
python = "3.12"
terraform = "1.14"
kubectl = "1.36"
helm = "4"
```

### Dev containers

The Development Containers specification describes a container with the tools a project needs; editors (VS Code, JetBrains IDEs) and remote services use it.

```json
{
  "name": "shop-api",
  "image": "mcr.microsoft.com/devcontainers/python:3.12",
  "features": {
    "ghcr.io/devcontainers/features/docker-outside-of-docker:1": {},
    "ghcr.io/devcontainers/features/kubectl-helm-minikube:1": {"minikube": "none"}
  },
  "postCreateCommand": "pip install -r requirements-dev.txt",
  "forwardPorts": [8080],
  "remoteUser": "vscode"
}
```

### Local dependencies with Docker Compose

```yaml
services:
  db:
    image: postgres:17
    environment:
      POSTGRES_PASSWORD: dev-only-password
      POSTGRES_DB: shop
    ports:
      - "127.0.0.1:5432:5432"
    healthcheck:
      test: ["CMD-SHELL", "pg_isready -U postgres -d shop"]
      interval: 5s
      timeout: 3s
      retries: 10
    volumes:
      - db-data:/var/lib/postgresql/data
  cache:
    image: redis:7
    ports:
      - "127.0.0.1:6379:6379"
  app:
    build: .
    environment:
      DATABASE_URL: postgresql://postgres:dev-only-password@db:5432/shop
      REDIS_URL: redis://cache:6379/0
      BIND: 0.0.0.0
    ports:
      - "127.0.0.1:8080:8080"
    depends_on:
      db:
        condition: service_healthy
      cache:
        condition: service_started
volumes:
  db-data:
```

Note the details: ports bound to `127.0.0.1` so development databases are not exposed to the network, a health check so the app starts only when the database is ready, and a clearly fake password. **Document differences from production** (managed database features, versions, TLS, identity), so nobody over-trusts local results.

## 5. The Kubernetes inner loop

Rebuilding an image, pushing it, and redeploying for every code change is slow. Tools shorten the loop:

| Tool type | Examples | What it does |
|---|---|---|
| Local clusters | kind, k3d, minikube | A real Kubernetes API on your machine (chapter 08) |
| Build-and-sync loops | Tilt, Skaffold, DevSpace | Watch files, rebuild or sync changes into running pods, stream logs |
| Connect local process to a cluster | Telepresence, mirrord | Run one service locally while it talks to the rest of the system in a shared cluster |
| Hot reload | Language frameworks | Update code without restarting the process |

**Do developers need Kubernetes at all?** Often not for daily work. Many teams only need `make run` locally and a preview environment for integration. Expose Kubernetes concepts where they matter (resources, probes, rollouts) through templates and good defaults, not raw YAML for every team (chapter 34).

## 6. Fast feedback

| Practice | Effect |
|---|---|
| Pre-commit hooks for formatting and quick checks | Problems found in seconds, before pushing |
| Same scripts locally and in CI | Reproduce CI failures on your machine |
| Build and dependency caching (remote caches, layer caching) | Minutes saved per run (chapter 13) |
| Run only affected tests on pull requests | Faster feedback in monorepos; full suites on main |
| Enough CI runners at peak times | Queue time is pure waste |
| Fix or quarantine flaky tests quickly | Trust in red builds (chapter 39) |
| Small pull requests and fast reviews | Review wait time often exceeds build time |
| Clear error messages | Say what failed, why, and what to do next |

```yaml
# .pre-commit-config.yaml: quick checks before each commit (pin revisions you have reviewed)
repos:
  - repo: https://github.com/pre-commit/pre-commit-hooks
    rev: v5.0.0
    hooks:
      - id: trailing-whitespace
      - id: end-of-file-fixer
      - id: check-yaml
      - id: check-added-large-files
      - id: detect-private-key
  - repo: https://github.com/shellcheck-py/shellcheck-py
    rev: v0.10.0.1
    hooks:
      - id: shellcheck
```

**Good error messages** are part of DevEx. Compare "Error: exit status 1" with "Migration 0042 failed: column `total` already exists. The local database may be out of date: run `make db-reset` (deletes local data) or see docs/migrations.md."

## 7. Preview environments

**What they are.** A short-lived, isolated copy of the application (or the changed part) for one pull request, with its own URL.

```mermaid
flowchart LR
  PR[Pull request opened or updated] --> B[Build image for the commit]
  B --> D[Deploy to namespace pr-123 with preview values]
  D --> T[Smoke and end-to-end tests; reviewers try it]
  PR2[Pull request closed or expired] --> X[Delete namespace and all resources]
```

```yaml
name: preview
on:
  pull_request:
    types: [opened, synchronize, reopened, closed]
permissions:
  contents: read
  id-token: write
concurrency:
  group: preview-${{ github.event.pull_request.number }}
  cancel-in-progress: true
jobs:
  deploy:
    if: github.event.action != 'closed'
    runs-on: ubuntu-latest
    environment: preview
    steps:
      - uses: actions/checkout@REPLACE_WITH_REVIEWED_SHA
      # Authenticate to the preview cluster with OIDC here (cloud-specific action), never static keys.
      - name: Deploy preview
        env:
          NS: pr-${{ github.event.pull_request.number }}
          SHA: ${{ github.event.pull_request.head.sha }}
          OWNER: ${{ github.actor }}
        run: |
          kubectl create namespace "$NS" --dry-run=client -o yaml | kubectl apply -f -
          kubectl label namespace "$NS" preview=true owner="$OWNER" \
            expires="$(date -u -d '+3 days' +%Y-%m-%d)" --overwrite
          helm upgrade --install shop charts/shop -n "$NS" \
            --set image.tag="$SHA" -f charts/shop/values-preview.yaml --wait --timeout 5m
  cleanup:
    if: github.event.action == 'closed'
    runs-on: ubuntu-latest
    environment: preview
    steps:
      - name: Delete preview
        env:
          NS: pr-${{ github.event.pull_request.number }}
        run: kubectl delete namespace "$NS" --ignore-not-found
```

| Concern | Practice |
|---|---|
| Lifecycle | Create on open, update on push, delete on close, plus a scheduled sweeper for expired or abandoned environments and half-failed deployments |
| Cost | Quotas per namespace, small sizes, scale to zero when idle (chapter 36) |
| Data | Synthetic seed data; never production data or production secrets |
| Identity and access | Scoped credentials; a preview URL is not access control: put previews behind authentication |
| Dependencies | Decide per dependency: shared test instance, a stub, or a per-preview copy |
| Forked pull requests | Workflows from forks do not get secrets; do not deploy untrusted code with privileged credentials (chapter 13) |

## 8. Remote development environments

Cloud development environments (for example GitHub Codespaces, Coder, Ona (formerly Gitpod), and cloud workstations) run the dev container on remote machines.

| Strength | Cost |
|---|---|
| Consistent, ready-to-code environments in minutes | Needs a good network connection |
| Powerful machines for big builds | Ongoing compute cost; auto-stop idle environments |
| Source code stays off laptops | Another platform to operate and secure |
| Easy onboarding and environment resets | Some tools and debugging workflows work differently |

## 9. Documentation as a product

Documentation is an operational interface: during incidents, onboarding, and handovers, it is what people actually use.

The **Diátaxis** framework separates four kinds of documentation, because mixing them makes each worse:

| Type | Purpose | Example |
|---|---|---|
| Tutorials | Learning by doing | "Deploy your first service" |
| How-to guides | Solving a specific task | "Rotate the database password" |
| Reference | Exact facts | Configuration options, API fields, CLI flags |
| Explanation | Understanding why | "How our deployment pipeline works and why" |

| Practice | Why |
|---|---|
| Docs as code: in the repository, reviewed with changes | Docs change when the code changes |
| Owners and review dates on high-risk docs (runbooks, security procedures) | Stale procedures are dangerous |
| Link to authoritative upstream docs instead of copying install steps | Copies go stale |
| Searchable in one place (portal or docs site) | People find answers without asking |
| Measure use and feedback | Fix the pages people struggle with |

## 10. Self-service and developer portals

An internal developer portal (for example Backstage) gives developers one place for the service catalog, documentation, templates, and status (chapter 34).

| Capability | DevEx effect |
|---|---|
| Software templates ("create a new service") | Minutes to a new repository with CI, deployment, observability, and ownership built in |
| Service catalog | Who owns what, dependencies, links to dashboards and runbooks |
| Scorecards | Visible progress on standards (SLOs, dependency updates) without manual audits |
| Self-service actions | Create a database, a preview environment, or a secret without a ticket |

A portal is only as good as the platform behind it; a nice front end over slow ticket queues does not help.

## 11. Security for developer environments

Developer machines and environments are attractive targets: they hold source code, credentials, and access to build systems.

| Risk | Control |
|---|---|
| Long-lived cloud keys on laptops | Short-lived credentials via SSO (for example `aws sso login`, `gcloud auth login`, `az login`) |
| Production access from development environments | Separate identities; no production secrets in dev, CI previews, or dev containers |
| Malicious or typo-squatted packages | Lock files, trusted registries or proxies, dependency review (chapter 23) |
| Untrusted repositories with dev container or editor configuration that runs code | Open untrusted repositories in restricted mode; review `postCreateCommand` and features |
| Editor extensions and AI tools with broad access | Approved extension lists; data policies for AI tools (chapter 41) |
| Secrets committed by accident | Pre-commit secret detection and server-side push protection (chapter 22) |
| Development databases exposed on the network | Bind to localhost; fake credentials |

## 12. Running developer experience as a priority (for senior engineers)

| Topic | Guidance |
|---|---|
| Treat it as a product | Developers are users; do user research (interviews, friction logs, watching onboarding), publish a roadmap, measure outcomes (chapter 34) |
| Prioritize by pain and reach | Fix what hurts many people often: CI queue time, flaky tests, slow reviews, broken environments |
| Reduce cognitive load | Fewer tools, consistent repository structure, good defaults, and abstractions that hide complexity without hiding important behavior |
| Protect focus | Sustainable on-call, fewer interrupts, asynchronous communication |
| Balance standardization and autonomy | Golden paths that are easy to follow, with supported ways to step off when needed |
| Show results | Before-and-after data: feedback time, onboarding time, survey scores, and the time returned to teams |
| Avoid metric misuse | Team-level and system-level measures only; never individual productivity scores |

## 13. Troubleshooting guide

| Symptom | Likely cause | Fix |
|---|---|---|
| New engineers need days of help to set up | Hidden prerequisites; stale README; manual steps | One-command setup tested from a clean environment in CI; observe a new user |
| "Works on my machine" failures | Unpinned tools and dependencies; OS or architecture differences | Version files, lock files, dev containers, the same scripts in CI |
| CI takes too long | No caching, serial jobs, runner shortage, full test suites on every change | Caching, parallelism, more runners at peak, affected-test selection |
| Developers rerun CI until green | Flaky tests | Track rerun rate; quarantine with owners; fix causes |
| Preview environments pile up and cost money | No cleanup on close; failed deployments not cleaned | Delete on close plus an expiry sweeper; quotas |
| Local stack differs from production | Emulators and local engines behave differently | Document differences; integration tests against real services in previews |
| Docs nobody trusts | No owners or review dates; docs separate from code | Docs as code, owners, review dates, feedback links |
| Developers avoid the platform | Golden path harder than doing it yourself | User research; simplify; fix the top friction points first |

## 14. Practice labs

### Lab 1: measure CI feedback (basic)

Run the CI script in section 2. Halve the p90 queue time by changing the queue distribution and see how the weekly waiting hours change. Then export real data from your CI system (run start, queue, duration, retries) and compute the same numbers.

### Lab 2: a one-command setup (basic)

Add a task runner (Makefile or equivalent) to the sample service with `setup`, `run`, `test`, `lint`, and `clean`. Make CI call the same targets. Then run `make setup && make check` in a fresh container to prove the README works.

### Lab 3: dev container (intermediate)

Create a dev container for the sample service with pinned Python, `kubectl`, and `helm`. Open it from a fresh clone, run the tests, and time how long it takes from clone to green tests.

### Lab 4: local dependencies with Compose (intermediate)

Write a Compose file for a service with PostgreSQL and Redis, health checks, localhost-only ports, and a seed data step. Document three differences from the production managed services.

### Lab 5: observe onboarding (intermediate)

Give a repository to someone who has never used it and watch, without helping, while they set it up and make a small change. Record every point of confusion and every hidden prerequisite, fix them, and repeat with another person.

### Lab 6: preview environments (advanced)

Implement the workflow in section 7 for a test cluster. Add a scheduled cleanup job that deletes namespaces whose `expires` label is in the past, and verify it removes environments left behind by a failed deployment.

### Lab 7: inner loop for Kubernetes (advanced)

Use Tilt or Skaffold with a kind cluster to run the sample service with live updates. Measure the time from saving a code change to seeing it in the running pod, compared with a full image rebuild and redeploy.

### Lab 8: a DevEx improvement plan (senior)

Run a short survey and collect CI, review, and onboarding data for a group of teams. Identify the top three sources of friction, propose fixes with expected impact and cost, and define how you will show results after one quarter.

## 15. Interview questions

<details><summary><b>1. (Basic) What is developer experience, and why should operations and platform engineers care?</b></summary>

How easy it is to make a safe, useful change and see its effect: setup, feedback loops, cognitive load, and focus. Poor DevEx leads to large risky batches, skipped tests, and workarounds that hurt reliability and security. Platform teams make the safe path the easy path.

</details>

<details><summary><b>2. (Basic) How do you make local environments reproducible?</b></summary>

Pin tool versions (version files or dev containers), use lock files for dependencies, run dependencies in containers with Compose, use the same task runner commands locally and in CI, and test the setup from a clean environment regularly.

</details>

<details><summary><b>3. (Intermediate) How would you measure developer experience?</b></summary>

Combine surveys about friction and satisfaction with system data: CI time to feedback (queue plus run time), flaky test rate, review wait time, onboarding time to first deploy, environment failures, and DORA metrics. Use them to find friction, never to rank individuals.

</details>

<details><summary><b>4. (Intermediate) What makes preview environments safe and affordable?</b></summary>

Automatic creation and deletion tied to pull requests, an expiry sweeper for abandoned ones, quotas and small sizes, synthetic data, scoped credentials with no production secrets, authentication on preview URLs, and care with pull requests from forks.

</details>

<details><summary><b>5. (Intermediate) Developers complain that Kubernetes is hard. What do you do?</b></summary>

Find the specific tasks causing friction, decide whether developers need to touch Kubernetes for them at all, and provide supported interfaces (templates, good defaults, a task runner, preview environments, an inner-loop tool) that reduce cognitive load without hiding important behavior such as resources, probes, and rollouts.

</details>

<details><summary><b>6. (Advanced) CI takes 40 minutes. How do you bring it down?</b></summary>

Measure where time goes: queue versus run time and the slowest jobs. Add runners for peak queues, cache dependencies and build layers, parallelize and shard tests, run only affected tests on pull requests, fix flaky tests, and move slow suites to later stages without losing their protection.

</details>

<details><summary><b>7. (Advanced) What security risks come with developer environments?</b></summary>

Long-lived credentials on laptops, production access from dev, malicious packages, untrusted repositories whose configuration runs code, risky extensions and AI tools, and leaked secrets. Use SSO with short-lived credentials, separate identities, trusted registries, restricted mode for untrusted code, approved tools, and secret scanning.

</details>

<details><summary><b>8. (Senior) How do you run developer experience as a product?</b></summary>

Treat developers as users: research their pain (surveys, interviews, friction logs, watching onboarding), prioritize by pain and reach, ship improvements iteratively, measure before and after, publish a roadmap, and report the time and quality returned to teams.

</details>

## 16. Cheat sheet

| Area | Remember |
|---|---|
| Dimensions | Feedback loops, cognitive load, flow state |
| Measure | Surveys + CI feedback time, flakiness, review wait, onboarding time; never rank individuals |
| Repository | README answers what, who, setup, run, test, deploy, debug, help |
| Commands | One task runner, same targets locally and in CI |
| Reproducibility | Version files, lock files, dev containers, Compose, clean-environment tests |
| Feedback | Pre-commit hooks, caching, affected tests, enough runners, flaky test fixes |
| Previews | Per pull request, expiry, quotas, synthetic data, authentication |
| Docs | Diátaxis types, docs as code, owners and review dates |
| Security | SSO, short-lived credentials, no prod secrets in dev, trusted packages |

## References

- [DevEx: what actually drives productivity (ACM Queue)](https://queue.acm.org/detail.cfm?id=3595878)
- [Development Containers specification](https://containers.dev/)
- [Docker Compose documentation](https://docs.docker.com/compose/)
- [mise documentation](https://mise.jdx.dev/)
- [pre-commit](https://pre-commit.com/)
- [Tilt documentation](https://docs.tilt.dev/)
- [Diátaxis documentation framework](https://diataxis.fr/)
- [Backstage software templates](https://backstage.io/docs/features/software-templates/)
- [DORA: documentation quality](https://dora.dev/capabilities/documentation-quality/)

---

[Index](../../README.md) · [← 44 Troubleshooting method](../44-troubleshooting-method/README.md) · [46 Multi-region and edge →](../46-multiregion-edge/README.md)

*Last reviewed 2026-12-04. Version-specific details: see [current guidance](../../about/CURRENT-STATUS.md).*
