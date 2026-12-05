# 06 · Build systems, dependencies, and artifact management

[Index](../../README.md) · [← 05 Scripting and automation](../05-scripting-automation/README.md) · [07 Containers →](../07-containers-docker/README.md)

> **In short:** A build turns source code and dependencies into an artifact you can deploy. This chapter explains versioning, dependencies and lockfiles in each major ecosystem, the "build once, promote the same artifact" rule, artifact repositories, safe caching, keeping dependencies updated, reproducible builds, and the supply-chain risks hiding in your dependency tree.

**Before you start:** Git basics (chapter 04) and some experience running a build or package manager.  
**Related topics:** [04 Git](../04-git-collaboration/README.md) · [07 Containers](../07-containers-docker/README.md) · [11 CI/CD design](../11-ci-cd-design/README.md) · [12 GitHub Actions](../12-github-actions/README.md) · [23 Supply-chain security](../23-devsecops-supply-chain/README.md) · [39 Testing](../39-testing-quality/README.md)

**Who needs this chapter:**

| Role | Priority | What to focus on |
|---|---|---|
| DevOps engineer | Core | Reproducible builds, caching, and artifact repositories |
| SRE | Useful | Knowing exactly which artifact is running |
| Platform engineer | Core | Shared build systems and artifact platforms |

## Contents

- [1. What a build is](#1-what-a-build-is)
- [2. Artifacts: what you ship](#2-artifacts-what-you-ship)
- [3. Versioning](#3-versioning)
- [4. Dependencies and lockfiles](#4-dependencies-and-lockfiles)
- [5. Package managers by ecosystem](#5-package-managers-by-ecosystem)
- [6. Build tools](#6-build-tools)
- [7. Build once, promote the same artifact](#7-build-once-promote-the-same-artifact)
- [8. Artifact repositories and registries](#8-artifact-repositories-and-registries)
- [9. Caching builds safely](#9-caching-builds-safely)
- [10. Keeping dependencies up to date](#10-keeping-dependencies-up-to-date)
- [11. Reproducible and hermetic builds (advanced)](#11-reproducible-and-hermetic-builds-advanced)
- [12. Dependency resolution and conflicts (advanced)](#12-dependency-resolution-and-conflicts-advanced)
- [13. Supply-chain safety for builds](#13-supply-chain-safety-for-builds)
- [14. Building large repositories and monorepos](#14-building-large-repositories-and-monorepos)
- [15. Release metadata and traceability](#15-release-metadata-and-traceability)
- [16. Running a build platform (for senior engineers)](#16-running-a-build-platform-for-senior-engineers)
- [17. Troubleshooting guide](#17-troubleshooting-guide)
- [18. Practice labs](#18-practice-labs)
- [19. Interview questions](#19-interview-questions)
- [20. Cheat sheet](#20-cheat-sheet)
- [References](#references)

---

**How to read this chapter.** Sections 1–8 are the everyday essentials. Sections 9–15 cover caching, updates, reproducibility, dependency conflicts, supply-chain safety, and monorepos. Section 16 is for senior engineers who run build platforms. Sections 17–20 are for practice.

## 1. What a build is

**What it is.** A build is a transformation: **inputs** (your source code, dependencies, compiler or runtime, build scripts, configuration, environment) go in, and an **artifact** (a binary, package, or container image) comes out.

```mermaid
flowchart LR
  A[Source code at a commit] --> E[Build]
  B[Dependencies at exact versions] --> E
  C[Toolchain: compiler, runtime, build tool] --> E
  D[Build script and settings] --> E
  E --> F[Artifact with a digest]
  E --> G[Test results, SBOM, provenance]
```

**Why it matters.** If you cannot say exactly which inputs produced the artifact running in production, you cannot reliably rebuild it, patch it, audit it, or know whether a newly announced vulnerability affects you.

**Typical build stages:** fetch dependencies → compile → run unit tests and static checks → package → publish the artifact → record metadata.

## 2. Artifacts: what you ship

| Artifact type | Examples | Stored in |
|---|---|---|
| Container image | `registry.example.com/shop/api@sha256:...` | Container registry (ECR, ACR, Artifact Registry, GHCR, Harbor) |
| Language package | Python wheel, npm package, JAR, NuGet package, Go module | Package repository (PyPI, npm, Maven Central, or a private mirror) |
| Binary | A Go or Rust executable | Release storage or artifact repository |
| OS package | `.deb`, `.rpm` | Package repository |
| Helm chart | `api-1.4.0.tgz` or an OCI artifact | Chart repository or OCI registry |
| Machine image | AMI, Azure image, GCE image | Cloud image library (chapter 17) |
| ML model | Model weights and metadata | Model registry (chapter 40) |
| Infrastructure bundle | Terraform module, configuration bundle | Module registry or Git tag |

**Two key properties of a good artifact:**
- **Immutable**: once published, version `1.4.0` never changes. Fixes become `1.4.1`.
- **Identifiable by content**: a **digest** (a hash such as `sha256:3f2a...`) identifies exactly these bytes. A tag or version number is a *name* that someone could point elsewhere; a digest cannot change without the content changing.

## 3. Versioning

### Semantic versioning (SemVer)

`MAJOR.MINOR.PATCH`, for example `2.7.1`:

| Part | Increase when | Example |
|---|---|---|
| MAJOR | You make an incompatible change | Removing an API field: 2.7.1 → 3.0.0 |
| MINOR | You add a compatible feature | New optional parameter: 2.7.1 → 2.8.0 |
| PATCH | You make a compatible bug fix | 2.7.1 → 2.7.2 |

Extras: pre-releases (`3.0.0-rc.1`) sort before the release; build metadata (`2.7.1+build.45`) is ignored for ordering. Versions below `1.0.0` promise nothing: any release may break compatibility.

### Other schemes

- **Calendar versioning (CalVer)**: `2026.11.0`. Useful when releases follow time rather than compatibility (Ubuntu `24.04`, many internal services).
- **Commit-based**: services deployed continuously are often identified by the Git commit (`api:9fceb02`) plus the image digest. Libraries that others depend on should use SemVer.

### Version ranges

Dependency files often allow a *range*, and the package manager picks a version inside it:

| Ecosystem | Range syntax | Means |
|---|---|---|
| npm | `^1.4.2` | `>=1.4.2 <2.0.0` (for `0.x`, `^0.4.2` means `<0.5.0`) |
| npm | `~1.4.2` | `>=1.4.2 <1.5.0` |
| Python | `requests>=2.31,<3` or `~=2.31` | `~=2.31` means `>=2.31, <3` |
| Maven | `[1.4,2.0)` | 1.4 inclusive to 2.0 exclusive (most projects pin exact versions instead) |
| Go | `require example.com/lib v1.4.2` | At least v1.4.2 (chosen by minimal version selection, section 12) |

Ranges let you receive fixes, but they also mean **two builds of the same commit can resolve to different versions**. That is why lockfiles exist.

## 4. Dependencies and lockfiles

- **Direct dependencies**: the ones you list.
- **Transitive dependencies**: their dependencies, and so on. A small web app commonly pulls in hundreds.
- **Development dependencies**: needed only to build and test (test frameworks, linters), not at runtime.

**A lockfile** records the exact version (and usually a checksum) of *every* dependency, direct and transitive, that was resolved. Commit it, and install from it in CI:

| Manifest (what you want) | Lockfile (what you got) | Install exactly from the lockfile |
|---|---|---|
| `package.json` | `package-lock.json` | `npm ci` |
| `pyproject.toml` or `requirements.in` | `uv.lock`, `poetry.lock`, or a hashed `requirements.txt` | `uv sync --frozen`, `poetry install`, `pip install --require-hashes -r requirements.txt` |
| `go.mod` | `go.sum` (checksums) | `go build` (uses `go.mod` and verifies `go.sum`) |
| `Cargo.toml` | `Cargo.lock` | `cargo build --locked` |
| `*.csproj` | `packages.lock.json` | `dotnet restore --locked-mode` |
| `build.gradle` | `gradle.lockfile` (if dependency locking is enabled) | `./gradlew build` |
| `Gemfile` | `Gemfile.lock` | `bundle install` with frozen mode |

A lockfile makes builds **repeatable**. It does not make dependencies **trustworthy**: it faithfully locks in a bad version too. You still need review, scanning, and updates (sections 10 and 13).

## 5. Package managers by ecosystem

### Python

```bash
python3 -m venv .venv && . .venv/bin/activate
pip install -r requirements.txt
pip install --require-hashes -r requirements.txt     # refuse anything whose checksum does not match
pip list --outdated
pipdeptree                                           # dependency tree (separate tool)
```

Wheels (`.whl`) are pre-built packages and install quickly; source distributions (sdists) must be built on install, which needs compilers and can run arbitrary build code. Prefer wheels, and build your own for internal use if needed.

### Node.js

```bash
npm ci                         # clean install exactly from package-lock.json; fails if it is out of date
npm ci --ignore-scripts        # also skip install-time scripts (a common attack vector)
npm ls lodash                  # why is this package here?
npm outdated
npm audit                      # known vulnerabilities (triage; do not blindly force-fix)
```

Use `npm ci` in CI, never `npm install` (which may rewrite the lockfile).

### Java

```bash
mvn -B dependency:tree                       # Maven: see the whole tree
mvn -B versions:display-dependency-updates
./gradlew dependencies --configuration runtimeClasspath   # Gradle
./gradlew dependencyInsight --dependency jackson-databind
```

Use the Gradle wrapper (`./gradlew`) or the Maven wrapper (`./mvnw`) so everyone uses the same build tool version. Use a bill of materials (BOM) or `dependencyManagement` to keep related library versions aligned.

### Go

```bash
go mod tidy          # add missing and remove unused requirements
go mod verify        # check downloaded modules match go.sum
go list -m all       # every module in the build
go mod why -m golang.org/x/text
```

Go downloads modules through a proxy (`GOPROXY`, by default the public Go module proxy) and checks them against a public checksum database. For private modules, set `GOPRIVATE=github.com/your-org/*` so they are fetched directly and not looked up publicly.

### Others

| Ecosystem | Key commands |
|---|---|
| .NET | `dotnet restore --locked-mode`, `dotnet list package --outdated`, `dotnet list package --vulnerable` |
| Rust | `cargo build --locked`, `cargo tree`, `cargo audit` (extension) |
| Debian/Ubuntu packages | `apt-cache policy PKG`, pinning in `/etc/apt/preferences.d/` |
| RHEL packages | `dnf list --showduplicates PKG`, `dnf versionlock` |

## 6. Build tools

| Tool | Good for | Notes |
|---|---|---|
| `make` | A simple, universal entry point for any project (`make build`, `make test`) | Old but everywhere; great as a thin wrapper |
| Maven / Gradle | Java and other JVM languages | Gradle has incremental builds and a build cache |
| npm scripts, pnpm, Yarn | JavaScript projects | Workspaces for multi-package repositories |
| Nx, Turborepo | JavaScript/TypeScript monorepos | Build and test only what changed, with caching |
| Bazel, Pants, Buck2 | Large multi-language monorepos | Hermetic builds and remote caching, with a steep learning curve |
| Language tools (`go build`, `cargo`, `dotnet`) | Single-language projects | Usually enough on their own |

A `Makefile` as a front door means developers and CI run the same commands:

```make
.PHONY: deps lint test build image

deps:
	python3 -m pip install --require-hashes -r requirements.txt

lint:
	ruff check .

test:
	python3 -m unittest discover -s tests -v

build:
	python3 -m build --wheel

image:
	docker build -t api:$(shell git rev-parse --short HEAD) .
```

Keep real logic in versioned scripts or build files, not inside CI configuration, so you can run it locally and move between CI systems (chapter 13).

## 7. Build once, promote the same artifact

**The rule.** Build an artifact **once**, test it, and then deploy *that exact artifact* (by digest) to staging and then production. Do not rebuild it for each environment.

```mermaid
flowchart LR
  A[Commit] --> B[Build once]
  B --> C[Artifact sha256:3f2a...]
  C --> D[Deploy to test]
  D --> E[Deploy to staging]
  E --> F[Deploy to production]
```

**Why rebuilding is risky:**

| Rebuilding per environment can change | Because |
|---|---|
| Dependency versions | Ranges resolve to newer releases between builds |
| Base image contents | `python:3.12-slim` is a moving tag |
| Toolchain behavior | Build agents get updated |
| The code itself | A Git tag can be moved, or a branch has new commits |
| Evidence | The new artifact is not the one that passed your tests |

**Configuration comes from outside.** Environment-specific settings (database URLs, feature flags, replica counts) are supplied at deploy time or runtime through environment variables, configuration files, or a configuration service, not baked into separate builds. This is one of the "twelve-factor app" principles.

**Promotion** can mean moving the artifact between repositories (dev → release), adding a tag or label recording that it passed a stage, or updating a deployment configuration to reference its digest (GitOps, chapter 15). Whatever the mechanism, the digest stays the same.

## 8. Artifact repositories and registries

**What they do:** store artifacts, control who can publish and read them, proxy and cache public sources, and enforce retention.

| Repository type | Purpose |
|---|---|
| **Local / hosted** | Your own published artifacts |
| **Remote / proxy** | A cached mirror of a public source (PyPI, npm, Docker Hub) |
| **Virtual / group** | One URL combining several local and remote repositories |

Products: JFrog Artifactory, Sonatype Nexus, GitHub Packages, GitLab Package Registry, AWS CodeArtifact and ECR, Azure Artifacts and ACR, Google Artifact Registry, Harbor (containers).

**Settings that matter:**
- **No overwrites** in release repositories: a published version is immutable.
- **Retention policies** that delete old snapshots and CI builds but **never delete anything currently deployed or needed for rollback**. Deleting the previous release's image is how a rollback becomes impossible.
- **Access control**: CI publishes; humans rarely need write access; production pulls with read-only credentials.
- **Proxying public registries** gives you a cache when the public source is slow, rate-limited, or down (Docker Hub enforces pull rate limits, for example), and one place to block bad packages.
- **High availability and backups.** The registry is a critical dependency: if it is down, nothing can deploy or scale up. Monitor it like production.

## 9. Caching builds safely

Caches make builds faster by reusing work: downloaded dependencies, compiled objects, test results, Docker layers.

**Rule 1: a cache must never decide correctness.** Deleting every cache should make the build slower, never different or broken.

**Rule 2: design cache keys from the real inputs.** A good dependency cache key includes the operating system, the toolchain version, and a hash of the lockfile:

```yaml
# GitHub Actions example (chapter 12)
- uses: actions/cache@<pinned-sha>
  with:
    path: ~/.cache/pip
    key: pip-${{ runner.os }}-py3.12-${{ hashFiles('requirements.txt') }}
    restore-keys: |
      pip-${{ runner.os }}-py3.12-
```

**Rule 3: do not let untrusted code poison trusted caches.** A pull request from a fork could write a tampered dependency into a cache that a later release build restores. Keep caches written by untrusted builds separate from those used by release builds; CI platforms scope caches by branch for this reason.

**Rule 4: caches are not artifacts.** Caches are disposable; release artifacts are durable, versioned, and retained.

| Cache type | Speeds up | Watch for |
|---|---|---|
| Dependency cache (pip, npm, Maven) | Downloads | Key must include the lockfile hash |
| Docker layer cache | Image builds | Order Dockerfile steps so slow layers change rarely (chapter 07) |
| Build tool cache (Gradle, Bazel, Nx) | Compilation and tests | Undeclared inputs give wrong cache hits |
| Remote shared cache | The whole organization | Who can write to it is a security decision |

## 10. Keeping dependencies up to date

Old dependencies collect known vulnerabilities and make future upgrades harder. Pinned versions without an update process are debt that grows silently.

### Automate update pull requests

**Dependabot** (GitHub):

```yaml
# .github/dependabot.yml
version: 2
updates:
  - package-ecosystem: "pip"
    directory: "/"
    schedule:
      interval: "weekly"
    groups:
      minor-and-patch:
        update-types: ["minor", "patch"]
    open-pull-requests-limit: 5
  - package-ecosystem: "github-actions"
    directory: "/"
    schedule:
      interval: "monthly"
```

**Renovate** (any Git platform):

```json
{
  "$schema": "https://docs.renovatebot.com/renovate-schema.json",
  "extends": ["config:recommended"],
  "schedule": ["before 6am on monday"],
  "minimumReleaseAge": "3 days",
  "packageRules": [
    {
      "matchUpdateTypes": ["patch", "minor"],
      "matchDepTypes": ["devDependencies"],
      "automerge": true
    },
    {
      "matchUpdateTypes": ["major"],
      "labels": ["major-update"]
    }
  ]
}
```

`minimumReleaseAge` waits a few days before proposing a brand-new release, which avoids picking up a release that is quickly found to be broken or malicious.

### An update policy that works

| Update type | Approach |
|---|---|
| Security fix for a reachable, exploitable vulnerability | Within days; can bypass the normal schedule |
| Patch and minor updates | Grouped weekly; auto-merge when tests pass for low-risk dependencies |
| Major updates | Planned work: read release notes, budget time, test carefully |
| Base images and toolchains | Regular cadence (for example monthly) plus urgent security updates |

Updates are only as safe as your tests. Auto-merge without good tests just moves the breakage to production.

## 11. Reproducible and hermetic builds (advanced)

- **Repeatable**: building the same commit twice in *your* environment gives an equivalent result.
- **Reproducible**: anyone building the same commit with the same toolchain gets **bit-for-bit identical** output, so third parties can verify that an artifact really came from the published source.
- **Hermetic**: the build uses only declared inputs (no surprise network downloads, no dependency on whatever is installed on the build machine).

**What makes builds differ, and the fix:**

| Source of difference | Fix |
|---|---|
| Timestamps embedded in files and archives | Set `SOURCE_DATE_EPOCH` (a standard many tools honor) |
| File order inside archives | Sort entries when packaging |
| Absolute build paths embedded in binaries | Go: `-trimpath`; similar flags exist for other compilers |
| Locale and time zone | Set `LC_ALL=C` and `TZ=UTC` in the build |
| Unpinned dependencies and base images | Lockfiles; base images pinned by digest |
| Network fetches during the build | Fetch dependencies in a separate, declared step; build offline |
| Random values and build IDs | Make them deterministic or move them to metadata |

Compare two builds with `sha256sum`, and when they differ, `diffoscope` shows exactly where. Full bit-for-bit reproducibility is hard for large projects; even partial progress (pinned inputs, no network during build) removes most practical risk.

## 12. Dependency resolution and conflicts (advanced)

**The diamond problem.** Your app depends on library A and library B. A needs `C 1.x`, B needs `C 2.x`. Different ecosystems handle this differently:

| Ecosystem | Behavior |
|---|---|
| npm | Can install *both* versions in nested folders, so each library gets its own copy (bigger installs, possible duplicate state) |
| Python (pip) | One version per environment; the resolver fails with a conflict error if no version satisfies everyone |
| Maven | "Nearest wins": the version closest to your project in the tree is chosen, which can silently pick an older version |
| Gradle | Picks the highest requested version by default |
| Go | **Minimal version selection**: uses the highest of the *minimum* versions anyone requires, deterministically, without a separate lockfile |

How to resolve conflicts:
1. Find who requires what (`npm ls C`, `pipdeptree -r -p C`, `mvn dependency:tree -Dincludes=group:C`, `go mod graph`).
2. Upgrade the library that holds the old requirement, if a newer one supports the shared version.
3. Override or pin the shared dependency explicitly (npm `overrides`, Maven `dependencyManagement`, Gradle constraints) and test thoroughly.
4. As a last resort, shade (rename and bundle) the dependency inside one library (JVM).

## 13. Supply-chain safety for builds

Chapter 23 covers supply-chain security in depth; these are the build-specific basics.

### Know what is inside: SBOMs

A **software bill of materials (SBOM)** lists every component in an artifact with versions, in a standard format (SPDX or CycloneDX). When a new vulnerability is announced, SBOMs tell you in minutes which artifacts contain the affected component.

```bash
syft dir:. -o cyclonedx-json > sbom.json                  # SBOM for a source directory (Syft)
syft registry.example.com/shop/api@sha256:... -o spdx-json > sbom.spdx.json   # for an image
```

### Prove where it came from: provenance and signing

- **Provenance**: signed metadata describing *how* an artifact was built: which source commit, which build platform, which build steps (SLSA provenance).
- **Signing**: a cryptographic signature tying the artifact digest to an identity (for example with cosign). Verify signatures before deploying.

### Dependency attacks to defend against

| Attack | How it works | Defense |
|---|---|---|
| **Dependency confusion** | An attacker publishes a public package with the same name as your internal package and a higher version; misconfigured builds install the public one | Scoped names (`@your-org/pkg`); route each namespace to exactly one registry; for pip, use one index (your proxy) instead of `--extra-index-url`; reserve your names publicly |
| **Typosquatting** | `reqeusts` instead of `requests` | Review new dependencies; allowlists; registry malware scanning |
| **Compromised maintainer or release** | A real package publishes a malicious version (the 2024 xz-utils backdoor hid in release files of a widely used project) | Pin and review updates; delay brand-new versions; watch provenance; limit install-time scripts |
| **Install-time scripts** | npm `postinstall` and Python build scripts run code during installation | `npm ci --ignore-scripts` where possible; build in isolated environments without secrets |
| **Compromised build system** | The source is clean but the build machine injects code | Ephemeral, isolated builders; provenance; reproducibility |

Keep build credentials short-lived and give the build only the permissions it needs; separate the permission to *publish* releases from ordinary test jobs.

## 14. Building large repositories and monorepos

In a monorepo with hundreds of projects, rebuilding and retesting everything on every change is too slow. Modern build tools model the **dependency graph** between projects and run only what a change affects:

```bash
npx nx affected -t test                 # Nx: test projects affected by this change
npx turbo run test --filter=...[origin/main]   # Turborepo: changed since main, plus dependents
bazel query 'rdeps(//..., //libs/auth:auth)'   # Bazel: everything depending on a library
```

**Risks:** an incomplete graph (an undeclared dependency) means a change can skip the tests that would have caught it. Run full builds on a schedule (for example nightly) as a safety net, and treat "affected" logic as code that needs tests.

**Remote caching** shares build outputs between CI and developers' machines, so the same compilation happens once for the whole team. Treat write access to the shared cache as security-sensitive.

## 15. Release metadata and traceability

For every release you should be able to answer, in minutes: *which commit is running in production, what is inside it, how was it built, what tests did it pass, and who deployed it?* Record a **release manifest** next to the artifact:

```yaml
# release-manifest.yaml (example structure)
service: shop-api
version: 1.14.0
source:
  repository: https://github.com/example/shop-api
  commit: 9fceb02d0ae598e95dc970b74767f19372d61af8
artifact:
  image: registry.example.com/shop/api
  digest: sha256:REPLACE_WITH_REAL_DIGEST
build:
  pipeline_run: https://ci.example.com/runs/48213
  toolchain: python 3.12, buildkit
  provenance: registry.example.com/shop/api:sha256-REPLACE.att
  sbom: registry.example.com/shop/api:sha256-REPLACE.sbom
evidence:
  unit_tests: passed
  integration_tests: passed
  vulnerability_scan: no unresolved critical findings
created_at: 2026-11-29T10:15:00Z
```

Annotate deployments in your dashboards with the version and commit (chapter 26) so incidents can be correlated with changes.

## 16. Running a build platform (for senior engineers)

| Area | Good practice |
|---|---|
| Speed | Track build duration (median and slow cases), queue time, and cache hit rate per repository; fix the biggest waits first |
| Standard toolchains | Provide maintained base images and language versions; publish an upgrade calendar |
| Registry strategy | One internal entry point proxying public sources; replication near build and run locations; retention rules that protect deployed artifacts |
| Dependency governance | Approved sources only; update SLAs by severity; a license policy (using standard SPDX license identifiers) agreed with legal |
| Security | Ephemeral builders; separate trust levels for pull requests and releases; provenance and SBOM for every release artifact |
| Measurement | Percentage of artifacts with provenance, median dependency age, time to patch critical vulnerabilities |
| Developer experience | The same commands locally and in CI; clear error messages; fast feedback on pull requests |

Treat the build system as a product with users (chapter 34): measure their waiting time and pain, not only the platform's uptime.

## 17. Troubleshooting guide

| Symptom | Likely cause | Fix |
|---|---|---|
| Works locally, fails in CI | Different toolchain, OS or CPU architecture, environment variables, locale, case-sensitive filesystem, network access | Compare versions; use the same container image locally and in CI |
| Build broke without any code change | A dependency range resolved to a new version, or a moving base-image tag | Commit lockfiles; pin images by digest; read what changed |
| `npm ci` fails: lockfile out of sync | `package.json` changed without updating the lock | Run `npm install` locally, commit the updated lockfile |
| Python: `ResolutionImpossible` | Conflicting version requirements | Find who requires what (`pipdeptree`); upgrade or relax constraints |
| Checksum or hash mismatch | Corrupted download, changed upstream file, or tampering | Do not disable checks; investigate the source and re-resolve |
| Module works in tests, missing in production | Listed as a development dependency | Move it to runtime dependencies |
| Builds are slow | No caching, cache keys that never match, serialized steps | Fix cache keys, parallelize, build only affected parts |
| Two builds of one commit differ | Timestamps, unpinned inputs, network fetches | Section 11 |
| Rate-limited pulls from a public registry | Unauthenticated pulls from Docker Hub or similar | Use a pull-through cache or mirror; authenticate |
| Rollback impossible: old artifact gone | Retention policy deleted it | Retain anything deployed plus N previous releases |
| `exec format error` when running the artifact | Built for the wrong CPU architecture | Build for the target platform, or multi-architecture artifacts (chapter 07) |
| Internal package replaced by a public one | Dependency confusion | Scoped names and single-registry routing |

## 18. Practice labs

### Lab 1: lockfiles in action (basic)

1. Create a Python project with `requests>=2.0` in `requirements.in`.
2. Install with a plain range and note the version (`pip show requests`).
3. Generate a locked file with hashes (`pip-compile --generate-hashes requirements.in`, or `uv pip compile --generate-hashes`) and install with `--require-hashes`.
4. Edit one hash by hand and confirm installation now fails. Explain what this protects against.

### Lab 2: is your build reproducible? (intermediate)

```bash
mkdir -p /tmp/repro/src && cd /tmp/repro && echo "hello" > src/app.txt
tar -czf build1.tgz src
sleep 2; touch src/app.txt
tar -czf build2.tgz src
sha256sum build1.tgz build2.tgz            # different: timestamps changed
export SOURCE_DATE_EPOCH=1700000000
tar --sort=name --mtime="@$SOURCE_DATE_EPOCH" --owner=0 --group=0 --numeric-owner -cf - src | gzip -n > build3.tgz
touch src/app.txt
tar --sort=name --mtime="@$SOURCE_DATE_EPOCH" --owner=0 --group=0 --numeric-owner -cf - src | gzip -n > build4.tgz
sha256sum build3.tgz build4.tgz            # identical
```

Explain each option that made the archives identical (`gzip -n` leaves out the file name and timestamp gzip would otherwise record).

### Lab 3: a Makefile front door (intermediate)

Add the `Makefile` from section 6 to the local service project (`projects/01-local-service`), adapting the targets. Make CI call `make lint test` instead of repeating the commands, and confirm the same command works on your machine.

### Lab 4: explain a dependency (intermediate)

In any Node.js, Java, Go, or Python project, pick one transitive dependency and find every path that pulls it in (`npm ls`, `mvn dependency:tree`, `go mod why`, `pipdeptree -r`). Decide whether it could be removed.

### Lab 5: write a release manifest (advanced)

Build the container image from Project 1 (`projects/01-local-service`), record its digest (`docker inspect --format '{{index .RepoDigests 0}}'` after pushing, or `docker images --digests`), generate an SBOM if you have Syft, and fill in the manifest from section 15 with real values.

### Lab 6: set up automated updates (advanced)

Add the Dependabot or Renovate configuration from section 10 to a test repository with a few outdated dependencies. Review the pull requests it opens: which would you merge automatically and which need a human, and why?

## 19. Interview questions

<details><summary><b>1. (Basic) What is a lockfile, and why commit it?</b></summary>

It records the exact versions (and usually checksums) of every direct and transitive dependency that was resolved. Committing it makes every build install the same dependencies instead of whatever versions a range resolves to today. It improves repeatability, but does not make dependencies safe; you still need updates and scanning.

</details>

<details><summary><b>2. (Basic) Explain semantic versioning.</b></summary>

`MAJOR.MINOR.PATCH`: increase MAJOR for incompatible changes, MINOR for compatible new features, PATCH for compatible bug fixes. It tells consumers how risky an upgrade is. Versions below 1.0.0 make no compatibility promise.

</details>

<details><summary><b>3. (Basic) What is the difference between a tag and a digest?</b></summary>

A tag or version label is a name that can be re-pointed (`api:latest`, sometimes even `api:1.4`). A digest is a hash of the content, so it identifies exactly one set of bytes and cannot change without the content changing. Deploy by digest for certainty.

</details>

<details><summary><b>4. (Intermediate) Why "build once, deploy many"? Why not rebuild for each environment?</b></summary>

Each rebuild can pick up different dependency versions, base images, toolchains, or even code, so production would run an artifact that was never tested. Building once and promoting the same digest guarantees that what you tested is what you run; environment differences come from configuration supplied at deploy or run time.

</details>

<details><summary><b>5. (Intermediate) Why is rebuilding the same Git tag for production risky?</b></summary>

Tags can be moved, dependency ranges can resolve differently, the build environment may have changed, and the new output is not the artifact that passed your tests. Promote the original artifact by digest instead.

</details>

<details><summary><b>6. (Intermediate) How do you design a good CI cache key?</b></summary>

Include everything that would change the cached content: operating system, toolchain version, and a hash of the lockfile or other inputs. Use fallback keys for partial hits. Keep untrusted pull-request caches separate from release caches, and make sure the build still succeeds with no cache.

</details>

<details><summary><b>7. (Intermediate) What is an artifact repository, and why proxy public registries through it?</b></summary>

It stores and serves your artifacts with access control, immutability, and retention. Proxying public registries gives a cache when the public source is slow, rate-limited, or down, a single place to block bad packages, and an audit trail of what you consume.

</details>

<details><summary><b>8. (Advanced) What is dependency confusion and how do you prevent it?</b></summary>

An attacker publishes a public package with the same name as your internal one and a higher version; a build that checks both registries installs the attacker's package. Prevent it with scoped package names, configuration that routes each namespace to exactly one registry (for pip, a single index URL pointing at your proxy rather than `--extra-index-url`), and by reserving your names in public registries.

</details>

<details><summary><b>9. (Advanced) What is a reproducible build, and why is it hard?</b></summary>

Building the same source with the same toolchain gives bit-for-bit identical output, so others can verify an artifact matches its source. It is hard because timestamps, file ordering, embedded paths, locale, randomness, and network-fetched inputs all leak into outputs. Fixes include `SOURCE_DATE_EPOCH`, sorted archives, `-trimpath`, pinned inputs, and offline builds.

</details>

<details><summary><b>10. (Advanced) Two libraries need incompatible versions of the same dependency. What happens and what do you do?</b></summary>

It depends on the ecosystem: npm can install both nested, pip refuses with a conflict, Maven picks the nearest (possibly older), Gradle picks the highest, Go picks the highest of the minimums. Find who requires what, upgrade the library holding the old requirement if possible, otherwise override the version explicitly and test, and shade only as a last resort.

</details>

<details><summary><b>11. (Advanced) What is an SBOM, and what does it not tell you?</b></summary>

A software bill of materials lists every component and version in an artifact (SPDX or CycloneDX format), so you can quickly find which artifacts contain a newly vulnerable component. It is an inventory, not a verdict: it does not say whether a vulnerability is reachable or exploitable, or prove the components are trustworthy.

</details>

<details><summary><b>12. (Senior) How would you set a dependency update policy for 200 repositories?</b></summary>

Automate update pull requests everywhere (Renovate or Dependabot) with shared presets; group patch and minor updates weekly and auto-merge where tests are strong; set SLAs for security fixes by severity and exploitability; treat major upgrades as planned work; delay brand-new releases a few days; measure dependency age and time to patch; and make the work visible so teams have time for it.

</details>

<details><summary><b>13. (Senior) The artifact registry was down for two hours and nothing could deploy or scale. What do you change?</b></summary>

Treat the registry as a critical dependency: run it highly available, replicate images close to clusters, use pull-through caches, keep images cached on nodes where possible, and add monitoring and an incident runbook. Check that scaling and recovery do not depend on pulling images from a single place, and review retention so a recovery never needs a deleted artifact.

</details>

## 20. Cheat sheet

| Task | Command |
|---|---|
| Install exactly from lockfile (Node) | `npm ci` (add `--ignore-scripts` where possible) |
| Why is a package installed (Node) | `npm ls PKG` |
| Install with hash checking (Python) | `pip install --require-hashes -r requirements.txt` |
| Lock Python dependencies with hashes | `pip-compile --generate-hashes` or `uv pip compile --generate-hashes` |
| Python dependency tree | `pipdeptree` / `pipdeptree -r -p PKG` |
| Maven dependency tree | `mvn -B dependency:tree` |
| Gradle dependency insight | `./gradlew dependencyInsight --dependency NAME` |
| Go: tidy, verify, explain | `go mod tidy`, `go mod verify`, `go mod why -m MOD` |
| Rust locked build | `cargo build --locked` |
| .NET locked restore | `dotnet restore --locked-mode` |
| Generate an SBOM | `syft dir:. -o cyclonedx-json` |
| Compare two builds | `sha256sum a b`, `diffoscope a b` |
| Reproducible timestamps | `export SOURCE_DATE_EPOCH=$(git log -1 --format=%ct)` |
| Affected projects in a monorepo | `npx nx affected -t test` |

| Concept | One line |
|---|---|
| Artifact | The deployable output of a build |
| Digest | Content hash identifying exact bytes |
| Lockfile | Exact resolved versions of all dependencies |
| Build once, promote | Test and deploy the same artifact by digest |
| Hermetic build | Uses only declared inputs |
| Reproducible build | Bit-for-bit identical output from the same source |
| SBOM | List of components inside an artifact |
| Provenance | Signed record of how an artifact was built |
| Dependency confusion | Public package hijacking an internal name |

## References

- [Semantic Versioning 2.0.0](https://semver.org/)
- [The Twelve-Factor App: config](https://12factor.net/config)
- [npm ci](https://docs.npmjs.com/cli/commands/npm-ci)
- [Python packaging user guide](https://packaging.python.org/en/latest/)
- [pip secure installs (hash-checking mode)](https://pip.pypa.io/en/stable/topics/secure-installs/)
- [Go modules reference](https://go.dev/ref/mod)
- [Maven: introduction to the dependency mechanism](https://maven.apache.org/guides/introduction/introduction-to-dependency-mechanism.html)
- [Gradle: dependency locking](https://docs.gradle.org/current/userguide/dependency_locking.html)
- [Reproducible Builds documentation](https://reproducible-builds.org/docs/)
- [SOURCE_DATE_EPOCH specification](https://reproducible-builds.org/specs/source-date-epoch/)
- [SLSA specifications](https://slsa.dev/spec/)
- [CycloneDX](https://cyclonedx.org/)
- [SPDX](https://spdx.dev/)
- [GitHub Dependabot options reference](https://docs.github.com/en/code-security/dependabot/working-with-dependabot/dependabot-options-reference)
- [Renovate documentation](https://docs.renovatebot.com/)

---

[Index](../../README.md) · [← 05 Scripting and automation](../05-scripting-automation/README.md) · [07 Containers →](../07-containers-docker/README.md)

*Last reviewed 2026-12-04. Version-specific details: see [current guidance](../../about/CURRENT-STATUS.md).*
