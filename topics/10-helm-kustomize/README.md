# 10 · Helm, Kustomize, and configuration design

[Index](../../README.md) · [← 09 Kubernetes production](../09-kubernetes-production/README.md) · [11 CI/CD design →](../11-ci-cd-design/README.md)

> **In short:** Real applications need slightly different Kubernetes manifests for each environment. Helm packages manifests as reusable, parameterized charts; Kustomize customizes plain YAML with overlays and patches. This chapter teaches both from scratch, how to test what they render, how Helm upgrades work underneath, and how to keep configuration manageable across many services.

**Before you start:** Kubernetes objects and kubectl (chapter 08); Git (chapter 04). Install helm and kubectl (which includes Kustomize) for the labs.  
**Related topics:** [08 Kubernetes fundamentals](../08-kubernetes-fundamentals/README.md) · [09 Kubernetes production](../09-kubernetes-production/README.md) · [11 CI/CD design](../11-ci-cd-design/README.md) · [15 GitOps](../15-gitops/README.md) · [24 Policy and governance](../24-policy-security-governance/README.md) · [34 Platform engineering](../34-platform-engineering/README.md)

**Who needs this chapter:**

| Role | Priority | What to focus on |
|---|---|---|
| DevOps engineer | Core | Packaging and configuring applications per environment |
| SRE | Useful | Reviewing rendered changes and rolling back |
| Platform engineer | Core | Chart and template standards for teams |

## Contents

- [1. The configuration problem](#1-the-configuration-problem)
- [2. Helm basics](#2-helm-basics)
- [3. Using Helm](#3-using-helm)
- [4. Chart anatomy](#4-chart-anatomy)
- [5. Writing templates](#5-writing-templates)
- [6. Values design and schema validation](#6-values-design-and-schema-validation)
- [7. Dependencies, subcharts, and library charts](#7-dependencies-subcharts-and-library-charts)
- [8. Hooks and tests](#8-hooks-and-tests)
- [9. CRDs and Helm](#9-crds-and-helm)
- [10. Kustomize basics](#10-kustomize-basics)
- [11. Kustomize features](#11-kustomize-features)
- [12. Helm versus Kustomize, and using both](#12-helm-versus-kustomize-and-using-both)
- [13. Reviewing and testing what you render](#13-reviewing-and-testing-what-you-render)
- [14. How Helm upgrades work (advanced)](#14-how-helm-upgrades-work-advanced)
- [15. Secrets with Helm and Kustomize](#15-secrets-with-helm-and-kustomize)
- [16. Configuration at scale (for senior engineers)](#16-configuration-at-scale-for-senior-engineers)
- [17. Troubleshooting guide](#17-troubleshooting-guide)
- [18. Practice labs](#18-practice-labs)
- [19. Interview questions](#19-interview-questions)
- [20. Cheat sheet](#20-cheat-sheet)
- [References](#references)

---

**How to read this chapter.** Sections 1–9 teach Helm from using charts to writing them. Sections 10–12 teach Kustomize and compare the two. Sections 13–15 cover testing, how upgrades work underneath, and secrets. Section 16 is for senior engineers designing configuration for many teams. Sections 17–20 are for practice.

## 1. The configuration problem

The same application runs in development, staging, and production, but with differences: replica counts, image versions, hostnames, resource sizes, feature flags. Copying the whole YAML for each environment works for a week, then the copies drift apart and nobody knows which differences are intentional.

Two common solutions:

| | Helm | Kustomize |
|---|---|---|
| Idea | **Templates** with variables, packaged as a versioned chart | **Plain YAML** plus overlays that patch it |
| You write | Go templates and a `values.yaml` interface | Normal manifests and small patch files |
| Packaging and sharing | Charts in repositories or OCI registries, with versions | Directories in Git (or remote bases) |
| Release tracking | Yes: history, rollback, status | No: it only renders YAML; something else applies it |
| Best for | Third-party software, apps installed many times with different settings | Your own apps where differences are small and you want readable YAML |

Both produce plain Kubernetes YAML in the end. **Always review that rendered output**, because that is what actually reaches the cluster.

## 2. Helm basics

| Term | Meaning |
|---|---|
| **Chart** | A package: templates, default values, and metadata |
| **Values** | The settings you pass to a chart (`values.yaml`, `-f file`, `--set key=value`) |
| **Release** | One installed instance of a chart in a cluster, with a name (`shop-api`) and a revision history |
| **Repository / registry** | Where charts are published: an HTTP chart repository or an OCI registry |
| **Revision** | Each install, upgrade, or rollback creates a numbered revision |

```mermaid
flowchart LR
  A[Chart templates] --> C[helm renders]
  B[Values: defaults + your files + --set] --> C
  C --> D[Plain Kubernetes YAML]
  D --> E[Applied to the cluster as release revision N]
```

## 3. Using Helm

```bash
helm repo add bitnami https://charts.bitnami.com/bitnami   # an HTTP chart repository (example)
helm repo update
helm search repo redis
helm show values bitnami/redis > redis-values.yaml         # see every setting the chart accepts

helm install cache bitnami/redis -n cache --create-namespace -f redis-values.yaml
helm upgrade --install cache bitnami/redis -n cache -f redis-values.yaml --wait --timeout 10m
helm list -A                                               # releases in all namespaces
helm status cache -n cache
helm history cache -n cache
helm get values cache -n cache                             # values used by the current revision
helm get manifest cache -n cache                           # the YAML actually applied
helm rollback cache 3 -n cache                             # back to revision 3
helm uninstall cache -n cache
```

**Charts from OCI registries** (increasingly the default way to publish charts):

```bash
helm install api oci://registry.example.com/charts/api --version 1.4.0 -n shop
helm pull oci://registry.example.com/charts/api --version 1.4.0      # download the .tgz
helm push api-1.4.0.tgz oci://registry.example.com/charts            # publish
```

**Always pin chart versions** (`--version 1.4.0`). Without it, the same command installs whatever is newest today.

**Helm 4.** Helm 4 (released in late 2025) changed several defaults: new releases use **server-side apply**, the plugin system was redesigned, and some flags were renamed, for example `--atomic` became `--rollback-on-failure` and `--force` became `--force-replace`. Check the release notes against your pipelines before switching versions; examples here use flags that exist in Helm 4.

## 4. Chart anatomy

```bash
helm create api       # generates a starter chart you can trim
```

```text
api/
├── Chart.yaml            # name, chart version, app version, dependencies
├── Chart.lock            # exact dependency versions (generated)
├── values.yaml           # default values: the chart's public interface
├── values.schema.json    # optional: validates values (recommended)
├── charts/               # downloaded dependency charts
├── crds/                 # CustomResourceDefinitions (special rules, section 9)
└── templates/
    ├── _helpers.tpl      # named template snippets (files starting with _ produce no output)
    ├── deployment.yaml
    ├── service.yaml
    ├── configmap.yaml
    ├── NOTES.txt         # message printed after install
    └── tests/
        └── test-connection.yaml
```

`Chart.yaml`:

```yaml
apiVersion: v2
name: api
description: Shop API service
type: application          # or "library" for reusable helpers only
version: 1.4.0             # the CHART version (SemVer); bump on every chart change
appVersion: "2.7.1"        # the application version it deploys (informational)
dependencies:
  - name: redis
    version: "20.x.x"
    repository: oci://registry.example.com/charts
    condition: redis.enabled
```

The **chart version** and the **app version** are different: you can release chart 1.4.1 to fix a template without changing the app.

## 5. Writing templates

Helm templates are Go templates with extra functions (from the Sprig library).

**`templates/_helpers.tpl`:**

```yaml
{{- define "api.fullname" -}}
{{- printf "%s-%s" .Release.Name .Chart.Name | trunc 63 | trimSuffix "-" -}}
{{- end -}}

{{- define "api.labels" -}}
app.kubernetes.io/name: {{ .Chart.Name }}
app.kubernetes.io/instance: {{ .Release.Name }}
app.kubernetes.io/version: {{ .Chart.AppVersion | quote }}
app.kubernetes.io/managed-by: {{ .Release.Service }}
{{- end -}}

{{- define "api.selectorLabels" -}}
app.kubernetes.io/name: {{ .Chart.Name }}
app.kubernetes.io/instance: {{ .Release.Name }}
{{- end -}}
```

**`templates/deployment.yaml`:**

```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: {{ include "api.fullname" . }}
  labels:
    {{- include "api.labels" . | nindent 4 }}
spec:
  replicas: {{ .Values.replicaCount }}
  selector:
    matchLabels:
      {{- include "api.selectorLabels" . | nindent 6 }}
  template:
    metadata:
      labels:
        {{- include "api.selectorLabels" . | nindent 8 }}
      annotations:
        # Changing the ConfigMap changes this hash, which triggers a rolling update.
        checksum/config: {{ include (print $.Template.BasePath "/configmap.yaml") . | sha256sum }}
    spec:
      containers:
        - name: api
          image: "{{ required "image.repository is required" .Values.image.repository }}:{{ .Values.image.tag | default .Chart.AppVersion }}"
          ports:
            - containerPort: {{ .Values.service.targetPort }}
          {{- with .Values.env }}
          env:
            {{- range $name, $value := . }}
            - name: {{ $name }}
              value: {{ $value | quote }}
            {{- end }}
          {{- end }}
          resources:
            {{- toYaml .Values.resources | nindent 12 }}
```

**The template language in one table:**

| Syntax | Meaning |
|---|---|
| `{{ .Values.x }}` | A value; `.Release.Name`, `.Chart.Name`, `.Capabilities.KubeVersion` are built-in objects |
| `{{- ... -}}` | Trim whitespace and newlines on the left / right |
| `{{ include "name" . }}` | Insert a named template (use `include`, not `template`, so you can pipe the result) |
| `\| nindent 4` | Add a newline and indent by 4 spaces (essential for YAML) |
| `\| toYaml` | Render a map or list as YAML |
| `\| quote`, `\| default "x"`, `\| upper` | Common transformations |
| `{{ required "msg" .Values.x }}` | Fail rendering with a clear message if the value is missing |
| `{{- if .Values.ingress.enabled }} ... {{- end }}` | Conditional |
| `{{- range .Values.hosts }} ... {{- end }}` | Loop (inside, `.` is the current item; use `$` for the top level) |
| `{{- with .Values.env }} ... {{- end }}` | Run the block only if the value is set, with `.` set to it |
| `{{ tpl .Values.someTemplateString . }}` | Render a string from values as a template |
| `lookup` | Read live cluster objects during install (returns nothing in `helm template`; use sparingly) |

**YAML type traps.** `true`, `yes`, `on`, `1.10`, and `0123` can be read as booleans or numbers. Quote string values (`{{ .Values.version | quote }}`) and keep numbers as numbers where Kubernetes expects integers (ports, replicas).

## 6. Values design and schema validation

`values.yaml` is your chart's **public interface**. Design it like an API:

```yaml
replicaCount: 2

image:
  repository: registry.example.com/shop/api
  tag: ""                    # defaults to the chart's appVersion
  pullPolicy: IfNotPresent

service:
  port: 80
  targetPort: 8080

resources:
  requests: { cpu: 100m, memory: 128Mi }
  limits: { memory: 256Mi }

env:
  LOG_LEVEL: info

ingress:
  enabled: false
  host: ""
```

Guidelines:
- Provide safe, production-sensible defaults (probes, resources, security context).
- Group related settings; use clear names; document each in comments.
- Avoid hundreds of toggles for every field; expose what users really change, and let advanced users patch the rest (section 12).
- Never put secrets in `values.yaml` committed to Git (section 15).

**Values precedence (lowest to highest):** the chart's `values.yaml` → a parent chart's values for its subcharts → each `-f` file in the order given → each `--set`, `--set-string`, `--set-file` in order. Later wins.

```bash
helm upgrade --install api ./api -f values/base.yaml -f values/prod.yaml --set image.tag=2.7.1
```

**Validate values with a schema** so mistakes fail at render time instead of in the cluster:

```json
{
  "$schema": "https://json-schema.org/draft-07/schema#",
  "type": "object",
  "required": ["image", "replicaCount"],
  "properties": {
    "replicaCount": { "type": "integer", "minimum": 1 },
    "image": {
      "type": "object",
      "required": ["repository"],
      "properties": {
        "repository": { "type": "string", "minLength": 1 },
        "tag": { "type": "string" }
      }
    }
  }
}
```

Save it as `values.schema.json`; `helm install`, `upgrade`, `lint`, and `template` all enforce it.

## 7. Dependencies, subcharts, and library charts

Declare dependencies in `Chart.yaml` (section 4), then:

```bash
helm dependency update ./api     # download into charts/ and write Chart.lock
helm dependency build ./api      # rebuild charts/ from Chart.lock exactly
```

- Configure a subchart through a key named after it: `redis.architecture: standalone` in the parent's values.
- `condition: redis.enabled` turns a dependency on or off.
- `global:` values are visible to the parent and all subcharts.
- **Library charts** (`type: library`) contain only named templates, such as a standard Deployment or label set, that many application charts include. They are a good way to standardize charts across an organization without one huge shared chart.

## 8. Hooks and tests

**Hooks** run resources at specific points in a release:

```yaml
apiVersion: batch/v1
kind: Job
metadata:
  name: {{ include "api.fullname" . }}-migrate
  annotations:
    "helm.sh/hook": pre-upgrade,pre-install
    "helm.sh/hook-weight": "0"
    "helm.sh/hook-delete-policy": before-hook-creation,hook-succeeded
spec:
  backoffLimit: 1
  activeDeadlineSeconds: 600
  template:
    spec:
      restartPolicy: Never
      containers:
        - name: migrate
          image: "{{ .Values.image.repository }}:{{ .Values.image.tag | default .Chart.AppVersion }}"
          args: ["migrate", "--to", "latest"]
```

Hook types include `pre-install`, `post-install`, `pre-upgrade`, `post-upgrade`, `pre-delete`, `post-delete`, `pre-rollback`, `post-rollback`, and `test`. Hooks are **not** managed as part of the release like normal resources, and a failing hook fails the release. Database migrations in hooks must be idempotent, time-limited, and backward-compatible (chapter 14); a rollback of the release does not roll back the migration.

**Tests** are pods with the `"helm.sh/hook": test` annotation, run with `helm test RELEASE`, for example a pod that curls the Service. Useful as a post-deploy smoke check.

## 9. CRDs and Helm

CustomResourceDefinitions (chapter 54) need special care:

- Files in a chart's `crds/` folder are installed on the **first install only**. Helm never upgrades or deletes them afterward (deleting a CRD deletes every resource of that type).
- So CRD upgrades must be handled separately: a dedicated CRD chart, the operator's own upgrade mechanism, or your GitOps tool applying them.
- CRDs must exist before resources that use them are applied, which is an ordering problem for installs (GitOps tools handle it with ordering waves, chapter 15).

## 10. Kustomize basics

Kustomize starts from plain, valid YAML (a **base**) and applies **overlays** with environment-specific changes. It is built into kubectl (`kubectl apply -k`, `kubectl kustomize`); the standalone `kustomize` binary is often newer.

```text
app/
├── base/
│   ├── kustomization.yaml
│   ├── deployment.yaml
│   └── service.yaml
└── overlays/
    ├── staging/
    │   ├── kustomization.yaml
    │   └── replicas.yaml
    └── prod/
        ├── kustomization.yaml
        └── resources.yaml
```

**`base/kustomization.yaml`:**

```yaml
apiVersion: kustomize.config.k8s.io/v1beta1
kind: Kustomization
resources:
  - deployment.yaml
  - service.yaml
labels:
  - pairs:
      app.kubernetes.io/name: api
    includeSelectors: true
```

**`overlays/prod/kustomization.yaml`:**

```yaml
apiVersion: kustomize.config.k8s.io/v1beta1
kind: Kustomization
namespace: shop-prod
resources:
  - ../../base
images:
  - name: registry.example.com/shop/api
    newTag: "2.7.1"
replicas:
  - name: api
    count: 4
patches:
  - path: resources.yaml
```

**`overlays/prod/resources.yaml`** (a strategic merge patch: only the fields you change):

```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: api
spec:
  template:
    spec:
      containers:
        - name: api
          resources:
            requests: { cpu: 500m, memory: 512Mi }
            limits: { memory: 1Gi }
```

```bash
kubectl kustomize overlays/prod          # print the rendered YAML
kubectl diff -k overlays/prod            # compare with the cluster
kubectl apply -k overlays/prod
```

**Rule:** the base expresses what is shared; an overlay expresses only what is different. If overlays copy large parts of the base, the structure is wrong.

## 11. Kustomize features

| Field | Does | Example |
|---|---|---|
| `resources` | Files, folders, or remote bases to include | `- ../../base` |
| `namespace` | Set the namespace on everything | `namespace: shop-prod` |
| `namePrefix` / `nameSuffix` | Rename everything (references are updated too) | `nameSuffix: -canary` |
| `labels` | Add labels, optionally to selectors | See base above |
| `commonAnnotations` | Add annotations | `team: storefront` |
| `images` | Change image names, tags, or set digests | `digest: sha256:...` |
| `replicas` | Change replica counts | |
| `patches` | Strategic merge or JSON 6902 patches, optionally targeted by kind, name, or label | |
| `configMapGenerator` / `secretGenerator` | Build ConfigMaps and Secrets from files or literals, with a **content hash in the name** | |
| `components` | Reusable optional features mixed into overlays | Monitoring sidecar, extra policy |
| `replacements` | Copy a value from one field to others | Put a Service name into an env variable |

**Generators trigger rollouts automatically.** The generated name includes a hash of the content (`api-config-7c9t2bk4m8`), and Kustomize updates every reference to it. Change the config and the Deployment's pod template changes, so pods roll:

```yaml
configMapGenerator:
  - name: api-config
    files:
      - config/app.yaml
    literals:
      - LOG_LEVEL=info
```

**A JSON 6902 patch for precise edits** (add, remove, replace at a path):

```yaml
patches:
  - target:
      kind: Deployment
      name: api
    patch: |-
      - op: add
        path: /spec/template/spec/containers/0/env/-
        value: { name: FEATURE_X, value: "true" }
```

**Components** for optional features:

```yaml
# components/debug-logging/kustomization.yaml
apiVersion: kustomize.config.k8s.io/v1alpha1
kind: Component
patches:
  - target: { kind: Deployment, name: api }
    patch: |-
      - op: add
        path: /spec/template/spec/containers/0/env/-
        value: { name: LOG_LEVEL, value: debug }
```

```yaml
# overlays/staging/kustomization.yaml
resources: [../../base]
components: [../../components/debug-logging]
```

## 12. Helm versus Kustomize, and using both

| Choose Helm when | Choose Kustomize when |
|---|---|
| Installing third-party software (most is published as charts) | Managing your own services with small per-environment differences |
| The same app is installed many times with different inputs | You want reviewers to read plain YAML |
| You want release history and rollback built in | Your GitOps tool already tracks history |
| You need conditionals, loops, or computed values | Patches cover the differences |

**Combining them** is common and fine, as long as you can still explain the final YAML:
- **Kustomize over Helm**: render a chart and patch what its values do not expose, either with Helm's `--post-renderer` or Kustomize's `helmCharts` field (requires `kustomize build --enable-helm`).
- GitOps tools (Argo CD, Flux) can render Helm charts and Kustomize overlays directly (chapter 15).

Each extra transformation layer makes the output harder to predict, so keep the chain short and always review rendered output.

## 13. Reviewing and testing what you render

The cluster only sees rendered YAML, so test the rendered YAML:

```bash
helm lint ./api -f values/prod.yaml                                   # chart structure and template errors
helm template api ./api -f values/prod.yaml > rendered.yaml            # render locally
kubectl kustomize overlays/prod > rendered.yaml                       # same for Kustomize
kubeconform -strict -summary rendered.yaml                            # validate against Kubernetes schemas
kube-linter lint rendered.yaml                                        # best-practice checks (probes, resources, security)
conftest test rendered.yaml                                           # your own policies (chapter 24)
kubectl apply --dry-run=server -f rendered.yaml                       # server-side validation and admission, nothing saved
kubectl diff -f rendered.yaml                                         # exact changes against the live cluster
```

| Tool | Catches |
|---|---|
| `helm lint` | Template syntax, missing required values, chart structure |
| Schema validation (`values.schema.json`) | Wrong value types and missing settings |
| `kubeconform` | Invalid fields and types for your Kubernetes version |
| Policy and lint tools | Missing probes, running as root, no resource limits, `latest` tags |
| Server-side dry run | Admission policies, quotas, conflicts, immutable fields |
| `kubectl diff` / `helm diff` plugin | Unexpected changes before you apply |
| `helm-unittest` plugin | Assertions on rendered templates ("when ingress.enabled, an Ingress exists") |
| chart-testing (`ct`) | Lint and install charts in a temporary cluster in CI |

**In pull requests, show the rendered diff.** A one-line values change can rename a selector, delete a resource, or replace a StatefulSet. Reviewers should see that, not just the values change. `kubectl diff` exits with status 1 when there are differences, which is not an error; handle it in CI scripts. Rendered output can contain sensitive values, so do not post it publicly.

## 14. How Helm upgrades work (advanced)

**Release storage.** Each revision is stored as a Kubernetes Secret in the release namespace (named `sh.helm.release.v1.NAME.vREVISION`), containing the chart, values, and rendered manifest, compressed. `--history-max` (10 by default for upgrades) limits how many are kept. A single Secret is limited to about 1 MiB, which very large charts can hit.

**How changes are applied.** Helm compares what it applied last time, what you want now, and what is live, so it can remove fields you deleted from the chart while preserving fields others manage. Helm 4 applies new releases with **server-side apply**, which tracks field ownership per manager and reports conflicts when another tool owns a field (chapter 08, section 18).

**Waiting and failure handling.**

```bash
helm upgrade --install api ./api -f values/prod.yaml --wait --timeout 10m --rollback-on-failure
```

`--wait` waits until resources are ready; with the rollback option (called `--atomic` in Helm 3), a failed upgrade rolls back automatically. Without waiting, "upgrade succeeded" only means the API accepted the objects.

**Immutable fields.** Some fields cannot change after creation: a Deployment's `spec.selector`, a Service's `clusterIP`, a StatefulSet's `volumeClaimTemplates`. Changing them through a chart makes the upgrade fail. Options: create the resource under a new name and migrate, or delete and recreate it deliberately (Helm 4's `--force-replace`), accepting the disruption.

**Adopting existing resources.** If a resource already exists but was not created by this release, Helm refuses ("invalid ownership metadata"). To adopt it on purpose, add the label `app.kubernetes.io/managed-by: Helm` and the annotations `meta.helm.sh/release-name` and `meta.helm.sh/release-namespace` that match the release.

**Stuck releases.** If an upgrade was interrupted, the release can be left `pending-upgrade`, and the next command fails with "another operation (install/upgrade/rollback) is in progress". Check `helm history`, then `helm rollback RELEASE LAST_GOOD_REVISION`. Deleting the pending release Secret by hand is a last resort.

**Rollback is not a time machine.** `helm rollback` re-applies an older manifest. It does not undo database migrations, data written by the new version, external side effects, or CRD changes.

## 15. Secrets with Helm and Kustomize

Never commit secrets in plain values files or kustomizations. Options, from most to least preferred:

| Approach | How it works |
|---|---|
| **External secret store** | The chart creates an `ExternalSecret` (External Secrets Operator) or uses a CSI secrets driver; the real value lives in Vault or a cloud secret manager (chapters 22 and 60) |
| **Encrypted files in Git** | SOPS encrypts values with a cloud KMS or age key; decrypted at deploy time (helm-secrets plugin, KSOPS, or Flux's built-in SOPS support) |
| **Sealed Secrets** | Encrypt for one cluster's controller; only that controller can decrypt |
| **Values injected by CI at deploy time** | Pulled from a secret manager and passed with `--set-file`; the secret appears in the release Secret and rendered output, so protect those |

Kustomize's `secretGenerator` is convenient for local development but still needs the secret material from somewhere safe.

## 16. Configuration at scale (for senior engineers)

- **Golden paths, not copy-paste.** Offer a library chart or a Kustomize base with probes, resources, security settings, PDBs, and spreading already correct (chapter 09). Version it, publish a changelog, and help teams upgrade.
- **Decide how environments differ.** Keep differences explicit and small: a file per environment that you can read in a minute. Environment branches in Git tend to drift; prefer folders or values files per environment on one branch (chapter 15).
- **Consider the rendered-manifests pattern.** CI renders Helm and Kustomize into plain YAML and commits it to a deployment repository or folder; the GitOps controller applies plain YAML. Reviews then show the exact change, and the cluster never depends on template logic at sync time.
- **Treat third-party charts as supply-chain dependencies.** Pin versions, mirror charts and images into your own registry, review default values (many charts default to permissive settings), and watch the publisher's distribution terms. In 2025, for example, the Bitnami catalog changed how its free images and charts are distributed, and many teams had to re-point or mirror dependencies at short notice.
- **Alternatives exist** for complex configuration: Jsonnet (with Tanka), CUE, cdk8s, KCL, Timoni. They add typing and abstraction; weigh that against your team's familiarity. A plain, boring YAML pipeline that everyone understands is often the better choice.
- **Measure configuration health**: render success in CI, policy violations per chart, chart version drift across services, and time to roll a library-chart change across the fleet.

## 17. Troubleshooting guide

| Symptom | Likely cause | Fix |
|---|---|---|
| `another operation (install/upgrade/rollback) is in progress` | A previous release operation was interrupted | `helm history`; `helm rollback` to the last good revision |
| `cannot patch ... field is immutable` | Selector or another immutable field changed | Revert the change, or recreate the resource deliberately under a new name |
| `invalid ownership metadata` / resource already exists | The object exists outside this release | Adopt it with Helm's label and annotations, or remove the conflicting object |
| `nil pointer evaluating interface` | Template reads a nested value that is not set | Use `default`, `with`, or `required`; fix the values structure |
| `error converting YAML to JSON` / bad indentation | Template whitespace or `nindent` wrong | Render with `helm template --debug`; fix `nindent` levels |
| My value has no effect | Wrong key path or indentation in the values file; overridden by a later `-f` or `--set` | `helm get values RELEASE --all`; check precedence |
| Pods did not restart after a config change | ConfigMap changed but the pod template did not | Checksum annotation (Helm) or a generator with a hash suffix (Kustomize) |
| `helm upgrade` "succeeded" but the app is broken | No `--wait`; readiness not configured | Use `--wait` with a timeout; add probes; smoke tests (`helm test`) |
| CRD changes not applied | Helm does not upgrade CRDs from `crds/` | Manage CRDs separately |
| Kustomize patch not applied | Name or kind in the patch does not match the base | Check `metadata.name` and `kind`; use `target` selectors |
| Different output from `kubectl kustomize` and `kustomize` | The embedded Kustomize version differs from the standalone one | Use one version consistently in CI and locally |
| Release Secret too large | Huge chart or many large files in templates | Move large data out of the chart; reduce history |

## 18. Practice labs

### Lab 1: install, inspect, upgrade, and roll back (basic)

Using any public chart (for example an NGINX chart from a chart repository), install a release in kind, view its values and manifest, upgrade it with a changed replica count, and roll back. Use `helm history` to watch revisions accumulate.

### Lab 2: write a small chart (intermediate)

1. Run `helm create api`, delete everything in `templates/` except `_helpers.tpl`, `deployment.yaml`, and `service.yaml`, and simplify them to deploy the sample service (`field-guide:local`, port 8080).
2. Add the checksum annotation and a `configmap.yaml`.
3. Add `values.schema.json` from section 6 and confirm that `--set replicaCount=0` now fails at render time.
4. Render with two values files (`values/staging.yaml`, `values/prod.yaml`) and compare the output with `diff`.

### Lab 3: a hook and a test (intermediate)

Add a `pre-upgrade` hook Job that prints the release revision (`{{ .Release.Revision }}`) and a test pod that requests the Service's `/healthz` endpoint. Run `helm upgrade` and `helm test`, then make the hook fail and observe the release status.

### Lab 4: the same app with Kustomize (intermediate)

Build the base and two overlays from section 10 for the sample service. Add a `configMapGenerator`, change one literal, and confirm the Deployment rolls out new pods. Add the `debug-logging` component to staging only.

### Lab 5: break an upgrade with an immutable field (advanced)

Change the Deployment selector labels in your chart and run `helm upgrade`. Read the error, explain why the selector is immutable, and decide how you would migrate safely in production.

### Lab 6: test the rendered output in CI (advanced)

Write a CI job (GitHub Actions or GitLab) that runs `helm lint`, renders each environment, validates with `kubeconform`, runs a policy check, and posts `kubectl diff`-style output as an artifact. Make the job fail on a missing resource limit.

## 19. Interview questions

<details><summary><b>1. (Basic) What are a Helm chart, values, and a release?</b></summary>

A chart is a package of templates, default values, and metadata. Values are the settings you supply to customize it. A release is one installed instance of a chart in a cluster, with a name and a numbered revision history that supports upgrades and rollbacks.

</details>

<details><summary><b>2. (Basic) What is the difference between Helm and Kustomize?</b></summary>

Helm renders Go templates from values and tracks releases with history and rollback; it is good for packaging and third-party software. Kustomize starts from plain YAML and applies overlays and patches without templates and without release tracking; it is good for your own apps with small environment differences. Both produce plain YAML, and they can be combined.

</details>

<details><summary><b>3. (Basic) What is the difference between a chart's <code>version</code> and <code>appVersion</code>?</b></summary>

`version` is the chart's own SemVer version, bumped on every chart change. `appVersion` is the version of the application the chart deploys, often used as the default image tag. A template fix produces a new chart version with the same app version.

</details>

<details><summary><b>4. (Intermediate) In what order are Helm values applied?</b></summary>

The chart's `values.yaml` first, then parent-chart values for subcharts, then each `-f` file in the order given, then `--set`-style flags in order; later sources override earlier ones. `helm get values RELEASE --all` shows the computed result.

</details>

<details><summary><b>5. (Intermediate) How do you make pods restart when configuration changes?</b></summary>

Changing a ConfigMap does not change the pod template, so nothing rolls. In Helm, add an annotation with a checksum of the rendered ConfigMap; in Kustomize, use `configMapGenerator`, whose content-hash name changes and updates references. Either changes the pod template and triggers a rolling update.

</details>

<details><summary><b>6. (Intermediate) Why did a successful chart install still cause downtime?</b></summary>

Helm may have reported success when the API accepted objects, not when pods were ready (no `--wait`). Other causes: missing or wrong readiness probes, insufficient capacity, a hook that ran a breaking migration, a selector change that replaced workloads, or an application incompatible with its dependencies. Object creation is not user success.

</details>

<details><summary><b>7. (Intermediate) How should you handle secrets in Helm charts?</b></summary>

Keep secret values out of Git and out of plain values files. Prefer referencing an external secret store (External Secrets Operator or a CSI secrets driver), or use SOPS-encrypted values decrypted at deploy time. Remember that values passed at install time are stored in the release Secret and appear in rendered output.

</details>

<details><summary><b>8. (Advanced) How does Helm store releases, and what problems can that cause?</b></summary>

Each revision is a Secret in the release namespace with the compressed chart, values, and manifest. Problems: the 1 MiB Secret size limit for huge charts, release history consuming space without `--history-max`, sensitive values readable by anyone allowed to read those Secrets, and stuck `pending-*` states after interrupted operations.

</details>

<details><summary><b>9. (Advanced) Why are CRDs tricky with Helm?</b></summary>

CRDs in the `crds/` folder are installed only on first install and never upgraded or deleted, because deleting a CRD deletes all its resources. They also must exist before resources using them. Manage CRDs separately, through a dedicated chart, the operator's upgrade process, or GitOps with ordering.

</details>

<details><summary><b>10. (Advanced) A Helm upgrade fails with "field is immutable". What happened and what do you do?</b></summary>

The chart changed a field that cannot be updated in place, often a Deployment selector or StatefulSet volume claim template. Revert the change if it was unintended. Otherwise create the new resource under a new name and migrate traffic, or deliberately delete and recreate it, planning for the disruption.

</details>

<details><summary><b>11. (Advanced) How do you test Helm charts and Kustomize overlays in CI?</b></summary>

Lint, render each environment, validate rendered YAML against Kubernetes schemas, run policy and best-practice checks, run unit tests on templates, do a server-side dry run or diff against a cluster, and install in a temporary cluster for smoke tests. Show the rendered diff in pull requests.

</details>

<details><summary><b>12. (Senior) How would you standardize Kubernetes configuration across 100 services?</b></summary>

Provide a versioned library chart or Kustomize base with secure, reliable defaults; keep per-service and per-environment differences small and explicit; enforce essentials with admission policies; render and test in CI; consider committing rendered manifests for reviewable GitOps; and track adoption and version drift, with automated upgrade pull requests when the shared template changes.

</details>

<details><summary><b>13. (Senior) Should you use third-party Helm charts in production?</b></summary>

Often yes, carefully: pin chart and image versions, mirror both into your registry, review the defaults (security context, resources, persistence), override what you need, test upgrades before production, and track the publisher's maintenance and distribution terms. Treat the chart as a supply-chain dependency with an owner.

</details>

## 20. Cheat sheet

| Helm task | Command |
|---|---|
| Install or upgrade, waiting | `helm upgrade --install R CHART -n NS -f values.yaml --wait --timeout 10m` |
| Pin a chart version | `--version 1.4.0` |
| Show chart defaults | `helm show values CHART` |
| Render locally | `helm template R CHART -f values.yaml` |
| Debug rendering | `helm template R CHART --debug` |
| Lint | `helm lint CHART -f values.yaml` |
| Releases / history | `helm list -A` / `helm history R -n NS` |
| Values and manifest in use | `helm get values R --all -n NS` / `helm get manifest R -n NS` |
| Roll back | `helm rollback R REVISION -n NS` |
| Dependencies | `helm dependency update CHART` |
| OCI publish / install | `helm push chart.tgz oci://REG/charts` / `helm install R oci://REG/charts/NAME --version V` |
| Run chart tests | `helm test R -n NS` |

| Kustomize task | Command |
|---|---|
| Render | `kubectl kustomize DIR` or `kustomize build DIR` |
| Diff / apply | `kubectl diff -k DIR` / `kubectl apply -k DIR` |
| Render with Helm charts | `kustomize build --enable-helm DIR` |

| Template function | Use |
|---|---|
| `include "name" . \| nindent N` | Insert a helper with indentation |
| `toYaml .Values.x \| nindent N` | Render a block |
| `required "msg" .Values.x` | Mandatory value |
| `default "x" .Values.y` | Fallback |
| `quote` | Force a string |
| `sha256sum` | Config checksum annotation |

## References

- [Helm documentation](https://helm.sh/docs/)
- [Helm 4 overview](https://helm.sh/docs/overview/)
- [Chart template guide](https://helm.sh/docs/chart_template_guide/)
- [Chart best practices](https://helm.sh/docs/chart_best_practices/)
- [Helm values files](https://helm.sh/docs/chart_template_guide/values_files/)
- [Helm chart hooks](https://helm.sh/docs/topics/charts_hooks/)
- [Using OCI-based registries with Helm](https://helm.sh/docs/topics/registries/)
- [Kustomize with kubectl](https://kubernetes.io/docs/tasks/manage-kubernetes-objects/kustomization/)
- [Kustomize reference](https://kubectl.docs.kubernetes.io/references/kustomize/)
- [Server-side apply](https://kubernetes.io/docs/reference/using-api/server-side-apply/)
- [kubeconform](https://github.com/yannh/kubeconform)
- [chart-testing](https://github.com/helm/chart-testing)
- [helm-unittest](https://github.com/helm-unittest/helm-unittest)

---

[Index](../../README.md) · [← 09 Kubernetes production](../09-kubernetes-production/README.md) · [11 CI/CD design →](../11-ci-cd-design/README.md)

*Last reviewed 2026-12-04. Version-specific details: see [current guidance](../../about/CURRENT-STATUS.md).*
