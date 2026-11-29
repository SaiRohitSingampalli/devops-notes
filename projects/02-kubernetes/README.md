# Project 2 — Operate the service on Kubernetes

[All projects](../README.md) · [Kubernetes fundamentals](../../topics/08-kubernetes-fundamentals/README.md)

**Goal:** understand desired state, readiness, Service selectors, and controlled recovery.  
**Needs:** Docker, a maintained [kind](https://kind.sigs.k8s.io/) release, and compatible kubectl. Use a disposable cluster named `field-guide`; do not reuse an unrelated cluster with that name.  
**Validation:** manifests were parsed and reviewed; no cluster execution was available during authoring.

## 1. Create the isolated cluster and image

```bash
kind create cluster --name field-guide
docker build -t field-guide:local projects/01-local-service/app
kind load docker-image field-guide:local --name field-guide
kubectl --context kind-field-guide apply -f projects/02-kubernetes/manifests/
kubectl --context kind-field-guide -n field-guide rollout status deployment/field-guide --timeout=120s
```

Expected: two ready replicas and a ClusterIP Service. These replicas share a single kind node by default, so this is not a node-resilience demonstration. The local image tag is a lab convenience; production promotion should use immutable registry digests.

```bash
kubectl --context kind-field-guide -n field-guide get pods,svc,endpointslices
kubectl --context kind-field-guide -n field-guide port-forward service/field-guide 8080:8080
```

Keep port-forward running and call `/work` from another terminal. Port-forward is a diagnostic tunnel; it does not test a public ingress path or normal Service load-balancing behavior. Metrics from one replica are not fleet totals.

## 2. Break the selector

Stop port-forward, then deliberately misconfigure only this lab Service:

```bash
kubectl --context kind-field-guide -n field-guide patch service field-guide \
  --type merge -p '{"spec":{"selector":{"app":"missing"}}}'
kubectl --context kind-field-guide -n field-guide get endpointslices
kubectl --context kind-field-guide -n field-guide get pods --show-labels
```

Expected: the Service no longer selects the intended Pods. Explain why Running Pods can coexist with failed routing. Restore the manifest:

```bash
kubectl --context kind-field-guide apply -f projects/02-kubernetes/manifests/20-service.yaml
```

Re-check endpoints and start a new port-forward before testing. An already-established port-forward can continue to a Pod, so it is weak evidence for selector recovery.

## 3. Inject application errors

```bash
kubectl --context kind-field-guide -n field-guide set env deployment/field-guide FAIL_EVERY=5
kubectl --context kind-field-guide -n field-guide rollout status deployment/field-guide --timeout=120s
```

Start a fresh port-forward after rollout and generate traffic. Probes remain healthy while some work fails. Recover by setting `FAIL_EVERY=0` and waiting for rollout. Discuss why a liveness restart would not fix this configuration.

## 4. Optional disruption exercise

Apply the optional budget and inspect its allowed disruptions:

```bash
kubectl --context kind-field-guide apply -f projects/02-kubernetes/pdb.yaml
kubectl --context kind-field-guide -n field-guide get pdb field-guide
```

Predict what would happen during a node drain with no spare nodes. Do not bypass the budget simply to make the command finish; explain the capacity and availability tradeoff first.

## Acceptance and cleanup

Retain manifests, observed endpoint evidence, fault/recovery timeline, and an explanation of requests, limits, probes, and security context. Confirm no service-account token is needed by the app.

Finish Project 3 before deleting this cluster. Then stop port-forwards and run:

```bash
kind delete cluster --name field-guide
```

This deletes the dedicated lab cluster and its data.
