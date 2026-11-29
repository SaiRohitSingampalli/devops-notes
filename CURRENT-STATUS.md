# Current guidance and version policy

[Home](README.md) · [Detailed sources](reference/README.md)

**Editorial/source-review date: 2026-11-29.** This date records preparation, not a guarantee that every upstream page changed that day. Official pages may lag release artifacts or describe a different version from the one you run. The guide emphasizes stable concepts and records selected current changes explicitly.

## Focused current checks

| Area | Reviewed guidance and implication | Primary source |
|---|---|---|
| DORA | The current model lists five delivery metrics; avoid teaching only the historical four or equating failed-deployment recovery with all incident recovery. | [Metric guide](https://dora.dev/guides/dora-metrics/) |
| Kubernetes | The retrieved release index lists 1.37, 1.36, and 1.35 as maintained branches. Select the actual provider-supported patch and add-on combination at deployment time. | [Release index](https://kubernetes.io/releases/) |
| Kubernetes compatibility | Component skew and upgrade order are constrained; providers may be stricter. | [Skew policy](https://kubernetes.io/releases/version-skew-policy/) |
| Helm | Helm 4 has migration-relevant apply, plugin, and CLI behavior. The Helm 3 announcement listed security support through 2026-11-11. Review installed integrations before moving. | [Overview](https://helm.sh/docs/overview/), [release/support announcement](https://helm.sh/blog/helm-4-released/) |
| Community Ingress NGINX | The official announcement set retirement/maintenance end for March 2026. Plan controller migration; this is not removal of the Ingress API or all NGINX products. | [Announcement](https://kubernetes.io/blog/2025/11/11/ingress-nginx-retirement/) |
| Terraform S3 backend | Native S3 lock files are documented via `use_lockfile`; DynamoDB locking is deprecated. Test engine/backend migration and IAM permissions. | [Backend reference](https://docs.hashicorp.com/terraform/language/backend/s3) |
| OpenTofu | State/plan encryption is documented with key-recovery and migration requirements. Do not assume permanent Terraform feature parity. | [Encryption guide](https://opentofu.org/docs/language/state/encryption/) |
| GitHub Actions | Current guidance documents generated workflow dependency lockfiles. Reusable workflow calls need separate pinning; use reviewed full SHA pins when not adopting lockfiles. | [Lockfile guidance](https://docs.github.com/en/actions/concepts/security/workflow-dependency-lockfiles) |
| Included checkout dependency | The workflow pins `3d3c42e5aac5ba805825da76410c181273ba90b1`, resolved from the official v7.0.1 release. Origin was checked; this is not an independent audit of all action code. | [Release](https://github.com/actions/checkout/releases/tag/v7.0.1), [commit](https://github.com/actions/checkout/commit/3d3c42e5aac5ba805825da76410c181273ba90b1) |
| Prometheus | Reviewed guidance prefers native histograms where the full path supports them. Classic examples remain labeled for existing instrumentation. | [Histogram guidance](https://prometheus.io/docs/practices/histograms/) |
| OpenTelemetry | Maturity differs by signal, SDK, semantic convention, and collector component; the reviewed specification page still lists profiling protocol development separately. | [Specification status](https://opentelemetry.io/docs/specs/status/) |
| SLSA | Use the current named track/version; the reviewed specification is v1.2. Do not reuse obsolete undifferentiated level summaries. | [Specification](https://slsa.dev/spec/v1.2/) |
| NIST SSDF | The reviewed publication list distinguishes final v1.1 from draft v1.2. A draft is not presented here as a finalized requirement. | [Publication list](https://csrc.nist.gov/Projects/ssdf/publications) |
| Gateway API | Review API maturity, release channel, controller implementation, and conformance. Installing a route without a compatible controller does not create traffic handling. | [API overview](https://gateway-api.sigs.k8s.io/docs/concepts/api-overview/) |
| AI serving | Serving metrics and features are version-specific. Use the selected stack's actual metric endpoint and release documentation. | [vLLM metrics](https://docs.vllm.ai/en/latest/usage/metrics/) |

## Why exact latest patches are not copied throughout

The retrieved Kubernetes release and patch schedules were not synchronized enough to infer the newest patch solely from a calendar target. This guide records the maintained branches and directs installation decisions to live release/provider records. A scheduled release date is not proof that the release shipped.

Similarly, cloud limits, pricing, action runtimes, package versions, and feature maturity can change independently. No current price quote or universal compatibility matrix is invented here.

## Example policy

- Python 3.12 is the locally tested baseline; it is not claimed to be the newest Python release.
- Docker base tags and `field-guide:local` are explicitly educational. Resolve and maintain digests for controlled deployments.
- The Prometheus lab resolves an image digest before Compose starts.
- IaC engine constraints describe the intended feature range; neither engine was installed for execution here.
- Cloud, Kubernetes, GitOps, and third-party service examples require environment-specific validation.
- No example is labeled production-certified or guaranteed safe for an arbitrary account.

## Maintenance routine

Before a real deployment or interview focused on a specific tool version, re-open its release notes, security advisories, compatibility policy, and referenced commands. Record the selected versions and test results. Review this repository quarterly and after material upstream changes; update the source-review log and changelog when doing so.
