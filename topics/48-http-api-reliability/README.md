# HTTP, APIs, proxies, and application reliability contracts

[Repository index](../../README.md) · [Learning path](../../LEARNING-PATH.md) · [Projects](../../projects/README.md) · [Interview bank](../../interview/README.md)

**Prerequisites:** Networking, TLS, identity, and distributed failure.  
**Reading levels:** understand the model first; practice the workflow next; use the tradeoffs and exercises for senior/principal preparation.  
**Edition:** 2026-11-29. See [source and version policy](../../CURRENT-STATUS.md).

## An API is a behavioral contract

Define resource semantics, authentication, authorization, request validation, response schema, errors, pagination, rate limits, deadlines, and compatibility. Document what happens when the caller times out or retries. Transport success is not necessarily business success.

Learn HTTP methods, status classes, headers, content negotiation, caching, connection reuse, HTTP/2 multiplexing, and HTTP/3 where relevant. A proxy may terminate one connection and create another, so inspect the whole path.

## Idempotency and retries

HTTP method semantics help describe intended behavior, but implementations and business effects still need review. A repeated payment request should use a stable idempotency key and durable result, not simply rely on the client choosing a particular method.

Retry only suitable failures within a total deadline. Respect server rate-limit guidance where supported. Distinguish connect timeout, TLS failure, read timeout, explicit rejection, and an unknown result after a connection breaks.

## Error design

| Situation | Contract to communicate |
|---|---|
| Invalid input | Which field or rule failed without exposing internals |
| Unauthenticated | How to obtain appropriate identity |
| Unauthorized | Access denied without leaking protected resource details |
| Rate limited | Retry guidance and scope where appropriate |
| Temporary dependency failure | Whether a retry is safe and useful |
| Accepted async work | Durable operation ID and status/retrieval behavior |

Use structured errors and correlation IDs. Avoid returning internal stack traces or credentials. A 202 response should have a meaningful asynchronous completion model rather than hiding lost work.

## Proxy and security boundaries

Trust forwarded headers only from known proxies. Enforce tenant authorization at the application/resource boundary. CORS is a browser policy mechanism, not a replacement for server-side authentication and authorization.

Validate request sizes, parsing consistency, and timeouts across proxies and backends. Mismatched parsing and normalization can create security and routing failures. Keep TLS and proxy stacks maintained and test unusual request shapes through the actual chain.

## Compatibility and lifecycle

Prefer additive changes when clients can tolerate them, but verify the contract: strict consumers can reject unknown fields. Version breaking behavior explicitly, communicate deprecation, observe usage, and maintain a sunset plan.

For gRPC, understand deadlines, status codes, streaming, message limits, load balancing, and health checking. A successful TCP connection does not establish that an RPC method is usable.

## Practice and interview

Write an API contract for a report-export job: submit, deduplicate, poll, retrieve, expire, and cancel. Include authorization and behavior after a timeout. Explain how a proxy should handle each endpoint.

**Interview:** “The load balancer returns 502.” Investigate backend connection, protocol, TLS, response validity, health routing, and timeout behavior. The status code identifies a boundary's failure report, not the root cause.

## Official references and further study

- [HTTP semantics RFC 9110](https://www.rfc-editor.org/rfc/rfc9110)
- [HTTP caching RFC 9111](https://www.rfc-editor.org/rfc/rfc9111)
- [gRPC core concepts](https://grpc.io/docs/what-is-grpc/core-concepts/)
- [OWASP API Security](https://owasp.org/www-project-api-security/)

The explanations, examples, and exercises are original teaching material. References identify the governing documentation; consult the version matching your environment before using commands in production.
