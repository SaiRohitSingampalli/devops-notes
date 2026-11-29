# IAM, workload identity, secrets, and key management

[Repository index](../../README.md) · [Learning path](../../LEARNING-PATH.md) · [Projects](../../projects/README.md) · [Interview bank](../../interview/README.md)

**Prerequisites:** Networking, cloud resource scopes, and TLS.  
**Reading levels:** understand the model first; practice the workflow next; use the tradeoffs and exercises for senior/principal preparation.  
**Edition:** 2026-11-29. See [source and version policy](../../CURRENT-STATUS.md).

## Authentication is not authorization

Authentication establishes an identity. Authorization decides what that identity may do to which resource in which context. Accounting and audit establish what happened. A valid token does not imply appropriate permission, and encrypted transport does not establish business authorization.

Learn users, groups, roles, policies, service accounts, federation, sessions, claims, audiences, trust relationships, and permission boundaries. Prefer a small number of understandable roles over a pile of unexplained exceptions.

## Identity lifecycle

Human access needs joiner/mover/leaver processes, MFA, privilege elevation, session controls, and periodic review. Workload access needs an owner, expected execution context, narrow permissions, rotation or short lifetime, and observable usage.

For OIDC federation, verify issuer, audience, subject, and other relevant claims. Bind trust to the intended repository/environment or workload. A policy that trusts every repository under an issuer is not least privilege merely because its tokens expire quickly.

## Secret lifecycle

1. Create or obtain a secret through an approved system.
2. Grant narrowly scoped retrieval or use permissions.
3. Deliver it without embedding it in source, images, or logs.
4. Rotate with overlap or another compatibility strategy when needed.
5. Verify consumers have adopted the new value.
6. Revoke the old value and retain audit evidence without retaining the secret.

Environment variables are convenient but can leak through diagnostics and child processes. Mounted files have different exposure and refresh behavior. A secret manager cannot protect a secret from an application identity authorized to read it; application and runtime security still matter.

## Encryption and key management

Distinguish data-encryption keys from key-encryption keys, envelope encryption, key rotation, access revocation, and cryptographic deletion. Protect recovery keys and test access during regional or identity outages. Encrypting a backup with a key available only in the failed environment can defeat the recovery plan.

Kubernetes Secrets are encoded objects; assess API access, encryption at rest, node exposure, admission, and workload mounting. External secret synchronization can copy sensitive material into the cluster, so inspect the complete path.

## A practical access review

| Question | Evidence |
|---|---|
| Who is calling? | Effective principal, token issuer and subject |
| What is requested? | Exact action, resource, API and region |
| Why allowed/denied? | Applicable policy layers and explicit conditions |
| How long valid? | Session lifetime and revocation behavior |
| Is it necessary? | Observed use and workload purpose |
| Can we recover? | Audited emergency access rehearsal |

Avoid printing tokens while debugging. Decode only what is necessary through a secure local process and never assume a decoded JWT has been cryptographically verified.

## Practice and interview

Write an access matrix for the sample service, its pipeline, an operator, and a backup job. Give each only the actions needed. Design a credential rotation that does not interrupt requests.

**Interview:** “We rotated the password but incidents continue.” Check old sessions, copied credentials, alternate identities, logs, artifacts, and root access paths. Rotation addresses one credential, not necessarily the entire compromise.

## Official references and further study

- [AWS IAM security practices](https://docs.aws.amazon.com/IAM/latest/UserGuide/best-practices.html)
- [Kubernetes Secrets](https://kubernetes.io/docs/concepts/configuration/secret/)
- [Google workload federation](https://docs.cloud.google.com/iam/docs/workload-identity-federation)
- [Vault concepts](https://developer.hashicorp.com/vault/docs/concepts)

The explanations, examples, and exercises are original teaching material. References identify the governing documentation; consult the version matching your environment before using commands in production.
