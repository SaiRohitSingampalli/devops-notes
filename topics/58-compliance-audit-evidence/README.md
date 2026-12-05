# 58 · Compliance engineering and audit evidence

[Index](../../README.md) · [← 57 Security operations](../57-security-operations-incident-response/README.md) · [59 Linux performance →](../59-linux-performance-tuning/README.md)

> **In short:** Compliance means meeting legal, regulatory, contractual, and standard requirements and being able to prove it; for engineering teams, it is mostly about building controls into systems and producing evidence automatically. This chapter covers the common frameworks, controls and how to map them, change management that satisfies auditors without slowing delivery, access reviews, policy as code and continuous control monitoring, automated evidence collection, privacy engineering, the audit process, supplier and software supply chain obligations, and running compliance as an engineering capability.

**Before you start:** CI/CD (chapter 13), IAM (chapter 22), and policy as code (chapter 24).  
**Related topics:** [13 GitLab CI and Jenkins](../13-gitlab-jenkins/README.md) · [14 Release engineering](../14-release-engineering/README.md) · [22 IAM and secrets](../22-iam-secrets/README.md) · [23 Supply-chain security](../23-devsecops-supply-chain/README.md) · [24 Policy and governance](../24-policy-security-governance/README.md) · [29 Incidents and on-call](../29-incidents-oncall/README.md) · [47 Storage and backup](../47-storage-backup/README.md) · [52 Kubernetes security](../52-kubernetes-security-multitenancy/README.md) · [56 Network security](../56-network-security-zero-trust/README.md) · [57 Security operations](../57-security-operations-incident-response/README.md)

**Who needs this chapter:**

| Role | Priority | What to focus on |
|---|---|---|
| DevOps engineer | Useful | Producing audit evidence from pipelines |
| SRE | Optional | Change and incident evidence |
| Platform engineer | Useful | Automated evidence from the platform |

## Contents

- [1. What compliance is, and why engineers are involved](#1-what-compliance-is-and-why-engineers-are-involved)
- [2. Common frameworks](#2-common-frameworks)
- [3. Controls](#3-controls)
- [4. Change management that auditors and engineers can both accept](#4-change-management-that-auditors-and-engineers-can-both-accept)
- [5. Access control and reviews](#5-access-control-and-reviews)
- [6. Policy as code and continuous control monitoring](#6-policy-as-code-and-continuous-control-monitoring)
- [7. Automating evidence collection](#7-automating-evidence-collection)
- [8. Privacy engineering](#8-privacy-engineering)
- [9. The audit process](#9-the-audit-process)
- [10. Suppliers and the software supply chain](#10-suppliers-and-the-software-supply-chain)
- [11. Running compliance as engineering (for senior engineers)](#11-running-compliance-as-engineering-for-senior-engineers)
- [12. Troubleshooting guide](#12-troubleshooting-guide)
- [13. Practice labs](#13-practice-labs)
- [14. Interview questions](#14-interview-questions)
- [15. Cheat sheet](#15-cheat-sheet)
- [References](#references)

---

**How to read this chapter.** Sections 1–2 explain compliance and frameworks. Sections 3–5 cover controls, change management, and access. Sections 6–7 cover policy as code and evidence automation. Sections 8–10 cover privacy, audits, and suppliers. Section 11 is for senior engineers. Sections 12–15 are for practice.

## 1. What compliance is, and why engineers are involved

**Compliance** is meeting obligations (laws, regulations, contracts, and standards) and being able to **prove** it to auditors, customers, and regulators. In cloud-native organizations, most controls live in engineering systems: identity providers, pipelines, cloud accounts, clusters, logs, and backups. That makes engineers the people who implement controls and the source of most evidence.

| Approach | What it looks like |
|---|---|
| Audit scramble | Screenshots and spreadsheets collected once a year; controls drift between audits |
| **Continuous compliance** | Controls built into platforms and pipelines; evidence generated automatically all year; dashboards show control health |

**Compliance is not the same as security.** A compliant system can still be insecure, and frameworks set minimums. Good engineering aims at real risk reduction and gets compliance evidence as a by-product.

## 2. Common frameworks

| Framework | What it is | Typically applies to |
|---|---|---|
| SOC 2 | Attestation report against the AICPA Trust Services Criteria (security, plus optional availability, confidentiality, processing integrity, privacy). Type I: controls designed at a point in time; Type II: controls operated effectively over a period | Service providers selling to businesses, especially in North America |
| ISO/IEC 27001:2022 | Certification of an information security management system, with Annex A controls (93, in organizational, people, physical, and technological themes) | Organizations worldwide wanting a certified security program |
| PCI DSS v4 | Requirements for systems that store, process, or transmit payment card data | Anyone handling card data |
| HIPAA | US rules for protected health information | US healthcare providers and their business associates |
| GDPR | EU data protection law | Anyone processing personal data of people in the EU |
| NIS2 | EU cybersecurity requirements and incident reporting for essential and important entities | Many sectors in the EU |
| DORA (Digital Operational Resilience Act) | EU rules for ICT risk, resilience testing, incident reporting, and third-party risk, applying since January 2025 | EU financial entities and their critical ICT providers |
| EU Cyber Resilience Act | Security requirements, vulnerability handling, and reporting for products with digital elements; reporting duties since September 2026, most other obligations from December 2027 | Manufacturers of software and connected products sold in the EU |
| FedRAMP | US federal cloud security authorization | Cloud services sold to US federal agencies |

Many frameworks overlap heavily: access control, change management, logging, vulnerability management, backups, and incident response appear in almost all of them. A **common controls framework** maps each control once to every framework that requires it.

## 3. Controls

A **control** is something that reduces a risk and can be tested.

| Type | Purpose | Example |
|---|---|---|
| Preventive | Stop bad things from happening | Branch protection, admission policies, SCPs |
| Detective | Notice when they happen | Alerts on public buckets, audit log reviews |
| Corrective | Fix them | Automatic remediation of misconfigurations, restores |

| Element | Meaning |
|---|---|
| Control objective | What the control must achieve ("only authorized, reviewed changes reach production") |
| Implementation | How it is done in your systems (pull request reviews, protected branches, deployment pipeline) |
| Evidence | Proof it operated (pull request records, pipeline logs, deployment records) |
| Test | How auditors (or you) verify it (sample changes, check approvals and pipeline results) |
| Owner | Who keeps it working |

### Controls engineering teams usually own

| Area | Typical controls |
|---|---|
| Access management | SSO and MFA, least privilege, joiner-mover-leaver processes, periodic access reviews, privileged access management |
| Change management | Reviewed and tested changes, segregation of duties, emergency change process |
| Logging and monitoring | Audit logs collected, protected, retained, and reviewed; alerting |
| Vulnerability management | Scanning, prioritized remediation within deadlines, exceptions (chapter 57) |
| Backup and recovery | Backups, restore tests, DR exercises (chapters 30 and 47) |
| Encryption | At rest and in transit, key management (chapter 60) |
| Incident response | Documented process, exercises, notifications (chapters 29 and 57) |
| Asset inventory | Systems, data stores, and software components with owners |
| Secure development | Code review, dependency and secret scanning, security testing (chapter 23) |

### A control mapping as code

```yaml
# controls/change-management.yaml: one control, mapped to several frameworks
- id: CHG-01
  objective: Only reviewed, tested changes are deployed to production
  frameworks:
    soc2: ["CC8.1"]
    iso27001_2022: ["A.8.32", "A.8.25"]
    pci_dss_4: ["6.5.1", "6.5.2"]
  implementation:
    - Protected main branch requires one approval from someone other than the author
    - Required CI checks (tests, scans) must pass before merge
    - Production deploys only from the pipeline, by artifact digest
  automated_checks:
    - name: deployment-evidence-test
      runs: daily
      source: deploy records joined with pull request and CI data
  evidence:
    - Population of production deployments with linked approvals and checks (exported daily)
    - Branch protection settings export (weekly)
  owner: platform-team
  exceptions_process: Emergency change procedure with post-review within 2 business days
```

Keep framework references current with the versions you are audited against; requirement numbering changes between versions.

## 4. Change management that auditors and engineers can both accept

Traditional change management (a weekly change advisory board approving tickets) is slow and does not reliably reduce failures. DORA's research found that heavyweight external approvals such as change advisory boards slow delivery and are not linked to fewer change failures, while peer review with automated testing and monitoring works better. Modern delivery can satisfy the same **control objectives** better:

| Control objective | Modern implementation |
|---|---|
| Changes are authorized | Pull request approval by a qualified reviewer; ticket or issue linked |
| Segregation of duties | Author cannot approve their own change; protected branches; no direct pushes to production |
| Changes are tested | Required CI checks before merge (chapter 13) |
| Changes are traceable | Commit → pull request → pipeline run → artifact digest → deployment record |
| Production integrity | Only the pipeline deploys; humans have no standing write access (chapter 22) |
| Risky changes get more scrutiny | Risk-based rules: extra approvers for sensitive paths (CODEOWNERS), canary analysis (chapter 14) |
| Emergencies are handled | Break-glass path with logging and review afterward |

### Test the control on every change, not on a sample

```python
"""Test a change-management control automatically for every production deployment.

Control (example): "Every production change is reviewed and approved by someone other than
its author, passes required checks, deploys an identified artifact, and links to a ticket;
emergency changes are reviewed within 2 business days."
Records below are synthetic; in practice export them from Git hosting, CI, and the deploy tool.
"""
DEPLOYS = [
    {"id": "d-101", "commit": "4f2a9c1", "pr": 812, "author": "ana", "approvers": ["ben"], "checks": "passed",
     "artifact": "sha256:" + "1" * 64, "ticket": "CHG-2201", "emergency": False},
    {"id": "d-102", "commit": "77b0e3d", "pr": 815, "author": "ben", "approvers": ["ben"], "checks": "passed",
     "artifact": "sha256:" + "2" * 64, "ticket": "CHG-2204", "emergency": False},
    {"id": "d-103", "commit": "9c1d2e4", "pr": None, "author": "carl", "approvers": [], "checks": "skipped",
     "artifact": "sha256:" + "3" * 64, "ticket": "INC-77", "emergency": True, "post_review_days": 1},
    {"id": "d-104", "commit": "a1b2c3d", "pr": 820, "author": "dina", "approvers": ["eve"], "checks": "failed",
     "artifact": "latest", "ticket": "", "emergency": False},
    {"id": "d-105", "commit": "e5f6a7b", "pr": None, "author": "carl", "approvers": [], "checks": "skipped",
     "artifact": "sha256:" + "4" * 64, "ticket": "INC-79", "emergency": True, "post_review_days": 6},
]


def exceptions(d):
    if d["emergency"]:
        if d.get("post_review_days", 99) > 2:
            yield "emergency change not reviewed within 2 business days"
    else:
        if not any(a != d["author"] for a in d["approvers"]):
            yield "no approval from someone other than the author"
        if d["checks"] != "passed":
            yield f"required checks {d['checks']}"
    if not d["artifact"].startswith("sha256:"):
        yield f"artifact not identified by digest ({d['artifact']})"
    if not d["ticket"]:
        yield "no linked ticket"


population = len(DEPLOYS)
failed = {d["id"]: list(exceptions(d)) for d in DEPLOYS}
failed = {k: v for k, v in failed.items() if v}
print(f"population: {population} production deployments; exceptions: {len(failed)}")
for deploy_id, problems in failed.items():
    print(f"  {deploy_id}: " + "; ".join(problems))
print("Every deployment is tested, not a sample, and the result itself is evidence.")
```

The test finds a self-approved change, a deployment with failed checks, a mutable `latest` artifact and no ticket, and an emergency change reviewed too late. Run it daily, alert on exceptions, and keep the reports: **you find control failures in a day instead of at the audit**, and the reports are themselves evidence.

## 5. Access control and reviews

| Control | Engineering implementation | Evidence |
|---|---|---|
| Unique identities, SSO, MFA | Identity provider for every system, phishing-resistant MFA | IdP configuration exports, MFA enrollment reports |
| Least privilege | Groups and roles, no standing admin access, just-in-time elevation (chapter 22) | Role definitions as code, elevation logs |
| Joiner-mover-leaver | Access from HR-driven group membership; automatic removal on leaving | Provisioning logs, leaver deprovisioning times |
| Periodic access reviews | Owners confirm who has access to their systems each quarter | Review records with decisions and removals |
| Privileged and break-glass access | Separate accounts, alerting on use, post-use review | Alerts and reviews |
| Service accounts and keys | Inventory with owners, rotation, no unused keys | Key age reports (chapter 60) |

**Automate access reviews:** export current access from the identity provider and cloud and cluster RBAC, send each owner the list for their systems, record decisions, remove what is rejected, and keep the record. Highlight risky access (admins, unused accounts, external users) so reviews focus on what matters.

## 6. Policy as code and continuous control monitoring

| Layer | Preventive | Detective |
|---|---|---|
| Cloud organization | Service control policies, organization policies, Azure Policy deny | AWS Config rules, Azure Policy audit, Google Security Command Center findings |
| Infrastructure as code | Policy checks on plans in CI (Conftest, Checkov) (chapter 24) | Drift detection (chapter 16) |
| Kubernetes | Admission policies, Pod Security (chapter 52) | Policy reports and audits |
| Pipelines | Required checks, signed artifacts (chapter 23) | Deployment evidence tests (section 4) |
| Identity | Conditional access policies | Access review findings, sign-in anomaly alerts |

**Continuous control monitoring** turns these into a dashboard: each control's automated checks, current pass rate, open exceptions with owners and expiry, and trend over time. Tag each policy with the control IDs it supports, so a failed check shows which obligation is at risk.

## 7. Automating evidence collection

### What auditors look for

| Quality | Meaning |
|---|---|
| Population | The complete set (all changes in the period, all users with access), from which they sample |
| System-generated | Exports from the source system, not hand-made spreadsheets |
| Completeness and accuracy | Proof the export includes everything (queries, filters, and counts shown) |
| Timeliness | Evidence from the audit period, timestamped |
| Integrity | Evidence that cannot be quietly altered |

### An evidence pipeline

```mermaid
flowchart LR
  S[Sources: Git hosting, CI, deploy tool, IdP, cloud configs, ticketing, backup reports] --> C[Scheduled collectors]
  C --> N[Normalize + metadata: control ID, period, source, query, hash]
  N --> E[(Evidence store: versioned, write-once, access-controlled)]
  E --> D[Control dashboards and auditor exports]
```

| Practice | Why |
|---|---|
| Collect on a schedule, not at audit time | Evidence exists for the whole period, and gaps are noticed early |
| Store with metadata and hashes in write-once storage (chapter 47) | Integrity and traceability |
| Record the query or API call used | Auditors can judge completeness |
| Avoid screenshots where an export or API exists | Screenshots are hard to verify and to repeat |
| Give auditors read access to curated evidence, not production | Least privilege for auditors too |

Governance, risk, and compliance (GRC) platforms automate much of this with integrations; they still depend on your systems being configured well.

## 8. Privacy engineering

| Obligation | Engineering work |
|---|---|
| Know your personal data | Data inventory and classification, data flow maps (chapter 49) |
| Records of processing and impact assessments | Data protection impact assessments for risky processing, with engineering input |
| Data minimization | Collect and keep only what is needed; pseudonymize analytics |
| Retention and deletion | Retention schedules enforced by lifecycle rules and deletion jobs, including copies and backups (chapter 47) |
| Data subject requests | Tooling to find, export, and delete a person's data across systems within legal deadlines |
| Residency and transfers | Keep data in permitted regions, including logs and support tools (chapter 46) |
| Breach notification | Incident process with legal involvement and deadlines (chapter 57) |
| Privacy by design | Privacy review in design documents (chapter 35) |

## 9. The audit process

| Stage | What happens | Engineering role |
|---|---|---|
| Scoping | Decide which systems, locations, and processes are in scope | Provide architecture and data flows; reduce scope through isolation (for example tokenizing card data so fewer systems handle it) |
| Readiness | Gap assessment against the framework | Fix gaps; set up evidence collection |
| Fieldwork | Walkthroughs, evidence requests, sample testing | Demonstrate controls; provide system-generated evidence |
| Findings | Exceptions and deficiencies reported | Root cause, remediation plans with dates |
| Report or certificate | SOC 2 report, ISO certificate, compliance attestation | Remediation tracked to completion |
| Continuous operation | Controls keep running between audits | Monitoring and evidence pipelines |

**During walkthroughs:** answer what is asked, precisely; show the system rather than describing it; say "I will find out" instead of guessing; and record follow-up requests.

## 10. Suppliers and the software supply chain

| Topic | Practice |
|---|---|
| Vendor risk | Inventory of SaaS and service providers with data access; security reviews proportional to risk; contracts with security and notification clauses |
| Sub-processors | Know which providers process personal data on your behalf (GDPR) |
| Concentration risk | Critical dependencies on one provider; exit plans (DORA requires them for critical ICT providers in finance) |
| SBOMs | Software bills of materials for what you build and ship, generated in CI (chapter 23) |
| Vulnerability handling | Published process for receiving and fixing vulnerability reports; security advisories; CRA reporting for products sold in the EU |
| Support periods | Declared security support periods for products, with updates delivered |

## 11. Running compliance as engineering (for senior engineers)

| Topic | Guidance |
|---|---|
| Common controls | One control set mapped to all frameworks; implement once, evidence many times |
| Compliant by default | Platforms and templates implement controls (logging, encryption, backups, policies) so teams inherit them (chapter 34) |
| Automation first | Automated checks and evidence for every control that allows it; manual controls documented and scheduled |
| Exceptions and risk acceptance | Documented, approved by the right person, time-limited, tracked |
| Real risk over checkboxes | Use frameworks as a floor; invest according to threat models and incidents |
| Ownership | Every control has an engineering owner and a compliance partner |
| Cost | Scope reduction, shared evidence, and automation keep audit effort and cost down |
| Regulatory change | Monitor new obligations (incident reporting rules, AI rules, product security laws) and plan engineering work early |

## 12. Troubleshooting guide

| Symptom | Likely cause | Fix |
|---|---|---|
| Audit preparation takes months | Manual evidence collection at audit time | Scheduled, automated evidence pipelines |
| Sample tests fail for "missing approval" | Direct pushes, self-approvals, or emergency changes without follow-up | Branch protection, deployment-only-through-pipeline, emergency review tracking, daily control tests |
| Auditors reject evidence | Screenshots, incomplete populations, no timestamps | System exports with queries, counts, and timestamps |
| Access review findings every quarter | Manual provisioning, no leaver automation, stale service accounts | HR-driven groups, automatic deprovisioning, key inventory |
| Scope keeps growing | Sensitive data spread across many systems | Data minimization, tokenization, segmentation |
| Controls fine at audit, broken between audits | No continuous monitoring | Control dashboards, alerts on control failures |
| Exceptions pile up | No expiry or ownership | Time-limited exceptions with owners and reviews |

## 13. Practice labs

### Lab 1: control testing (basic)

Run the change evidence script in section 4. Add a rule that changes to files under `infra/production/` need two approvers, extend the records, and test it.

### Lab 2: map controls (basic)

Write three controls in the YAML format from section 3 (access reviews, backup restore tests, vulnerability remediation), each with objectives, implementation, automated checks, evidence, and owners.

### Lab 3: export deployment evidence (intermediate)

Using your Git hosting API (or a local repository and CI logs), export the last month of merges to main with authors, approvers, required check results, and deployment records. Feed them into the control test from Lab 1.

### Lab 4: access review automation (intermediate)

Export group memberships for a system from your identity provider (or a sample file), produce a review sheet per owner highlighting admins, external users, and inactive accounts, and record decisions in a structured file that becomes evidence.

### Lab 5: continuous control monitoring (intermediate)

Pick five policy checks you already run (for example storage encryption, public access blocks, required tags, Pod Security labels, branch protection). Tag each with a control ID and build a simple dashboard or report of pass rates over time.

### Lab 6: evidence pipeline (advanced)

Build a scheduled job that collects three evidence types (branch protection settings, backup restore test results, IAM role definitions), adds metadata and a SHA-256 hash, and stores them in a versioned bucket with object lock (chapter 47).

### Lab 7: data subject request (advanced)

For a small application with a database, logs, and an analytics copy, implement tooling that exports and deletes a person's data everywhere it lives, and document how backups are handled (chapter 47, section 12).

### Lab 8: compliance roadmap (senior)

Your company must achieve SOC 2 Type II in a year and ISO 27001 the year after. Write the engineering roadmap: common controls, platform defaults, automation, evidence pipelines, scope decisions, owners, and the audit timeline.

## 14. Interview questions

<details><summary><b>1. (Basic) What is the difference between SOC 2 Type I and Type II?</b></summary>

Type I reports on whether controls are suitably designed at a point in time; Type II reports on whether they operated effectively over a period, typically several months to a year, based on testing samples from that period.

</details>

<details><summary><b>2. (Basic) Is a compliant system secure?</b></summary>

Not necessarily. Frameworks set minimum requirements and test that controls exist and operate; real security depends on threat models, good engineering, and attention to the risks specific to your systems. Use compliance as a floor.

</details>

<details><summary><b>3. (Intermediate) How do you satisfy change management requirements with continuous delivery?</b></summary>

Implement the control objectives in the pipeline: reviewed pull requests with segregation of duties, required automated checks, deployments only through the pipeline by artifact digest, traceability from commit to deployment, risk-based extra review, and an emergency path with post-review. Test the control automatically on every deployment.

</details>

<details><summary><b>4. (Intermediate) What makes good audit evidence?</b></summary>

System-generated exports of complete populations, with the query used, timestamps from the audit period, and integrity protection, rather than screenshots or hand-made spreadsheets.

</details>

<details><summary><b>5. (Intermediate) How would you automate quarterly access reviews?</b></summary>

Export access from the identity provider, cloud, and cluster RBAC; send each system owner their list with risky access highlighted; record approve or remove decisions; remove rejected access automatically; and store the records as evidence.

</details>

<details><summary><b>6. (Advanced) What is a common controls framework, and why use one?</b></summary>

A single set of controls mapped to the requirements of every framework you follow, so each control is implemented and evidenced once. It reduces duplicated work and audit effort and makes gaps visible across frameworks.

</details>

<details><summary><b>7. (Advanced) How can engineering reduce compliance scope?</b></summary>

Keep sensitive data in as few systems as possible: tokenize payment data, segment networks, minimize personal data collection, and isolate in-scope systems in separate accounts. Fewer in-scope systems mean fewer controls to operate and audit.

</details>

<details><summary><b>8. (Senior) How do you turn compliance from a yearly scramble into a continuous capability?</b></summary>

Common controls with owners, platform defaults that implement controls, automated checks with control IDs, continuous monitoring dashboards, scheduled evidence pipelines with integrity, time-limited exceptions, and regular internal control testing, so the audit becomes a review of evidence that already exists.

</details>

## 15. Cheat sheet

| Topic | Remember |
|---|---|
| Goal | Meet obligations and prove it, continuously |
| Controls | Objective → implementation → evidence → test → owner |
| Change management | PR review by another person, required checks, pipeline-only deploys by digest, traceability, emergency post-review |
| Access | SSO + MFA, least privilege, joiner-mover-leaver automation, quarterly reviews |
| Policy as code | Preventive and detective checks tagged with control IDs |
| Evidence | Complete populations, system exports, queries, timestamps, hashes, write-once storage |
| Privacy | Inventory, minimization, retention and deletion, data subject requests, residency |
| Suppliers | Vendor risk, sub-processors, exit plans, SBOMs, vulnerability handling |

## References

- [AICPA: SOC suite of services, including SOC 2](https://www.aicpa-cima.com/topic/audit-assurance/audit-and-assurance-greater-than-soc-2)
- [ISO/IEC 27001:2022](https://www.iso.org/standard/27001)
- [PCI Security Standards Council: document library](https://www.pcisecuritystandards.org/document_library/)
- [EU GDPR text](https://eur-lex.europa.eu/eli/reg/2016/679/oj)
- [EU NIS2 Directive](https://eur-lex.europa.eu/eli/dir/2022/2555/oj)
- [EU Digital Operational Resilience Act (DORA)](https://eur-lex.europa.eu/eli/reg/2022/2554/oj)
- [EU Cyber Resilience Act](https://eur-lex.europa.eu/eli/reg/2024/2847/oj)
- [DORA research: streamlining change approval](https://dora.dev/capabilities/streamlining-change-approval/)
- [NIST Cybersecurity Framework 2.0](https://www.nist.gov/cyberframework)

---

[Index](../../README.md) · [← 57 Security operations](../57-security-operations-incident-response/README.md) · [59 Linux performance →](../59-linux-performance-tuning/README.md)

*Last reviewed 2026-12-04. Version-specific details: see [current guidance](../../about/CURRENT-STATUS.md).*
