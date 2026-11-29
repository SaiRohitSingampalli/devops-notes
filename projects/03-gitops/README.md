# Project 3 — Reconcile desired state with GitOps

[All projects](../README.md) · [GitOps chapter](../../topics/15-gitops/README.md)

**Goal:** observe the difference between a live change and a reviewed desired-state change.  
**Needs:** Project 2, your own Git repository containing these files, and an Argo CD installation in the disposable cluster. Follow the [current installation documentation](https://argo-cd.readthedocs.io/en/stable/getting_started/) and record its version. Do not expose its administrative interface publicly for this exercise.

## 1. Prepare the source

Push your repository using your own normal GitHub workflow. This guide does not publish it for you. Edit `application.yaml`:

- Replace `YOUR_ACCOUNT/YOUR_REPOSITORY` with the actual repository URL.
- Replace `YOUR_REVIEWED_COMMIT_SHA` with the full commit containing the manifests.
- For private repositories, configure scoped repository access in Argo CD without committing credentials.
- Keep the destination in the disposable cluster and verify the `argocd` namespace exists.

The sample uses the default Argo project for a lab. Production should use a constrained AppProject with explicit allowed repositories, destinations, and resource kinds. The local image must already be loaded as in Project 2; a GitOps controller does not build application images.

## 2. Apply and inspect

```bash
kubectl --context kind-field-guide apply -f projects/03-gitops/application.yaml
kubectl --context kind-field-guide -n argocd get application field-guide -o yaml
```

Inspect sync and health status through the CLI or a loopback administrative tunnel. The template enables self-healing and leaves pruning disabled. Wait for reconciliation and inspect any errors rather than repeatedly reapplying.

## 3. Make a live-only change

```bash
kubectl --context kind-field-guide -n field-guide scale deployment/field-guide --replicas=3
```

Observe the controller returning replicas to the value in the pinned source. Record time to reconciliation. This is a lab demonstration; production autoscalers and GitOps need explicit field-ownership agreements to avoid fighting over replica count.

## 4. Promote a desired change

Change the Deployment replica count in your repository, review and commit it, then update the Application's `targetRevision` to that new full commit. Apply the Application and observe the resulting state. Explain why the pinned revision did not automatically follow a branch commit.

In production, the Application itself should also have a controlled source of truth. This lab leaves it manually applied to keep the bootstrap boundary visible.

## 5. Explore deletion safely

Remove a disposable resource from source and predict the outcome with pruning disabled. Inspect the drift without assuming the controller will delete it. Do not enable broad pruning on a stateful system simply to make a status indicator green.

## Acceptance and cleanup

Capture the two source commits, live-change timeline, controller status, and recovery procedure. Explain how an emergency fix would be reconciled back to source.

Deleting the dedicated kind cluster is the complete lab cleanup. If removing only the Application, inspect finalizers and cascading-deletion semantics first; deleting an application definition can also delete managed resources depending on configuration.
