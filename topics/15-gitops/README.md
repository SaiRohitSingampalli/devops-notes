# GitOps, Argo CD, Flux, and reconciliation ownership

[Repository index](../../README.md) · [Learning path](../../LEARNING-PATH.md) · [Projects](../../projects/README.md) · [Interview bank](../../interview/README.md)

**Prerequisites:** Git, Kubernetes, and deployment strategies.  
**Reading levels:** understand the model first; practice the workflow next; use the tradeoffs and exercises for senior/principal preparation.  
**Edition:** 2026-11-29. See [source and version policy](../../CURRENT-STATUS.md).

## Desired state with continuous reconciliation

GitOps uses declarative, versioned desired state and automated reconciliation. Git is commonly the review and history interface; the essential property is that the intended state can be retrieved and reconciled consistently. A script that runs `kubectl apply` from CI is not automatically a complete GitOps operating model.

CI builds and verifies artifacts. A deployment configuration references an immutable artifact. A controller reads the desired state and applies it within its authority. This can reduce the need to give build runners direct cluster credentials, while increasing the importance of controller and configuration-repository security.

## Repository design

Separate application source from environment state when the release and access models benefit. A monorepo can also work. Choose boundaries around ownership, blast radius, and review—not a universal folder pattern.

Promotion should change an explicit artifact digest and associated configuration. Avoid environment branches that accumulate unexplained differences. Keep secrets outside plaintext Git; encrypted manifests still need sound key distribution, rotation, and recovery.

## Argo CD and Flux

Argo CD models applications and synchronization with health and drift information. Flux uses controllers and Kubernetes custom resources to reconcile sources and workloads. Learn the chosen product's source verification, RBAC, tenancy model, dependency handling, and recovery procedures before enabling broad automation.

With Argo CD, automated synchronization, pruning, and self-healing are separate decisions. Pruning authorizes deletion of resources absent from desired state. Self-healing can reverse manual changes. Their exact semantics vary with configuration and version; inspect the effective Application and controller documentation.

## Safe reconciliation

| Concern | Design response |
|---|---|
| Emergency manual change | Document temporary ownership, reconcile it back into source |
| Accidental deletion | Review prune scope and protect stateful resources |
| Conflicting controllers | Assign ownership of fields and resources explicitly |
| Broken source repository | Preserve last known state and a controlled recovery path |
| Controller compromise | Scope identities, destinations, and allowed repositories |
| Dependency ordering | Use supported health/dependency mechanisms, not sleep commands |

Git revert changes desired state; it does not undo data migrations or external effects. A controller may repeatedly apply a bad desired state, so stopping or scoping reconciliation is part of incident response.

## Bootstrap and disaster recovery

Document how to reconstruct the controller, its credentials, trust roots, source references, and configuration. Avoid a circular dependency where the only key needed to recover GitOps is stored in the unavailable cluster managed by GitOps.

Back up stateful application data separately. Restoring manifests recreates resources, not necessarily the data they used. Test deletion protection, orphaned resources, and finalizers before a real recovery.

## Practice and interview

Use [Project 3](../../projects/03-gitops/README.md) to compare a live replica change with a source change. Observe drift and self-healing in a disposable cluster. Then remove a resource from source and predict whether it is deleted under your prune policy.

**Interview:** “An operator patched production, but the fix disappeared.” Identify the authoritative controller and desired source. Preserve the recovery change through an explicit reconciliation decision instead of fighting the controller indefinitely.

## Official references and further study

- [OpenGitOps principles](https://opengitops.dev/)
- [Argo CD automated sync](https://argo-cd.readthedocs.io/en/stable/user-guide/auto_sync/)
- [Flux concepts](https://fluxcd.io/flux/concepts/)
- [Argo CD security considerations](https://argo-cd.readthedocs.io/en/stable/operator-manual/security/)

The explanations, examples, and exercises are original teaching material. References identify the governing documentation; consult the version matching your environment before using commands in production.
