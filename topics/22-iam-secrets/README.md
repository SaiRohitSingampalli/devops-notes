# 22 · IAM, workload identity, secrets, and key management

[Index](../../README.md) · [← 21 Google Cloud](../21-google-cloud/README.md) · [23 Supply-chain security →](../23-devsecops-supply-chain/README.md)

> **In short:** Identity decides who or what is making a request; authorization decides what they may do; secrets and keys protect the credentials and data in between. This chapter explains authentication and authorization models, OAuth 2.0, OpenID Connect, and JWTs, the lifecycle of human access, workload identity and keyless federation, designing least privilege, Kubernetes RBAC basics, the secret lifecycle and zero-downtime rotation, encryption and key management, detecting identity attacks, and responding when a credential leaks.

**Before you start:** Linux and networking basics (chapters 02 and 03), and the cloud chapters (18–21) for context. The labs need Python 3; some need Docker or a kind cluster.  
**Related topics:** [12 GitHub Actions](../12-github-actions/README.md) · [18 Cloud foundations](../18-cloud-architecture/README.md) · [19 AWS](../19-aws/README.md) · [20 Azure](../20-azure/README.md) · [21 Google Cloud](../21-google-cloud/README.md) · [23 Supply-chain security](../23-devsecops-supply-chain/README.md) · [52 Kubernetes security](../52-kubernetes-security-multitenancy/README.md) · [56 Network security](../56-network-security-zero-trust/README.md) · [57 Security operations](../57-security-operations-incident-response/README.md) · [60 PKI and secrets platforms](../60-pki-certificates-secrets-platforms/README.md)

**Who needs this chapter:**

| Role | Priority | What to focus on |
|---|---|---|
| DevOps engineer | Core | Keyless CI/CD and secrets in pipelines |
| SRE | Core | Access during incidents and responding to leaked credentials |
| Platform engineer | Core | Workload identity and secrets as paved roads |

## Contents

- [1. Authentication, authorization, and audit](#1-authentication-authorization-and-audit)
- [2. Kinds of identities](#2-kinds-of-identities)
- [3. The protocols: SAML, OAuth 2.0, OpenID Connect, SCIM](#3-the-protocols-saml-oauth-20-openid-connect-scim)
- [4. JSON Web Tokens: decoding is not verifying](#4-json-web-tokens-decoding-is-not-verifying)
- [5. Human access: the lifecycle](#5-human-access-the-lifecycle)
- [6. Workload identity: credentials that cannot leak](#6-workload-identity-credentials-that-cannot-leak)
- [7. Designing least privilege](#7-designing-least-privilege)
- [8. Kubernetes RBAC in brief](#8-kubernetes-rbac-in-brief)
- [9. Secrets: lifecycle, storage, and delivery](#9-secrets-lifecycle-storage-and-delivery)
- [10. Rotating secrets without downtime](#10-rotating-secrets-without-downtime)
- [11. Encryption and key management](#11-encryption-and-key-management)
- [12. Detecting identity attacks](#12-detecting-identity-attacks)
- [13. When a credential leaks](#13-when-a-credential-leaks)
- [14. Identity architecture for an organization (for senior engineers)](#14-identity-architecture-for-an-organization-for-senior-engineers)
- [15. Troubleshooting guide](#15-troubleshooting-guide)
- [16. Practice labs](#16-practice-labs)
- [17. Interview questions](#17-interview-questions)
- [18. Cheat sheet](#18-cheat-sheet)
- [References](#references)

---

**How to read this chapter.** Sections 1–4 explain the concepts: authentication versus authorization, kinds of identities, and the protocols (SAML, OAuth 2.0, OpenID Connect, JWT). Sections 5–8 cover access in practice: people, workloads, least-privilege design, and Kubernetes RBAC. Sections 9–11 cover secrets, rotation, and encryption with key management. Sections 12–13 cover detection and incident response. Section 14 is for senior engineers designing identity for an organization. Sections 15–18 are for practice. Chapter 60 goes deeper into PKI, certificates, and secrets platforms such as Vault.

## 1. Authentication, authorization, and audit

| Concept | Question | Examples |
|---|---|---|
| **Authentication** (authn) | Who are you? | Password plus MFA, a passkey, a client certificate, a signed token from a trusted issuer |
| **Authorization** (authz) | What may you do, to which resource, in which context? | IAM policies, Kubernetes RBAC, application permission checks |
| **Audit** (accounting) | What happened, and who did it? | Cloud audit logs, identity provider sign-in logs, application audit trails |

A valid token proves identity, not permission. TLS protects data in transit, but says nothing about whether the caller should be allowed to do what it asks.

### Authorization models

| Model | How decisions are made | Example |
|---|---|---|
| ACL (access control list) | A list of who can access each object | File permissions, S3 object ACLs (legacy) |
| RBAC (role-based) | Users get roles; roles have permissions | Kubernetes RBAC, cloud predefined roles |
| ABAC (attribute-based) | Rules over attributes of the principal, resource, and context | "Allow if `principal.team == resource.tag.team` and the device is managed" |
| ReBAC (relationship-based) | Permissions follow relationships in a graph | "Editors of a folder can edit its documents" (Google Zanzibar style; OpenFGA, SpiceDB) |

Most organizations combine RBAC for coarse access with attributes and conditions for finer rules. A useful mental model: a **policy enforcement point** (the API gateway, the cloud API, the application) asks a **policy decision point** (IAM, an authorization service, OPA) whether to allow the request.

## 2. Kinds of identities

| Kind | Who | Managed by |
|---|---|---|
| Workforce identities | Employees and contractors | The company identity provider (Microsoft Entra ID, Okta, Google Workspace, and others) |
| Customer identities | Users of your product | A customer identity system (CIAM) |
| **Workload identities** | Services, jobs, pipelines, functions | Cloud roles and service accounts, Kubernetes service accounts, SPIFFE IDs, CI/CD federation |
| Devices | Laptops, servers | Device management and certificates |

**Non-human identities** usually outnumber people many times over, and they are the ones most often forgotten: old service accounts, unused access keys, tokens in CI variables. Inventory them, give each an owner, and prefer identities that cannot leak because they have no long-lived secret (section 6).

## 3. The protocols: SAML, OAuth 2.0, OpenID Connect, SCIM

| Protocol | Purpose | Typical use |
|---|---|---|
| **SAML 2.0** | Single sign-on with signed XML assertions | Enterprise web applications, cloud consoles |
| **OAuth 2.0** | Delegated **authorization**: a client gets an access token to call an API | APIs, mobile and web apps, service-to-service with client credentials |
| **OpenID Connect (OIDC)** | An **identity** layer on OAuth 2.0: adds the ID token (a JWT about the user or workload) | Modern single sign-on; workload federation from CI/CD and Kubernetes |
| **SCIM** | Provisioning: create, update, and deactivate accounts in applications from the identity provider | Joiner, mover, and leaver automation |

### OAuth 2.0 roles and grants

**Roles:** the **resource owner** (the user), the **client** (the app asking for access), the **authorization server** (issues tokens), and the **resource server** (the API that accepts tokens).

| Grant | Use |
|---|---|
| **Authorization code with PKCE** | Users signing into web, mobile, and single-page apps. PKCE protects the code from interception |
| **Client credentials** | Service-to-service calls with no user |
| Device authorization | Devices without browsers (CLIs, TVs) |
| Refresh token | Getting new access tokens without asking the user again |
| Implicit and password grants | **Deprecated**; do not use |

```mermaid
sequenceDiagram
  participant U as User's browser
  participant C as Client app
  participant A as Authorization server
  participant R as API (resource server)
  C->>U: Redirect to authorization server with code_challenge (PKCE)
  U->>A: User signs in and consents
  A->>U: Redirect back with authorization code
  U->>C: Delivers the code
  C->>A: Exchange code + code_verifier for tokens
  A->>C: Access token (and ID token, refresh token)
  C->>R: Call API with access token
  R->>R: Validate token: signature, issuer, audience, expiry, scopes
```

**Tokens:**
- **Access token**: presented to APIs. Can be opaque (the API asks the authorization server to introspect it) or a JWT (the API validates it locally). Keep lifetimes short (minutes).
- **ID token**: tells the *client* who signed in. Do not send it to APIs as an access token.
- **Refresh token**: long-lived and powerful; store it securely, rotate it, and revoke it on logout or compromise.

**Discovery:** OIDC providers publish their configuration at `/.well-known/openid-configuration`, including the **JWKS** URL with the public keys used to verify token signatures.

## 4. JSON Web Tokens: decoding is not verifying

A JWT has three base64url-encoded parts: `header.payload.signature`.

| Claim | Meaning | What the receiver must check |
|---|---|---|
| `iss` | Issuer | Exactly the issuer you trust |
| `sub` | Subject (who the token is about) | Used for identity and authorization decisions |
| `aud` | Audience (who the token is for) | **Your** service; reject tokens meant for others |
| `exp`, `nbf`, `iat` | Expiry, not-before, issued-at | Current time within the window (allow a small clock skew) |
| `scope` / custom claims | Permissions and attributes | Authorization decisions |

**Validation rules:**
1. Verify the **signature** with the issuer's key (found in its JWKS by the header's `kid`).
2. Accept only expected **algorithms** (an allowlist); never accept `alg: none`, and never let the token choose between symmetric and asymmetric verification.
3. Check `iss`, `aud`, `exp`, and `nbf`.
4. Then apply authorization based on the claims.

Anyone can **decode** a JWT (it is only base64); that proves nothing. Never trust a decoded token you have not verified, and never paste real tokens into websites to inspect them: decode locally, and only what you need.

## 5. Human access: the lifecycle

| Stage | Practice |
|---|---|
| **Joiner** | Account created automatically from the HR system into the identity provider, and from there into applications through SCIM; access through group membership based on role |
| **Mover** | Group memberships change with the new role, and old access is removed (access tends to accumulate otherwise) |
| **Leaver** | Disable the identity provider account immediately; revoke sessions and refresh tokens; remove from groups; rotate any shared secrets the person knew; transfer ownership of their resources |
| Authentication | Single sign-on everywhere; **phishing-resistant MFA** (passkeys, FIDO2 security keys) for administrators at least; avoid SMS codes for privileged access |
| Context | Conditional access: require managed devices, block risky sign-ins, limit by location where it makes sense |
| Privilege | **Just-in-time elevation** for powerful roles (Entra PIM, Google Privileged Access Manager, AWS temporary elevation tools, or access brokers), with approval and expiry |
| Review | Regular **access reviews** where managers or owners confirm or remove access |
| **Break-glass** | A few emergency accounts that work if single sign-on fails, stored securely, monitored, and tested |

Session length is a trade-off: shorter sessions limit the damage from stolen sessions but annoy users; use short sessions for administrative access and re-authentication for sensitive actions.

## 6. Workload identity: credentials that cannot leak

Static secrets (access keys, service account key files, API tokens in CI variables) are the most common cause of cloud breaches: they leak through code, logs, images, and laptops, and they work from anywhere until someone notices. The modern alternative is **workload identity**: the platform vouches for the workload and issues short-lived credentials.

| Platform | Mechanism |
|---|---|
| AWS | IAM roles attached to EC2, ECS tasks, Lambda; EKS Pod Identity or IAM Roles for Service Accounts |
| Azure | Managed identities; Microsoft Entra Workload ID for AKS |
| Google Cloud | Attached service accounts; Workload Identity Federation for GKE |
| Kubernetes itself | Projected service account tokens: short-lived and audience-bound, issued by the API server |
| CI/CD | **OIDC federation**: the CI system issues a signed token for each job, and the cloud exchanges it for temporary credentials (chapters 12, 13, 19–21) |
| Anywhere | **SPIFFE/SPIRE**: workloads receive SPIFFE IDs (`spiffe://example.org/ns/shop/sa/api`) as short-lived X.509 or JWT documents after attestation of the node and workload |

### Federation trust must be narrow

A token from a CI provider proves which repository, branch, environment, and workflow produced it. Your trust policy must check those claims:

| Claim | Example value | Why it matters |
|---|---|---|
| `iss` | `https://token.actions.githubusercontent.com` | Only tokens from this issuer |
| `aud` | `sts.amazonaws.com` (or your configured audience) | Token minted for this purpose |
| `sub` | `repo:example-org/shop:environment:production` | Only this repository **and** this environment |
| Extra claims | `job_workflow_ref`, `ref`, `repository_owner` | Only an approved reusable workflow, only the main branch |

A policy that trusts every repository under an issuer is **not** least privilege merely because its tokens expire quickly: any repository on that platform could obtain your credentials. Tie trust to the specific repository and environment, and protect those environments with required reviewers (chapter 12).

## 7. Designing least privilege

### Start from an access matrix

List the actors and what each must do. For the sample service in this guide:

| Actor | Needs | Does not need |
|---|---|---|
| Application runtime | Read its own secrets; read and write its own database and bucket prefix; publish to its queue | Create infrastructure, read other services' secrets, change IAM |
| CI pipeline (build) | Push images to its repository; write provenance | Production deploy rights; read production data |
| CD pipeline (deploy to production) | Update the service's deployment; read the image | Modify IAM, networks, or databases |
| On-call operator | Read logs, metrics, and configuration; restart and scale the service; temporary elevation for more | Permanent administrator rights; read customer data by default |
| Backup job | Read the database for snapshots; write to the backup vault | Delete backups; modify the database |

Turn each row into a role, grant it to a group or workload identity, and scope it to specific resources.

### Practices

- **No wildcards** in actions or resources unless reviewed and justified.
- **Separation of duties**: the person who writes a change is not the only approver; the deploy pipeline cannot change its own permissions.
- **Short-lived credentials** everywhere; long-lived only with an owner, an expiry, and monitoring.
- **Conditions** to narrow access (source network, organization, tags, time).
- **Remove unused access** using the provider's analyzers (unused roles and permissions).
- **Treat IAM as code**: reviewed in pull requests, checked by policy (chapter 24).

### Privilege escalation paths to watch

Some permissions let an identity gain more permissions. Guard them carefully:

| Platform | Dangerous permissions |
|---|---|
| AWS | `iam:PassRole` (launch something with a more powerful role), `iam:CreatePolicyVersion`, `iam:AttachRolePolicy`, `iam:UpdateAssumeRolePolicy`, `sts:AssumeRole` on powerful roles |
| Azure | `Microsoft.Authorization/roleAssignments/write`, owning an app registration with privileged permissions, managed identity assignment to resources you control |
| Google Cloud | `iam.serviceAccounts.actAs` (`roles/iam.serviceAccountUser`), `iam.serviceAccountKeys.create`, `setIamPolicy` on projects or folders |
| Kubernetes | Creating pods (can mount any service account in the namespace), `pods/exec`, reading Secrets, the `escalate`, `bind`, and `impersonate` verbs, `nodes/proxy` |

## 8. Kubernetes RBAC in brief

Chapter 52 covers Kubernetes security in depth. The basics:

| Object | Meaning |
|---|---|
| `Role` / `ClusterRole` | A set of allowed verbs on resources, in a namespace or cluster-wide |
| `RoleBinding` / `ClusterRoleBinding` | Grants a role to users, groups, or service accounts |
| `ServiceAccount` | The identity pods run as |

```yaml
apiVersion: v1
kind: ServiceAccount
metadata:
  name: shop-api
  namespace: shop
---
apiVersion: rbac.authorization.k8s.io/v1
kind: Role
metadata:
  name: read-config
  namespace: shop
rules:
  - apiGroups: [""]
    resources: ["configmaps"]
    verbs: ["get", "list", "watch"]
---
apiVersion: rbac.authorization.k8s.io/v1
kind: RoleBinding
metadata:
  name: shop-api-read-config
  namespace: shop
subjects:
  - kind: ServiceAccount
    name: shop-api
    namespace: shop
roleRef:
  apiGroup: rbac.authorization.k8s.io
  kind: Role
  name: read-config
```

```bash
kubectl auth can-i list configmaps -n shop --as=system:serviceaccount:shop:shop-api   # yes
kubectl auth can-i get secrets -n shop --as=system:serviceaccount:shop:shop-api       # no
kubectl auth can-i --list -n shop --as=system:serviceaccount:shop:shop-api
```

Set `automountServiceAccountToken: false` for pods that never call the Kubernetes API, and never bind `cluster-admin` to workloads.

## 9. Secrets: lifecycle, storage, and delivery

**A secret** is anything that grants access: passwords, API keys, tokens, private keys, connection strings with credentials, signing keys, session secrets.

### Where secrets leak

| Leak path | Prevention |
|---|---|
| Source code and Git history | Secret scanning before commit and on push (gitleaks, trufflehog, GitHub push protection); remember that deleting a file does not remove it from history |
| Container images | Never `COPY` secrets or pass them as build arguments; use build secrets mounts (chapter 07) |
| CI logs | Masking, no `set -x` around secrets, no printing of environment variables |
| Environment dumps and crash reports | Error reporters and debug endpoints that print the environment; child processes inherit environment variables |
| Process arguments | Visible to other users through `ps` and `/proc`; pass secrets in files or standard input instead |
| Shell history, tickets, chat | Paste secrets only into a secret manager |
| Infrastructure state and backups | Terraform state, database dumps, and backups contain secrets; protect them like secrets (chapter 16) |

### The secret lifecycle

1. **Create** or obtain the secret through an approved system (preferably generated, never chosen by a person).
2. **Grant** narrowly scoped permission to read or use it.
3. **Deliver** it to the workload without embedding it in source, images, or logs.
4. **Rotate** it on a schedule and on suspicion, with overlap so nothing breaks (section 10).
5. **Verify** that every consumer uses the new value.
6. **Revoke** the old value, keeping audit evidence but not the secret itself.

### Where to store secrets

| Option | Notes |
|---|---|
| Cloud secret managers (AWS Secrets Manager, Azure Key Vault, Google Secret Manager) | IAM-controlled, audited, versioned; the default choice on one cloud |
| HashiCorp Vault or OpenBao | Multi-platform, dynamic secrets, PKI, encryption as a service (chapter 60) |
| Kubernetes Secrets | Only **base64-encoded**, not encrypted, by default. Enable encryption at rest with a KMS provider, restrict who can read Secrets, and prefer syncing from a secret manager (External Secrets Operator) |
| Encrypted in Git (SOPS, Sealed Secrets) | Works with GitOps (chapter 15); key management becomes the critical part |
| CI/CD secret stores | For CI-only values; prefer OIDC federation over storing cloud credentials there |

A secret manager cannot protect a secret from an application identity that is authorized to read it. If the application is compromised, its secrets are too; application and runtime security still matter.

### How workloads receive secrets

| Method | Strengths | Weaknesses |
|---|---|---|
| Environment variables | Simple; supported everywhere | Visible to child processes and debugging tools; often logged; no refresh without restart |
| Mounted files (Kubernetes Secret volumes, CSI secrets drivers) | Not inherited by child processes; can be refreshed in place | The app must re-read the file to pick up rotation |
| Fetched at run time from the secret manager (SDK or sidecar agent) | Always current; access audited per read | Startup depends on the secret manager; needs caching and retries |
| **Dynamic secrets** (generated per workload with a short lease, for example Vault database credentials) | Unique per consumer, short-lived, automatically revoked | More moving parts (chapter 60) |

## 10. Rotating secrets without downtime

Rotation fails when an old value is revoked before every consumer has the new one. Use **two valid credentials at once**:

```mermaid
flowchart LR
  A[1. Create credential B while A is still valid] --> B[2. Store B as the current version in the secret manager]
  B --> C[3. Consumers pick up B: reload or rolling restart]
  C --> D[4. Verify: no more uses of A in audit logs or metrics]
  D --> E[5. Revoke A]
```

| Secret type | Overlap technique |
|---|---|
| Database passwords | Two database users (`app_a` and `app_b`) with the same grants; alternate between them each rotation. Or databases that allow two passwords per user during a transition |
| API keys | Providers that allow two active keys; create the new one, switch, delete the old |
| Signing keys (JWT, webhooks) | Publish the new public key first (verifiers accept both), then start signing with the new key, then remove the old one after the longest token lifetime |
| TLS certificates | Issue the new certificate before the old one expires; automate renewal (chapter 60) |

**Verify before revoking**: look for the old credential in database connection logs, cloud audit logs (`last used` information for access keys), or application metrics. Automate the whole flow; manual rotation is postponed until it is an emergency.

## 11. Encryption and key management

### The basic tools

| Tool | Purpose | Examples |
|---|---|---|
| Symmetric encryption | Fast encryption with one shared key | AES-256-GCM |
| Asymmetric encryption and signatures | Public and private key pairs: encrypt to someone, or prove who signed | RSA, ECDSA, Ed25519 |
| Hashing | Fingerprint of data; one-way | SHA-256 |
| Message authentication codes | Prove data came from someone holding a shared key and was not changed | HMAC-SHA256 (webhook signatures) |
| Password hashing | Store passwords so stolen databases cannot be easily reversed | Argon2id, scrypt, bcrypt; **never** plain or fast hashes |

**Encryption at rest** protects stolen disks and backups; **encryption in transit** (TLS) protects networks; neither protects against an attacker who has your application's access. That is why identity and authorization matter more than encryption checkboxes.

### Envelope encryption

Cloud key management services (AWS KMS, Azure Key Vault, Google Cloud KMS) use **envelope encryption**:

- A **data encryption key (DEK)** encrypts the data, locally and quickly.
- A **key encryption key (KEK)**, which never leaves the KMS or HSM, encrypts ("wraps") the DEK.
- The encrypted data is stored together with the wrapped DEK. To read, the service asks the KMS to unwrap the DEK, which requires permission on the KEK and is logged.

Benefits: large data never travels to the KMS; access to data is controlled and audited through access to the KEK; rotating the KEK only re-wraps small DEKs; and destroying a key makes all data encrypted under it unreadable (**crypto-shredding**), which is useful for deletion requirements.

### Key management practices

| Practice | Why |
|---|---|
| Separate key administrators from key users | Those who manage keys should not automatically be able to decrypt data |
| Key policies scoped to the services and roles that need them | Cross-account and cross-service access fails or leaks most often here |
| Automatic rotation | New key versions for new encryption; old versions still decrypt existing data |
| Deletion with a waiting period and alerts | Deleting a key destroys all data encrypted with it; providers enforce waiting periods for a reason |
| Keys available for disaster recovery | A backup encrypted with a key that exists only in the failed region or account cannot be restored. Use multi-region keys or keys in the recovery location, and test restores with them |
| Hardware security modules where required | FIPS 140-3 validated hardware for regulated keys |
| Customer-managed or external keys only where needed | More control means more responsibility for availability and rotation |

## 12. Detecting identity attacks

| Signal | Why it matters |
|---|---|
| Root, global administrator, or break-glass account use | Should almost never happen |
| New access keys, service account keys, or app registration secrets | Common persistence techniques |
| New role assignments, policy changes, trust policy edits | Privilege escalation or backdoors |
| MFA disabled, new MFA device registered, password reset followed by sign-in from a new location | Account takeover |
| Credentials used from unusual networks, countries, or user agents | Stolen keys or tokens |
| Token or role use outside the workload's normal pattern | Compromised workload |
| Spikes in secret reads or KMS decrypt calls | Data or credential harvesting |
| Failed authorization bursts across many resources | Reconnaissance with stolen credentials |

Send identity provider sign-in logs and cloud audit logs to a central place, alert on the high-value signals above, and route alerts to the security on-call process (chapter 57).

## 13. When a credential leaks

**"We rotated the password, but the incidents continue."** Rotation addresses one credential, not the whole compromise. Work through the complete response:

1. **Revoke first**: disable or delete the leaked key or token immediately. Assume anything exposed publicly was copied within minutes.
2. **Kill existing sessions**: tokens already issued may stay valid until they expire. Revoke sessions and refresh tokens (for example, Entra session revocation, AWS policies that deny sessions issued before a time, Google Cloud disabling the service account or deleting keys).
3. **Scope the access**: what could this credential do? What did it actually do? Read the audit logs for every action taken with it.
4. **Hunt for persistence**: new users, access keys, roles, trust policy changes, OAuth applications, SSH keys, scheduled jobs, or modified CI workflows created by the attacker.
5. **Rotate what the attacker could have seen**: other secrets readable with that identity, secrets in the same file or repository, credentials in the same CI environment.
6. **Fix the cause**: how did it leak (commit, log, image, laptop)? Add scanning, remove the static credential entirely if possible (move to federation).
7. **Purge and verify**: remove the secret from Git history and artifacts (it is still compromised; purging only reduces future exposure), and confirm the old credential no longer works.
8. **Record and learn**: incident timeline and follow-ups (chapter 29).

## 14. Identity architecture for an organization (for senior engineers)

| Topic | Guidance |
|---|---|
| One source of truth | One identity provider of record for the workforce, fed by HR, federating into every cloud and tool; no local accounts |
| Workload identity standard | Every platform has a paved road for keyless workload identity; static keys need an exception with an owner and an expiry |
| Non-human identity inventory | Every service account, key, token, and app registration has an owner, a purpose, and a last-used date; unused ones are disabled automatically |
| Trust policy templates | Reviewed templates for CI/CD federation that always pin repository, environment, and audience |
| Privileged access program | Just-in-time elevation, phishing-resistant MFA, privileged access workstations for the highest-risk roles, recorded sessions where required |
| Secrets paved road | One secret manager per platform, synced into runtimes by standard tooling, with rotation automated by default |
| Key management strategy | Who owns which keys, rotation and deletion policies, disaster recovery for keys, and when customer-managed keys are required |
| Policy as code | IAM changes reviewed in pull requests with automated checks for wildcards, escalation paths, and trust policy mistakes |
| Measures | Percentage of workloads using keyless identity, count and age of long-lived credentials, time to offboard a leaver, access review completion, mean time to revoke a leaked secret, break-glass test results |

## 15. Troubleshooting guide

| Symptom | Likely cause | Fix |
|---|---|---|
| `401 Unauthorized` | Authentication failed: missing, expired, or invalid token | Check the token is sent, not expired, and from the right issuer |
| `403 Forbidden` | Authenticated, but not authorized | Check roles, scopes, and resource policies for that identity |
| `Not authorized to perform sts:AssumeRoleWithWebIdentity` (or equivalent federation errors) | The token's `sub`, `aud`, or issuer does not match the trust policy | Print the token's claims inside the job (without printing the token itself) and compare with the trust conditions |
| Token "not yet valid" or "expired" right after issue | Clock skew between systems | Fix time synchronization (NTP); allow a small leeway |
| Signature validation fails after the provider rotated keys | The verifier cached old JWKS keys | Refresh JWKS when an unknown `kid` appears; respect cache headers |
| Long jobs fail midway with expired credentials | Session shorter than the job | Use SDKs that refresh credentials automatically, or request a longer session within policy |
| A pod still uses the old secret after rotation | Environment variables do not change in running containers | Restart or roll out; or mount secrets as files and reload them |
| Secret manager throttling errors | Every request fetches the secret | Cache secrets in memory with a refresh interval |
| KMS `AccessDenied` | The key policy does not allow the caller (common across accounts) | Update the key policy and the caller's permissions |
| Decryption fails for old data | The key or key version was disabled or scheduled for deletion | Re-enable it if possible; review deletion procedures |
| `kubectl auth can-i` says no for a workload | Missing Role or RoleBinding, wrong namespace, wrong service account | Check bindings in the right namespace; check the pod's `serviceAccountName` |

## 16. Practice labs

### Lab 1: decoding is not verifying (basic)

This script creates a signed token, shows that anyone can decode it, and shows that verification catches tampering and wrong audiences. It uses only the Python standard library:

```python
"""Decoding a JWT is not verifying it. A teaching example using HS256 and the standard library."""
import base64, hashlib, hmac, json, time

def b64url(data: bytes) -> str:
    return base64.urlsafe_b64encode(data).rstrip(b"=").decode()

def b64url_decode(text: str) -> bytes:
    return base64.urlsafe_b64decode(text + "=" * (-len(text) % 4))

def sign(claims: dict, key: bytes) -> str:
    header = {"alg": "HS256", "typ": "JWT"}
    signing_input = f"{b64url(json.dumps(header).encode())}.{b64url(json.dumps(claims).encode())}"
    signature = hmac.new(key, signing_input.encode(), hashlib.sha256).digest()
    return f"{signing_input}.{b64url(signature)}"

def decode_without_verifying(token: str) -> dict:
    return json.loads(b64url_decode(token.split(".")[1]))    # anyone can do this: it proves nothing

def verify(token: str, key: bytes, issuer: str, audience: str, leeway: int = 60) -> dict:
    header_b64, payload_b64, signature_b64 = token.split(".")
    header = json.loads(b64url_decode(header_b64))
    if header.get("alg") != "HS256":                          # allowlist algorithms; never accept "none"
        raise ValueError(f"unexpected algorithm {header.get('alg')}")
    expected = hmac.new(key, f"{header_b64}.{payload_b64}".encode(), hashlib.sha256).digest()
    if not hmac.compare_digest(expected, b64url_decode(signature_b64)):
        raise ValueError("bad signature")
    claims = json.loads(b64url_decode(payload_b64))
    now = time.time()
    if claims.get("iss") != issuer:
        raise ValueError("wrong issuer")
    if audience not in ([claims["aud"]] if isinstance(claims.get("aud"), str) else claims.get("aud", [])):
        raise ValueError("wrong audience")
    if now > claims["exp"] + leeway:
        raise ValueError("expired")
    if now + leeway < claims.get("nbf", 0):
        raise ValueError("not valid yet")
    return claims

key = b"demo-only-shared-secret-change-me"
now = int(time.time())
good = sign({"iss": "https://idp.example.com", "sub": "svc-shop-api", "aud": "orders-api",
             "iat": now, "nbf": now, "exp": now + 300}, key)

print("decoded (unverified):", decode_without_verifying(good)["sub"])
print("verified:", verify(good, key, "https://idp.example.com", "orders-api")["sub"])

header_b64, payload_b64, signature_b64 = good.split(".")
claims = decode_without_verifying(good)
claims["sub"] = "admin"                                         # an attacker edits the payload...
tampered = f"{header_b64}.{b64url(json.dumps(claims).encode())}.{signature_b64}"
print("tampered decodes as:", decode_without_verifying(tampered)["sub"])   # ...decoding still "works"
for name, token, aud in [("tampered", tampered, "orders-api"), ("other audience", good, "billing-api")]:
    try:
        verify(token, key, "https://idp.example.com", aud)
    except ValueError as err:
        print(f"{name}: rejected ({err})")
```

Expected output: the tampered token decodes as `admin`, but verification rejects it ("bad signature"), and the valid token is rejected for the wrong audience. In production, use a maintained library and asymmetric keys from the issuer's JWKS; this script exists to show the checks.

### Lab 2: an access matrix (basic)

Write the access matrix from section 7 for a system you know (or the sample service): runtime, build pipeline, deploy pipeline, on-call operator, backup job, and a data analyst. For each, list the exact actions and resources, what is explicitly excluded, and how the credential is obtained (attached identity, federation, or elevation).

### Lab 3: Kubernetes RBAC (intermediate)

In a kind cluster, apply the ServiceAccount, Role, and RoleBinding from section 8 (create the `shop` namespace first). Run the `kubectl auth can-i` commands. Then create a pod that uses the service account and, from inside it, try listing ConfigMaps and Secrets with `kubectl` or `curl` to the API server. Add `automountServiceAccountToken: false` and observe what changes.

### Lab 4: envelope encryption and key rotation (intermediate)

With `pip install cryptography`, run:

```python
"""Envelope encryption, the pattern cloud KMS services use. Requires: pip install cryptography."""
import os
from cryptography.hazmat.primitives.ciphers.aead import AESGCM

# The key-encryption key (KEK) normally lives inside a KMS or HSM and never leaves it.
# Here it is a local variable so you can see every step.
kek_v1 = AESGCM.generate_key(bit_length=256)

def wrap(kek: bytes, dek: bytes) -> bytes:
    nonce = os.urandom(12)
    return nonce + AESGCM(kek).encrypt(nonce, dek, b"dek")    # "KMS Encrypt" of the data key

def unwrap(kek: bytes, wrapped: bytes) -> bytes:
    return AESGCM(kek).decrypt(wrapped[:12], wrapped[12:], b"dek")   # "KMS Decrypt"

# 1. Generate a fresh data-encryption key (DEK) for this object and encrypt the data locally.
dek = AESGCM.generate_key(bit_length=256)
nonce = os.urandom(12)
record = b'{"customer": 123, "card_last4": "4242"}'
ciphertext = AESGCM(dek).encrypt(nonce, record, b"orders/123")   # associated data binds it to its key name

# 2. Store the ciphertext together with the wrapped DEK. Throw away the plaintext DEK.
stored = {"nonce": nonce, "ciphertext": ciphertext, "wrapped_dek": wrap(kek_v1, dek)}
del dek

# 3. To read: ask the KMS to unwrap the DEK, then decrypt locally.
plaintext = AESGCM(unwrap(kek_v1, stored["wrapped_dek"])).decrypt(stored["nonce"], stored["ciphertext"], b"orders/123")
print("decrypted:", plaintext.decode())

# 4. Rotate the KEK: re-wrap the small DEK; the (possibly huge) data is not re-encrypted.
kek_v2 = AESGCM.generate_key(bit_length=256)
stored["wrapped_dek"] = wrap(kek_v2, unwrap(kek_v1, stored["wrapped_dek"]))
plaintext = AESGCM(unwrap(kek_v2, stored["wrapped_dek"])).decrypt(stored["nonce"], stored["ciphertext"], b"orders/123")
print("after KEK rotation:", plaintext.decode())

# 5. Crypto-shredding: destroy every KEK version that can unwrap the DEK, and the data is unreadable.
del kek_v1, kek_v2
print("ciphertext bytes still stored:", len(stored["ciphertext"]), "- but no key can unwrap the DEK any more")
```

Then change the associated data in the decrypt call from `b"orders/123"` to `b"orders/124"` and explain the error. Map each step to the cloud KMS calls you would use (generate data key, encrypt, decrypt, re-encrypt).

### Lab 5: catch a secret before it is committed (intermediate)

In a scratch repository, add a file containing a fake credential in a well-known format (for example an AWS-style access key ID from the provider's documentation examples). Install a secret scanner such as gitleaks, run it against the repository and its history, and set it up as a pre-commit hook. Commit the file anyway with `--no-verify`, then run the scanner on the history and practice removing it. Explain why a pushed secret must still be revoked.

### Lab 6: rotate a database password with zero downtime (advanced)

Start PostgreSQL in Docker. Create two login roles, `app_a` and `app_b`, both members of a role `app` that owns the grants. Run a small client loop (for example `psql` in a shell loop or a Python script) that reads its username and password from a file every few seconds and runs a query. Rotate: set a new password on `app_b`, update the file to use `app_b`, confirm in `pg_stat_activity` that no sessions use `app_a`, then change `app_a`'s password (or disable login). Record that no query failed.

### Lab 7: harden a CI federation trust (advanced)

For your cloud of choice (chapters 19–21), write a trust policy for GitHub Actions that allows only `example-org/shop`, only the `production` environment, and only the expected audience. Write down which claim each condition checks. Then list three mistakes that would widen it (a wildcard subject, a missing audience check, trusting the whole organization) and what an attacker could do with each.

### Lab 8: a leaked key tabletop (senior)

Scenario: an access key with write access to production storage was pushed to a public repository three hours ago and has been used from an unknown IP. With your team, walk through section 13 step by step: who does what in the first 15 minutes, which logs you query, how you find persistence, what you rotate, how you communicate, and which follow-ups would prevent it. Time each step and write a runbook from the result.

## 17. Interview questions

<details><summary><b>1. (Basic) What is the difference between authentication and authorization?</b></summary>

Authentication establishes who the caller is (credentials, MFA, a signed token from a trusted issuer). Authorization decides what that identity may do to which resource in which context (policies, roles, conditions). A valid token does not imply permission, and both are separate from audit, which records what happened.

</details>

<details><summary><b>2. (Basic) What is the difference between OAuth 2.0 and OpenID Connect?</b></summary>

OAuth 2.0 is a framework for delegated authorization: clients obtain access tokens to call APIs. OpenID Connect adds an identity layer: an ID token (a JWT) that tells the client who authenticated, plus discovery and user information endpoints. Use OIDC for sign-in and OAuth access tokens for API calls.

</details>

<details><summary><b>3. (Basic) What must a service check when it receives a JWT?</b></summary>

The signature with the issuer's key (from its JWKS, by `kid`), an allowed algorithm, the issuer, the audience (it must be this service), expiry and not-before with small clock skew, and then the claims used for authorization. Decoding alone proves nothing.

</details>

<details><summary><b>4. (Basic) Why are long-lived access keys risky, and what replaces them?</b></summary>

They leak through code, logs, images, and laptops, work from anywhere, and often stay valid for years. Replace them with workload identities (attached roles, managed identities, service accounts) and federation (OIDC from CI/CD, Kubernetes service account tokens), which issue short-lived credentials bound to the workload.

</details>

<details><summary><b>5. (Intermediate) How do you secure OIDC federation from CI/CD to the cloud?</b></summary>

Trust only the CI provider's issuer, require the expected audience, and pin the subject to the specific repository and environment (or branch), optionally also the reusable workflow. Grant the role least privilege, protect the environment with required reviewers, and monitor role use. Trusting every repository under an issuer is not least privilege.

</details>

<details><summary><b>6. (Intermediate) Name privilege escalation paths in the cloud and in Kubernetes.</b></summary>

In AWS, `iam:PassRole` and policy or trust-policy edits; in Azure, role assignment write permissions; in Google Cloud, `actAs` on service accounts, key creation, and `setIamPolicy`. In Kubernetes, creating pods (which can use any service account in the namespace), `pods/exec`, reading Secrets, and the `escalate`, `bind`, and `impersonate` verbs.

</details>

<details><summary><b>7. (Intermediate) Are Kubernetes Secrets secure?</b></summary>

By default they are only base64-encoded and stored in etcd. Make them safer by enabling encryption at rest with a KMS provider, restricting who can read Secrets through RBAC (remember that anyone who can create pods in a namespace can read its Secrets), avoiding environment variables for sensitive values where possible, and syncing from an external secret manager.

</details>

<details><summary><b>8. (Intermediate) How do you rotate a database password without downtime?</b></summary>

Keep two valid credentials during the change: two database users with the same grants (alternating each rotation) or two active passwords. Create the new credential, publish it in the secret manager, roll consumers to it, verify that nothing still uses the old one, then revoke the old one. Automate the cycle.

</details>

<details><summary><b>9. (Intermediate) Environment variables or files for secrets?</b></summary>

Environment variables are simple but are inherited by child processes, often appear in debug output and crash reports, and do not change without a restart. Mounted files are not inherited, can be permission-restricted, and can be refreshed for rotation if the application re-reads them. Fetching from a secret manager at run time adds audit and freshness at the cost of a dependency.

</details>

<details><summary><b>10. (Advanced) Explain envelope encryption and why cloud KMS services use it.</b></summary>

Data is encrypted locally with a data key; the data key is encrypted (wrapped) with a key-encryption key that never leaves the KMS. Only wrapped keys travel to the KMS, access to data is controlled and audited through the master key, key rotation re-wraps small data keys instead of re-encrypting data, and destroying the master key makes data unreadable (crypto-shredding).

</details>

<details><summary><b>11. (Advanced) "We rotated the password, but incidents continue." What did they miss?</b></summary>

Rotation handles one credential. Existing sessions and refresh tokens may still be valid; the attacker may have created persistence (new keys, users, roles, OAuth apps, SSH keys, CI changes); other secrets readable by the same identity may be compromised; and the original leak path may still exist. Revoke sessions, hunt for persistence in audit logs, rotate everything exposed, and fix the cause.

</details>

<details><summary><b>12. (Advanced) How do you make sure backups can be decrypted during a disaster?</b></summary>

Make the keys available where you would restore: multi-region keys or keys in the recovery region and account, key policies that allow the restore identities, and key administrators reachable during an identity outage (break-glass). Test restores regularly using exactly the keys, identities, and network paths the real recovery would use.

</details>

<details><summary><b>13. (Advanced) What identity signals would you alert on?</b></summary>

Use of root, global administrator, or break-glass accounts; new access keys or service account keys; role assignment and trust policy changes; MFA being disabled or new MFA devices; sign-ins or key use from unusual locations; workloads using credentials outside their normal pattern; and spikes in secret reads or decryption calls.

</details>

<details><summary><b>14. (Senior) How would you move an organization from static cloud keys to keyless workload identity?</b></summary>

Inventory every static credential with owner and last use; provide paved roads for each platform (attached identities, Kubernetes federation, CI/CD OIDC with trust templates); migrate the highest-risk credentials first; block new static keys with organization guardrails and an exception process; automatically disable unused keys; and track the percentage of keyless workloads and the count of remaining keys.

</details>

<details><summary><b>15. (Senior) What does a good privileged access program include?</b></summary>

Few standing administrators; just-in-time elevation with approval, expiry, and justification; phishing-resistant MFA; separate administrative accounts or workstations for the highest-risk roles; session logging where required; tested break-glass accounts with alerting; regular access reviews; and metrics on standing privilege and elevation use.

</details>

## 18. Cheat sheet

| Concept | Remember |
|---|---|
| Authentication / authorization | Who you are / what you may do |
| OAuth 2.0 | Authorization code with PKCE for users, client credentials for services |
| OIDC | ID token for the client; access token for the API |
| JWT validation | Signature, algorithm allowlist, `iss`, `aud`, `exp`/`nbf`, then claims |
| Workload identity | Attached identities and federation instead of keys |
| Federation trust | Pin issuer, audience, repository, and environment |
| Escalation paths | PassRole, actAs, role assignment write, pod creation, `bind`, `escalate`, `impersonate` |
| Kubernetes Secrets | Base64, not encryption: encrypt etcd and restrict access |
| Rotation | Two valid credentials, switch, verify, revoke |
| Envelope encryption | DEK encrypts data; KEK in KMS wraps the DEK |
| Key deletion | Destroys the data: waiting periods and alerts |
| Leaked secret | Revoke, kill sessions, scope, hunt persistence, rotate, fix cause |

| Command | Purpose |
|---|---|
| `kubectl auth can-i VERB RESOURCE -n NS --as=system:serviceaccount:NS:SA` | Test Kubernetes permissions |
| `aws sts get-caller-identity` / `az account show` / `gcloud auth list` | Which identity am I using? |
| `gitleaks detect` | Scan a repository for secrets |

## References

- [NIST SP 800-63B-4: Authentication and authenticator management](https://csrc.nist.gov/pubs/sp/800/63/b/4/final)
- [RFC 6749: The OAuth 2.0 authorization framework](https://www.rfc-editor.org/rfc/rfc6749)
- [RFC 9700: Best current practice for OAuth 2.0 security](https://www.rfc-editor.org/rfc/rfc9700)
- [RFC 7636: Proof Key for Code Exchange (PKCE)](https://www.rfc-editor.org/rfc/rfc7636)
- [OpenID Connect Core 1.0](https://openid.net/specs/openid-connect-core-1_0.html)
- [RFC 7519: JSON Web Token](https://www.rfc-editor.org/rfc/rfc7519)
- [RFC 8725: JSON Web Token best current practices](https://www.rfc-editor.org/rfc/rfc8725)
- [SPIFFE overview](https://spiffe.io/docs/latest/spiffe-about/overview/)
- [GitHub Actions: OpenID Connect](https://docs.github.com/en/actions/concepts/security/openid-connect)
- [AWS IAM security best practices](https://docs.aws.amazon.com/IAM/latest/UserGuide/best-practices.html)
- [Google Cloud Workload Identity Federation](https://docs.cloud.google.com/iam/docs/workload-identity-federation)
- [Kubernetes Secrets](https://kubernetes.io/docs/concepts/configuration/secret/)
- [Kubernetes: good practices for Secrets](https://kubernetes.io/docs/concepts/security/secrets-good-practices/)
- [Kubernetes RBAC authorization](https://kubernetes.io/docs/reference/access-authn-authz/rbac/)
- [OWASP Secrets Management Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Secrets_Management_Cheat_Sheet.html)
- [OWASP Password Storage Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Password_Storage_Cheat_Sheet.html)
- [NIST SP 800-57 Part 1: Recommendation for key management](https://csrc.nist.gov/pubs/sp/800/57/pt1/r5/final)
- [Vault concepts](https://developer.hashicorp.com/vault/docs/concepts)

---

[Index](../../README.md) · [← 21 Google Cloud](../21-google-cloud/README.md) · [23 Supply-chain security →](../23-devsecops-supply-chain/README.md)

*Last reviewed 2026-12-04. Version-specific details: see [current guidance](../../about/CURRENT-STATUS.md).*
