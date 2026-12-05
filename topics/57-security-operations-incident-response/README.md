# 57 · Security operations, detection engineering, and security incident response

[Index](../../README.md) · [← 56 Network security](../56-network-security-zero-trust/README.md) · [58 Compliance →](../58-compliance-audit-evidence/README.md)

> **In short:** Security operations finds attacks and weaknesses early and responds to security incidents in a controlled way. This chapter covers what security operations is and how it relates to reliability incident response, security logging, detection engineering with detections as code, vulnerability prioritization, the security incident lifecycle, cloud credential and Kubernetes compromise playbooks, evidence and forensics basics, notification duties, exercises, metrics, and how platform, DevOps, and SRE teams work with security teams.

**Before you start:** Incident response (chapter 29), IAM and secrets (chapter 22), and logging (chapter 27). Supply chain security (chapter 23) for section 4.  
**Related topics:** [22 IAM and secrets](../22-iam-secrets/README.md) · [23 Supply-chain security](../23-devsecops-supply-chain/README.md) · [24 Policy and governance](../24-policy-security-governance/README.md) · [27 Logging, tracing, profiling](../27-logging-tracing-profiling/README.md) · [29 Incidents and on-call](../29-incidents-oncall/README.md) · [52 Kubernetes security](../52-kubernetes-security-multitenancy/README.md) · [56 Network security](../56-network-security-zero-trust/README.md) · [58 Compliance](../58-compliance-audit-evidence/README.md) · [60 PKI and secrets platforms](../60-pki-certificates-secrets-platforms/README.md)

**Who needs this chapter:**

| Role | Priority | What to focus on |
|---|---|---|
| DevOps engineer | Useful | Detection-friendly pipelines and logs |
| SRE | Useful | Security incidents alongside reliability incidents |
| Platform engineer | Useful | Security telemetry from the platform |

## Contents

- [1. What security operations is](#1-what-security-operations-is)
- [2. Security logging](#2-security-logging)
- [3. Detection engineering](#3-detection-engineering)
- [4. Vulnerability management and prioritization](#4-vulnerability-management-and-prioritization)
- [5. The security incident lifecycle](#5-the-security-incident-lifecycle)
- [6. Playbooks for common cloud incidents](#6-playbooks-for-common-cloud-incidents)
- [7. Evidence and forensics basics](#7-evidence-and-forensics-basics)
- [8. Notification duties](#8-notification-duties)
- [9. Exercises](#9-exercises)
- [10. Metrics](#10-metrics)
- [11. Working together: security, SRE, platform, and DevOps](#11-working-together-security-sre-platform-and-devops)
- [12. Building security operations capability (for senior engineers)](#12-building-security-operations-capability-for-senior-engineers)
- [13. Troubleshooting guide](#13-troubleshooting-guide)
- [14. Practice labs](#14-practice-labs)
- [15. Interview questions](#15-interview-questions)
- [16. Cheat sheet](#16-cheat-sheet)
- [References](#references)

---

**How to read this chapter.** Section 1 explains security operations. Sections 2–3 cover logging and detection engineering. Section 4 covers vulnerability prioritization. Sections 5–8 cover incident response, playbooks, evidence, and notifications. Sections 9–11 cover exercises, metrics, and collaboration. Section 12 is for senior engineers. Sections 13–16 are for practice.

## 1. What security operations is

**Security operations** (often run by a security operations center, SOC) monitors for threats, investigates alerts, responds to incidents, and manages vulnerabilities. For DevOps, SRE, and platform engineers, it matters because:

- Your systems produce the **logs** that detections depend on.
- Your pipelines, clusters, and cloud accounts are **attack targets**.
- You are often the people who **contain and recover** during a security incident.

### Security incidents versus reliability incidents

| Aspect | Reliability incident (chapter 29) | Security incident |
|---|---|---|
| Cause | Failures, bugs, overload | An adversary (or an accidental exposure) |
| Adversary adapts | No | Yes: attackers react to your actions |
| Communication | Open, broad | **Need-to-know**; possibly out-of-band if systems are compromised |
| Evidence | Helpful for learning | **Must be preserved**, sometimes for legal use |
| Priority | Restore service fast | Contain, understand scope, eradicate, then restore; sometimes stay quiet while scoping |
| External duties | Status page, customers | Possibly regulators, law enforcement, customers within legal deadlines (section 8) |

The structure is the same (roles, severity, timeline, postmortem), so share the tooling and practice, but follow the security-specific rules.

## 2. Security logging

Detections and investigations need the right logs, kept safely, for long enough.

| Source | What it shows |
|---|---|
| Identity provider logs | Sign-ins, MFA, risky sessions, password resets, admin changes |
| Cloud control plane audit logs (AWS CloudTrail, Azure activity and Entra logs, Google Cloud Audit Logs) | Who changed what in cloud accounts, including IAM |
| Kubernetes audit logs | API actions: exec into pods, Secret reads, RBAC changes (chapter 52) |
| Source control and CI/CD audit logs | Repository settings, branch protection changes, workflow runs, secret access (chapter 13) |
| Secrets manager and KMS logs | Who read which secret or used which key |
| Network flow and DNS logs | Connections and lookups, including exfiltration patterns (chapter 56) |
| Endpoint and runtime detection (EDR, Falco, Tetragon) | Processes, files, system calls on hosts and containers |
| Application security events | Logins, failed authorization, privilege changes, admin actions, data exports |
| WAF, load balancer, and CDN logs | Attacks against public endpoints |

| Practice | Why |
|---|---|
| Central collection in a security log platform (SIEM) | Correlate across sources |
| Store in a **separate account** with write-once retention | Attackers often delete logs first |
| Synchronized time (NTP) and UTC timestamps | Timelines across systems |
| Retention long enough for investigations | Attacks are often discovered weeks or months later; check legal requirements |
| Structured, consistent fields (user, source IP, resource, action, result) | Detections work across sources (chapter 27) |
| Privacy controls | Security logs contain personal data: access control, minimization, retention limits |
| Alert on logging gaps | A silent source may be broken, or disabled by an attacker |

## 3. Detection engineering

**What it is.** Treating detections like software: written as code, tested, reviewed, versioned, tuned, and measured.

### A detection lifecycle

1. **Hypothesis:** what attacker behavior to catch, often mapped to a **MITRE ATT&CK** technique.
2. **Data:** which logs show it; confirm they are collected.
3. **Rule:** the query or code.
4. **Tests:** sample malicious and benign events; the rule must fire on one and stay quiet on the other.
5. **Triage guide:** what the analyst checks when it fires, and the response.
6. **Deploy and tune:** measure precision; adjust without losing the true positives.
7. **Review:** retire or update rules as systems and attacks change.

### Sigma: a shared rule format

```yaml
title: CloudTrail logging stopped or deleted
id: 0b2f6d1e-6f5a-4c6a-9a4e-5f1c2d3b4a50
status: stable
description: Detects attempts to disable audit logging, a common step before or during an attack
logsource:
  product: aws
  service: cloudtrail
detection:
  selection:
    eventSource: cloudtrail.amazonaws.com
    eventName:
      - StopLogging
      - DeleteTrail
      - UpdateTrail
  condition: selection
falsepositives:
  - Planned logging changes made through reviewed infrastructure as code
level: high
tags:
  - attack.defense-evasion
  - attack.t1562.008
```

Sigma rules can be converted to the query languages of many SIEMs.

### Detections as code with tests

```python
"""Detections as code: a few cloud audit-log detections with tests, on synthetic events.

Event fields loosely follow AWS CloudTrail (eventName, userIdentity, sourceIPAddress).
Each detection is a small function that can be unit-tested like any other code.
"""
from datetime import datetime, timedelta

EVENTS = [
    {"time": "2026-12-04T08:00:00Z", "eventName": "ConsoleLogin", "user": "alice", "mfa": True, "country": "DE"},
    {"time": "2026-12-04T08:20:00Z", "eventName": "ConsoleLogin", "user": "bob", "mfa": False, "country": "DE"},
    {"time": "2026-12-04T08:35:00Z", "eventName": "ConsoleLogin", "user": "alice", "mfa": True, "country": "BR"},
    {"time": "2026-12-04T09:00:00Z", "eventName": "CreateUser", "user": "ci-deployer", "target": "backup-svc"},
    {"time": "2026-12-04T09:01:30Z", "eventName": "AttachUserPolicy", "user": "ci-deployer",
     "target": "backup-svc", "policy": "arn:aws:iam::aws:policy/AdministratorAccess"},
    {"time": "2026-12-04T09:02:00Z", "eventName": "CreateAccessKey", "user": "ci-deployer", "target": "backup-svc"},
    {"time": "2026-12-04T09:05:00Z", "eventName": "StopLogging", "user": "ci-deployer"},
]


def ts(event):
    return datetime.fromisoformat(event["time"].replace("Z", "+00:00"))


def console_login_without_mfa(events):
    return [f"{e['user']} signed in to the console without MFA"
            for e in events if e["eventName"] == "ConsoleLogin" and not e.get("mfa")]


def impossible_travel(events, window=timedelta(hours=2)):
    logins = sorted((e for e in events if e["eventName"] == "ConsoleLogin"), key=ts)
    alerts = []
    for a in logins:
        for b in logins:
            if a["user"] == b["user"] and a["country"] != b["country"] and timedelta(0) < ts(b) - ts(a) <= window:
                alerts.append(f"{a['user']} signed in from {a['country']} and {b['country']} "
                              f"{int((ts(b) - ts(a)).total_seconds() // 60)} minutes apart")
    return alerts


def new_admin_user_with_keys(events, window=timedelta(minutes=10)):
    """A principal creates a user, makes it admin, and gives it keys: a classic persistence pattern."""
    alerts = []
    for created in (e for e in events if e["eventName"] == "CreateUser"):
        related = [e for e in events if e.get("target") == created["target"]
                   and timedelta(0) <= ts(e) - ts(created) <= window]
        admin = any(e["eventName"] == "AttachUserPolicy" and e["policy"].endswith("/AdministratorAccess")
                    for e in related)
        keys = any(e["eventName"] == "CreateAccessKey" for e in related)
        if admin and keys:
            alerts.append(f"{created['user']} created admin user {created['target']} with access keys")
    return alerts


def audit_logging_disabled(events):
    return [f"{e['user']} called {e['eventName']}" for e in events
            if e["eventName"] in {"StopLogging", "DeleteTrail"}]


DETECTIONS = [console_login_without_mfa, impossible_travel, new_admin_user_with_keys, audit_logging_disabled]

# Tests: each detection fires on the bad pattern and stays quiet on normal activity.
assert console_login_without_mfa(EVENTS) == ["bob signed in to the console without MFA"]
assert len(impossible_travel(EVENTS)) == 1
assert new_admin_user_with_keys(EVENTS[:4]) == []          # no admin policy yet: no alert
assert audit_logging_disabled(EVENTS[:6]) == []

for detection in DETECTIONS:
    for alert in detection(EVENTS):
        print(f"[{detection.__name__}] {alert}")
```

The four alerts tell a story: a sign-in without MFA, "impossible travel" for another user, and then a CI identity creating an administrator with access keys and switching off audit logging. That is the pattern of a stolen pipeline credential being used for persistence and cover-up. **Correlating detections into one incident** is what turns alerts into understanding.

### Good detections

| Quality | Practice |
|---|---|
| High precision | Few false positives; otherwise analysts start ignoring them (chapter 26 has the same lesson for alerts) |
| Context in the alert | Who, what, where, related events, and links to the triage guide |
| Tested continuously | Replay test events or run attack simulations (for example Atomic Red Team) to confirm rules still fire |
| Coverage tracked | Map rules to ATT&CK techniques relevant to your environment; know the gaps |
| Automation with care | Enrichment and ticket creation are safe to automate; containment actions need guardrails (chapter 41) |

## 4. Vulnerability management and prioritization

Scanners report thousands of findings (chapter 23). Fixing them by CVSS score alone wastes effort on vulnerabilities nobody exploits while exploited ones wait.

| Signal | Meaning |
|---|---|
| CVSS | How severe the vulnerability could be |
| EPSS (from FIRST) | Estimated probability that it will be exploited in the next 30 days |
| CISA KEV catalog | Known to be exploited in the wild right now |
| Exposure | Internet-facing, internal, or not reachable |
| Asset criticality | Tier of the system and the data it holds |

```python
"""Prioritize vulnerability findings by real-world risk, not by CVSS score alone.

Inputs per finding: CVSS base score (severity), EPSS (estimated probability of exploitation
in the next 30 days, from FIRST), whether it is in CISA's Known Exploited Vulnerabilities
(KEV) catalog, whether the asset is internet-exposed, and the asset's tier.
All findings and values below are invented for practice.
"""
FINDINGS = [
    # id, cvss, epss, known_exploited, internet_exposed, tier
    ("VULN-A in edge proxy",        7.5, 0.62, True,  True,  1),
    ("VULN-B in internal batch",    9.8, 0.01, False, False, 3),
    ("VULN-C in public API library", 8.1, 0.35, False, True,  1),
    ("VULN-D in build agent image", 6.5, 0.70, True,  False, 2),
    ("VULN-E in admin dashboard",   9.1, 0.05, False, True,  2),
]


def priority(cvss, epss, known_exploited, exposed, tier):
    if known_exploited and exposed:
        return "P1: fix within 2 days"
    if known_exploited or (epss >= 0.3 and exposed):
        return "P2: fix within 7 days"
    if cvss >= 9 and (exposed or tier == 1):
        return "P2: fix within 7 days"
    if cvss >= 7:
        return "P3: fix within 30 days"
    return "P4: next regular update"


ranked = sorted(FINDINGS, key=lambda f: (priority(*f[1:]), -f[2]))
for name, cvss, epss, kev, exposed, tier in ranked:
    print(f"{priority(cvss, epss, kev, exposed, tier):<24} {name:<30} CVSS {cvss:<4} EPSS {epss:.2f}"
          f"{'  KEV' if kev else ''}{'  internet' if exposed else ''}")
```

The finding with the highest CVSS score (9.8, internal and unlikely to be exploited) ranks last, while a 7.5 that is known to be exploited on an internet-facing proxy ranks first. Adjust the thresholds and deadlines to your risk appetite, write them down as policy, and track exceptions with expiry dates.

## 5. The security incident lifecycle

NIST SP 800-61 (revision 3, 2025) frames incident response within the Cybersecurity Framework 2.0 functions; the classic phases remain a practical guide:

| Phase | Key activities |
|---|---|
| Preparation | Playbooks, contacts (legal, provider support, external responders), log coverage, tooling, access for responders, exercises |
| Detection and analysis | Triage alerts, confirm an incident, determine scope and severity, start the timeline |
| Containment | Stop the damage: revoke credentials, isolate hosts or pods, block indicators, without destroying evidence |
| Eradication | Remove the attacker's access and persistence: backdoors, rogue identities, malicious workloads; fix the entry point |
| Recovery | Rebuild from known-good sources, restore data, monitor closely for return |
| Post-incident | Blameless review, detection and control improvements, evidence retention, notifications completed |

### Roles

| Role | Responsibility |
|---|---|
| Incident commander | Coordinates, decides, keeps the timeline |
| Security lead or investigator | Analysis, scoping, forensics |
| Platform or service owners | Containment and recovery actions in their systems |
| Legal and privacy | Notification duties, privilege, evidence handling |
| Communications | Internal and external messages, coordinated with legal |
| Scribe | Timestamped record of actions and findings |

**Confidentiality:** use a private incident channel with need-to-know membership; if collaboration tools or email may be compromised, switch to an out-of-band channel prepared in advance.

### Containment choices and trade-offs

| Action | Benefit | Risk |
|---|---|---|
| Revoke or rotate credentials | Cuts the attacker's access | Breaks systems using them; the attacker may have other footholds and notice |
| Isolate a host or pod (quarantine security group, NetworkPolicy, cordon) | Stops spread while keeping evidence | Service impact |
| Block IPs or domains | Quick | Attackers change infrastructure easily |
| Shut down systems | Stops activity | Destroys volatile evidence; service outage |

Decide quickly but deliberately; **scope before eradicating** where possible, so you remove every foothold at once instead of tipping off the attacker one step at a time.

## 6. Playbooks for common cloud incidents

### Leaked cloud credentials

1. **Identify** the credential (access key, token, service account key) and its owner and permissions.
2. **Check activity** in audit logs since the earliest possible exposure: what did it call, from where?
3. **Contain:** disable or delete the key; revoke active sessions; for workload identity, remove the trust.
4. **Look for persistence:** new users, access keys, roles, changed trust policies, new functions or instances (crypto mining is common), changed logging settings.
5. **Eradicate** everything the attacker created; **rotate** other secrets the credential could read.
6. **Fix the cause** (secret in a repository, overly broad permissions, missing MFA) and add a detection.

The repository's [credential exposure runbook](../../runbooks/credential-exposure.md) has the step-by-step version, and the [incident response runbook](../../runbooks/incident-response.md) covers coordination.

### Compromised Kubernetes workload

1. Preserve evidence: pod spec, logs, events, the node it ran on (snapshot), and audit logs (chapter 52).
2. Isolate: a deny-all NetworkPolicy for the pod's labels, cordon the node, remove the pod from Services without deleting it if analysis is needed.
3. Check the service account's permissions and audit log usage; check for new workloads, RBAC changes, and secrets read.
4. Rotate secrets the workload could access; rebuild the node; redeploy from a patched, verified image.
5. Close the entry point (vulnerable dependency, exposed dashboard) and add detections.

### Compromised CI/CD pipeline

Treat as critical: the pipeline can deploy to production and holds credentials. Freeze deployments, review recent pipeline changes and runs, rotate all pipeline credentials, verify artifacts by digest and provenance against trusted builds (chapter 23), and redeploy known-good versions.

## 7. Evidence and forensics basics

| Practice | Why |
|---|---|
| Collect volatile data first when it matters (memory, running processes, connections) | Lost on reboot or termination |
| Snapshot disks and volumes before rebuilding | Analysis later without keeping the compromised system running |
| Export and protect relevant logs | Retention may expire; attackers may delete them |
| Hash evidence and record who handled it (chain of custody) | Integrity for legal or regulatory use |
| Use UTC and note clock offsets | Accurate timelines |
| Work on copies | Preserve the originals |
| Involve legal early | Privilege, holds, and law enforcement decisions |

Cloud and container environments help: snapshots are quick, infrastructure can be rebuilt from code, and immutable images make "known good" clear. They also hurt: ephemeral containers and autoscaled instances disappear, so collect evidence centrally and continuously.

## 8. Notification duties

Many laws and contracts set deadlines for reporting incidents. Examples (check with legal for your situation):

| Regime | Example duty |
|---|---|
| EU GDPR | Notify the supervisory authority of a personal data breach within 72 hours of becoming aware, where required |
| EU NIS2 | Early warning to authorities within 24 hours of a significant incident, notification within 72 hours, final report within a month |
| EU Cyber Resilience Act | Since September 2026, manufacturers of products with digital elements report actively exploited vulnerabilities and severe incidents, with an early warning within 24 hours |
| US SEC rules for public companies | Disclose material cybersecurity incidents within four business days of determining materiality |
| Contracts and customers | Notification clauses in customer and partner agreements |

The practical lesson: **the clock starts early**, so incident response must quickly involve legal and privacy owners and keep an accurate timeline of when the organization became aware.

## 9. Exercises

| Exercise | What it tests |
|---|---|
| Tabletop | Decisions, roles, communication, legal steps, by walking through a scenario |
| Purple team | Attackers (red) and defenders (blue) work together: run a technique, check detection and response, improve |
| Attack simulation | Automated tests of detections (for example Atomic Red Team) |
| Recovery exercises | Rebuild from known-good sources; restore from isolated backups (chapter 47) |

Run scenarios relevant to your environment: leaked CI credentials, ransomware in a data center, a compromised Kubernetes pod, a malicious dependency, an insider exporting data.

## 10. Metrics

| Metric | Meaning |
|---|---|
| Mean time to detect | From compromise (or first malicious action) to detection |
| Mean time to contain | From detection to containment |
| Detection coverage | Relevant ATT&CK techniques with tested detections |
| Alert precision | Share of alerts that were true positives |
| Vulnerability remediation within policy | Especially for KEV and internet-exposed findings |
| Log source health | Sources collecting and arriving on time |
| Exercise findings closed | Improvements actually delivered |

## 11. Working together: security, SRE, platform, and DevOps

| Shared area | How |
|---|---|
| Logging pipelines | One pipeline with routing to observability and security stores (chapter 27) |
| Incident process | The same roles and tools, with security-specific playbooks and confidentiality |
| Paved roads | Secure defaults in templates: identity, logging, scanning, policies (chapter 34) |
| On-call | Clear escalation between SRE and security on-call, with joint exercises |
| Change data | Deployment and configuration change events available to security investigations |
| Automation | Security automation follows the same review, testing, and guardrails as other automation |

## 12. Building security operations capability (for senior engineers)

| Topic | Guidance |
|---|---|
| Build, buy, or partner | In-house SOC, managed detection and response (MDR), or a hybrid; engineering teams still own logs, containment, and recovery |
| Detection strategy | Start with the highest-risk attack paths in your environment (identity, CI/CD, cloud control plane, internet-facing apps); detections as code with tests |
| Log economics | Security logs are large: tier storage, filter noise at the source, keep high-value sources longer (chapter 36) |
| Response readiness | Playbooks, responder access (break-glass), retainer with an incident response firm, legal contacts |
| Automation | Enrichment and routing automated; containment automated only for narrow, reversible, well-tested cases |
| Measurement | Detection and containment times, coverage, and vulnerability policy compliance reported to leadership |
| Culture | Blameless reviews and early reporting: people who report mistakes (a leaked key) quickly limit damage |

## 13. Troubleshooting guide

| Symptom | Likely cause | Fix |
|---|---|---|
| Analysts ignore alerts | Too many false positives | Tune, add context, retire low-value rules, measure precision |
| Investigation stalls for lack of logs | Sources not collected or retention too short | Logging requirements per system; retention by risk |
| Logs missing exactly when needed | Attacker or misconfiguration disabled logging | Separate log accounts, immutability, alerts on logging changes and gaps |
| Containment broke production | Credentials revoked without knowing dependencies | Credential inventory with owners; staged rotation playbooks |
| Attacker came back after cleanup | Persistence missed; entry point not fixed | Scope fully before eradication; check all persistence mechanisms; rebuild |
| Notification deadline nearly missed | Legal involved late; unclear awareness time | Early legal engagement in playbooks; accurate timeline |
| Vulnerability backlog never shrinks | Prioritized by CVSS only; no ownership | Risk-based prioritization; owners and deadlines; fix root causes such as base images |

## 14. Practice labs

### Lab 1: detections as code (basic)

Run the detection script in section 3. Add a detection for "access key used from a new country" and one for "security group opened SSH to the internet", each with a test that fires and a test that stays quiet.

### Lab 2: vulnerability prioritization (basic)

Run the prioritization script in section 4. Export real scanner results for one image or host, add EPSS values and KEV membership (both are published openly), and compare the risk-based order with the CVSS order.

### Lab 3: a Sigma rule (intermediate)

Write Sigma rules for two detections from Lab 1, convert them with the Sigma tooling into a query language you use (or review the output for one backend), and document false positives and triage steps.

### Lab 4: Kubernetes audit detections (intermediate)

With audit logging enabled in a kind cluster (chapter 52), perform an exec into a pod and create a ClusterRoleBinding to cluster-admin. Write detections for both and test them against the audit log.

### Lab 5: leaked key tabletop (intermediate)

Run a tabletop for "a cloud access key was pushed to a public repository two hours ago". Walk through the credential runbook, decide containment, list persistence checks, identify notification duties, and record gaps.

### Lab 6: purple team exercise (advanced)

In a test cloud account, simulate the attack chain from section 3 (create a user, attach an admin policy, create keys, stop logging) using a test identity. Confirm which detections fire, how fast, and what the triage would find. Clean up and record improvements.

### Lab 7: evidence collection (advanced)

For a test VM and a test pod, write and run the evidence collection steps: snapshots, logs export, process and connection lists, hashes, and a chain-of-custody record. Measure how long it takes.

### Lab 8: security operations plan (senior)

Write a plan for security operations for a 200-engineer organization: log sources and retention, detection priorities mapped to attack paths, SOC model (in-house or MDR), playbooks, notification process with legal, exercises, metrics, and the roles of platform and SRE teams.

## 15. Interview questions

<details><summary><b>1. (Basic) How is a security incident different from a reliability incident?</b></summary>

There is an adaptive adversary, so communication is need-to-know, evidence must be preserved, scoping comes before full eradication, and legal notification duties may apply. The coordination structure (roles, timeline, reviews) is similar.

</details>

<details><summary><b>2. (Basic) Which logs matter most for cloud security investigations?</b></summary>

Identity provider sign-ins, cloud control plane audit logs, Kubernetes audit logs, CI/CD and source control audit logs, secrets manager and KMS access, network flow and DNS logs, and application security events, stored centrally in a separate, write-once location.

</details>

<details><summary><b>3. (Intermediate) What is detection engineering?</b></summary>

Building detections like software: a hypothesis mapped to attacker behavior, verified data sources, rules as code, tests with malicious and benign samples, triage guides, deployment, tuning for precision, and regular review of coverage.

</details>

<details><summary><b>4. (Intermediate) Why not prioritize vulnerabilities by CVSS alone?</b></summary>

CVSS describes potential severity, not likelihood or exposure. Known exploitation (KEV), exploitation probability (EPSS), internet exposure, and asset criticality predict real risk much better, so a lower-CVSS exploited vulnerability on an exposed system should be fixed first.

</details>

<details><summary><b>5. (Intermediate) A cloud access key leaked. What do you do?</b></summary>

Identify the key and its permissions, review its activity in audit logs since exposure, disable it and revoke sessions, hunt for persistence (new users, keys, roles, trust changes, new workloads, logging changes), remove what the attacker created, rotate reachable secrets, fix the cause, and add detections.

</details>

<details><summary><b>6. (Advanced) How do you contain a compromised pod without destroying evidence?</b></summary>

Capture the pod spec, logs, events, and audit logs; isolate it with a deny-all NetworkPolicy and remove it from Services instead of deleting it; cordon and snapshot the node; then review its service account's actions, rotate reachable secrets, and rebuild from a verified image.

</details>

<details><summary><b>7. (Advanced) Why involve legal early in a security incident?</b></summary>

Notification deadlines (for example 72 hours under GDPR, 24-hour early warnings under NIS2 and the Cyber Resilience Act) start when the organization becomes aware, and evidence handling, privilege, and law enforcement decisions need legal guidance.

</details>

<details><summary><b>8. (Senior) How should platform and SRE teams support security operations?</b></summary>

Provide complete, centralized, tamper-resistant logs; secure defaults in paved roads; credential inventories with owners for safe rotation; shared incident tooling with security playbooks; joint exercises; and containment and recovery capabilities such as rebuilding from code and isolated backups.

</details>

## 16. Cheat sheet

| Topic | Remember |
|---|---|
| Logs | Identity, cloud audit, Kubernetes audit, CI/CD, secrets, network, runtime, app security events; separate write-once storage |
| Detections | Hypothesis → data → rule → tests → triage guide → tune → review; map to ATT&CK |
| Vulnerabilities | KEV + EPSS + exposure + criticality, then CVSS |
| Lifecycle | Prepare → detect and analyze → contain → eradicate → recover → review |
| Containment | Scope first where possible; preserve evidence; know the trade-offs |
| Leaked credentials | Disable, review activity, hunt persistence, rotate, fix cause, detect |
| Evidence | Volatile first, snapshots, protected logs, hashes, chain of custody, UTC |
| Notifications | Clocks start at awareness; involve legal early |

## References

- [NIST SP 800-61 Rev. 3: incident response recommendations](https://csrc.nist.gov/pubs/sp/800/61/r3/final)
- [NIST Cybersecurity Framework 2.0](https://www.nist.gov/cyberframework)
- [MITRE ATT&CK](https://attack.mitre.org/)
- [Sigma detection format](https://sigmahq.io/docs/)
- [FIRST: Exploit Prediction Scoring System (EPSS)](https://www.first.org/epss/)
- [CISA Known Exploited Vulnerabilities catalog](https://www.cisa.gov/known-exploited-vulnerabilities-catalog)
- [Atomic Red Team](https://github.com/redcanaryco/atomic-red-team)
- [AWS security incident response guide](https://docs.aws.amazon.com/security-ir/latest/userguide/security-incident-response-guide.html)

---

[Index](../../README.md) · [← 56 Network security](../56-network-security-zero-trust/README.md) · [58 Compliance →](../58-compliance-audit-evidence/README.md)

*Last reviewed 2026-12-04. Version-specific details: see [current guidance](../../about/CURRENT-STATUS.md).*
