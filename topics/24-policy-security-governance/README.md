# Policy as code, threat modeling, and security governance

[Repository index](../../README.md) · [Learning path](../../LEARNING-PATH.md) · [Projects](../../projects/README.md) · [Interview bank](../../interview/README.md)

**Prerequisites:** Identity, infrastructure, and delivery controls.  
**Reading levels:** understand the model first; practice the workflow next; use the tradeoffs and exercises for senior/principal preparation.  
**Edition:** 2026-11-29. See [source and version policy](../../CURRENT-STATUS.md).

## Begin with a threat model

Identify assets, actors, entry points, trust boundaries, data flows, and plausible abuse cases. Ask what an attacker or mistaken operator could do at each boundary. Prioritize controls by impact and exposure instead of attaching every available product to the architecture.

Threat modeling should change the design: reduce privileges, eliminate unnecessary public paths, constrain data retention, isolate tenants, and make suspicious activity observable. Review the model after major identity, network, data, or deployment changes.

## Policy as code

A policy engine evaluates structured input against rules. Enforcement can happen in a pull request, IaC plan, admission request, deployment gate, or runtime system. Early feedback is cheaper, but only a control at the authoritative boundary can prevent bypass through another path.

OPA/Rego is a general policy approach; Gatekeeper, Kyverno, cloud-native policy services, and built-in Kubernetes admission capabilities solve overlapping but different problems. Choose based on input model, enforcement point, operational burden, and team skill.

Example policy requirement: production workloads must declare an owner, use an approved registry, and avoid privileged containers. Write positive and negative fixtures. Include malformed input and exceptions. A rule that silently ignores an unfamiliar schema can fail open.

## Rollout policy safely

1. Observe and inventory existing violations.
2. Explain the intended behavior and remediation path to owners.
3. Run in audit mode where supported and measure false positives.
4. Enforce for a limited scope with a tested recovery path.
5. Expand gradually and review exceptions regularly.

Admission controls can become availability dependencies. Decide timeout, failure behavior, replicas, version compatibility, and emergency bypass authority. “Fail closed” protects one property while potentially blocking incident recovery; design the tradeoff explicitly.

## Evidence and compliance

Security controls and compliance obligations overlap but are not identical. Map a requirement to a control, owner, implementation, evidence, review frequency, and exception process. Applicable obligations depend on contracts, jurisdiction, data, and scope; this guide does not assert that a tool installation certifies compliance.

Use the status of the actual standard. The reviewed NIST publication list distinguishes final SSDF v1.1 from the v1.2 draft; do not label a draft as a finalized requirement. Verify that status again for a real assessment.

## Operational security

Maintain asset inventory, vulnerability response, access review, audit-log protection, encryption lifecycle, incident response, and secure disposal. Logs need integrity and controlled access, but collecting every payload can create unnecessary sensitive-data exposure.

Use separation of duties where it meaningfully reduces risk. A two-person approval that everyone rubber-stamps may add delay without useful scrutiny. Prefer evidence tied to a specific change and clear decision authority.

## Practice and interview

Write five policy requirements for a production service, then describe exactly where each is enforced and how it is tested. Add one legitimate exception with an expiry and owner.

**Interview:** “A new admission policy blocks an emergency fix.” Explain scoped recovery authority, evidence preservation, temporary exception, compensating controls, and prompt reconciliation. Disabling all controls indefinitely is not a recovery design.

## Official references and further study

- [OPA policy language](https://www.openpolicyagent.org/docs/policy-language)
- [Kubernetes admission controllers](https://kubernetes.io/docs/reference/access-authn-authz/admission-controllers/)
- [NIST SSDF publications](https://csrc.nist.gov/Projects/ssdf/publications)
- [OWASP threat modeling](https://owasp.org/www-community/Threat_Modeling)

The explanations, examples, and exercises are original teaching material. References identify the governing documentation; consult the version matching your environment before using commands in production.
