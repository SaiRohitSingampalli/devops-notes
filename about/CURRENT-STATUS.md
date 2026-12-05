# Current guidance and version policy

[Home](../README.md) · [Sources and reference map](SOURCES.md)

**Last source review: 2026-12-04.** This is the date the guide was prepared and its version-sensitive claims were checked. It does not mean every upstream page changed on that date. Tools release often, so check the official release notes for the version you actually run.

The guide teaches stable concepts first and names versions only where a change matters for what you do. The table below lists those changes and where they were checked.

## Version-sensitive facts used in this edition

| Area | What the guide says | Chapters | Primary source |
|---|---|---|---|
| DORA metrics | Five delivery metrics in two groups (throughput and instability); the recovery metric covers failed deployments, not all incidents. | 01 | [DORA metrics guide](https://dora.dev/guides/dora-metrics/) |
| Kubernetes releases | The release page listed 1.37, 1.36, and 1.35 as maintained branches. Pick the patch release your provider supports. | 08, 09 | [Kubernetes releases](https://kubernetes.io/releases/) |
| Kubernetes version skew | Upgrade the control plane first; kubelets may be up to three minor versions older than the API server. Providers can be stricter. | 09 | [Version skew policy](https://kubernetes.io/releases/version-skew-policy/) |
| kube-proxy nftables mode | Generally available since Kubernetes 1.33; must be selected explicitly; check CNI compatibility. | 51 | [Kubernetes blog: nftables mode](https://kubernetes.io/blog/2025/02/28/nftables-kube-proxy/) |
| Dynamic Resource Allocation | Generally available since Kubernetes 1.34, for requesting devices such as GPUs. | 40 | [DRA documentation](https://kubernetes.io/docs/concepts/scheduling-eviction/dynamic-resource-allocation/) |
| In-place pod resize | Generally available since Kubernetes 1.35 (requires cgroup v2). | 53 | [Kubernetes blog: in-place resize GA](https://kubernetes.io/blog/2025/12/19/kubernetes-v1-35-in-place-pod-resize-ga/) |
| Ingress NGINX | The community Ingress NGINX controller was retired in March 2026. This is not removal of the Ingress API or of other NGINX products. Plan a migration, usually to Gateway API. | 38, 51, 55 | [Retirement announcement](https://kubernetes.io/blog/2025/11/11/ingress-nginx-retirement/) |
| Gateway API | Check the API version, release channel, and your controller's conformance. A route does nothing without a compatible controller. | 38 | [Gateway API](https://gateway-api.sigs.k8s.io/), [v1.4 announcement](https://kubernetes.io/blog/2025/11/06/gateway-api-v1-4/) |
| Helm | Helm 4 uses server-side apply for new releases, redesigned plugins, and renamed some flags. The Helm 4 announcement gave Helm 3 security fixes until 2026-11-11, so plan the move if you still run Helm 3. | 10 | [Helm overview](https://helm.sh/docs/overview/), [Helm 4 announcement](https://helm.sh/blog/helm-4-released/) |
| Terraform S3 backend | Native S3 locking (`use_lockfile`) is documented; DynamoDB locking is deprecated. | 16 | [S3 backend reference](https://developer.hashicorp.com/terraform/language/backend/s3) |
| OpenTofu | State and plan encryption is available, with key-recovery and migration requirements. Do not assume the two tools stay identical. | 16 | [OpenTofu state encryption](https://opentofu.org/docs/language/state/encryption/) |
| GitHub Actions | Pin actions to full commit SHAs or use the workflow dependency lockfile; pin reusable workflows separately. | 12 | [Workflow dependency lockfiles](https://docs.github.com/en/actions/concepts/security/workflow-dependency-lockfiles) |
| This repository's workflow | `actions/checkout` is pinned to `3d3c42e5aac5ba805825da76410c181273ba90b1`, which the official `v7.0.1` tag pointed to on 2026-12-04. This confirms origin, not a security audit of the action. | — | [Release v7.0.1](https://github.com/actions/checkout/releases/tag/v7.0.1) |
| Prometheus | Prefer native histograms where the whole pipeline supports them; classic histograms remain for existing instrumentation. | 26 | [Histogram practices](https://prometheus.io/docs/practices/histograms/) |
| OpenTelemetry | Maturity differs by signal, language SDK, and Collector component. | 25 | [Specification status](https://opentelemetry.io/docs/specs/status/) |
| SLSA | The current specification is v1.2. | 23 | [SLSA v1.2](https://slsa.dev/spec/v1.2/) |
| Public TLS certificate lifetimes | Maximum validity falls to 200 days from March 15, 2026, 100 days from March 15, 2027, and 47 days from March 15, 2029. Automate renewal. | 60, 03 | [CA/Browser Forum ballot SC-081v3](https://cabforum.org/2025/04/11/ballot-sc081v3-introduce-schedule-of-reducing-validity-and-data-reuse-periods/) |
| Let's Encrypt | 90-day certificates by default, optional 6-day certificates, and a plan to move to 45-day certificates by 2028. | 60 | [Certificate lifetimes](https://letsencrypt.org/docs/cert-lifetimes/) |
| cert-manager | `rotationPolicy: Always` (a new private key at each renewal) is the default since cert-manager 1.18. | 60 | [cert-manager 1.18 release notes](https://cert-manager.io/docs/releases/release-notes/release-notes-1.18/) |
| Incident response guidance | NIST SP 800-61 Revision 3 (2025) frames incident response within the Cybersecurity Framework 2.0. | 29, 57 | [NIST SP 800-61r3](https://csrc.nist.gov/pubs/sp/800/61/r3/final) |
| HTTP API standards | RFC 9457 (Problem Details) for error bodies; RFC 9745 for the `Deprecation` response header. | 48 | [RFC 9457](https://www.rfc-editor.org/rfc/rfc9457), [RFC 9745](https://www.rfc-editor.org/rfc/rfc9745) |
| Cost data | The FinOps FOCUS specification is supported by cloud billing exports. | 36 | [FOCUS specification](https://focus.finops.org/focus-specification/) |
| AI serving | Serving stacks change quickly: TorchServe is in limited maintenance, and Text Generation Inference is in maintenance mode. Use your chosen stack's current metrics and release notes. | 40 | [vLLM metrics](https://docs.vllm.ai/en/latest/usage/metrics/) |

## Why exact patch versions are not repeated everywhere

Release dates, patch versions, cloud limits, prices, and feature maturity all change independently. Copying them into every chapter would make the guide wrong quickly. Instead, chapters name the version where a feature arrived when that matters, and point to the official release pages.

## Policy for examples

- Python 3.12 is the tested baseline. It is not claimed to be the newest Python.
- Image tags such as `field-guide:local` are for labs. For real deployments, pin images by digest and keep the digests updated.
- GitHub Actions examples in chapters use `REPLACE_WITH_REVIEWED_SHA` where you must pin an action yourself.
- Terraform and OpenTofu examples were syntax-checked but not run against a cloud provider.
- Cloud, Kubernetes, GitOps, and third-party service examples need testing in your own environment.
- No example is certified for production or guaranteed safe for any particular account.

## Keeping it current

Before relying on a version-specific detail in a real deployment or interview, open the current release notes, security advisories, and compatibility policy for that tool. Review this repository quarterly and after major upstream changes, and record what changed in the [changelog](CHANGELOG.md).
