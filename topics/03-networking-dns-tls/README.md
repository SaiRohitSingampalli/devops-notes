# Networking, DNS, TLS, and packet paths

[Repository index](../../README.md) · [Learning path](../../LEARNING-PATH.md) · [Projects](../../projects/README.md) · [Interview bank](../../interview/README.md)

**Prerequisites:** Basic Linux and binary arithmetic.  
**Reading levels:** understand the model first; practice the workflow next; use the tradeoffs and exercises for senior/principal preparation.  
**Edition:** 2026-11-29. See [source and version policy](../../CURRENT-STATUS.md).

## Build a packet-path model

A client resolves a name, chooses an address, reaches a network route, establishes transport, negotiates security when applicable, and speaks an application protocol. Debug in that order while remembering that proxies and caches can move or repeat these steps.

Ethernet handles local frames; IP provides addressing and routing; TCP provides an ordered byte stream; UDP provides datagrams. HTTP/3 uses QUIC over UDP. A port identifies a transport endpoint, not a security boundary. Learn CIDR, private address ranges, IPv4/IPv6, routing tables, subnet overlap, NAT, firewalls, and load-balancing layers.

For IPv4, a `/24` contains 256 addresses, but usable allocations depend on the network and provider. Do not apply a generic host-count formula to cloud-reserved addresses without checking provider rules.

## DNS is part of availability

Understand authoritative servers, recursive resolvers, caching, TTLs, A/AAAA records, CNAMEs, MX, TXT, and negative caching. A DNS record change is not an instant traffic switch. Existing connections, client caches, and resolver behavior can prolong use of an old address.

Split-horizon DNS can return different answers inside and outside a network. Private endpoints frequently fail because the name resolves publicly or the private zone is not linked to the caller's network. Distinguish NXDOMAIN, SERVFAIL, and a successful answer containing an unreachable IP.

## Inspect each layer

Use the host and port you are authorized to diagnose. These examples use reserved documentation names.

```bash
getent ahosts service.example.com
dig service.example.com A
dig service.example.com AAAA
ip route get 192.0.2.10
curl --connect-timeout 3 --max-time 10 -v https://service.example.com/healthz
openssl s_client -connect service.example.com:443 -servername service.example.com </dev/null
```

`getent` follows the host's configured resolution path; `dig` queries DNS more directly. A successful ping does not prove that HTTPS works. An unsuccessful ping does not prove HTTPS is unavailable. Capture packets only where authorized and protect captures as potentially sensitive data.

## TLS and identity

TLS authenticates endpoints and protects data in transit. Verify certificate names, trust roots, expiry, intermediate certificates, protocol policy, and clock accuracy. Server Name Indication selects the intended virtual host; it does not replace certificate validation. Mutual TLS also authenticates the client certificate, but application authorization is still required.

Automate certificate issuance and renewal, monitor expiry, and rehearse rotation. Avoid permanent `--insecure` workarounds. A successful handshake to a load balancer says little about the security of its backend connection.

## Production failure patterns

| Pattern | Why it happens | Investigation |
|---|---|---|
| Intermittent connection failures | NAT or ephemeral-port exhaustion | Connection churn, keep-alive, port allocation |
| Large responses hang | MTU or path-MTU issues | Packet size, fragmentation, tunnel overhead |
| Only one subnet fails | Route or policy asymmetry | Forward and return paths, route tables |
| TLS fails after rotation | Missing trust or stale certificate | Chain, SNI, cert served on every endpoint |
| Private service times out | DNS, route, or endpoint policy | Resolve from the actual caller and test each hop |

## Architecture and practice

Design address space before connecting networks. Decide where TLS terminates, where identity is enforced, and which paths require egress. Test failover from a real client location, not only from a cloud console.

Draw the path from browser to database, including resolvers, CDN, load balancer, firewall, application, and database connection pool. Mark every timeout and owner. Explain how a five-second client deadline can be exceeded by retries at several layers.

**Interview:** A service works by IP but fails by name. Ask about the resolved address, search domains, host header, SNI, certificate name, proxy configuration, and IPv6; DNS is a hypothesis, not a conclusion.

## Official references and further study

- [IETF HTTP semantics, RFC 9110](https://www.rfc-editor.org/rfc/rfc9110)
- [IETF TLS 1.3, RFC 8446](https://www.rfc-editor.org/rfc/rfc8446)
- [IETF DNS concepts, RFC 1034](https://www.rfc-editor.org/rfc/rfc1034)
- [IETF QUIC, RFC 9000](https://www.rfc-editor.org/rfc/rfc9000)

The explanations, examples, and exercises are original teaching material. References identify the governing documentation; consult the version matching your environment before using commands in production.
