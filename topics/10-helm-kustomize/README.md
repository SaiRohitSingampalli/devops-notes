# Helm, Kustomize, and configuration design

[Repository index](../../README.md) · [Learning path](../../LEARNING-PATH.md) · [Projects](../../projects/README.md) · [Interview bank](../../interview/README.md)

**Prerequisites:** Kubernetes manifests and Git.  
**Reading levels:** understand the model first; practice the workflow next; use the tradeoffs and exercises for senior/principal preparation.  
**Edition:** 2026-11-29. See [source and version policy](../../CURRENT-STATUS.md).

## Two different configuration models

Helm packages parameterized Kubernetes resources as charts and tracks releases. Kustomize transforms a set of resources using bases and overlays. Both can be used by GitOps controllers; neither guarantees that the rendered resources are operationally sound.

Choose Helm when packaging and a values interface are useful. Choose Kustomize when existing YAML and targeted overlays communicate intent more clearly. Combining them can be reasonable, but every extra transformation makes it harder to explain the final object.

## Helm fundamentals

Understand chart metadata, templates, values precedence, dependencies, schema validation, release history, hooks, and CRDs. Values files can contain sensitive data; they are not a secret-management system. Avoid embedding business logic in templates or creating hundreds of unrelated switches in one chart.

```bash
helm lint ./chart
helm template example ./chart -f values/staging.yaml > rendered.yaml
kubectl diff -f rendered.yaml
```

These commands assume the named chart and values exist. `kubectl diff` contacts the selected cluster and returns a nonzero status when differences exist; distinguish expected differences from command failure in CI. Rendered output may contain sensitive values.

## Current migration considerations

Helm 4 introduces changes including a redesigned plugin model and server-side apply behavior. New releases default to server-side apply; existing releases retain their prior apply method unless overridden. The documented flag names include `--rollback-on-failure` and `--force-replace`; old names have deprecation implications. Chart API v3 is documented as experimental in the reviewed overview. Review the exact CLI and plugin versions before adapting a Helm 3 pipeline. [Helm 4 overview](https://helm.sh/docs/overview/).

Do not assume rollback reverses database migrations, external side effects, or CRD changes. A Helm release operation and an application recovery procedure are different things.

## Kustomize fundamentals

A base should express shared intent. An overlay should express an environment's differences: replicas, image digest, endpoint, or policy. Avoid copying entire manifests into each environment because copies diverge quietly.

```yaml
apiVersion: kustomize.config.k8s.io/v1beta1
kind: Kustomization
resources:
  - ../../base
nameSuffix: -staging
patches:
  - path: replicas.yaml
```

This is a structural example, not a standalone directory. Render with the chosen Kustomize version and check the output. The version embedded in `kubectl` can differ from a standalone binary.

## Review the rendered result

Review changes to selectors, service accounts, volumes, permissions, and resource deletion. A tiny values change can replace a large workload. Validate against the target API schemas, then use a server-side dry run where available to exercise admission rules. Schema validation cannot establish that a readiness endpoint reflects real user availability.

Define who owns each field. Multiple reconcilers writing the same field create drift or apply conflicts; reconcile ownership before adding ignore rules.

## Practice and interview

Express the same two-environment service using a small Helm chart and Kustomize overlays. Compare the rendered manifests and review effort. Change a selector in the lab and observe immutability or routing effects.

**Interview:** Why did a successful chart install still produce downtime? Discuss workload health, resource capacity, hooks, startup time, application compatibility, routing, and the gap between object creation and user success.

## Official references and further study

- [Helm 4 overview](https://helm.sh/docs/overview/)
- [Helm chart best practices](https://helm.sh/docs/chart_best_practices/)
- [Kustomize with kubectl](https://kubernetes.io/docs/tasks/manage-kubernetes-objects/kustomization/)
- [Server-side apply](https://kubernetes.io/docs/reference/using-api/server-side-apply/)

The explanations, examples, and exercises are original teaching material. References identify the governing documentation; consult the version matching your environment before using commands in production.
