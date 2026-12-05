# 23 · DevSecOps and software supply-chain security

[Index](../../README.md) · [← 22 IAM and secrets](../22-iam-secrets/README.md) · [24 Policy and governance →](../24-policy-security-governance/README.md)

> **In short:** DevSecOps builds security into every stage of delivery instead of checking it at the end, and supply-chain security protects the path from source code to running software. This chapter explains the secure development lifecycle, how supply chains are attacked, what each security tool does and does not prove, protecting source and dependencies, build integrity and SLSA, SBOMs and VEX, signing and verification with Sigstore, vulnerability management, pipeline gates, responding to supply-chain incidents, and running a DevSecOps program.

**Before you start:** Builds and artifacts (chapter 06), containers (chapter 07), CI/CD (chapters 11 and 12), and identity basics (chapter 22).  
**Related topics:** [06 Builds and artifacts](../06-builds-artifacts-dependencies/README.md) · [07 Containers](../07-containers-docker/README.md) · [11 CI/CD design](../11-ci-cd-design/README.md) · [12 GitHub Actions](../12-github-actions/README.md) · [22 IAM and secrets](../22-iam-secrets/README.md) · [24 Policy and governance](../24-policy-security-governance/README.md) · [52 Kubernetes security](../52-kubernetes-security-multitenancy/README.md) · [57 Security operations](../57-security-operations-incident-response/README.md) · [58 Compliance](../58-compliance-audit-evidence/README.md)

**Who needs this chapter:**

| Role | Priority | What to focus on |
|---|---|---|
| DevOps engineer | Core | Scanning, SBOMs, and signing in pipelines |
| SRE | Useful | Patch urgency and responding to compromised dependencies |
| Platform engineer | Core | Secure-by-default pipeline templates |

## Contents

- [1. What DevSecOps means](#1-what-devsecops-means)
- [2. The secure development lifecycle](#2-the-secure-development-lifecycle)
- [3. How software supply chains are attacked](#3-how-software-supply-chains-are-attacked)
- [4. Controls and what they prove](#4-controls-and-what-they-prove)
- [5. Protecting source code](#5-protecting-source-code)
- [6. Dependencies](#6-dependencies)
- [7. Build integrity](#7-build-integrity)
- [8. SBOMs and VEX](#8-sboms-and-vex)
- [9. Signing and verification](#9-signing-and-verification)
- [10. Vulnerability management](#10-vulnerability-management)
- [11. Security gates in the pipeline](#11-security-gates-in-the-pipeline)
- [12. Runtime protection](#12-runtime-protection)
- [13. Responding to a supply-chain incident](#13-responding-to-a-supply-chain-incident)
- [14. Running a DevSecOps program (for senior engineers)](#14-running-a-devsecops-program-for-senior-engineers)
- [15. Troubleshooting guide](#15-troubleshooting-guide)
- [16. Practice labs](#16-practice-labs)
- [17. Interview questions](#17-interview-questions)
- [18. Cheat sheet](#18-cheat-sheet)
- [References](#references)

---

**How to read this chapter.** Sections 1–4 explain the ideas: what DevSecOps is, the secure lifecycle, how supply chains are attacked, and what each control proves. Sections 5–9 protect each link: source, dependencies, builds, SBOMs, and signatures. Sections 10–13 cover operations: vulnerability management, pipeline gates, runtime, and incident response. Section 14 is for senior engineers running a program. Sections 15–18 are for practice.

## 1. What DevSecOps means

**What it is.** Making security part of how software is designed, built, released, and run, owned by the same teams that ship it, with security specialists providing tools, guidance, and review instead of acting as a final gate.

**Why it matters.** Security found late is expensive and gets skipped under deadline pressure; security found in the pull request is cheap and fixed by the person who wrote the code. At the same time, attackers increasingly target the delivery system itself (build servers, dependencies, CI secrets), which only the people running that system can protect.

**What good looks like:**
- **Paved roads**: templates and pipelines with security built in, so the secure way is also the easy way.
- **Fast, relevant feedback**: findings appear in the pull request or IDE, with a clear fix.
- **Risk-based decisions**: not every finding is urgent; exposure and exploitability matter.
- **Actionable findings**: every finding has an owner, the affected assets, a severity rationale, a deadline, and a verified fix.
- **Honest exceptions**: risk acceptances have a scope, a justification, compensating controls, an owner, and an **expiry date**.

"Shift left" (earlier) is only half of it: "shift right" (runtime detection, monitoring, incident response) catches what earlier stages miss.

## 2. The secure development lifecycle

| Stage | Security activities |
|---|---|
| Design | Threat modeling (chapter 24), security requirements, data classification |
| Code | Secure coding standards (OWASP Top 10, ASVS), code review, IDE linting, secret scanning before commit |
| Build | Static analysis (SAST), dependency analysis (SCA), infrastructure-as-code scanning, provenance and SBOM generation |
| Test | Dynamic testing (DAST), fuzzing, security unit tests (authorization checks) |
| Release | Signing, policy checks, vulnerability thresholds, approvals |
| Deploy | Admission control: only verified artifacts and compliant configuration |
| Operate | Runtime detection, vulnerability monitoring of running artifacts, incident response, penetration tests, bug bounties |

**The NIST Secure Software Development Framework (SSDF, SP 800-218)** organizes these practices into four groups, widely used for customer and government attestations:

| Group | Meaning |
|---|---|
| PO: Prepare the Organization | Roles, training, toolchains, security requirements |
| PS: Protect the Software | Protect code, builds, and releases from tampering; archive releases |
| PW: Produce Well-Secured Software | Design, review, test, and configure securely |
| RV: Respond to Vulnerabilities | Find, fix, and learn from vulnerabilities |

## 3. How software supply chains are attacked

```mermaid
flowchart LR
  S[Source repository] --> B[Build system]
  D[Dependencies and base images] --> B
  B --> A[Artifact registry]
  A --> P[Deploy pipeline]
  P --> R[Runtime]
  X1([Malicious commit or stolen maintainer account]) -.-> S
  X2([Malicious or typosquatted package, dependency confusion]) -.-> D
  X3([Compromised build worker, poisoned cache, leaked CI secrets]) -.-> B
  X4([Tampered or re-tagged artifact]) -.-> A
  X5([Stolen deploy credentials]) -.-> P
```

| Real-world pattern | What happened | Control that helps |
|---|---|---|
| Build system tampering (SolarWinds, 2020) | Attackers modified the build process so signed releases contained a backdoor | Hardened, isolated builds; provenance; reproducible builds (SLSA Build L3) |
| Compromised CI script (Codecov, 2021) | A modified uploader script exfiltrated CI environment variables, including secrets | Pinning and verifying downloaded tools; no long-lived secrets in CI; egress control |
| Malicious maintainer or takeover (event-stream 2018, ua-parser-js 2021, npm packages in 2025) | Popular packages published with malicious code after a handover, account takeover, or phishing of maintainers | Lockfiles, version cooldowns, malicious-package detection, private proxies, maintainer MFA |
| Long-game backdoor (xz utils, 2024) | A contributor built trust for years, then hid a backdoor in release tarballs | Building from source rather than release tarballs, reproducible builds, defense in depth at runtime |
| Dependency confusion (2021) | Public packages with the same names as internal ones were installed by build tools | Scoped names, registry configuration that never falls back to public for internal names |
| Compromised CI action (tj-actions/changed-files, 2025) | A widely used GitHub Action was modified to print CI secrets into logs | Pin actions by commit SHA, workflow lockfiles, least-privilege tokens, OIDC instead of stored secrets (chapter 12) |
| Self-spreading package worms (npm, 2025) | Malware stole publishing tokens and used them to publish infected versions of more packages | Short-lived publish credentials (trusted publishing), MFA, install-script restrictions |

**The lesson:** map the paths into your system first, then choose controls. A clean application scan says nothing about a compromised build process.

## 4. Controls and what they prove

| Control | Helps establish | Does **not** prove |
|---|---|---|
| SAST (static analysis) | Some weaknesses in source code (injection patterns, unsafe functions) | Correct authorization logic, runtime behavior |
| SCA (software composition analysis) | Known vulnerabilities and licenses in dependencies | Actual exploitability in your context |
| DAST (dynamic testing) | Weaknesses visible in the running application during testing | Coverage of every code path |
| IAST and fuzzing | Runtime-observed flaws; crashes from unexpected input | Absence of logic flaws |
| Secret scanning | Recognizable leaked credentials | Absence of every sensitive value |
| IaC and configuration scanning | Risky cloud and Kubernetes settings | That the deployed state matches the code |
| Container image scanning | Known vulnerable packages in an image | Safety of your own code |
| SBOM | An inventory of components | Safety or provenance by itself |
| Signature | The artifact digest is bound to a signing identity or key | That the signer is trustworthy or the content is correct |
| Provenance | How, where, and from what source an artifact was built | That the source has no flaws |
| Penetration test | What a skilled tester found in a time window | That nothing else exists |

Use them together, and be precise when you report what a control shows.

## 5. Protecting source code

| Control | Purpose |
|---|---|
| Branch protection or rulesets on main and release branches | No direct pushes, no force pushes, no deletions |
| Required reviews (at least one other person), CODEOWNERS for sensitive paths | Two-person control over changes, including CI workflows and infrastructure code |
| Required status checks | Tests and security scans must pass before merge |
| Protected tags and releases | Tags cannot be moved to point at different code |
| Signed commits or verified pushes | Evidence of who authored or pushed changes (only meaningful if keys and identities are protected) |
| Organization MFA and SSO, least-privilege repository roles | Fewer stolen accounts; fewer people who can change protections |
| Audit logs and alerts on protection changes | Detect someone disabling the controls |
| OpenSSF Scorecard | Automated checks of a repository's security practices |

**SLSA Source track (v1.2)** describes increasing trust in source:

| Level | Requirement | Gives consumers |
|---|---|---|
| Source L1 | Use a version control system | Discrete, identifiable revisions |
| Source L2 | Preserve change history and generate source provenance | Reliable history with evidence |
| Source L3 | Enforce organizational technical controls continuously | Knowledge that controls were enforced |
| Source L4 | Require code review | Resistance to a single malicious or careless contributor |

Remember that **CI workflow files are code that runs with secrets**: protect `.github/workflows/` (or `.gitlab-ci.yml`, `Jenkinsfile`) with CODEOWNERS and review as strictly as production code.

## 6. Dependencies

### Know and pin what you use

- **Lockfiles** record exact versions (and usually integrity hashes) of every direct and transitive dependency: commit them, and install from them in CI (`npm ci`, `pip install --require-hashes -r requirements.txt`, `go mod verify`, `cargo build --locked`).
- **Pin base images by digest** and update them through automated pull requests (chapter 07).
- **Pin CI actions and plugins** by commit SHA (chapter 12).

Python hash-checking mode refuses any package whose hash does not match:

```text
# requirements.txt (generated, for example, with: pip-compile --generate-hashes)
six==1.17.0 --hash=sha256:REPLACE_WITH_THE_HASH_FROM_pip_hash
```

```bash
pip download six==1.17.0 --no-deps -d dl && pip hash dl/*.whl    # compute the hash
pip install --require-hashes -r requirements.txt                 # fails if any hash differs
```

### Control where packages come from

- Route all installs through a **private proxy or mirror** (Artifactory, Nexus, cloud artifact registries) so you have an audit trail, a cache during public outages, and a place to block bad versions.
- Prevent **dependency confusion**: use scoped or namespaced internal package names, reserve your names on public registries, and configure tools so internal names never resolve from public registries.
- Watch for **typosquatting** (`reqeusts` instead of `requests`) with malicious-package detection in the proxy or pull-request checks.
- Be careful with **install scripts**: package managers that run arbitrary code at install time (npm lifecycle scripts, Python `setup.py`) execute with the build's privileges. Disable them where possible (`npm ci --ignore-scripts`, or package managers that block them by default) and allow only known exceptions.

### Update safely and continuously

Old dependencies accumulate vulnerabilities; brand-new versions are where malicious releases appear. Update **often**, but let new versions **age** a few days first:

```json
{
  "$schema": "https://docs.renovatebot.com/renovate-schema.json",
  "extends": ["config:recommended"],
  "minimumReleaseAge": "3 days",
  "packageRules": [
    { "matchUpdateTypes": ["major"], "dependencyDashboardApproval": true },
    { "matchManagers": ["github-actions"], "pinDigests": true }
  ]
}
```

Group minor and patch updates to reduce pull-request noise, run the full test suite on every update, and merge automatically when tests pass for low-risk updates. Track **license** obligations too: SCA tools report licenses, and some licenses conflict with how you distribute software.

## 7. Build integrity

| Practice | Why |
|---|---|
| **Ephemeral, isolated build workers** (fresh for every job) | A compromised build cannot persist or affect the next one |
| **Separate untrusted and privileged builds** | Pull requests from forks run without secrets; release builds run only from protected branches (chapter 12) |
| **Least-privilege CI tokens** (`permissions:` blocks) and **OIDC** instead of stored cloud keys | Stolen tokens are short-lived and narrow |
| **No secrets in build caches**; scope caches per branch | Cache poisoning cannot cross from untrusted to release builds |
| **Restricted network egress** from builders | Malicious dependencies cannot exfiltrate secrets or download payloads easily |
| **Hermetic and reproducible builds** where feasible (chapter 06) | Independent rebuilds can confirm an artifact matches its source |
| **Provenance generated by the build platform**, not by the build steps | User-controlled steps cannot forge where the artifact came from |
| **Immutable artifacts by digest** | What was tested is what is deployed |

**SLSA Build track (v1.2):**

| Level | Requirement | Protects against |
|---|---|---|
| Build L0 | Nothing | n/a |
| Build L1 | Provenance exists, showing how the package was built | Mistakes; gives documentation |
| Build L2 | Builds run on a **hosted build platform** that generates and **signs** the provenance | Tampering after the build |
| Build L3 | **Hardened** build platform: builds isolated from each other, signing secrets inaccessible to build steps | Tampering during the build |

When you claim SLSA compliance, name the track, level, and specification version, and meet the actual requirements; generating a provenance JSON file is not the same as meeting Build L3.

**Generating provenance** in practice: GitHub artifact attestations (`actions/attest-build-provenance`), the SLSA GitHub generators, GitLab's provenance support, or Tekton Chains for Tekton pipelines. All produce **in-toto attestations**: signed statements about an artifact digest.

## 8. SBOMs and VEX

**An SBOM (software bill of materials)** lists the components in an artifact: names, versions, package identifiers (purl), licenses, and relationships.

| Format | Notes |
|---|---|
| SPDX | Linux Foundation standard (also ISO/IEC 5962); strong on licensing |
| CycloneDX | OWASP standard; strong on security use cases, also supports VEX and services |

```bash
syft ghcr.io/example-org/shop-api@sha256:REPLACE_WITH_DIGEST -o cyclonedx-json > sbom.cdx.json
trivy image --format cyclonedx --output sbom.cdx.json ghcr.io/example-org/shop-api@sha256:REPLACE_WITH_DIGEST
grype sbom:sbom.cdx.json --fail-on high          # scan the SBOM instead of the image
```

**Use SBOMs for:**
- **Fast answers during incidents**: "which of our running images contain library X version Y?" Store SBOMs per artifact digest (for example as signed attestations in the registry) and index them.
- **Customer and regulatory requests**: many customers and regulations now expect SBOMs.
- **License review.**

**Limits:** SBOMs can miss components (statically linked binaries, vendored code, files copied into images), and an SBOM says nothing about whether components are safe.

**VEX (Vulnerability Exploitability eXchange)** states whether a vulnerability actually affects a product: `not_affected` (with a justification such as "vulnerable code not present" or "not reachable"), `affected`, `fixed`, or `under_investigation`. Formats include OpenVEX, CSAF VEX, and CycloneDX VEX. Publishing VEX alongside SBOMs saves your customers (and your own teams) from chasing irrelevant findings.

## 9. Signing and verification

### Sigstore and keyless signing

**Sigstore** lets a CI job sign artifacts without managing long-lived keys:
1. The job gets an OIDC identity token (for example from GitHub Actions).
2. **Fulcio** issues a short-lived certificate binding a temporary key to that identity (repository, workflow, ref).
3. **cosign** signs the artifact digest; the signature and certificate are recorded in the **Rekor** transparency log.
4. Verifiers check the signature, the certificate identity, the issuer, and the log entry.

```bash
# In CI (keyless): sign the digest, never a mutable tag
cosign sign --yes ghcr.io/example-org/shop-api@sha256:REPLACE_WITH_DIGEST

# Attach an SBOM as a signed attestation
cosign attest --yes --type cyclonedx --predicate sbom.cdx.json \
  ghcr.io/example-org/shop-api@sha256:REPLACE_WITH_DIGEST

# Verify: require the expected workflow identity AND issuer
cosign verify ghcr.io/example-org/shop-api@sha256:REPLACE_WITH_DIGEST \
  --certificate-identity "https://github.com/example-org/shop/.github/workflows/release.yml@refs/heads/main" \
  --certificate-oidc-issuer "https://token.actions.githubusercontent.com"

# GitHub artifact attestations (build provenance)
gh attestation verify oci://ghcr.io/example-org/shop-api@sha256:REPLACE_WITH_DIGEST --owner example-org
```

**The most common mistake** is verifying "is there any valid signature?" Anyone can create a valid Sigstore signature with their own identity. Always constrain the **certificate identity** (which workflow on which ref) and the **OIDC issuer**. Different CI systems and signing contexts use different issuers; check what your real producer uses.

**Key-based signing** (cosign with a KMS-held key, or the Notary Project's Notation) is an alternative when you need offline verification or have policies requiring managed keys. Protect signing privileges: untrusted builds must never be able to sign.

### Verify at deployment

Signatures matter only if something **refuses** unsigned or wrongly signed artifacts. Enforce at admission (chapter 24): Kyverno `verifyImages`, the Sigstore policy controller, or Ratify with Gatekeeper.

```yaml
apiVersion: kyverno.io/v1
kind: ClusterPolicy
metadata:
  name: require-signed-shop-images
spec:
  rules:
    - name: verify-shop-images
      match:
        any:
          - resources:
              kinds: [Pod]
      verifyImages:
        - imageReferences:
            - "ghcr.io/example-org/*"
          failureAction: Enforce      # block, not just report (Audit)
          mutateDigest: true          # replace tags with the verified digest
          verifyDigest: true
          attestors:
            - entries:
                - keyless:
                    subject: "https://github.com/example-org/shop/.github/workflows/release.yml@refs/heads/main"
                    issuer: "https://token.actions.githubusercontent.com"
                    rekor:
                      url: https://rekor.sigstore.dev
```

**Plan for failure modes:** what happens if the transparency log or registry is unreachable (cache verification results, or use offline verification bundles), and how emergencies are handled (a documented, audited break-glass path). **Test rejection**: an unsigned image, a wrong digest, and a valid signature from an unauthorized identity must all be refused.

## 10. Vulnerability management

### Inputs for prioritization

| Signal | What it tells you |
|---|---|
| **CVSS** (base score; version 4.0 is current) | Technical severity in general, not for you |
| **EPSS** (FIRST) | Probability of exploitation activity in the next 30 days |
| **CISA KEV catalog** | The vulnerability is known to be exploited in the wild |
| **Reachability** | Your code actually calls the vulnerable function or loads the vulnerable component |
| **Exposure** | Internet-facing, handles sensitive data, runs privileged |
| **Fix availability** | Upgrade, patch, configuration change, or only mitigation |

A critical CVSS score in a library your code never loads, in an internal batch job, may matter less than a medium-severity flaw on the internet-facing login path that is being exploited today. Do not equate a scanner's severity label with business priority.

### A workable policy

| Priority | Criteria | Target |
|---|---|---|
| P1 | Known exploited (KEV) or high EPSS, and reachable on an exposed system | Fix or mitigate within days (often 24–72 hours) |
| P2 | Critical or high, reachable, exposed | Within one to two weeks |
| P3 | Reachable, lower exposure | Within the normal sprint or monthly SLA |
| P4 | Not reachable or no realistic exposure | Backlog; documented with VEX; re-evaluate when code or exposure changes |

### Keep artifacts fresh

- **Rebuild images regularly** (for example weekly) even without code changes, so base image patches flow in; redeploy them.
- **Minimal base images** (distroless, slim, or vendor-hardened images) mean fewer packages and fewer findings.
- **Scan continuously, not only at build time**: new CVEs appear for old images. Scan registries and running workloads daily.
- **Maintain a deployed-artifact inventory**: which digest runs where, owned by whom. When a new vulnerability is disclosed, you can map it to running services in minutes.

```bash
trivy image --severity HIGH,CRITICAL --ignore-unfixed ghcr.io/example-org/shop-api@sha256:REPLACE_WITH_DIGEST
grype ghcr.io/example-org/shop-api@sha256:REPLACE_WITH_DIGEST --only-fixed
```

Suppressions (ignore files, scanner exceptions) must have a reason and an **expiry**, and should be visible in reviews.

## 11. Security gates in the pipeline

| Stage | Checks | Blocking? |
|---|---|---|
| Pre-commit / IDE | Secret scanning, linters | Locally, fast |
| Pull request | SAST, SCA on changed dependencies, IaC scanning, secret scanning, license check, unit tests | Block on new high-confidence findings, secrets, and policy violations |
| Main branch build | Full SCA and image scan, SBOM, provenance, signing | Block release on P1/P2 findings without an approved exception |
| Before production deploy | Signature and provenance verification, policy checks | Always block unverified artifacts |
| Scheduled (nightly, weekly) | Deep scans, DAST, fuzzing, dependency freshness | Create tickets with owners |
| Runtime | Admission policies, runtime detection | Block or alert |

```yaml
name: security-checks
on:
  pull_request:
permissions:
  contents: read
jobs:
  scan:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@REPLACE_WITH_REVIEWED_SHA
        with:
          fetch-depth: 0                        # secret scanners need history
      - name: Secret scan
        run: gitleaks detect --source . --redact --exit-code 1
      - name: Dependency and IaC scan
        run: trivy fs --scanners vuln,misconfig,secret --severity HIGH,CRITICAL --exit-code 1 .
```

(The tools must be installed on the runner, for example from a pinned setup action or a pre-built runner image.)

**Avoid gate fatigue**: block only on high-confidence, high-impact findings; report the rest. New findings in the changed code should block; the existing backlog should be worked down with owners and deadlines, not used to block unrelated pull requests. Provide a documented, audited override for emergencies.

## 12. Runtime protection

Chapters 52 and 57 cover these in depth:
- **Admission control**: only signed images from approved registries; required security context settings; no privileged pods without an exception.
- **Least-privilege workloads**: non-root users, read-only root file systems, dropped capabilities, network policies (chapter 52).
- **Runtime detection**: tools such as Falco or Tetragon alert on unexpected process execution, file access, or network connections inside containers.
- **Drift detection**: a container that writes new executables is suspicious; read-only file systems make it visible.
- **Egress controls**: restrict outbound traffic so compromised workloads cannot easily reach attacker infrastructure.

## 13. Responding to a supply-chain incident

Example: a dependency or CI action you use has been compromised.

1. **Contain**: stop builds and deployments that use the affected component; block the bad versions in your package proxy; pause automatic dependency merges.
2. **Identify impact**: which builds ran the compromised version (CI logs, lockfile history), which artifact **digests** they produced, and where those digests run (deployed-artifact inventory, SBOM index).
3. **Assess exposure**: what could the malicious code access in your builds? If it could read CI secrets or tokens, treat **all** of them as exposed.
4. **Rotate** every exposed credential (cloud keys, registry tokens, signing credentials, deploy keys) and revoke sessions (chapter 22).
5. **Rebuild** affected artifacts through a clean, trusted path from known-good source and dependency versions; deploy the new digests.
6. **Do not "fix" by re-tagging.** Moving a tag to a new image does not clean systems that pulled the old digest, and it destroys evidence. Track digests.
7. **Verify recovery**: no running workload uses an affected digest; the compromised component is blocked everywhere.
8. **Communicate** with affected customers if your published artifacts were affected, and write the postmortem (chapter 29).

## 14. Running a DevSecOps program (for senior engineers)

| Topic | Guidance |
|---|---|
| Strategy | Start from a threat model of your delivery system; protect privilege transitions first (who can change code, builds, artifacts, and deployments) |
| Paved roads | Organization-wide pipeline templates with scanning, SBOM, provenance, and signing built in; teams inherit improvements automatically |
| Policy | Admission policies that require verified artifacts in production; vulnerability SLAs by priority; an exception process with expiry |
| People | Security champions in each team; short, practical training; security engineers who pair on designs rather than only review |
| Maturity models | OWASP SAMM or BSIMM to assess and plan improvements; SLSA levels for build and source integrity |
| Regulation and customers | SSDF-based attestations, SBOM requests, the EU Cyber Resilience Act (vulnerability reporting obligations since September 2026, full obligations from December 2027) for products sold in the EU |
| Metrics | Time to remediate by priority, share of builds with signed provenance, share of production deployments verified at admission, open exceptions and their age, dependency freshness, vulnerabilities found in production versus before release |
| Vendor risk | Ask suppliers for SBOMs, VEX, provenance, and their vulnerability disclosure process; prefer suppliers with verifiable builds |

## 15. Troubleshooting guide

| Symptom | Likely cause | Fix |
|---|---|---|
| Thousands of findings; teams ignore the scanner | Every finding treated as urgent; no reachability or exposure context | Prioritize with KEV, EPSS, reachability, and exposure; block only on new high-confidence findings; use VEX for not-affected cases |
| Many false positives from SAST | Generic rules not tuned to your frameworks | Tune rules, mark false positives with reasons, report noisy rules upstream |
| `cosign verify`: no matching signatures | The identity or issuer constraint does not match the signer, a tag was signed instead of a digest, or the image was copied to another registry without its signatures | Inspect the certificate (`cosign verify` with broader flags in a test, or `cosign tree`); sign digests; copy signatures with the image (`cosign copy`) |
| Verification fails when the transparency log is unreachable | Online verification required | Use bundles for offline verification; cache results; plan an audited break-glass |
| Admission webhook timeouts block all deployments | Verification is slow or the policy engine is unhealthy | Raise timeouts carefully, scale the policy engine, decide the failure policy deliberately, exclude system namespaces |
| SBOM misses obvious components | Static binaries, vendored code, or files copied without package metadata | Generate SBOMs from source and build manifests too; use tools that understand the language ecosystem |
| `pip --require-hashes` fails in CI but not locally | Different platform wheels with different hashes | Generate hashes for all target platforms, or build from source distributions |
| Dependency update pull requests overwhelm the team | No grouping or automerge | Group minor and patch updates, automerge on green tests, schedule updates |
| Provenance verification fails for a new release | Built from a different workflow, ref, or builder than the policy expects | Fix the release process or update the policy through review, never by loosening it to "any" |
| Secret scanner flags test fixtures | Fake credentials that look real | Use clearly fake values and scanner allowlists with comments |

## 16. Practice labs

### Lab 1: threat-model the delivery pipeline (basic)

Draw the sample project's pipeline (or your own): repository, pull request checks, caches, artifacts, release job, registry, deploy job, and runtime identities. Trace an attacker-controlled pull request from a fork: what can it run, which secrets and tokens can it reach, can it write to caches the release job reads, and can it influence what gets deployed? Mark each privilege transition and propose one control for each.

### Lab 2: SBOM and scan (basic)

Build the sample application image from [Project 1](../../projects/01-local-service/README.md). Generate an SBOM with Syft or Trivy, scan the image and the SBOM with Grype or Trivy, and compare the results. Then rebuild on a different base image (for example a slim or distroless Python image) and compare the package counts and findings.

### Lab 3: pin dependencies with hashes (intermediate)

In a new virtual environment, download a small package and compute its hash (`pip download six==1.17.0 --no-deps -d dl && pip hash dl/*.whl`). Write `requirements.txt` with that `--hash`, install with `pip install --require-hashes -r requirements.txt`, then change one character of the hash and install again in a fresh environment. Read the error and explain what attack it stops.

### Lab 4: keyless signing in CI and negative tests (intermediate)

In a test repository, add a release workflow that builds an image, pushes it to GitHub Container Registry, and signs the digest with `cosign sign --yes` (the job needs `id-token: write` and `packages: write`). Verify it locally with the exact `--certificate-identity` and `--certificate-oidc-issuer`. Then show that verification fails for: an unsigned image, the right image with a wrong digest, and a signature made from a different workflow file.

### Lab 5: local signing with a key and a local registry (intermediate)

Run a local registry (`docker run -d -p 5000:5000 registry:2`). Generate a key pair with `cosign generate-key-pair`, push an image, sign it by digest with the private key, and verify with the public key. Push a different image under the **same tag** and verify again by tag: explain the result and why deployments should reference digests.

### Lab 6: enforce signatures at admission (advanced)

In a kind cluster, install Kyverno and write a `verifyImages` policy for images from your test registry (keyless from Lab 4, or the key from Lab 5). Deploy a signed image (accepted) and an unsigned one (rejected). Read the rejection message, then decide what failure policy you want if Kyverno itself is unavailable.

### Lab 7: prioritize vulnerabilities by risk (advanced)

```python
"""Rank vulnerability findings by risk, not by CVSS alone. Data below is made up for practice."""
findings = [
    # id,            cvss, epss, in_kev, reachable, internet_facing, fix_available
    ("CVE-A (openssl)",   7.5, 0.02, False, True,  True,  True),
    ("CVE-B (log lib)",   9.8, 0.94, True,  True,  True,  True),
    ("CVE-C (image lib)", 9.1, 0.01, False, False, True,  True),
    ("CVE-D (dev tool)",  8.8, 0.30, False, False, False, False),
    ("CVE-E (web fw)",    6.1, 0.45, True,  True,  True,  True),
]

def priority(cvss, epss, in_kev, reachable, internet_facing, fix_available):
    if in_kev and reachable:
        return "P1: fix now (known exploited, reachable)"
    if reachable and internet_facing and (epss >= 0.1 or cvss >= 9.0):
        return "P2: fix this week"
    if reachable:
        return "P3: fix within the normal SLA"
    return "P4: backlog; re-check if code paths change" + ("" if fix_available else " (no fix yet: consider mitigation)")

ranked = sorted(((priority(*data), -data[1], name, data) for name, *data in findings))
for label, _, name, data in ranked:
    print(f"{name:18} CVSS {data[0]:>4}  EPSS {data[1]:.2f}  KEV {str(data[2]):5}  -> {label}")
```

Run it: the medium-severity, known-exploited web framework flaw ranks above the 9.1 CVSS image library that is not reachable. Argue with the rules: what would you change for a system that handles payment data? Write the VEX statement you would publish for CVE-C.

### Lab 8: a compromised action tabletop (senior)

Scenario: a third-party CI action used by 40 of your repositories was modified to print secrets into build logs, and your repositories ran it during the last 18 hours. Walk through section 13: how you find every affected run, which secrets you rotate and in what order, how you check whether attackers used them, what you change so the next incident is smaller (SHA pinning, lockfiles, OIDC, egress control), and what you tell stakeholders.

## 17. Interview questions

<details><summary><b>1. (Basic) What is DevSecOps?</b></summary>

Integrating security into design, coding, building, releasing, and operating software, owned by delivery teams and supported by security specialists through tools, paved roads, and guidance. It emphasizes fast, actionable feedback and risk-based decisions over late, manual gates.

</details>

<details><summary><b>2. (Basic) What is the difference between SAST, SCA, and DAST?</b></summary>

SAST analyzes your source code for weaknesses without running it. SCA inventories third-party dependencies and reports known vulnerabilities and licenses. DAST tests the running application from the outside. Each finds different problems, and none proves the application is secure.

</details>

<details><summary><b>3. (Basic) What is an SBOM, and what is it good for?</b></summary>

A machine-readable inventory of an artifact's components, in formats like SPDX or CycloneDX. It lets you answer quickly which artifacts contain a vulnerable component, supports license review, and satisfies customer and regulatory requests. It does not prove the components are safe.

</details>

<details><summary><b>4. (Basic) Why pin dependencies and CI actions?</b></summary>

So builds use exactly the reviewed code. Floating versions and tags can change underneath you, either through normal releases or a compromise. Lockfiles with hashes, digests for images, and commit SHAs for actions make changes explicit and reviewable.

</details>

<details><summary><b>5. (Intermediate) What is dependency confusion, and how do you prevent it?</b></summary>

An attacker publishes a public package with the same name as an internal one, and build tools install the public one (often because of a higher version). Prevent it with scoped or namespaced internal names, registry configuration that resolves internal names only from the private registry, reserving names publicly, and a proxy that controls sources.

</details>

<details><summary><b>6. (Intermediate) Explain the SLSA Build track levels.</b></summary>

Build L1: provenance exists. Build L2: builds run on a hosted platform that generates and signs provenance, protecting against tampering after the build. Build L3: the build platform is hardened so builds are isolated and signing material is inaccessible to build steps, protecting against tampering during the build. Claims should name the track, level, and specification version.

</details>

<details><summary><b>7. (Intermediate) How does keyless signing with Sigstore work, and what must a verifier check?</b></summary>

The CI job obtains an OIDC token; Fulcio issues a short-lived certificate for that identity; cosign signs the artifact digest and the signature is logged in Rekor. The verifier must check the signature, the certificate identity (the expected workflow and ref), the OIDC issuer, and the transparency log entry. Accepting any valid signature is not enough.

</details>

<details><summary><b>8. (Intermediate) Our images are signed. Can we skip vulnerability management?</b></summary>

No. A signature binds an artifact digest to an identity; it says nothing about correctness, the absence of malicious logic, or vulnerabilities discovered after signing. Signed images still need scanning, patching, and continuous monitoring.

</details>

<details><summary><b>9. (Intermediate) How do you prioritize vulnerabilities?</b></summary>

Combine technical severity (CVSS) with likelihood (EPSS, the CISA KEV catalog), reachability in your code, and exposure (internet-facing, sensitive data, privileges), plus fix availability. Set remediation targets per priority and document not-affected decisions with VEX.

</details>

<details><summary><b>10. (Advanced) Where would you put security gates in a pipeline, and how do you avoid gate fatigue?</b></summary>

Fast checks (secrets, SAST, SCA on changes, IaC) on pull requests; full scans, SBOM, provenance, and signing on main; signature and policy verification before production; deep scans on a schedule; admission and runtime controls in the cluster. Block only on new, high-confidence, high-impact issues, report the rest with owners, and keep an audited emergency override.

</details>

<details><summary><b>11. (Advanced) A widely used dependency was compromised and you used it. What do you do?</b></summary>

Contain (stop builds and deploys, block versions in the proxy), identify affected builds and digests and where they run, assess what the malicious code could access and rotate all exposed credentials, rebuild through a clean path from known-good versions, redeploy, verify no affected digests remain, communicate, and run a postmortem. Re-tagging artifacts does not clean anything.

</details>

<details><summary><b>12. (Advanced) How do you protect the build system itself?</b></summary>

Ephemeral isolated workers, separation of untrusted pull-request builds from privileged release builds, least-privilege tokens and OIDC instead of stored secrets, per-branch caches, restricted egress, pinned tools and actions, platform-generated signed provenance, and protected workflow files reviewed through CODEOWNERS.

</details>

<details><summary><b>13. (Advanced) What is VEX, and why publish it?</b></summary>

A statement of whether a vulnerability affects a product (not affected with a justification, affected, fixed, or under investigation). Published with SBOMs, it lets consumers and internal teams skip irrelevant scanner findings and focus on real risk.

</details>

<details><summary><b>14. (Senior) How would you measure a supply-chain security program?</b></summary>

Share of builds with signed provenance at a stated SLSA level, share of production deployments verified at admission, time to map a new CVE to running services, time to remediate by priority, number and age of exceptions, dependency freshness, pinned versus floating dependencies and actions, and incidents caught before versus after release.

</details>

<details><summary><b>15. (Senior) Design supply-chain controls for an organization with 300 repositories.</b></summary>

Organization rulesets for branch protection and workflow file ownership; a shared, versioned pipeline template that pins tools, uses OIDC, generates SBOMs and provenance, and signs by digest; a package proxy with malicious-package detection and dependency-confusion protection; automated dependency updates with cooldowns; admission policies requiring verified artifacts; a deployed-artifact inventory; vulnerability SLAs with VEX; and an incident playbook for compromised dependencies.

</details>

## 18. Cheat sheet

| Task | Command or setting |
|---|---|
| Install exactly the lockfile | `npm ci`, `pip install --require-hashes -r requirements.txt`, `go mod verify` |
| Generate an SBOM | `syft IMAGE@DIGEST -o cyclonedx-json > sbom.json` |
| Scan an image or SBOM | `trivy image IMAGE@DIGEST`, `grype sbom:sbom.json` |
| Scan a repository for secrets | `gitleaks detect --source . --redact` |
| Sign an image (keyless) | `cosign sign --yes IMAGE@DIGEST` |
| Verify with identity | `cosign verify IMAGE@DIGEST --certificate-identity ID --certificate-oidc-issuer ISSUER` |
| Attach an SBOM attestation | `cosign attest --yes --type cyclonedx --predicate sbom.json IMAGE@DIGEST` |
| Verify GitHub provenance | `gh attestation verify oci://IMAGE@DIGEST --owner ORG` |
| Let new versions age | Renovate `minimumReleaseAge` |

| Idea | Remember |
|---|---|
| Controls prove different things | Signature ≠ safety; SBOM ≠ provenance |
| Verification | Constrain identity and issuer; test rejections |
| Digests | Deploy, sign, and track by digest; re-tagging cleans nothing |
| Prioritize | KEV, EPSS, reachability, exposure, then CVSS |
| Exceptions | Scope, reason, owner, expiry |
| SLSA v1.2 | Build L1–L3, Source L1–L4; name the version when claiming |

## References

- [SLSA v1.2 specification](https://slsa.dev/spec/v1.2/)
- [Sigstore: verifying signatures with cosign](https://docs.sigstore.dev/cosign/verifying/verify/)
- [NIST Secure Software Development Framework](https://csrc.nist.gov/Projects/ssdf)
- [OWASP DevSecOps Guideline](https://owasp.org/www-project-devsecops-guideline/)
- [OWASP Top 10](https://owasp.org/www-project-top-ten/)
- [OWASP SAMM](https://owaspsamm.org/)
- [OpenSSF Scorecard](https://scorecard.dev/)
- [in-toto](https://in-toto.io/)
- [SPDX](https://spdx.dev/)
- [CycloneDX](https://cyclonedx.org/)
- [OpenVEX](https://openvex.dev/)
- [CISA Known Exploited Vulnerabilities catalog](https://www.cisa.gov/known-exploited-vulnerabilities-catalog)
- [FIRST EPSS](https://www.first.org/epss/)
- [FIRST CVSS v4.0](https://www.first.org/cvss/v4-0/)
- [Kyverno documentation](https://kyverno.io/docs/)
- [EU Cyber Resilience Act](https://digital-strategy.ec.europa.eu/en/policies/cyber-resilience-act)

---

[Index](../../README.md) · [← 22 IAM and secrets](../22-iam-secrets/README.md) · [24 Policy and governance →](../24-policy-security-governance/README.md)

*Last reviewed 2026-12-04. Version-specific details: see [current guidance](../../about/CURRENT-STATUS.md).*
