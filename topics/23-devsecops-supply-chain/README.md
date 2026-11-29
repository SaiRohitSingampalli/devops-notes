# DevSecOps and software supply-chain security

[Repository index](../../README.md) · [Learning path](../../LEARNING-PATH.md) · [Projects](../../projects/README.md) · [Interview bank](../../interview/README.md)

**Prerequisites:** Builds, CI/CD trust, artifacts, and identity.  
**Reading levels:** understand the model first; practice the workflow next; use the tradeoffs and exercises for senior/principal preparation.  
**Edition:** 2026-11-29. See [source and version policy](../../CURRENT-STATUS.md).

## Protect the path from source to runtime

Software can be compromised through source changes, dependencies, build workers, package registries, signing identities, deployment configuration, and runtime access. Map those paths before selecting scanners. A clean application scan does not detect every compromised build process.

Security work belongs throughout design, development, build, release, and operation. Make findings actionable with an owner, affected assets, severity rationale, remediation deadline, and a verified fix. Exceptions need scope, justification, compensating controls, and expiry.

## Controls and their limits

| Control | What it helps establish | What it does not prove |
|---|---|---|
| SAST | Some source-level weaknesses | Correct runtime authorization |
| SCA | Known dependency findings | Actual exploitability in every context |
| DAST | Behavior exposed during testing | Complete path coverage |
| Secret scanning | Recognizable leaked credentials | Absence of every sensitive value |
| SBOM | Component inventory | Safety or provenance by itself |
| Signature | Artifact bound to a signing identity/key | Trustworthiness of that identity |
| Provenance | How an artifact was produced | That its source has no flaws |

Use risk-based triage that considers reachability, asset exposure, exploitation evidence, and remediation options. Do not blindly equate a scanner's severity label with your business priority.

## SLSA and attestations

Use the current SLSA specification's named track and version when making a maturity claim. Avoid older undifferentiated “levels 1–4” summaries. The reviewed v1.2 material distinguishes build and source concerns; compliance requires meeting the actual requirements, not merely generating a JSON file.

Keep attestations bound to artifact digests. A verifier needs trusted producer identity, expected source/build context, and policy. Storing provenance without enforcing or inspecting it provides limited protection.

## Signing and verification

For keyless Sigstore verification, constrain the expected certificate identity and OIDC issuer. Different signing contexts can use different issuer values; inspect the real producer and current documentation. Accepting any valid signature is weaker than accepting the expected authorized producer.

Protect signing privileges from untrusted builds. Decide how verification works offline, during registry outages, and after key or identity changes. Test rejection of an unsigned artifact, a wrong digest, and a valid signature from an unauthorized identity.

## Operational workflow

Review dependency updates, isolate builders, constrain network access, publish immutable artifacts, generate provenance and inventory, and verify before deployment. Maintain a deployed-artifact inventory so a newly disclosed vulnerability can be mapped to running services quickly.

Respond to a compromised dependency by containing publication and deployment, identifying affected digests, rebuilding through a trusted path, rotating exposed credentials where necessary, and verifying recovery. Re-tagging a previously published artifact does not clean it.

## Practice and interview

Create a threat model for the sample project's build pipeline. Trace an attacker-controlled pull request through caches, artifacts, release jobs, and deployment identities. Propose controls at the actual privilege transitions.

**Interview:** “Our images are signed, so can we skip vulnerability management?” Explain that signatures establish an identity/content relationship; they do not establish correctness, absence of malicious logic, or ongoing security after new discoveries.

## Official references and further study

- [SLSA v1.2 specification](https://slsa.dev/spec/v1.2/)
- [Sigstore verification](https://docs.sigstore.dev/cosign/verifying/verify/)
- [NIST SSDF project](https://csrc.nist.gov/Projects/ssdf)
- [OWASP DevSecOps guideline](https://owasp.org/www-project-devsecops-guideline/)

The explanations, examples, and exercises are original teaching material. References identify the governing documentation; consult the version matching your environment before using commands in production.
