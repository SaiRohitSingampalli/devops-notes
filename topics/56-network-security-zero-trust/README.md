# 56 · Network security, zero trust, WAF, and DDoS defense

[Index](../../README.md) · [← 55 Load balancers and proxies](../55-load-balancers-proxies/README.md) · [57 Security operations →](../57-security-operations-incident-response/README.md)

> **In short:** Network security limits who can reach what, detects attacks on the network, and keeps services available under attack, while zero trust moves the main decision from "which network are you on" to "who are you and should you have this access right now". This chapter covers network threats, segmentation with security groups and firewalls, rule hygiene, private connectivity and access without VPNs, egress control, zero trust architecture, DNS security, web application firewalls, DDoS defense, network monitoring, and how to design and test network controls.

**Before you start:** Networking basics (chapter 03), cloud foundations (chapter 18), and IAM (chapter 22).  
**Related topics:** [03 Networking, DNS, TLS](../03-networking-dns-tls/README.md) · [18 Cloud foundations](../18-cloud-architecture/README.md) · [22 IAM and secrets](../22-iam-secrets/README.md) · [24 Policy and governance](../24-policy-security-governance/README.md) · [38 Gateway API and service mesh](../38-gateway-service-mesh/README.md) · [46 Multi-region and edge](../46-multiregion-edge/README.md) · [51 Kubernetes networking](../51-kubernetes-networking/README.md) · [55 Load balancers and proxies](../55-load-balancers-proxies/README.md) · [57 Security operations](../57-security-operations-incident-response/README.md) · [60 PKI and secrets platforms](../60-pki-certificates-secrets-platforms/README.md)

**Who needs this chapter:**

| Role | Priority | What to focus on |
|---|---|---|
| DevOps engineer | Useful | Network controls for your services |
| SRE | Useful | DDoS and attack-driven incidents |
| Platform engineer | Useful | Zero-trust access and network guardrails |

## Contents

- [1. Threats and principles](#1-threats-and-principles)
- [2. Segmentation](#2-segmentation)
- [3. Firewall rule hygiene](#3-firewall-rule-hygiene)
- [4. Private connectivity and administrative access](#4-private-connectivity-and-administrative-access)
- [5. Egress control](#5-egress-control)
- [6. Zero trust](#6-zero-trust)
- [7. DNS security](#7-dns-security)
- [8. Web application firewalls](#8-web-application-firewalls)
- [9. DDoS defense](#9-ddos-defense)
- [10. Monitoring and testing network controls](#10-monitoring-and-testing-network-controls)
- [11. Designing network security (for senior engineers)](#11-designing-network-security-for-senior-engineers)
- [12. Troubleshooting guide](#12-troubleshooting-guide)
- [13. Practice labs](#13-practice-labs)
- [14. Interview questions](#14-interview-questions)
- [15. Cheat sheet](#15-cheat-sheet)
- [References](#references)

---

**How to read this chapter.** Section 1 covers threats and principles. Sections 2–4 cover segmentation, rule hygiene, and private access. Section 5 covers egress. Section 6 covers zero trust. Section 7 covers DNS security. Sections 8–9 cover WAF and DDoS. Section 10 covers monitoring and testing. Section 11 is for senior engineers. Sections 12–15 are for practice.

## 1. Threats and principles

| Threat | Example | Main controls |
|---|---|---|
| Unintended exposure | A database or admin port reachable from the internet | Private subnets, security groups, policy checks, attack surface scanning |
| Lateral movement | An attacker in one server reaches everything on a flat network | Segmentation, micro-segmentation, identity-based access |
| Data exfiltration | A compromised workload uploads data to an attacker's server | Egress control, DNS monitoring, data loss prevention |
| Denial of service | A flood of traffic or requests takes a service down | CDNs, DDoS protection, rate limits, capacity (sections 8–9) |
| Application attacks | Injection, exploitation of known vulnerabilities | Secure code, patching, WAF as an extra layer |
| DNS and routing attacks | Hijacked domains, dangling records, route leaks | Registrar locks, DNSSEC, CAA, record hygiene (section 7) |
| Interception | Unencrypted traffic read or modified in transit | TLS everywhere, mTLS between services (chapter 60) |

**Principles:**

- **Defense in depth:** several independent layers, so one mistake is not a breach.
- **Default deny:** allow only what is needed, explicitly.
- **Identity over location:** being "inside the network" is not proof of trust (section 6).
- **Least privilege for networks too:** narrow sources, ports, and destinations.
- **Assume breach:** design so a compromised component can reach little.

## 2. Segmentation

**What it is.** Dividing the network so each part can reach only what it needs.

| Layer | Cloud building blocks |
|---|---|
| Accounts, subscriptions, projects | Separate environments and teams; the strongest boundary (chapter 18) |
| Virtual networks and subnets | Public subnets (load balancers only), private subnets (applications), isolated subnets (databases) |
| Stateful instance firewalls | AWS security groups, Azure network security groups, Google Cloud firewall rules and policies |
| Stateless subnet filters | AWS network ACLs (rarely needed; coarse guardrails) |
| Central network firewalls | Cloud firewall services or appliances for inspection between zones and for egress |
| Workload micro-segmentation | Kubernetes NetworkPolicy, service mesh authorization (chapters 38 and 51) |

**Reference security groups instead of IP ranges** where possible: "the app accepts traffic from the load balancer's group" stays correct as instances come and go.

```hcl
resource "aws_security_group" "alb" {
  name        = "shop-alb"
  description = "Public HTTPS entry point"
  vpc_id      = var.vpc_id
}

resource "aws_vpc_security_group_ingress_rule" "alb_https" {
  security_group_id = aws_security_group.alb.id
  description       = "HTTPS from the internet"
  cidr_ipv4         = "0.0.0.0/0"
  from_port         = 443
  to_port           = 443
  ip_protocol       = "tcp"
}

resource "aws_security_group" "app" {
  name        = "shop-app"
  description = "Application instances"
  vpc_id      = var.vpc_id
}

resource "aws_vpc_security_group_ingress_rule" "app_from_alb" {
  security_group_id            = aws_security_group.app.id
  description                  = "HTTP from the load balancer only"
  referenced_security_group_id = aws_security_group.alb.id
  from_port                    = 8080
  to_port                      = 8080
  ip_protocol                  = "tcp"
}

resource "aws_security_group" "db" {
  name        = "shop-db"
  description = "Orders database"
  vpc_id      = var.vpc_id
}

resource "aws_vpc_security_group_ingress_rule" "db_from_app" {
  security_group_id            = aws_security_group.db.id
  description                  = "PostgreSQL from the application only"
  referenced_security_group_id = aws_security_group.app.id
  from_port                    = 5432
  to_port                      = 5432
  ip_protocol                  = "tcp"
}
```

Note: when Terraform creates an AWS security group, it removes the default "allow all outbound" rule, so you must declare egress rules explicitly. That is a good default, but it surprises people the first time.

## 3. Firewall rule hygiene

Rules accumulate. Every "temporary" exception that is never removed widens the attack surface.

| Practice | Why |
|---|---|
| Rules as code with review (chapter 16) | Every change is visible, reviewed, and reversible |
| A description, owner, and ticket on every rule | Someone can answer "is this still needed?" |
| Expiry dates for temporary rules, enforced automatically | Exceptions end |
| Policy checks in CI (chapter 24) | Block world-open SSH, RDP, and database ports before they exist |
| Regular review using flow logs | Remove rules with no traffic |
| No `0.0.0.0/0` except on public entry points | Everything else is reached through load balancers or private access |

```python
"""Review firewall or security group rules for common risks. Standard library only.

Rules are simplified: inbound only, TCP port ranges, source CIDR, owner, and an optional
expiry date for temporary rules. Export real rules from your cloud or IaC to the same shape.
"""
import ipaddress
from datetime import date

TODAY = date(2026, 12, 4)
INTERNAL = [ipaddress.ip_network(n) for n in ("10.0.0.0/8", "172.16.0.0/12", "192.168.0.0/16")]
SENSITIVE = {22: "SSH", 3389: "RDP", 5432: "PostgreSQL", 3306: "MySQL", 6379: "Redis",
             9200: "Elasticsearch/OpenSearch", 27017: "MongoDB", 2379: "etcd", 10250: "kubelet"}

RULES = [
    {"id": "r1", "ports": (443, 443), "source": "0.0.0.0/0", "owner": "edge-team", "why": "public HTTPS"},
    {"id": "r2", "ports": (22, 22), "source": "0.0.0.0/0", "owner": "ops", "why": "temporary debugging",
     "expires": "2026-10-01"},
    {"id": "r3", "ports": (5432, 5432), "source": "10.20.0.0/16", "owner": "payments", "why": "app subnets"},
    {"id": "r4", "ports": (0, 65535), "source": "10.0.0.0/8", "owner": "", "why": "legacy"},
    {"id": "r5", "ports": (6379, 6379), "source": "203.0.113.0/24", "owner": "search", "why": "partner cache"},
    {"id": "r6", "ports": (8080, 8090), "source": "10.20.4.0/24", "owner": "shop", "why": "health checks"},
]


def findings(rule):
    network = ipaddress.ip_network(rule["source"])
    internal = any(network.subnet_of(n) for n in INTERNAL)
    low, high = rule["ports"]
    covers = [name for port, name in SENSITIVE.items() if low <= port <= high]
    if covers and not internal:
        where = "the whole internet" if network.prefixlen == 0 else f"outside the internal network ({rule['source']})"
        yield "HIGH", f"{', '.join(covers)} reachable from {where}"
    if high - low > 1000:
        yield "MEDIUM", f"wide port range {low}-{high}"
    if internal and network.prefixlen <= 8:
        yield "MEDIUM", f"very wide internal source {rule['source']} ({network.num_addresses:,} addresses)"
    if not rule.get("owner"):
        yield "LOW", "no owner: nobody can say whether it is still needed"
    if "expires" in rule and date.fromisoformat(rule["expires"]) < TODAY:
        yield "HIGH", f"temporary rule expired on {rule['expires']} but is still active"


for rule in RULES:
    for severity, message in findings(rule):
        print(f"{severity:<6} {rule['id']} ({rule['why']}): {message}")
```

The review finds SSH open to the whole internet on a "temporary" rule that expired two months ago, Redis reachable from outside the internal network, and an owner-less legacy rule that opens every port to 16 million internal addresses.

## 4. Private connectivity and administrative access

| Need | Instead of | Use |
|---|---|---|
| Reach managed services (object storage, databases, registries) | Traffic over the internet or through NAT | Private endpoints: AWS PrivateLink and gateway endpoints, Azure Private Link, Google Private Service Connect |
| Connect networks | Peering everything to everything | Hub-and-spoke or transit gateways with routing and inspection (chapter 18) |
| Administer servers | Inbound SSH or RDP from the internet, bastion hosts with shared keys | Session services with identity and audit logs: AWS Systems Manager Session Manager, Google Cloud IAP TCP forwarding, Azure Bastion; or a zero-trust access proxy |
| Employee access to internal apps | A VPN that puts devices on the network | Identity-aware access proxies (section 6) |

**Private endpoints need private DNS.** The service name must resolve to the private address inside your network; mistakes here send traffic to public endpoints or fail to resolve (chapter 03).

## 5. Egress control

Most attention goes to inbound traffic, but **outbound** control limits what a compromised workload can do: download tools, contact command-and-control servers, or exfiltrate data.

| Control | How |
|---|---|
| No direct internet access by default | Private subnets; outbound only through NAT or an egress firewall |
| Allow-lists of destinations | Egress firewalls or proxies with fully qualified domain name rules (`api.partner.com`, package registries) |
| DNS firewall | Block resolution of known-bad or unexpected domains; log all queries |
| Kubernetes egress policies | Default-deny egress per namespace (chapter 51) |
| Protect metadata endpoints | Block or harden access to the cloud instance metadata service (chapter 52) |
| Monitor | Flow logs and DNS logs for unusual destinations or volumes (section 10) |

Start with visibility (log all egress), then allow-list the destinations each workload actually needs, beginning with the most sensitive environments.

## 6. Zero trust

**What it is.** A security model in which **no request is trusted because of where it comes from**. Every access is authenticated, authorized against policy, encrypted, and limited to what is needed, continuously. NIST SP 800-207 defines the architecture; Google's BeyondCorp is a well-known implementation.

| Principle | In practice |
|---|---|
| Verify explicitly | Strong authentication of users and devices (phishing-resistant MFA) and of workloads (mTLS, workload identity) |
| Least privilege | Per-application access, just-in-time elevation, short-lived credentials (chapter 22) |
| Assume breach | Segment, encrypt, monitor, and limit blast radius |
| Continuous evaluation | Re-check device posture, risk signals, and session context, not just at login |

```mermaid
flowchart LR
  U[User + managed device] -->|identity, device posture| P[Identity-aware access proxy: policy enforcement point]
  P <-->|decision| PDP[Policy decision: identity provider, device management, risk signals]
  P -->|only allowed apps, per request| A[Internal applications]
  S1[Service A with workload identity] -->|mTLS + authorization policy| S2[Service B]
```

| Area | Zero trust approach |
|---|---|
| Employee access | Identity-aware proxies (zero trust network access) per application instead of network-wide VPN access |
| Service-to-service | Workload identities (for example SPIFFE IDs), mTLS, and authorization policies (chapter 38) |
| Administration | Just-in-time, audited sessions instead of standing network access (section 4) |
| Data | Access decisions at the data layer, encryption, and monitoring |

**Zero trust is a direction, not a product.** Network segmentation still matters as a second layer. Migrate application by application: inventory who accesses what, put identity-aware access in front, then remove broad network access. The CISA Zero Trust Maturity Model helps measure progress.

## 7. DNS security

| Risk | Control |
|---|---|
| Domain hijacking at the registrar | Registrar lock, strong MFA on registrar accounts, few administrators |
| Forged DNS answers | DNSSEC signing for your zones; validating resolvers |
| Unauthorized certificates for your domains | CAA records listing the certificate authorities allowed to issue; certificate transparency monitoring (chapter 60) |
| **Dangling records (subdomain takeover)** | A CNAME points to a deleted cloud resource (a bucket, app, or CDN endpoint); an attacker creates a resource with that name and serves content on your subdomain. Delete DNS records when resources are deleted; scan for dangling records |
| DNS as an exfiltration channel | DNS query logging and anomaly detection |
| Single DNS provider outage | Secondary DNS or multiple providers for critical zones (chapter 46) |

## 8. Web application firewalls

**What a WAF does.** Inspects HTTP requests at the edge or load balancer and blocks known attack patterns (injection, cross-site scripting, known exploits), abusive rates, and bad bots.

| Rule type | Examples |
|---|---|
| Managed rule sets | Cloud provider managed rules, the OWASP Core Rule Set (CRS) with paranoia levels |
| Virtual patches | Block exploitation of a newly announced vulnerability until the application is patched |
| Rate-based rules | Requests per client per time window |
| Custom rules | Block paths, methods, countries, or headers your application never uses |
| Bot management | Distinguish good bots, bad bots, and humans |

**Operating a WAF:**

1. Start in **detection (count) mode** and study what would be blocked.
2. Tune false positives with narrow exceptions (by path and rule), not by disabling whole rule groups.
3. Switch to **blocking** gradually, monitoring 403 rates by path and client.
4. Log decisions with request IDs so support can explain blocked requests.
5. Manage WAF rules as code with review; a bad rule can block every user (chapter 46).

**A WAF is a safety net, not a fix.** Vulnerabilities still need to be fixed in code and dependencies (chapter 23).

## 9. DDoS defense

| Attack type | Target | Defenses |
|---|---|---|
| Volumetric (L3/L4 floods) | Network bandwidth | Absorb with provider networks: CDNs and anycast, cloud DDoS protection (AWS Shield, Azure DDoS Protection, Google Cloud Armor) |
| Protocol (SYN floods, malformed packets) | Load balancers and servers | Provider protection, SYN cookies, stateful edge services |
| Application (L7 HTTP floods) | Expensive endpoints, databases | Caching, rate limiting, WAF rules, bot challenges, load shedding, autoscaling with limits |

### Preparing for an attack

| Preparation | Why |
|---|---|
| Put public endpoints behind a CDN or DDoS-protected edge | Absorbs most volume before it reaches you |
| Hide origins (accept traffic only from the edge) | Attackers cannot bypass the protection (chapter 46) |
| Make expensive endpoints cheap or protected | Caching, authentication before heavy work, rate limits |
| Autoscaling **with** maximums and cost alerts | Scale to absorb, but avoid a "denial of wallet" |
| A DDoS runbook | Who decides, how to contact the provider's response team, which stricter rules to enable, how to communicate |
| Practice | Test rate limits and runbooks (only with providers' permission and within their policies) |

### During an attack

1. Confirm it is an attack, not a legitimate traffic spike or a retry storm (chapter 30).
2. Engage the provider's DDoS response if available.
3. Enable stricter rules: rate limits, challenges, geographic or ASN blocks if appropriate.
4. Shed non-critical features; protect critical paths.
5. Communicate status; watch costs.
6. Afterward: postmortem and hardening (chapter 29).

## 10. Monitoring and testing network controls

| Source | Use |
|---|---|
| Flow logs (VPC, NSG, firewall) | Who talked to whom; rule cleanup; investigations |
| DNS query logs | Malware callbacks, exfiltration, unexpected dependencies |
| WAF and DDoS protection logs | Attack patterns, false positives |
| Network intrusion detection (for example Suricata, Zeek) | Known attack signatures and protocol anomalies |
| Cloud threat detection (AWS GuardDuty, Microsoft Defender for Cloud, Google Security Command Center) | Managed detections from cloud logs |

**Testing:**

- **Attack surface monitoring:** regularly list everything reachable from the internet (public IPs, load balancers, DNS names) and compare with what should be.
- **Authorized scanning** of your own ranges (for example `nmap` from outside) to confirm only intended ports answer.
- **Policy tests** in CI for security groups and NetworkPolicies (chapters 24 and 39).
- **Cloud security posture management** tools for misconfigurations.
- **Penetration tests** for important systems, with clear rules of engagement.

## 11. Designing network security (for senior engineers)

| Topic | Guidance |
|---|---|
| Identity first | Treat network controls as a second layer behind strong identity and authorization |
| Standard patterns | Landing zones with public, private, and isolated subnets, private endpoints, central egress, and logging by default (chapter 18) |
| Ownership | Platform teams own shared network controls; application teams own their service-level rules through reviewed code |
| Exceptions | Time-limited, approved, and tracked; reviewed regularly |
| Egress strategy | Visibility everywhere, allow-lists for sensitive environments, fixed egress IPs for partners |
| Edge protection | CDN, WAF, and DDoS protection for all public endpoints, with origin cloaking |
| Zero trust roadmap | Inventory, identity-aware access per application, removal of broad VPN access, service identity with mTLS |
| Evidence | Flow logs, rule reviews, and scan results as compliance evidence (chapter 58) |

## 12. Troubleshooting guide

| Symptom | Likely cause | Fix |
|---|---|---|
| Connection times out (no response) | A firewall or security group silently drops the traffic; routing problem | Check rules in both directions, route tables, NACLs; flow logs show rejected flows |
| Connection refused | Traffic arrives but nothing listens on that port | Check the service and port; firewalls usually drop rather than refuse |
| Works from one subnet, not another | Rules reference specific CIDRs or groups | Use group references; check the source address actually seen |
| Private endpoint not used | DNS resolves to the public address | Private DNS zones linked to the network; check resolution from the client |
| Some users get 403 errors | WAF false positive | Find the rule in WAF logs by request ID; add a narrow exception |
| Traffic spike with high cost | DDoS or abusive bots, or a retry storm | Identify sources and patterns; rate limits and WAF rules; engage the provider |
| Outbound calls fail after adding egress control | Destination not on the allow-list; DNS blocked | Use flow and DNS logs to find needed destinations; add them deliberately |
| Asymmetric routing through a firewall breaks connections | Return traffic takes another path that bypasses the stateful firewall | Symmetric routing design; check route tables |
| A subdomain shows content you do not own | Dangling DNS record taken over | Remove the record; scan for others; review the deletion process |

## 13. Practice labs

### Lab 1: firewall rule review (basic)

Run the audit script in section 3. Export the security groups of a test account (or your Terraform) into the same format, run it, and fix or justify each finding.

### Lab 2: three-tier security groups (basic)

Apply the Terraform from section 2 in a test account with a load balancer, an application instance, and a database. Confirm the database is reachable only from the application tier and the application only from the load balancer, using connection tests from each tier.

### Lab 3: replace SSH with session access (intermediate)

Remove inbound SSH from a test instance and set up session-based access (Session Manager, IAP TCP forwarding, or Azure Bastion). Confirm you can still administer it and that sessions appear in audit logs.

### Lab 4: egress allow-list (intermediate)

Route a test workload's outbound traffic through an egress proxy or firewall with an allow-list (for example only your package registry and one partner API). Watch what breaks, use logs to complete the list, and verify that other destinations are blocked.

### Lab 5: WAF tuning (intermediate)

Put a WAF (a cloud WAF in count mode, or ModSecurity or Coraza with the OWASP CRS in front of a test app) in detection mode, send normal traffic and simple attack payloads to your own test app, and tune one false positive with a narrow exception before switching to blocking.

### Lab 6: dangling DNS (advanced)

In a test domain, create a CNAME to a test cloud resource, delete the resource, and write a script that finds CNAME records whose targets no longer resolve or return provider "not found" responses. Add it to a scheduled job.

### Lab 7: DDoS runbook (advanced)

Write a DDoS runbook for a public API: detection signals, the decision tree for attack versus legitimate spike, provider contacts, rules to enable in stages, shedding priorities, cost guardrails, and communication. Test the rate-limit part against your own test endpoint.

### Lab 8: zero trust roadmap (senior)

For an organization with a VPN to a flat internal network, write a two-year zero trust roadmap: application inventory, identity and device foundations, identity-aware access per application, service identity, segmentation, VPN retirement criteria, and measures of progress.

## 14. Interview questions

<details><summary><b>1. (Basic) What is the difference between a security group and a network ACL?</b></summary>

Security groups are stateful firewalls attached to instances or interfaces: return traffic is allowed automatically, and they can reference other groups. Network ACLs are stateless subnet-level filters that need rules for both directions and are evaluated in order. Most designs rely on security groups, with ACLs as coarse guardrails.

</details>

<details><summary><b>2. (Basic) What is zero trust?</b></summary>

A model where network location grants no trust: every request is authenticated, authorized against policy, encrypted, and limited to least privilege, with continuous evaluation and an assume-breach mindset. It applies to users, devices, and workloads.

</details>

<details><summary><b>3. (Intermediate) Why control egress traffic?</b></summary>

To limit what a compromised workload can do: download tools, contact attackers, or exfiltrate data. Default-deny outbound with allow-lists, DNS monitoring, and flow logs make attacks harder and easier to detect.

</details>

<details><summary><b>4. (Intermediate) What is a subdomain takeover?</b></summary>

A DNS record (often a CNAME) still points to a cloud resource that was deleted; an attacker creates a resource with the same name and serves content on your subdomain. Prevent it by deleting records with resources and scanning for dangling records.

</details>

<details><summary><b>5. (Intermediate) How do you roll out a WAF without blocking real users?</b></summary>

Run it in detection mode first, study would-be blocks, tune false positives with narrow exceptions, switch to blocking gradually while monitoring 403 rates, log decisions with request IDs, and manage rules as reviewed code.

</details>

<details><summary><b>6. (Advanced) How do you defend against an application-layer DDoS attack?</b></summary>

Absorb at the edge (CDN, anycast, provider protection), make expensive endpoints cheap or protected (caching, authentication before work, rate limits), use WAF rules and bot challenges, shed non-critical work, autoscale with maximums and cost alerts, and keep origins reachable only through the edge.

</details>

<details><summary><b>7. (Advanced) How would you replace a VPN with zero trust access?</b></summary>

Inventory applications and who uses them, establish strong identity and device posture signals, put each application behind an identity-aware proxy with per-application policies, migrate users application by application, monitor, and finally remove broad network access.

</details>

<details><summary><b>8. (Senior) How do you keep firewall rules under control in a large organization?</b></summary>

Rules as reviewed code with owners, descriptions, and expiry dates; policy checks in CI; group references instead of IP ranges; regular reviews using flow logs; automated expiry of temporary rules; and an exception process with approvals and tracking.

</details>

## 15. Cheat sheet

| Topic | Remember |
|---|---|
| Principles | Defense in depth, default deny, identity over location, assume breach |
| Segmentation | Accounts → networks → subnets → security groups → NetworkPolicy/mesh |
| Rules | As code, owner, description, expiry; no world-open admin or database ports |
| Admin access | Session services with identity and audit, not inbound SSH/RDP |
| Private access | Private endpoints + private DNS |
| Egress | Default deny, allow-lists, DNS firewall, logs |
| Zero trust | Verify explicitly, least privilege, assume breach, continuous evaluation |
| DNS | Registrar lock, DNSSEC, CAA, delete dangling records |
| WAF | Count → tune → block; safety net, not a fix |
| DDoS | Edge absorption, hidden origins, rate limits, runbook, cost limits |

| Command | Purpose |
|---|---|
| `nc -vz HOST PORT` | Is a port reachable? (timeout = dropped, refused = no listener) |
| `nmap -Pn -p 22,443,5432 HOST` | Authorized external check of open ports |
| `dig CAA example.com` | Which CAs may issue certificates |
| `dig +dnssec example.com` | DNSSEC signatures present? |

## References

- [NIST SP 800-207: Zero Trust Architecture](https://csrc.nist.gov/pubs/sp/800/207/final)
- [CISA Zero Trust Maturity Model](https://www.cisa.gov/zero-trust-maturity-model)
- [Google: BeyondCorp](https://cloud.google.com/beyondcorp)
- [OWASP Core Rule Set](https://coreruleset.org/docs/)
- [AWS security groups](https://docs.aws.amazon.com/vpc/latest/userguide/vpc-security-groups.html)
- [Azure network security groups](https://learn.microsoft.com/en-us/azure/virtual-network/network-security-groups-overview)
- [Google Cloud firewall policies](https://docs.cloud.google.com/firewall/docs/firewall-policies-overview)
- [AWS Shield](https://docs.aws.amazon.com/waf/latest/developerguide/shield-chapter.html)
- [Google Cloud Armor](https://docs.cloud.google.com/armor/docs/cloud-armor-overview)
- [RFC 8659: DNS Certification Authority Authorization (CAA)](https://www.rfc-editor.org/rfc/rfc8659)

---

[Index](../../README.md) · [← 55 Load balancers and proxies](../55-load-balancers-proxies/README.md) · [57 Security operations →](../57-security-operations-incident-response/README.md)

*Last reviewed 2026-12-04. Version-specific details: see [current guidance](../../about/CURRENT-STATUS.md).*
