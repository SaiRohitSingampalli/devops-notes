# Gateway API, service mesh, and traffic policy

[Repository index](../../README.md) · [Learning path](../../LEARNING-PATH.md) · [Projects](../../projects/README.md) · [Interview bank](../../interview/README.md)

**Prerequisites:** Kubernetes networking, TLS, HTTP, and identity.  
**Reading levels:** understand the model first; practice the workflow next; use the tradeoffs and exercises for senior/principal preparation.  
**Edition:** 2026-11-29. See [source and version policy](../../CURRENT-STATUS.md).

## Separate the traffic problems

North-south traffic enters or leaves a system. East-west traffic flows between services. API gateways, ingress controllers, load balancers, and service meshes can overlap, but their ownership and policy models differ. Choose the control needed for the problem instead of installing every layer.

A service mesh commonly adds workload identity, encrypted transport, traffic policy, and telemetry. It also adds components, upgrades, resource use, and failure modes. Application-level authorization and semantic retry safety remain application responsibilities.

## Gateway API

Gateway API separates infrastructure capability, gateway instances, and routes. Learn GatewayClass, Gateway, HTTPRoute, listener configuration, route attachment, status conditions, and cross-namespace reference authorization. CRDs and a compatible implementation must be installed; a route object alone does not forward traffic.

Inspect conformance and supported features for the selected controller and release. Standard and experimental APIs have different maturity. Test TLS termination, redirects, path matching, timeouts, and backend behavior before migration.

## Current ingress lifecycle

The Kubernetes project's community Ingress NGINX retirement announcement set maintenance end for March 2026. Treat existing deployments as migration work and verify current vendor support where applicable. This announcement concerns that controller, not removal of the Kubernetes Ingress API or every product using NGINX. [Official announcement](https://kubernetes.io/blog/2025/11/11/ingress-nginx-retirement/).

Plan migration by actual behavior: annotations, rewrite rules, TLS, authentication, client IP handling, rate limiting, timeouts, WebSockets, and observability. A syntactic YAML translation is not enough.

## Mesh choices

Sidecar and node/shared-proxy approaches move responsibilities and overhead differently. Assess protocol coverage, identity, L7 policy, resource isolation, failure domains, and debugging. Product-specific labels such as ambient mode do not imply identical capabilities across implementations.

Gradually introduce identity and policy, validate telemetry, then enforce. An mTLS-only policy can break unmanaged clients. Certificate rotation and control-plane outages need explicit testing.

## Retry and timeout budgets

A mesh cannot know whether an arbitrary application operation is safe to retry. Retrying non-idempotent requests can duplicate effects. Coordinate client, proxy, service, and database deadlines so abandoned requests do not continue consuming resources indefinitely.

Outlier detection and circuit breaking can isolate failing instances, but aggressive thresholds can eject healthy capacity during a shared dependency incident. Rate limits should reflect tenant fairness and business priorities.

## Practice and interview

Map one request through edge gateway, internal proxy, service, and database. Write the timeout and retry count at each hop. Calculate the worst plausible amplification and redesign it.

**Interview:** “Do we need a service mesh?” Ask which unmet requirement justifies its cost, whether simpler controls suffice, and who will operate certificates, policy, upgrades, and incidents.

## Official references and further study

- [Gateway API overview](https://gateway-api.sigs.k8s.io/docs/concepts/api-overview/)
- [Gateway API implementations](https://gateway-api.sigs.k8s.io/implementations/)
- [Ingress NGINX retirement](https://kubernetes.io/blog/2025/11/11/ingress-nginx-retirement/)
- [Istio data-plane modes](https://istio.io/latest/docs/overview/dataplane-modes/)

The explanations, examples, and exercises are original teaching material. References identify the governing documentation; consult the version matching your environment before using commands in production.
