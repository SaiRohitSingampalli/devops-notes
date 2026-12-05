# 60 · PKI, certificate lifecycle, and secrets platforms

[Index](../../README.md) · [← 59 Linux performance](../59-linux-performance-tuning/README.md)

> **In short:** Certificates prove identity and enable encryption; secrets give systems access to each other. Both expire, leak, and need rotation, and both cause outages when handled by hand. This chapter covers certificate and PKI essentials, the shrinking lifetimes of public certificates, ACME automation, cert-manager, internal PKI and workload identity, certificate monitoring and incidents, secrets platforms (cloud secret managers, Vault and OpenBao), delivering secrets to workloads, rotation without outages, secret sprawl, cryptographic hygiene and post-quantum readiness, and running PKI and secrets as platform products.

**Before you start:** TLS basics (chapter 03) and IAM and secrets fundamentals (chapter 22). Kubernetes (chapter 08) for sections 5 and 9.  
**Related topics:** [03 Networking, DNS, TLS](../03-networking-dns-tls/README.md) · [22 IAM and secrets](../22-iam-secrets/README.md) · [23 Supply-chain security](../23-devsecops-supply-chain/README.md) · [38 Gateway API and service mesh](../38-gateway-service-mesh/README.md) · [47 Storage and backup](../47-storage-backup/README.md) · [52 Kubernetes security](../52-kubernetes-security-multitenancy/README.md) · [55 Load balancers and proxies](../55-load-balancers-proxies/README.md) · [56 Network security](../56-network-security-zero-trust/README.md) · [57 Security operations](../57-security-operations-incident-response/README.md) · [58 Compliance](../58-compliance-audit-evidence/README.md)

**Who needs this chapter:**

| Role | Priority | What to focus on |
|---|---|---|
| DevOps engineer | Useful | Certificates and secrets for your services |
| SRE | Useful | Certificate expiry and rotation incidents |
| Platform engineer | Core | PKI and secrets platforms for every team |

## Contents

- [1. Certificate and PKI essentials](#1-certificate-and-pki-essentials)
- [2. Shrinking certificate lifetimes](#2-shrinking-certificate-lifetimes)
- [3. ACME: automated certificate management](#3-acme-automated-certificate-management)
- [4. cert-manager in Kubernetes](#4-cert-manager-in-kubernetes)
- [5. Internal PKI and workload identity](#5-internal-pki-and-workload-identity)
- [6. Certificate monitoring and incidents](#6-certificate-monitoring-and-incidents)
- [7. Secrets platforms](#7-secrets-platforms)
- [8. Delivering secrets to workloads](#8-delivering-secrets-to-workloads)
- [9. Rotation without outages](#9-rotation-without-outages)
- [10. Secret sprawl and leak prevention](#10-secret-sprawl-and-leak-prevention)
- [11. Cryptographic hygiene and post-quantum readiness](#11-cryptographic-hygiene-and-post-quantum-readiness)
- [12. PKI and secrets as platform products (for senior engineers)](#12-pki-and-secrets-as-platform-products-for-senior-engineers)
- [13. Troubleshooting guide](#13-troubleshooting-guide)
- [14. Practice labs](#14-practice-labs)
- [15. Interview questions](#15-interview-questions)
- [16. Cheat sheet](#16-cheat-sheet)
- [References](#references)

---

**How to read this chapter.** Sections 1–2 cover certificate essentials and shrinking lifetimes. Sections 3–4 cover ACME and cert-manager. Section 5 covers internal PKI. Section 6 covers monitoring and certificate incidents. Sections 7–10 cover secrets platforms, delivery, rotation, and sprawl. Section 11 covers cryptographic hygiene. Section 12 is for senior engineers. Sections 13–16 are for practice.

## 1. Certificate and PKI essentials

A **certificate** binds a public key to an identity (a domain name, a service, a person), signed by a **certificate authority (CA)**. Clients trust it if it chains up to a CA in their **trust store**.

| Field | Meaning | Common problems |
|---|---|---|
| Subject Alternative Names (SAN) | The names the certificate is valid for | Missing name → "name mismatch" errors (the old Common Name field is ignored by modern clients) |
| Validity (`notBefore`, `notAfter`) | When it is valid | Expiry outages; clock skew makes valid certificates look invalid |
| Issuer and chain | Who signed it; intermediates up to a root | Server not sending the intermediate → "unable to get local issuer certificate" |
| Key usage, extended key usage | What the key may be used for (server auth, client auth) | mTLS fails when client certificates lack the client-auth usage |
| Basic constraints | Whether it is a CA | Leaf certificates must not be CAs |
| Public key and signature algorithm | ECDSA or RSA, SHA-256 | Weak keys (RSA under 2048 bits) rejected |

| Type | Trusted by | Used for |
|---|---|---|
| Public (WebPKI) | Browsers and operating systems by default | Websites and public APIs |
| Private (internal) | Only clients you configure with your CA | Internal services, mTLS, devices, VPNs |

**Revocation** (CRLs, OCSP) lets CAs invalidate certificates early, but it works unreliably in practice; Let's Encrypt, for example, has replaced OCSP with CRLs. Short certificate lifetimes reduce the damage of a stolen key regardless of revocation.

```bash
# What does a server actually present? Names, issuer, validity, and the chain
openssl s_client -connect shop.example.com:443 -servername shop.example.com -showcerts </dev/null \
  | openssl x509 -noout -subject -issuer -dates -ext subjectAltName
```

## 2. Shrinking certificate lifetimes

Under CA/Browser Forum ballot SC-081v3 (April 2025), the maximum lifetime of publicly trusted TLS certificates falls in steps:

| Certificates issued from | Maximum lifetime | Domain validation reuse |
|---|---|---|
| Before March 15, 2026 | 398 days | 398 days |
| March 15, 2026 | 200 days | 200 days |
| March 15, 2027 | 100 days | 100 days |
| March 15, 2029 | 47 days | 10 days |

Let's Encrypt still issues 90-day certificates by default, offers optional 6-day certificates, and plans to move to 45-day certificates by 2028.

**What this means:** manual renewal stops being viable. Every public certificate needs **automated** issuance, renewal, deployment, and reload, plus monitoring that tells you when automation fails. With 47-day certificates and renewal at two thirds of their lifetime, each certificate renews about every month.

## 3. ACME: automated certificate management

The **ACME** protocol (RFC 8555) lets software prove control of a domain and obtain certificates automatically.

| Challenge | How you prove control | Notes |
|---|---|---|
| HTTP-01 | Serve a token at `http://DOMAIN/.well-known/acme-challenge/` | Needs port 80 reachable; redirects, WAF rules, or auth in front of the path break it |
| DNS-01 | Publish a TXT record `_acme-challenge.DOMAIN` | Works for wildcards and internal-only hosts; needs DNS API credentials (scope them narrowly) |
| TLS-ALPN-01 | Answer a special TLS handshake on port 443 | Used by some servers and proxies |

| Tool | Where |
|---|---|
| cert-manager | Kubernetes (section 4) |
| Caddy, Traefik | Web servers and proxies with built-in ACME |
| certbot, lego, acme.sh | Hosts and scripts |
| Cloud managed certificates (AWS Certificate Manager, Google-managed certificates, Azure-managed certificates) | Load balancers and CDNs; renewal handled by the provider |

**Practices:** test against the CA's staging environment, respect rate limits, renew at about two thirds of the lifetime, use the ACME Renewal Information (ARI) extension where supported so the CA can tell clients when to renew early, and never rely on expiry emails (Let's Encrypt stopped sending them in 2025): monitor instead (section 6).

## 4. cert-manager in Kubernetes

```yaml
apiVersion: cert-manager.io/v1
kind: ClusterIssuer
metadata:
  name: letsencrypt-prod
spec:
  acme:
    server: https://acme-v02.api.letsencrypt.org/directory
    email: platform-team@example.com
    privateKeySecretRef:
      name: letsencrypt-prod-account-key
    solvers:
      - dns01:
          route53:
            region: eu-west-1          # credentials from workload identity, not static keys
---
apiVersion: cert-manager.io/v1
kind: Certificate
metadata:
  name: shop-example-com
  namespace: infra
spec:
  secretName: shop-example-com-tls
  dnsNames:
    - shop.example.com
    - api.shop.example.com
  issuerRef:
    name: letsencrypt-prod
    kind: ClusterIssuer
  privateKey:
    algorithm: ECDSA
    size: 256
    rotationPolicy: Always             # new key at every renewal (the default since cert-manager 1.18)
```

| Component | Role |
|---|---|
| `Issuer` / `ClusterIssuer` | Where certificates come from: ACME, a private CA, Vault or OpenBao, cloud private CAs |
| `Certificate` | The desired certificate; cert-manager keeps a Secret with the key and certificate up to date |
| Gateway and Ingress integration | Annotations or Gateway API settings request certificates automatically (chapter 38) |
| trust-manager | Distributes CA bundles (trust anchors) to namespaces so clients trust internal CAs |
| CSI driver (csi-driver, csi-driver-spiffe) | Issues certificates directly into pod volumes, keys never stored as Secrets |

**Reloading matters.** Renewing the Secret is only half the job: the application or proxy must load the new certificate. Most proxies watch files; some applications need a reload or restart (tools such as Reloader trigger rollouts on Secret changes).

**Rotation can break trust.** When a CA certificate (a trust anchor) is rotated with a new key, clients that trust only the old anchor fail. Keep old and new anchors in trust bundles during the overlap. For example, some Linkerd setups whose trust bundle held a single anchor broke when cert-manager 1.18 started generating a new key at every renewal by default.

## 5. Internal PKI and workload identity

### Designing a private PKI

```mermaid
flowchart TB
  R[Root CA: offline, HSM-protected, long-lived, used rarely] --> I1[Issuing CA: production, online, name-constrained]
  R --> I2[Issuing CA: non-production]
  I1 --> L1[Service certificates: hours to days]
  I1 --> L2[mTLS client certificates]
  I2 --> L3[Test certificates]
```

| Practice | Why |
|---|---|
| Offline root, online intermediates | A compromised intermediate can be revoked and replaced without rebuilding every trust store |
| Keys in HSMs or cloud KMS | Private CA keys cannot be copied |
| Name constraints on intermediates | Limit which names an intermediate can issue for |
| Short-lived leaf certificates (hours or days) | Little value in stealing them; revocation rarely needed |
| Automated issuance with policy | Who may request which names, enforced by the issuer (for example cert-manager approver policies or CA policies) |
| Planned CA rotation | Overlapping trust (old and new anchors) and tested procedures, long before expiry |

| Option | Notes |
|---|---|
| Cloud private CAs (AWS Private CA, Google Certificate Authority Service) | Managed, HSM-backed, priced per CA and certificate |
| Vault or OpenBao PKI secrets engine | Issues short-lived certificates by policy |
| step-ca (Smallstep) | Open-source online CA with ACME support |
| cert-manager CA issuer | Simple internal CA for development and small setups |

### Workload identity certificates

Service meshes and **SPIFFE/SPIRE** issue each workload a short-lived certificate carrying its identity (`spiffe://trust-domain/ns/checkout/sa/checkout`), rotated automatically. Services then authenticate each other with mTLS and authorize by identity rather than IP address (chapters 38 and 56).

## 6. Certificate monitoring and incidents

Expired certificates remain one of the most common causes of avoidable outages, often in places nobody remembered: load balancers, CDNs, appliances, internal admin tools, mTLS client certificates, webhook certificates (chapter 54), and code-signing certificates.

| Practice | How |
|---|---|
| Inventory | Discover certificates by scanning endpoints, cloud certificate services, Kubernetes Secrets, and Certificate Transparency logs for public names |
| External probes | Blackbox exporter TLS probes report the earliest expiry in the served chain |
| Automation health | Alert when a managed certificate is not ready or fails to renew, not just when it is about to expire |
| Ownership | Every certificate has an owner and a renewal mechanism |
| Reissue capability | Be able to reissue every certificate quickly: CAs must revoke misissued certificates within days, and mass reissuance events happen |

```promql
# Served certificates expiring within 14 days (blackbox exporter TLS probes)
(probe_ssl_earliest_cert_expiry - time()) / 86400 < 14

# cert-manager certificates that are not ready (renewal or issuance failing)
certmanager_certificate_ready_status{condition="False"} == 1
```

### A certificate inventory check

```python
"""Audit a set of certificates: chain, names, key strength, lifetime, and renewal timing.

Builds a throwaway private CA and leaf certificates in memory (pip install cryptography),
then checks them the way a certificate inventory job would. Dates are relative to "now".
"""
from datetime import datetime, timedelta, timezone

from cryptography import x509
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.asymmetric import ec, rsa
from cryptography.x509.oid import NameOID

NOW = datetime.now(timezone.utc)
MAX_PUBLIC_DAYS = 200          # public TLS maximum since March 2026; set your own policy for internal CAs
WARN_DAYS = 14


def name(cn):
    return x509.Name([x509.NameAttribute(NameOID.COMMON_NAME, cn)])


ca_key = ec.generate_private_key(ec.SECP256R1())
ca_cert = (x509.CertificateBuilder().subject_name(name("Example Internal Root CA"))
           .issuer_name(name("Example Internal Root CA")).public_key(ca_key.public_key())
           .serial_number(x509.random_serial_number())
           .not_valid_before(NOW - timedelta(days=365)).not_valid_after(NOW + timedelta(days=3650))
           .add_extension(x509.BasicConstraints(ca=True, path_length=0), critical=True)
           .sign(ca_key, hashes.SHA256()))


def issue(hostname, sans, issued_days_ago, lifetime_days, key=None):
    key = key or ec.generate_private_key(ec.SECP256R1())
    start = NOW - timedelta(days=issued_days_ago)
    return (x509.CertificateBuilder().subject_name(name(hostname)).issuer_name(ca_cert.subject)
            .public_key(key.public_key()).serial_number(x509.random_serial_number())
            .not_valid_before(start).not_valid_after(start + timedelta(days=lifetime_days))
            .add_extension(x509.SubjectAlternativeName([x509.DNSName(s) for s in sans]), critical=False)
            .sign(ca_key, hashes.SHA256()))


INVENTORY = {  # hostname served -> certificate presented
    "api.example.com": issue("api.example.com", ["api.example.com"], 80, 90),
    "www.example.com": issue("www.example.com", ["www.example.com"], 10, 90),
    "legacy.example.com": issue("legacy.example.com", ["legacy.example.com"], 30, 398,
                                key=rsa.generate_private_key(public_exponent=65537, key_size=1024)),
    "checkout.example.com": issue("checkout.example.com", ["www.checkout.example.com"], 5, 90),
    "old-admin.example.com": issue("old-admin.example.com", ["old-admin.example.com"], 120, 90),
}

for host, cert in INVENTORY.items():
    problems = []
    try:
        cert.verify_directly_issued_by(ca_cert)
    except Exception as error:                     # signature or issuer mismatch
        problems.append(f"chain does not verify ({error.__class__.__name__})")
    sans = cert.extensions.get_extension_for_class(x509.SubjectAlternativeName).value.get_values_for_type(x509.DNSName)
    if host not in sans:
        problems.append(f"name mismatch: serves {host}, certificate covers {sans}")
    public_key = cert.public_key()
    if isinstance(public_key, rsa.RSAPublicKey) and public_key.key_size < 2048:
        problems.append(f"weak RSA key ({public_key.key_size} bits)")
    lifetime = (cert.not_valid_after_utc - cert.not_valid_before_utc).days
    if lifetime > MAX_PUBLIC_DAYS:
        problems.append(f"lifetime {lifetime} days exceeds the {MAX_PUBLIC_DAYS}-day public maximum")
    left = (cert.not_valid_after_utc - NOW).days
    renew_at = cert.not_valid_before_utc + (cert.not_valid_after_utc - cert.not_valid_before_utc) * 2 / 3
    if left < 0:
        problems.append(f"EXPIRED {-left} days ago")
    elif left < WARN_DAYS:
        problems.append(f"expires in {left} days")
    elif NOW > renew_at:
        problems.append("past its renewal point (two thirds of lifetime): renewal is failing?")
    print(f"{host:<24} {'OK' if not problems else '; '.join(problems)}")
```

The audit finds a certificate about to expire (its renewal is clearly failing), a weak 1,024-bit RSA key with a lifetime longer than public CAs now allow, a name mismatch, and an already expired certificate still being served.

### Common certificate incidents

| Incident | Prevention |
|---|---|
| Certificate expired | Automation plus monitoring of automation health; inventory with owners |
| Renewal silently failing | Alerts on not-ready certificates; ACME challenge paths kept reachable; DNS API permissions monitored |
| Renewed but not loaded | Reload on change; probe the **served** certificate, not just the stored one |
| Missing intermediate | Serve the full chain; test with clients that do not fetch intermediates |
| Trust anchor rotation broke mTLS | Overlapping trust bundles; staged rotation |
| Mass revocation by a CA | Ability to reissue everything quickly; a second CA option for critical names |

## 7. Secrets platforms

A **secret** is anything that grants access: passwords, API keys, tokens, private keys, connection strings, signing keys. A secrets platform stores them encrypted, controls who can read them, records every access, and supports rotation.

| Platform | Notes |
|---|---|
| Cloud secret managers (AWS Secrets Manager, Azure Key Vault, Google Secret Manager) | Managed, integrated with cloud identity and KMS, rotation hooks; per-cloud |
| HashiCorp Vault | Rich features: dynamic secrets, PKI, encryption as a service; licensed under the Business Source License since 2023 |
| OpenBao | Open-source fork of Vault under the Linux Foundation |
| Kubernetes Secrets | Delivery mechanism inside clusters, not a full secrets platform (chapter 52) |
| SOPS, Sealed Secrets | Encrypted secrets in Git for GitOps (chapter 15) |

### Capabilities to require

| Capability | Why |
|---|---|
| Identity-based access (workload identity, OIDC) | No secret needed to fetch secrets ("secret zero" solved by platform identity, chapter 22) |
| Fine-grained policies | Each workload reads only its own secrets |
| Audit logs | Who read what, when (chapter 57) |
| Versioning | Roll back a bad rotation; support overlapping versions |
| Rotation support | Managed rotation functions or dynamic credentials |
| Encryption with KMS or HSM | Keys protected outside the platform |
| High availability and disaster recovery | The secrets platform is a **tier-0 dependency**: if it is down, deployments and restarts fail |

### Vault and OpenBao concepts

| Concept | Meaning |
|---|---|
| Auth methods | How clients prove identity: Kubernetes service accounts, OIDC, cloud IAM, AppRole |
| Secrets engines | KV (static secrets), database (dynamic credentials), PKI (certificates), transit (encryption as a service) |
| Policies | Paths and capabilities each identity may use |
| Tokens and leases | Access is time-limited; dynamic credentials are revoked when leases expire |
| Seal and unseal | Data is encrypted at rest; auto-unseal with a cloud KMS or HSM avoids manual unsealing after restarts |
| Integrated storage (Raft) | Built-in replicated storage; back up snapshots regularly |

```hcl
# Policy for the orders service: read its own static secrets, request dynamic database credentials
path "kv/data/shop/orders/*" {
  capabilities = ["read"]
}

path "database/creds/orders-readwrite" {
  capabilities = ["read"]
}
```

```bash
# Dynamic database credentials: each request creates a short-lived database user
vault secrets enable database
vault write database/config/orders-db plugin_name=postgresql-database-plugin \
  connection_url="postgresql://{{username}}:{{password}}@orders-db.internal:5432/orders" \
  allowed_roles="orders-readwrite" username="vault-admin" password="$INITIAL_ADMIN_PASSWORD"
vault write database/roles/orders-readwrite db_name=orders-db default_ttl=1h max_ttl=24h \
  creation_statements="CREATE ROLE \"{{name}}\" WITH LOGIN PASSWORD '{{password}}' VALID UNTIL '{{expiration}}'; \
    GRANT SELECT, INSERT, UPDATE ON ALL TABLES IN SCHEMA public TO \"{{name}}\";"
vault read database/creds/orders-readwrite        # returns a username and password valid for 1 hour
```

After setup, rotate the admin password the platform uses (`vault write -f database/rotate-root/orders-db`) so no human knows it. Dynamic credentials mean a leaked password expires on its own and every client is individually attributable in database logs, but each lease creates a database user: watch connection and user limits.

## 8. Delivering secrets to workloads

| Method | Rotation without restart | Exposure | Notes |
|---|---|---|---|
| Environment variables | No | Visible to the process tree and often in crash dumps and debug output | Simple; avoid for highly sensitive secrets |
| Files from Kubernetes Secrets | Yes (files update; the app must re-read) | Stored in etcd (encrypt at rest) | Common baseline |
| External Secrets Operator (syncs from a secrets platform into Kubernetes Secrets) | Yes, on refresh | Copy in etcd | Familiar for apps; one platform as the source of truth |
| Secrets Store CSI driver (mounts directly from the platform) | Yes | Avoids etcd unless syncing is enabled | Pod start depends on the platform |
| Agent or sidecar (for example Vault Agent) | Yes, with templates and renewal | Files in a shared volume | Handles leases and renewal |
| SDK calls from the application | Yes | In memory only | Most control; most code |

```yaml
apiVersion: external-secrets.io/v1
kind: ExternalSecret
metadata:
  name: orders-db
  namespace: shop
spec:
  refreshInterval: 1h
  secretStoreRef:
    name: aws-secrets-manager
    kind: ClusterSecretStore
  target:
    name: orders-db
  data:
    - secretKey: password
      remoteRef:
        key: prod/shop/orders-db
        property: password
```

**Plan for the platform being unavailable:** cache secrets in running workloads, keep serving with current credentials, and make sure a short platform outage does not turn into restart failures across the fleet.

## 9. Rotation without outages

Changing a credential in one step breaks every client still using the old value until it refreshes. **Overlap** the old and new versions instead.

```python
"""Rotate a credential without an outage: single-credential swap versus overlapping versions.

Clients cache the secret and refresh it from the secrets manager every 15 minutes, at
different offsets. The server (for example a database) accepts the set of active passwords.
"""
REFRESH_MIN = 15
CLIENTS = 12
offsets = [i * REFRESH_MIN / CLIENTS for i in range(CLIENTS)]      # when each client refreshes


def simulate(strategy):
    secret_store = "v1"            # what the secrets manager hands out
    accepted = {"v1"}              # what the server accepts
    cached = ["v1"] * CLIENTS
    failures = 0
    for minute in range(0, 60):
        if strategy == "swap" and minute == 10:
            secret_store, accepted = "v2", {"v2"}          # change both at once
        if strategy == "overlap":
            if minute == 10:
                secret_store, accepted = "v2", {"v1", "v2"}  # add v2, keep v1 valid
            if minute == 10 + REFRESH_MIN + 5:
                accepted = {"v2"}                            # remove v1 after every client refreshed
        for c in range(CLIENTS):
            if (minute - offsets[c]) % REFRESH_MIN < 1:
                cached[c] = secret_store                     # periodic refresh
            if cached[c] not in accepted:
                failures += 1                                # one failed minute of requests
    return failures


for strategy in ("swap", "overlap"):
    print(f"{strategy:<8} client-minutes with authentication failures: {simulate(strategy)}")
```

The one-step swap causes 87 client-minutes of authentication failures; the overlapping rotation causes none.

| Rotation pattern | How |
|---|---|
| Two active credentials | Create the new one, distribute it, wait longer than the slowest refresh, then revoke the old (many APIs and databases support two keys or two users for this) |
| Dynamic short-lived credentials | Nothing long-lived to rotate (section 7) |
| Managed rotation | Cloud secret managers run rotation functions on a schedule |
| Certificates | Automated renewal before expiry (sections 3–4) |
| Emergency rotation | Practiced runbooks for suspected leaks: revoke first, then clean up (chapter 57) |

**Test rotation regularly.** A rotation that has never run will fail when you need it during an incident.

## 10. Secret sprawl and leak prevention

| Problem | Control |
|---|---|
| Secrets in source code and Git history | Pre-commit scanning, server-side push protection, CI scanning; if one leaks, **revoke it first**, then clean history |
| Secrets in container images | Image scanning for secrets; build secrets mounted at build time, not copied into layers (chapter 07) |
| Secrets in logs and traces | Redaction in logging libraries and collectors (chapter 27) |
| Secrets in chat and tickets | Policy plus scanning integrations |
| Long-lived keys nobody owns | Inventory with owners, age reports, expiry dates; replace with workload identity federation where possible (chapter 22) |

The best secret is one that does not exist: workload identity federation, managed identities, and OIDC between CI and clouds remove whole classes of secrets.

## 11. Cryptographic hygiene and post-quantum readiness

| Area | Current practice |
|---|---|
| TLS versions | TLS 1.3 preferred, TLS 1.2 minimum; disable older versions |
| Keys | ECDSA P-256 or Ed25519 where supported; RSA at least 2048 bits (3072 for long-lived keys) |
| Hashes | SHA-256 or better; no MD5 or SHA-1 for signatures |
| Randomness | Use the platform's cryptographically secure generator; never roll your own crypto |
| Inventory | Know where certificates, keys, and algorithms are used: needed for any future migration |

**Post-quantum cryptography.** NIST published its first post-quantum standards in 2024 (ML-KEM for key exchange, ML-DSA and SLH-DSA for signatures). Hybrid key exchange that combines X25519 with ML-KEM is already enabled by default in major browsers and many TLS servers and CDNs, protecting today's traffic against "harvest now, decrypt later" attacks. Practical steps: keep TLS libraries and proxies up to date, build a cryptographic inventory, prefer components that support hybrid key exchange, and design for **crypto agility** (algorithms configurable, not hard-coded).

## 12. PKI and secrets as platform products (for senior engineers)

| Topic | Guidance |
|---|---|
| Self-service with policy | Teams request certificates and secrets through templates and APIs; policies decide what each team may get |
| Tier-0 reliability | The secrets platform and CAs need SLOs, high availability, tested backups, disaster recovery, and break-glass procedures that work when identity providers are down |
| Recovery material | Unseal and recovery keys, root CA keys, and break-glass credentials split among people (key ceremonies), stored offline, and tested |
| Migration path | Static secrets → secrets manager → dynamic credentials and workload identity, service by service |
| Lifetimes | Short-lived certificates and credentials by default; automation and monitoring make them safe |
| Evidence | Inventories, rotation logs, and access logs as compliance evidence (chapter 58) |
| Readiness for change | Shrinking public lifetimes, CA distrust events, and post-quantum migration all reward automation and inventory |

## 13. Troubleshooting guide

| Symptom | Likely cause | Fix |
|---|---|---|
| Browser or client says the certificate expired | Renewal failed or the new certificate was not loaded | Fix automation; reload; probe the served certificate |
| `unable to get local issuer certificate` | Server does not send the intermediate, or the client does not trust the CA | Serve the full chain; add the internal CA to the client's trust store |
| Works in the browser, fails in `curl` or an app | Browsers fetch missing intermediates; other clients do not | Serve the full chain |
| Name mismatch errors | Hostname not in the SANs | Reissue with the right names |
| ACME HTTP-01 challenge fails | Port 80 blocked, redirect or auth in front of the challenge path, wrong ingress | Allow the challenge path; or use DNS-01 |
| mTLS fails after rotation | Clients trust only the old CA | Overlapping trust bundles; staged CA rotation |
| Valid certificate rejected on some hosts | Clock skew | Fix time synchronization |
| Vault or OpenBao sealed after a restart | Auto-unseal misconfigured or KMS unreachable | Fix the KMS access; test restarts |
| Database refuses new connections with dynamic credentials | Too many leased users or connections | Shorter leases, connection pooling, limits |
| External secret not synced | Store credentials or permissions wrong, key path typo | Check the ExternalSecret status and controller logs |
| App broke during password rotation | Single-step swap | Overlapping credentials; refresh intervals shorter than the overlap |

## 14. Practice labs

### Lab 1: certificate audit (basic)

Run the audit script in section 6 (`pip install cryptography`). Add a check for certificates without the server-auth extended key usage, then point the logic at real certificates exported from a few of your own endpoints with `openssl s_client`.

### Lab 2: rotation simulation (basic)

Run the rotation script in section 9. Make some clients refresh only every 60 minutes and find the shortest safe overlap. Write the rule for your rotation runbooks.

### Lab 3: cert-manager with a private CA (intermediate)

In a kind cluster, install cert-manager, create a self-signed root, a CA issuer, and a Certificate with a 1-hour duration. Watch it renew, mount it into an NGINX pod, and confirm NGINX serves the new certificate after renewal (and what is needed for reload).

### Lab 4: expiry monitoring (intermediate)

Run the blackbox exporter with a TLS probe against a few endpoints, add the PromQL alert from section 6, and test it with a short-lived certificate from Lab 3.

### Lab 5: secrets platform basics (intermediate)

Run OpenBao or Vault in development mode in a container. Store a KV secret, write the policy from section 7, authenticate a Kubernetes service account (kind cluster) with the Kubernetes auth method, and read only the allowed secret.

### Lab 6: dynamic database credentials (advanced)

Connect OpenBao or Vault to a PostgreSQL container with the database secrets engine, issue 1-hour credentials, watch the database users appear and disappear as leases expire, and rotate the root credential.

### Lab 7: External Secrets Operator (advanced)

Install External Secrets Operator, connect it to a secrets backend (a cloud secret manager in a test account, or OpenBao), sync a secret into a namespace, rotate the value in the backend, and observe the refresh in the pod.

### Lab 8: PKI and secrets strategy (senior)

Write the strategy for certificates and secrets in your organization for the next three years: public certificate automation ahead of the 100-day and 47-day deadlines, internal PKI design, workload identity, secrets platform choice and reliability, migration from static secrets, rotation standards, monitoring, and post-quantum readiness.

## 15. Interview questions

<details><summary><b>1. (Basic) What is in a TLS certificate, and what usually goes wrong?</b></summary>

A public key bound to names (Subject Alternative Names), a validity period, an issuer and signature, and usage constraints. Common problems are expiry, missing names, missing intermediates in the served chain, untrusted private CAs, and clock skew.

</details>

<details><summary><b>2. (Basic) Why are public certificate lifetimes getting shorter, and what should you do?</b></summary>

Shorter lifetimes limit the damage from compromised keys and reduce reliance on revocation. The maximum is 200 days since March 2026, 100 days from March 2027, and 47 days from March 2029, so issuance, renewal, deployment, and reload must be fully automated and monitored.

</details>

<details><summary><b>3. (Intermediate) HTTP-01 or DNS-01 challenges?</b></summary>

HTTP-01 is simple for public web servers but needs port 80 and an unobstructed challenge path. DNS-01 works for wildcards and internal hosts and does not need inbound access, but requires DNS API credentials, which should be narrowly scoped.

</details>

<details><summary><b>4. (Intermediate) How do you design an internal PKI?</b></summary>

An offline, HSM-protected root; online issuing intermediates with name constraints and keys in HSMs or KMS; short-lived, automatically issued leaf certificates with issuance policies; trust bundles distributed automatically; and planned, overlapping CA rotation.

</details>

<details><summary><b>5. (Intermediate) How do you rotate a database password without an outage?</b></summary>

Use overlapping credentials: create the new one, make it available, wait longer than the slowest client refresh, then revoke the old one. Better still, use dynamic short-lived credentials so nothing long-lived needs rotating.

</details>

<details><summary><b>6. (Advanced) What are dynamic secrets, and what are their trade-offs?</b></summary>

Credentials created on demand per client with a short lease and revoked automatically, so leaks expire and actions are attributable. Trade-offs include dependency on the secrets platform, many short-lived users or connections on the target system, and clients that must handle renewal.

</details>

<details><summary><b>7. (Advanced) How should applications receive secrets in Kubernetes?</b></summary>

From a secrets platform as the source of truth, through mounted files (Kubernetes Secrets synced by External Secrets Operator, the Secrets Store CSI driver, or an agent), with workload identity for authentication, encryption at rest for etcd, and applications that re-read updated files. Avoid environment variables for highly sensitive secrets.

</details>

<details><summary><b>8. (Senior) What does post-quantum readiness mean for an operations team today?</b></summary>

Keep TLS libraries, proxies, and runtimes current so hybrid post-quantum key exchange is available; build a cryptographic inventory of certificates, keys, and algorithms; prefer crypto-agile components; and plan migrations for long-lived signatures and data that must stay confidential for many years.

</details>

## 16. Cheat sheet

| Topic | Remember |
|---|---|
| Public lifetimes | 200 days (from Mar 2026), 100 (Mar 2027), 47 (Mar 2029) |
| Automation | ACME everywhere; renew at about two thirds of lifetime; reload; monitor automation health |
| cert-manager | Issuers, Certificates, trust-manager; `rotationPolicy: Always` is the default since 1.18 |
| Internal PKI | Offline root, constrained intermediates, short-lived leaves, overlapping trust during rotation |
| Monitoring | Served certificate expiry, not-ready certificates, inventory with owners |
| Secrets platform | Identity-based access, policies, audit, versions, rotation, KMS, tier-0 reliability |
| Delivery | Files over environment variables; one source of truth; cache through platform outages |
| Rotation | Overlap versions; dynamic credentials; test regularly |
| Leaks | Revoke first, then clean up; prevent with scanning and workload identity |
| Crypto | TLS 1.3/1.2, ECDSA P-256 or RSA ≥ 2048, inventory, hybrid post-quantum key exchange |

| Command | Purpose |
|---|---|
| `openssl s_client -connect HOST:443 -servername HOST -showcerts` | Inspect the served chain |
| `openssl x509 -noout -dates -ext subjectAltName -in cert.pem` | Dates and names of a certificate |
| `kubectl get certificates -A` | cert-manager certificates and readiness |
| `kubectl describe certificate NAME -n NS` | Why issuance or renewal fails |
| `vault read database/creds/ROLE` | Request dynamic credentials |

## References

- [CA/Browser Forum ballot SC-081v3](https://cabforum.org/2025/04/11/ballot-sc081v3-introduce-schedule-of-reducing-validity-and-data-reuse-periods/)
- [Let's Encrypt: certificate lifetime rationale and plans](https://letsencrypt.org/docs/cert-lifetimes/)
- [RFC 8555: ACME](https://www.rfc-editor.org/rfc/rfc8555)
- [cert-manager documentation](https://cert-manager.io/docs/)
- [cert-manager 1.18 release notes](https://cert-manager.io/docs/releases/release-notes/release-notes-1.18/)
- [SPIFFE and SPIRE](https://spiffe.io/docs/latest/)
- [OpenBao documentation](https://openbao.org/docs/)
- [HashiCorp Vault documentation](https://developer.hashicorp.com/vault/docs)
- [External Secrets Operator](https://external-secrets.io/latest/)
- [NIST post-quantum cryptography standards](https://csrc.nist.gov/projects/post-quantum-cryptography)
- [OWASP Secrets Management Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Secrets_Management_Cheat_Sheet.html)

---

[Index](../../README.md) · [← 59 Linux performance](../59-linux-performance-tuning/README.md)

*Last reviewed 2026-12-04. Version-specific details: see [current guidance](../../about/CURRENT-STATUS.md).*
