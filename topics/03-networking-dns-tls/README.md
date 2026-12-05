# 03 · Networking, DNS, TLS, and packet paths

[Index](../../README.md) · [← 02 Linux](../02-linux-operating-systems/README.md) · [04 Git →](../04-git-collaboration/README.md)

> **In short:** Every request your systems make crosses a network: a name is resolved, a route is found, a connection is opened, encryption is negotiated, and data flows. This chapter explains each step (IP addressing, routing, TCP/UDP, NAT, DNS, TLS, HTTP) and gives you a reliable method and toolkit for debugging network problems.

**Before you start:** Basic Linux command-line use (chapter 02). Binary numbers help for subnetting but are explained here.  
**Related topics:** [02 Linux](../02-linux-operating-systems/README.md) · [38 Gateway API and service mesh](../38-gateway-service-mesh/README.md) · [46 Multi-region and edge](../46-multiregion-edge/README.md) · [48 HTTP and APIs](../48-http-api-reliability/README.md) · [51 Kubernetes networking](../51-kubernetes-networking/README.md) · [55 Load balancers and proxies](../55-load-balancers-proxies/README.md) · [56 Network security](../56-network-security-zero-trust/README.md) · [60 PKI and secrets platforms](../60-pki-certificates-secrets-platforms/README.md)

**Who needs this chapter:**

| Role | Priority | What to focus on |
|---|---|---|
| DevOps engineer | Core | DNS, TLS, load balancers, and firewall rules for your services |
| SRE | Core | Packet-level troubleshooting, latency, and TLS failures |
| Platform engineer | Core | Network designs for clusters and shared services |

## Contents

- [1. The big picture: how data travels](#1-the-big-picture-how-data-travels)
- [2. Local networks: Ethernet, MAC addresses, ARP, and VLANs](#2-local-networks-ethernet-mac-addresses-arp-and-vlans)
- [3. IP addresses and subnets](#3-ip-addresses-and-subnets)
- [4. IPv6 essentials](#4-ipv6-essentials)
- [5. Routing: how packets find their way](#5-routing-how-packets-find-their-way)
- [6. TCP and UDP](#6-tcp-and-udp)
- [7. Inside TCP: reliability, windows, and congestion (advanced)](#7-inside-tcp-reliability-windows-and-congestion-advanced)
- [8. NAT, firewalls, and connection tracking](#8-nat-firewalls-and-connection-tracking)
- [9. DNS: how names become addresses](#9-dns-how-names-become-addresses)
- [10. DNS in practice](#10-dns-in-practice)
- [11. DNS deeper: transport, security, and anycast (advanced)](#11-dns-deeper-transport-security-and-anycast-advanced)
- [12. TLS: encryption and identity](#12-tls-encryption-and-identity)
- [13. Working with certificates](#13-working-with-certificates)
- [14. HTTP in brief, and HTTP/2 and HTTP/3](#14-http-in-brief-and-http2-and-http3)
- [15. Load balancers and proxies in brief](#15-load-balancers-and-proxies-in-brief)
- [16. VPNs, tunnels, and private connectivity](#16-vpns-tunnels-and-private-connectivity)
- [17. The network toolbox](#17-the-network-toolbox)
- [18. Seeing packets with tcpdump](#18-seeing-packets-with-tcpdump)
- [19. MTU and fragmentation problems](#19-mtu-and-fragmentation-problems)
- [20. Network performance basics](#20-network-performance-basics)
- [21. What happens when you open https://shop.example.com](#21-what-happens-when-you-open-httpsshopexamplecom)
- [22. Designing networks (for senior engineers)](#22-designing-networks-for-senior-engineers)
- [23. Troubleshooting guide](#23-troubleshooting-guide)
- [24. Practice labs](#24-practice-labs)
- [25. Interview questions](#25-interview-questions)
- [26. Cheat sheet](#26-cheat-sheet)
- [References](#references)

---

**How to read this chapter.** Sections 1–6 are the essentials: layers, addresses, routing, TCP/UDP. Sections 7–16 cover NAT, DNS, TLS, HTTP, load balancers, and VPNs. Sections 17–21 are the practical toolkit and a full end-to-end walk-through. Section 22 is for senior engineers designing networks. Sections 23–26 are for practice.

## 1. The big picture: how data travels

**What happens when one computer talks to another.** Data is passed down a stack of layers on the sender, each adding its own header (an "envelope"), sent across the wire, and unwrapped layer by layer on the receiver.

| Layer (TCP/IP model) | Roughly OSI layer | What it does | Examples |
|---|---|---|---|
| Application | 5–7 | The actual conversation | HTTP, DNS, SSH, TLS |
| Transport | 4 | Connects programs on two hosts (ports); reliability for TCP | TCP, UDP, QUIC |
| Internet | 3 | Gets packets from one host to another across networks | IPv4, IPv6, ICMP |
| Link | 2 | Moves frames to the next device on the local network | Ethernet, Wi-Fi, ARP |
| Physical | 1 | Bits on cables or radio | Copper, fiber |

People say "layer 4 load balancer" (works with TCP connections) or "layer 7 load balancer" (understands HTTP). Those numbers come from the 7-layer OSI model.

**Encapsulation:**

```mermaid
flowchart LR
  A[HTTP request] --> B[+ TCP header: ports] --> C[+ IP header: addresses] --> D[+ Ethernet header: MAC addresses] --> E[Bits on the wire]
```

Typical header sizes: Ethernet 14 bytes, IPv4 20 bytes, IPv6 40 bytes, TCP 20 bytes (more with options), UDP 8 bytes. A standard Ethernet frame carries at most 1500 bytes of IP packet: this is the **MTU** (section 19).

**Debug in the same order a connection is made:** name → route → connection → encryption → application. Most network problems are found by checking those steps one at a time.

## 2. Local networks: Ethernet, MAC addresses, ARP, and VLANs

- **MAC address**: a hardware address of a network interface, such as `52:54:00:12:34:56`. Used only on the local network segment.
- **Switch**: forwards Ethernet frames to the right port based on MAC addresses.
- **ARP** (Address Resolution Protocol): "who has IP 10.0.0.1? Tell me your MAC". Before sending to an IP on the same subnet, a host asks via ARP and caches the answer. IPv6 uses NDP (Neighbor Discovery) instead.
- **VLAN**: splits one physical switch network into separate logical networks, using a 4-byte tag (IDs 1–4094).

```bash
ip link              # interfaces and their MAC addresses
ip neigh             # ARP/NDP cache: IP -> MAC of neighbors
```

**Why you care:** if two hosts on the same subnet cannot talk, check the ARP cache (`FAILED` or `INCOMPLETE` entries), duplicate IP addresses, and VLAN membership. In the cloud the provider handles this layer for you, so problems there are rare.

## 3. IP addresses and subnets

### IPv4 addresses

An IPv4 address is 32 bits, written as four numbers from 0 to 255: `192.168.10.77`. Each number is 8 bits.

### CIDR notation and subnet masks

`192.168.10.0/24` means "the first 24 bits are the network part; the remaining 8 bits identify hosts". The **prefix length** after the slash decides the size:

| Prefix | Subnet mask | Addresses | Typical use |
|---|---|---|---|
| /32 | 255.255.255.255 | 1 | A single host (firewall rules, routes) |
| /30 | 255.255.255.252 | 4 | Point-to-point links |
| /28 | 255.255.255.240 | 16 | Small cloud subnets |
| /26 | 255.255.255.192 | 64 | Small subnets |
| /24 | 255.255.255.0 | 256 | A classic "office" or app subnet |
| /20 | 255.255.240.0 | 4,096 | Larger cloud subnets, Kubernetes pods |
| /16 | 255.255.0.0 | 65,536 | A whole cloud VPC |
| /8 | 255.0.0.0 | 16,777,216 | The whole 10.x range |

**Formula:** addresses = 2^(32 − prefix). A /26 has 2^6 = 64 addresses.

Traditionally the first address is the **network address** and the last is the **broadcast address**, so a /24 has 254 usable hosts. Cloud providers reserve extra addresses in every subnet: AWS and Azure reserve 5, Google Cloud reserves 4. Always check your provider's rules when sizing subnets.

### Worked example: which subnet is 192.168.10.77/26 in?

A /26 has 64 addresses, so subnets start at multiples of 64 in the last number: .0, .64, .128, .192. 77 falls between 64 and 127:

- Network: `192.168.10.64`
- First host: `192.168.10.65`
- Last host: `192.168.10.126`
- Broadcast: `192.168.10.127`

Let Python do the math when it matters:

```bash
python3 -c "import ipaddress as i; n=i.ip_network('192.168.10.77/26', strict=False); print(n, n.broadcast_address, n.num_addresses)"
# 192.168.10.64/26 192.168.10.127 64
python3 -c "import ipaddress as i; print([str(s) for s in i.ip_network('10.0.0.0/16').subnets(new_prefix=18)])"
# ['10.0.0.0/18', '10.0.64.0/18', '10.0.128.0/18', '10.0.192.0/18']
```

### Special address ranges

| Range | Purpose |
|---|---|
| `10.0.0.0/8`, `172.16.0.0/12`, `192.168.0.0/16` | Private networks (RFC 1918); not routed on the internet |
| `100.64.0.0/10` | Carrier-grade NAT shared space; also used inside some cloud and Kubernetes setups |
| `127.0.0.0/8` | Loopback: the host itself |
| `169.254.0.0/16` | Link-local; cloud instance metadata lives at `169.254.169.254` |
| `192.0.2.0/24`, `198.51.100.0/24`, `203.0.113.0/24` | Reserved for documentation and examples |
| `224.0.0.0/4` | Multicast |
| `0.0.0.0/0` | "Everything": the default route |

**Common mistake: overlapping ranges.** If two networks both use `10.0.0.0/16`, you can never connect them directly (VPN, peering) without painful NAT. Plan address space before you build (section 22).

## 4. IPv6 essentials

IPv4 ran out of free addresses. IPv6 has 128-bit addresses, written in hexadecimal groups: `2001:db8:0:0:0:0:0:1`, shortened to `2001:db8::1` (`::` replaces one run of zero groups).

| Concept | IPv6 |
|---|---|
| Standard subnet size | /64 |
| Loopback | `::1` |
| Link-local (every interface has one) | `fe80::/10` |
| Private (unique local) | `fc00::/7`, in practice `fd00::/8` |
| Global addresses | `2000::/3` |
| Documentation | `2001:db8::/32` |
| Neighbor discovery | NDP (replaces ARP) |
| Address configuration | SLAAC (automatic) or DHCPv6 |

**Things that surprise IPv4 people:**
- Hosts usually have several IPv6 addresses at once (link-local plus one or more global).
- There is normally no NAT; firewalls do the protecting.
- Clients that have both IPv4 and IPv6 try both and use whichever connects first ("Happy Eyeballs"). A broken IPv6 path can therefore cause *slowness* rather than failure.
- `curl -4` and `curl -6` force one family, which is a quick test.

## 5. Routing: how packets find their way

**What a route is.** A rule saying "to reach these addresses, send packets to this next hop through this interface". Every host and router has a **routing table**.

```bash
ip route
# default via 10.0.0.1 dev eth0            <- everything else goes to the gateway
# 10.0.0.0/24 dev eth0 proto kernel        <- local subnet: deliver directly
# 172.17.0.0/16 dev docker0                <- containers on this host

ip route get 8.8.8.8
# 8.8.8.8 via 10.0.0.1 dev eth0 src 10.0.0.15   <- the route and source IP actually chosen
```

**Longest prefix match.** If several routes match, the most specific one (longest prefix) wins. `10.0.5.0/24` beats `10.0.0.0/16`, which beats `0.0.0.0/0`.

**The return path matters too.** A connection needs routes in *both* directions. If traffic goes out through one firewall and comes back through another (asymmetric routing), a stateful firewall that never saw the outbound packet drops the reply. Symptom: "only one subnet can't connect".

**traceroute** sends packets with a short time-to-live (TTL): each router decrements it, and the router where it reaches zero replies. This reveals each hop:

```bash
traceroute -n example.com          # UDP probes by default on Linux
sudo traceroute -T -p 443 -n example.com   # TCP probes to port 443 (passes more firewalls)
mtr -rwzc 50 example.com           # traceroute + ping combined: loss and latency per hop
```

A row of `* * *` usually means a router does not answer traceroute probes, not that traffic stops there. Look at whether the *final* destination answers.

## 6. TCP and UDP

### Ports

An IP address identifies a host; a **port** (0–65535) identifies a program on it. A connection is identified by five things: protocol, source IP, source port, destination IP, destination port.

- Well-known ports: 22 SSH, 53 DNS, 80 HTTP, 443 HTTPS, 5432 PostgreSQL, 6379 Redis.
- **Ephemeral ports**: the random source ports a client uses for outgoing connections. On Linux the default range is 32768–60999 (`net.ipv4.ip_local_port_range`).

### TCP: reliable, ordered streams

TCP guarantees data arrives complete and in order, or the connection reports an error.

**Opening a connection (the three-way handshake):**

```mermaid
sequenceDiagram
  participant C as Client
  participant S as Server
  C->>S: SYN (I want to connect)
  S->>C: SYN-ACK (OK, I acknowledge)
  C->>S: ACK (connection established)
  C->>S: Data...
  C->>S: FIN (I am done sending)
  S->>C: ACK, then FIN
  C->>S: ACK
```

The handshake costs one full round trip before any data flows. That is why connection reuse (keep-alive) matters for latency.

**TCP states you will see in `ss`:**

| State | Meaning | Worry when |
|---|---|---|
| `LISTEN` | Server waiting for connections | Missing: nothing is listening |
| `SYN-SENT` | Client sent SYN, no answer yet | Many: destination unreachable or filtered |
| `SYN-RECV` | Server got SYN, waiting for final ACK | Many: SYN flood or broken return path |
| `ESTABLISHED` | Open connection | Huge numbers: connection leak |
| `CLOSE-WAIT` | The other side closed; *our program has not closed its socket* | Growing: application bug (sockets never closed) |
| `TIME-WAIT` | We closed first; waiting about 60 seconds before reusing the port pair | Tens of thousands: many short connections; use keep-alive or pooling |
| `FIN-WAIT-2` | We closed; waiting for the other side | Many: peer not closing |

```bash
ss -tan | awk 'NR>1 {print $1}' | sort | uniq -c | sort -rn   # count connections by state
```

### What the three classic errors mean

| Error | What happened on the network | Typical cause |
|---|---|---|
| **Connection refused** | The SYN reached the host, which replied with a reset (RST) | Nothing listening on that port, or a firewall that rejects |
| **Connection timed out** | No reply at all | A firewall silently dropping, wrong route, host down |
| **Connection reset by peer** | An established connection got an RST | The program crashed, a proxy or load balancer closed an idle connection, or a middlebox interfered |

"Refused" is actually good news: you reached the machine. "Timeout" means something in the path is dropping packets.

### UDP: fast, no guarantees

UDP sends independent datagrams with no handshake, no retransmission, and no ordering. Used by DNS, QUIC (HTTP/3), video and voice, and metrics agents. Applications handle loss themselves. A UDP "connection" cannot be refused in the TCP sense; you usually just get no answer.

## 7. Inside TCP: reliability, windows, and congestion (advanced)

- **Acknowledgements and retransmission.** The receiver acknowledges data; if no acknowledgement arrives in time, the sender retransmits. Retransmissions mean packet loss and add latency. Check with `ss -ti` (look at `retrans`) or `nstat -az TcpRetransSegs`.
- **Flow control.** The receiver advertises a **window**: how much unacknowledged data it can accept. A slow reader shrinks the window and slows the sender.
- **Congestion control.** The sender also limits itself to avoid overloading the network. A new connection starts slowly (**slow start**) and speeds up as acknowledgements arrive, then backs off when it detects loss. Linux uses CUBIC by default; Google's BBR estimates bandwidth and delay instead of reacting only to loss. This is why a single new TCP connection cannot instantly use a fast link.
- **Bandwidth-delay product (BDP).** To keep a link full, the window must hold bandwidth × round-trip time of data. A 1 Gbit/s link with 100 ms RTT needs 1,000,000,000 / 8 × 0.1 = 12.5 MB in flight. Small buffers on long-distance links cap throughput no matter how fast the link is (tuning in chapter 59).
- **Nagle's algorithm and delayed ACKs.** TCP may hold back small writes to combine them. Together with delayed acknowledgements this can add tens of milliseconds to request/response protocols; latency-sensitive programs set `TCP_NODELAY`.
- **Keepalives.** Optional probes on idle connections that detect dead peers and stop NAT devices and load balancers from silently dropping idle connections.
- **Listen backlog.** When connections arrive faster than the program accepts them, they queue. If the queue (`net.core.somaxconn` and the program's own backlog) overflows, new connections are dropped and clients see timeouts.

## 8. NAT, firewalls, and connection tracking

### NAT (network address translation)

NAT rewrites addresses as packets pass through a device.

| Type | Does | Example |
|---|---|---|
| **Source NAT (SNAT)** | Rewrites the *source* address of outgoing traffic | Private servers reach the internet through one public IP (a cloud NAT gateway) |
| **Destination NAT (DNAT)** | Rewrites the *destination* of incoming traffic | Port forwarding; Kubernetes Services; load balancers |
| **PAT / masquerade** | SNAT that also rewrites ports so many hosts share one IP | Home routers, NAT gateways |

**Port exhaustion.** When many internal clients talk to the *same* destination through one public IP, the NAT device can run out of source ports for that destination. Symptoms: intermittent connection failures that grow with traffic. Fixes: connection reuse (keep-alive, pools), more NAT IPs, or private endpoints that bypass NAT.

### Firewalls

| Type | Remembers connections? | Examples |
|---|---|---|
| Stateless | No: rules must allow both directions explicitly | AWS network ACLs, simple router ACLs |
| Stateful | Yes: return traffic for an allowed connection is allowed automatically | Linux nftables/iptables with conntrack, AWS security groups, Azure NSGs |

A firewall that **drops** causes timeouts; one that **rejects** causes "connection refused" or ICMP errors. Dropping hides your hosts from scanners; rejecting gives clearer errors. Chapter 56 covers firewall design.

### Connection tracking (conntrack)

Linux tracks every connection that passes through NAT or stateful rules in a table. If it fills up, new connections are dropped and the kernel logs `nf_conntrack: table full, dropping packet`. Busy NAT hosts and Kubernetes nodes can hit this.

```bash
sudo conntrack -C                                  # current entries (conntrack-tools package)
cat /proc/sys/net/netfilter/nf_conntrack_max       # the limit
```

## 9. DNS: how names become addresses

### The idea

DNS is a distributed, cached phone book: it turns `www.example.com` into an IP address (and stores other data, such as mail servers).

### The pieces

| Part | Role |
|---|---|
| **Stub resolver** | The small client in your OS or app that asks a resolver |
| **Recursive resolver** | Does the work of finding the answer and caches it (your company resolver, your cloud VPC resolver, 8.8.8.8, 1.1.1.1) |
| **Root servers** | Know where each top-level domain's servers are |
| **TLD servers** | Know where each domain's servers are (`.com`, `.org`, `.io`) |
| **Authoritative servers** | Hold the real records for a domain (Route 53, Cloud DNS, Azure DNS, your own) |

### A lookup, step by step

```mermaid
sequenceDiagram
  participant A as Your app
  participant R as Recursive resolver
  participant Root as Root server
  participant T as .com server
  participant Auth as example.com server
  A->>R: www.example.com?
  R->>Root: www.example.com?
  Root->>R: ask the .com servers
  R->>T: www.example.com?
  T->>R: ask example.com's servers
  R->>Auth: www.example.com?
  Auth->>R: 203.0.113.10, TTL 300
  R->>A: 203.0.113.10 (and caches it for 300 s)
```

Caches at every level make most lookups instant: your app, the OS, and the recursive resolver all remember answers until their **TTL** (time to live) expires.

### Record types

| Type | Holds | Example |
|---|---|---|
| A | IPv4 address | `www → 203.0.113.10` |
| AAAA | IPv6 address | `www → 2001:db8::10` |
| CNAME | An alias to another name | `shop → shops.cdn-provider.net` |
| MX | Mail servers, with priority | `10 mail.example.com` |
| TXT | Free text: domain ownership checks, SPF, DKIM | `"v=spf1 include:_spf.example.net -all"` |
| NS | The authoritative servers of a zone | `ns1.example-dns.net` |
| SOA | Zone administrative info, including the negative-caching TTL | |
| PTR | Reverse lookup: IP → name | `10.113.0.203.in-addr.arpa → www.example.com` |
| SRV | Host and port for a service | `_sip._tcp.example.com` |
| CAA | Which certificate authorities may issue certificates for the domain | `0 issue "letsencrypt.org"` |

**A CNAME cannot sit at the zone apex** (`example.com` itself), because the apex must also hold SOA and NS records and a CNAME cannot coexist with other records. DNS providers offer workarounds called ALIAS, ANAME, or "CNAME flattening".

### TTL and caching, and why "DNS propagation" is a myth

DNS changes do not propagate; old answers simply sit in caches until their TTL runs out. Some clients and applications also cache longer than they should, and existing TCP connections keep using the old address no matter what DNS says.

**Before a migration:** lower the TTL (for example from 3600 to 60) *at least one old-TTL period ahead*, so caches already hold short-lived answers when you switch.

**Negative caching:** "this name does not exist" (NXDOMAIN) answers are cached too, for a time set in the zone's SOA record. Creating a record right after someone looked it up can appear not to work for a while.

### Response codes

| Status | Meaning |
|---|---|
| `NOERROR` with an answer | Success |
| `NOERROR` with no answer | The name exists but has no record of that type (often a missing AAAA record) |
| `NXDOMAIN` | The name does not exist |
| `SERVFAIL` | The resolver could not get a valid answer (authoritative servers unreachable, DNSSEC failure) |
| `REFUSED` | The server will not answer you (for example a private resolver queried from outside) |

## 10. DNS in practice

### Tools

```bash
dig www.example.com                  # full answer, with TTL and status
dig +short www.example.com           # just the addresses
dig AAAA www.example.com             # a specific record type
dig @1.1.1.1 www.example.com         # ask a specific resolver
dig +trace www.example.com           # follow the delegation from the root yourself
dig -x 203.0.113.10                  # reverse lookup
dig NS example.com +short            # who is authoritative
getent hosts www.example.com         # resolve exactly as programs do (hosts file, then DNS)
resolvectl query www.example.com     # on systemd-resolved hosts
```

**`dig` and your application can disagree.** `dig` talks to DNS directly. Programs use the system resolver path: `/etc/hosts` first (as configured in `/etc/nsswitch.conf`), then the servers in `/etc/resolv.conf`, which on many distributions is a local stub (`127.0.0.53`) run by systemd-resolved. When debugging "the app can't resolve", use `getent hosts`.

### /etc/resolv.conf options that matter

```text
nameserver 10.0.0.2
search corp.example.com svc.cluster.local
options ndots:5 timeout:2 attempts:2
```

- `search`: suffixes tried for short names. `db` may be tried as `db.corp.example.com`, then `db.svc.cluster.local`.
- `ndots`: names with fewer dots than this are tried with the search suffixes *first*. Kubernetes sets `ndots:5`, so looking up `api.example.com` (2 dots) first tries several cluster suffixes, multiplying DNS traffic (chapter 51). A trailing dot (`api.example.com.`) marks a name as complete and skips the search list.
- `timeout` and `attempts`: a dead first nameserver adds this delay to *every* lookup.

### Split-horizon and private DNS

The same name can return different answers inside and outside a network: a private IP for internal callers, a public IP for the internet. Cloud **private endpoints** depend on this. The classic failure: a private zone exists but is not linked to the caller's network, so the name resolves to the *public* address and the connection fails or bypasses security controls. Always resolve from the actual calling machine or pod.

### Common DNS failures

| Symptom | Check | Likely cause |
|---|---|---|
| Works by IP, fails by name | `getent hosts NAME` on the caller | Resolver config, search domains, `/etc/hosts` entry |
| Intermittent slow requests (seconds) | Time a lookup repeatedly; check each nameserver | One dead resolver in the list; UDP packet loss |
| New record "does not work" | `dig @authoritative` vs `dig @your-resolver` | Cached negative answer or old TTL |
| Private endpoint goes public | Resolve from the caller's network | Private zone not linked to that network |
| Only some clients fail | Compare resolvers used | Split-horizon differences, VPN DNS settings |
| `SERVFAIL` for one domain | `dig +trace`, `dig +cd` (skip DNSSEC checking) | Authoritative servers down, or broken DNSSEC signatures |

## 11. DNS deeper: transport, security, and anycast (advanced)

- **UDP and TCP.** DNS normally uses UDP port 53. Large answers set the "truncated" flag and the client retries over TCP 53, so firewalls must allow TCP 53 too. EDNS0 lets UDP carry larger answers.
- **DNSSEC** adds signatures (RRSIG records) that resolvers verify through a chain of keys (DNSKEY and DS records) up to the root. It proves an answer is **authentic**; it does not encrypt anything. A mistake in key rollover makes the whole domain fail (`SERVFAIL`) for validating resolvers.
- **Encrypted DNS.** DNS over TLS (port 853) and DNS over HTTPS (port 443) hide queries from the network path. Browsers may use DoH directly, bypassing corporate resolvers, which affects internal name resolution and monitoring.
- **Anycast.** Many DNS providers announce the same IP address from dozens of locations, and the internet routes you to the nearest one. This is how root and large resolvers survive heavy load and attacks.
- **Delegation and glue.** A parent zone delegates a subdomain with NS records; if the name servers live inside that subdomain, the parent must also provide their IPs ("glue records").
- **DNS is a critical dependency.** If your resolvers or your DNS provider fail, almost everything fails. Monitor resolution latency and errors, run redundant resolvers, and know your provider's failure modes (chapter 46).

## 12. TLS: encryption and identity

### What TLS gives you

1. **Confidentiality**: nobody on the path can read the data.
2. **Integrity**: nobody can change it without detection.
3. **Authentication**: you know you are talking to the real server (and, with mutual TLS, the server knows the client).

HTTPS is HTTP inside TLS. TLS 1.3 (2018) is current; TLS 1.2 is still common; TLS 1.0 and 1.1 are deprecated and should be disabled.

### The TLS 1.3 handshake

```mermaid
sequenceDiagram
  participant C as Client
  participant S as Server
  C->>S: ClientHello: versions, ciphers, key share, SNI hostname, ALPN protocols
  S->>C: ServerHello: chosen key share
  S->>C: Encrypted: certificate, proof of key ownership, Finished
  C->>S: Finished (client checks certificate first)
  C->>S: Encrypted HTTP request
```

TLS 1.3 needs one round trip (TLS 1.2 needed two). Both sides derive the same secret keys from their key shares (Diffie-Hellman), which also gives **forward secrecy**: stealing the server's private key later does not decrypt old traffic.

- **SNI** (Server Name Indication): the client names the host it wants, so one IP can serve many sites with different certificates. Sent in the clear unless Encrypted Client Hello is used.
- **ALPN**: client and server agree on the application protocol, such as `h2` (HTTP/2) or `http/1.1`.
- **0-RTT resumption** lets a returning client send data immediately, but that data can be replayed by an attacker, so only safe, idempotent requests should use it.

### Certificates and the chain of trust

A certificate binds a public key to names, and is signed by a **certificate authority (CA)**.

```text
Root CA (in your OS/browser trust store)
  └── Intermediate CA (sent by the server)
        └── Leaf certificate for www.example.com (sent by the server)
```

The client checks that:
1. The chain leads to a root it trusts.
2. The hostname it requested is listed in the certificate's **Subject Alternative Name (SAN)** field. Modern clients ignore the old Common Name field.
3. The current time is within the validity period, so clock errors break TLS.
4. The key usage allows TLS server authentication.

The **server must send the intermediate certificate(s)**. Browsers sometimes repair a missing intermediate on their own, while `curl`, Java, and Go clients fail, which makes "works in my browser, fails in my service" a classic.

**Mutual TLS (mTLS)**: the client also presents a certificate. It proves *who* the client is; the server still has to decide what that client is allowed to do (authorization).

## 13. Working with certificates

```bash
# See the certificate a server presents (SNI matters: always pass -servername)
openssl s_client -connect www.example.com:443 -servername www.example.com </dev/null 2>/dev/null \
  | openssl x509 -noout -subject -issuer -dates -ext subjectAltName

# Show the full chain the server sends
openssl s_client -connect www.example.com:443 -servername www.example.com -showcerts </dev/null

# Days until a local certificate expires
openssl x509 -in cert.pem -noout -enddate

# Does this private key match this certificate? (the two hashes must be equal)
openssl x509 -in cert.pem -noout -pubkey | openssl sha256
openssl pkey -in key.pem -pubout | openssl sha256

# Let curl show the TLS handshake and certificate checks
curl -v https://www.example.com -o /dev/null
```

| Error | Meaning | Fix |
|---|---|---|
| `certificate has expired` | Past its end date | Renew; automate renewal and monitor expiry |
| `unable to get local issuer certificate` | Chain incomplete or root not trusted | Serve the intermediate; add your private CA to the client's trust store |
| `hostname mismatch` / `does not match` | Requested name not in the SAN list | Issue a certificate covering that name; check SNI |
| `self-signed certificate in certificate chain` | A private CA or a corporate TLS-inspecting proxy | Trust the right CA explicitly; never disable verification |
| `certificate is not yet valid` | Client clock is behind | Fix time sync |
| `handshake failure` / `no shared cipher` | Protocol or cipher mismatch | Align TLS versions and cipher policies |

Never fix TLS errors with `curl -k` or `verify=False` in code. That turns off the protection completely. Chapter 60 covers certificate automation and private CAs.

## 14. HTTP in brief, and HTTP/2 and HTTP/3

HTTP is a request/response protocol: a method (`GET`, `POST`, ...), a path, headers, and an optional body; the response has a status code, headers, and a body. Status code classes: 2xx success, 3xx redirect, 4xx client error, 5xx server error. Chapter 48 covers HTTP and API design in depth.

| Version | Transport | Key feature | Limitation |
|---|---|---|---|
| HTTP/1.1 | TCP | Keep-alive connections | One request at a time per connection, so browsers open several connections |
| HTTP/2 | TCP + TLS | Many parallel requests (streams) over one connection; header compression | A lost TCP packet stalls *all* streams (head-of-line blocking) |
| HTTP/3 | QUIC over UDP | Streams independent at transport level; faster handshake; survives IP changes (Wi-Fi to mobile) | UDP 443 must be allowed; harder to inspect |

Long-lived HTTP/2 or gRPC connections affect load balancing: a layer-4 balancer spreads *connections*, not requests, so one busy connection can pin all its traffic to one backend (chapter 55).

## 15. Load balancers and proxies in brief

| | Layer 4 (transport) load balancer | Layer 7 (application) load balancer |
|---|---|---|
| Understands | IP addresses and ports | HTTP: hosts, paths, headers, cookies |
| TLS | Usually passes it through | Usually terminates it |
| Routing options | By connection | By URL, host, header; retries; redirects |
| Client IP | Often preserved | Passed in `X-Forwarded-For` |
| Examples | AWS NLB, Google passthrough network LB, Linux IPVS | AWS ALB, NGINX, HAProxy, Envoy, Azure Application Gateway |

A **reverse proxy** sits in front of servers and accepts client connections on their behalf; a **forward proxy** sits in front of clients and makes requests for them (corporate web proxies). Both terminate one connection and open another, so **each hop has its own timeouts and its own TLS**. A successful TLS handshake with the load balancer tells you nothing about the connection behind it. Chapter 55 goes deep.

## 16. VPNs, tunnels, and private connectivity

| Option | What it is | Typical use |
|---|---|---|
| Site-to-site IPsec VPN | Encrypted tunnel between two networks over the internet | Office or data center to cloud |
| WireGuard | Modern, simple, fast VPN protocol | Server-to-server links, remote access |
| Remote-access VPN | A user's device joins the private network | Employees working remotely (often replaced by zero-trust access, chapter 56) |
| Dedicated circuits | Private links from the provider (AWS Direct Connect, Azure ExpressRoute, Google Cloud Interconnect) | Steady, high-volume, or latency-sensitive hybrid traffic |
| Peering and transit hubs | Connecting private cloud networks to each other | Multi-VPC and multi-account designs (chapter 18) |
| Overlays (VXLAN, Geneve) | Wraps packets inside UDP packets | Kubernetes networking, virtual networks |

Every tunnel adds headers, which reduces the space for data. This is the most common cause of MTU problems (section 19).

## 17. The network toolbox

| Question | Tool | Example |
|---|---|---|
| Is the host reachable at all? | `ping` | `ping -c 3 10.0.0.5` (ICMP can be blocked; failure is not proof) |
| Which path do packets take? | `traceroute`, `mtr` | `mtr -rwzc 50 host` |
| Does the name resolve, and to what? | `dig`, `getent` | `dig +short host`; `getent hosts host` |
| Is a TCP port open? | `nc`, `curl` | `nc -vz -w 3 db.internal 5432` |
| What is listening here? | `ss` | `sudo ss -tlnp` |
| What does the HTTP request do? | `curl` | `curl -v https://host/healthz` |
| What certificate is served? | `openssl s_client` | Section 13 |
| What is actually on the wire? | `tcpdump` | Section 18 |
| How fast is the link? | `iperf3` | `iperf3 -s` on one host, `iperf3 -c HOST` on the other |
| Which interface/route will be used? | `ip route get` | `ip route get 10.20.0.7` |

**curl's timing breakdown** shows where the time goes:

```bash
curl -o /dev/null -s -w '
  dns lookup:   %{time_namelookup}s
  tcp connect:  %{time_connect}s
  tls done:     %{time_appconnect}s
  first byte:   %{time_starttransfer}s
  total:        %{time_total}s
' https://www.example.com/
```

Each value is cumulative from the start. A large jump between `tls done` and `first byte` means the server is slow; a large `dns lookup` means resolution is slow.

**Test against a specific IP without changing DNS:**

```bash
curl --resolve www.example.com:443:203.0.113.10 https://www.example.com/   # keeps the right Host and SNI
```

## 18. Seeing packets with tcpdump

```bash
sudo tcpdump -ni eth0 host 10.0.0.5 and port 443        # live, numeric output
sudo tcpdump -ni any -c 20 'tcp[tcpflags] & (tcp-syn|tcp-rst) != 0'   # only SYNs and resets
sudo tcpdump -ni eth0 -w /tmp/capture.pcap port 5432     # save for Wireshark
tcpdump -nr /tmp/capture.pcap | head                     # read a saved capture
```

Reading the TCP flags in the output:

| Flag shown | Meaning |
|---|---|
| `[S]` | SYN: connection request |
| `[S.]` | SYN-ACK: server accepts |
| `[.]` | ACK |
| `[P.]` | Data being pushed |
| `[F.]` | FIN: closing |
| `[R]` or `[R.]` | Reset: refused or aborted |

**How to read a failure:** client sends `[S]` and nothing comes back, repeatedly → packets are dropped (firewall, routing). `[S]` answered by `[R.]` → port closed. Handshake completes and then `[R]` → the application or a middlebox killed the connection.

Captures can contain passwords, tokens, and customer data. Capture only what you need, only where you are authorized, and delete captures when done.

## 19. MTU and fragmentation problems

**What MTU is.** The largest packet a link carries, normally 1500 bytes on Ethernet. Tunnels and overlays (VPNs, VXLAN) add headers, so the usable size inside them is smaller. Some cloud networks support larger "jumbo" frames internally.

**How it breaks.** Large packets that do not fit are either fragmented or, for TCP with the "don't fragment" bit set, dropped with an ICMP "fragmentation needed" message telling the sender to use smaller packets (Path MTU Discovery). If a firewall blocks that ICMP message, the sender never learns, and large packets vanish: an **MTU black hole**.

**Classic symptoms:**
- Small requests work; large responses hang.
- SSH connects, but the session freezes when a command prints a lot of output.
- TLS handshakes stall at the certificate (certificates are large).
- Problems appear only over the VPN.

**Test it:**

```bash
ping -M do -s 1472 10.0.0.5      # 1472 bytes of data + 28 bytes of headers = 1500; "do" forbids fragmentation
ping -M do -s 1400 10.0.0.5      # if this works and 1472 fails, the path MTU is below 1500
tracepath -n 10.0.0.5            # reports the discovered path MTU
```

**Fixes:** allow the ICMP "fragmentation needed" message (IPv4 type 3 code 4, IPv6 "packet too big") through firewalls; lower the interface MTU on tunnel interfaces; or clamp the TCP MSS on the tunnel router so endpoints send smaller segments.

## 20. Network performance basics

- **Latency** is the time for one round trip. **Bandwidth** is how much data per second a link can carry. A small API call is limited by latency; a large file transfer by bandwidth (and by the TCP window, section 7).
- **Physics sets a floor.** Light in fiber travels about 200,000 km per second, so every 1,000 km of fiber adds about 10 ms of round-trip time. A request across an ocean cannot be faster than tens of milliseconds, whatever the hardware.
- **Round trips add up.** A new HTTPS connection needs a TCP handshake (1 round trip) plus a TLS 1.3 handshake (1 round trip) before the request itself (1 round trip). At 80 ms RTT, the first byte arrives after about 240 ms plus server time. Connection reuse, HTTP/2, HTTP/3, and CDNs (chapter 46) exist to cut these round trips.
- **Rough intuition for cloud networks:** within one availability zone, round trips are typically well under a millisecond; across zones in one region, around a millisecond or two; across regions, tens to hundreds of milliseconds. Measure your own paths with `ping` and `mtr` rather than relying on rules of thumb.

## 21. What happens when you open https://shop.example.com

A complete walk-through, the classic interview question:

1. **Browser cache and connection reuse.** If the browser already has an open connection to this host, it skips straight to step 6.
2. **DNS.** The browser and OS check their caches, then ask the recursive resolver, which (if not cached) walks root → `.com` → `example.com`'s authoritative servers. The answer might be a CNAME to a CDN, which resolves to the CDN edge nearest to you.
3. **Route.** The OS picks a route (`ip route get`) and the source address; on the local network, ARP finds the gateway's MAC address.
4. **TCP handshake** (or a QUIC handshake for HTTP/3) with the CDN edge or load balancer: one round trip.
5. **TLS handshake.** The client sends SNI `shop.example.com`; the edge presents a certificate; the browser verifies the chain, the hostname, and the dates; keys are agreed.
6. **HTTP request.** `GET /` with headers (Host, cookies, Accept).
7. **At the edge.** The CDN serves from cache if possible; otherwise it forwards to the origin load balancer (a new connection, with its own TLS).
8. **Load balancer** picks a healthy backend server and forwards the request, adding `X-Forwarded-For`.
9. **Application** handles the request: reads a cache, queries a database through a connection pool, calls other services, each a network hop with its own timeout.
10. **Response** flows back through each hop; the browser renders the page and fetches more resources (often reusing the connection).

Every arrow in this path can fail independently and has its own timeout and owner. Strong answers mention caching, connection reuse, and where TLS terminates.

## 22. Designing networks (for senior engineers)

### Plan IP address space early

- Give every environment, region, and account its own non-overlapping range from a central plan (IPAM). Overlaps are cheap to avoid and very expensive to fix.
- Leave room to grow: Kubernetes pods, new regions, acquisitions, and partner connections all need addresses.
- Decide your IPv6 approach deliberately: dual-stack, IPv6-only internal networks, or IPv4 for now with a dated plan.

### Treat DNS as critical infrastructure

- Run redundant resolvers in every network; monitor query latency, errors, and `SERVFAIL` rates.
- Keep a clear model for private zones: which networks are linked to which zones, and who owns each zone.
- Manage records as code, with review, and keep TTLs appropriate to how quickly each record needs to change.

### Decide where TLS terminates, and encrypt inside too

- Write down every place TLS is terminated (CDN, load balancer, mesh proxy, application) and how each next hop is protected.
- Automate certificate issuance and renewal everywhere; monitor expiry centrally (chapter 60).
- Plan for crypto agility: major browsers and CDNs have started enabling hybrid post-quantum key exchange in TLS 1.3. Inventory where you control TLS libraries and settings so you can adopt changes like this without a scramble.

### Budget timeouts across hops

A client with a 5-second deadline that calls a gateway, which retries a service 3 times, which calls a database with a 10-second timeout, will exceed its deadline and multiply load during an outage. Set timeouts so each inner hop gives up before the outer one, and avoid retries at several layers (chapters 38 and 48).

### Observe the network

Collect flow logs, load balancer metrics, DNS metrics, and TLS expiry; run synthetic probes from where your users and dependent services actually are. Test failover from a real client location, not only from the cloud console.

## 23. Troubleshooting guide

### A layer-by-layer method

Work from the **caller's** machine, network, and identity, in this order:

```bash
# 1. Name: does it resolve, and to the address you expect?
getent hosts api.example.internal
dig +short api.example.internal

# 2. Route: which way will packets go?
ip route get 10.20.0.7

# 3. Connection: can TCP connect?
nc -vz -w 3 api.example.internal 443

# 4. Encryption: does TLS succeed with the right name?
openssl s_client -connect api.example.internal:443 -servername api.example.internal </dev/null

# 5. Application: what does the service answer?
curl -sv --max-time 10 https://api.example.internal/healthz
```

Stop at the first step that fails; that is where the problem is.

### Symptom → cause → fix

| Symptom | Likely cause | What to check |
|---|---|---|
| Connection refused | Nothing listening, wrong port, or a rejecting firewall | `ss -tlnp` on the server; listening on 127.0.0.1 vs 0.0.0.0 |
| Connection timed out | Firewall dropping, missing route, wrong security group | Security groups/NACLs both directions, routes, `tcpdump` on both ends |
| Connection reset mid-request | App crash, idle timeout on a proxy or load balancer, NAT expiry | Proxy and LB idle timeouts versus keep-alive settings |
| Works by IP, fails by name | DNS, search domains, Host header or SNI | `getent hosts` on the caller; `curl --resolve` |
| Intermittent failures that grow with load | NAT or ephemeral port exhaustion, conntrack table full | NAT metrics, `ss -s` (TIME-WAIT), `dmesg` for conntrack messages |
| Small requests work, large ones hang | MTU black hole | `ping -M do -s 1472`, `tracepath` |
| Slow first request, fast afterwards | DNS lookups, TLS handshakes, cold connection pools | curl timing breakdown |
| Every lookup takes 2+ seconds extra | First nameserver dead | `/etc/resolv.conf` order; time lookups per server |
| Only one subnet or zone fails | Route table, ACL, or asymmetric routing | Forward and return routes; firewall state |
| TLS fails right after a certificate rotation | Missing intermediate, old certificate still served somewhere | `openssl s_client -showcerts` against every endpoint |
| Private endpoint unreachable | Name resolving to public IP; private zone not linked | Resolve from the caller; check zone links |
| Slow only over IPv6 | Broken IPv6 path, clients try it first | `curl -4` vs `curl -6` |
| High retransmissions | Packet loss, congestion, bad NIC or cable | `mtr`, `ss -ti`, interface error counters |

## 24. Practice labs

### Lab 1: subnetting drills (basic)

Answer these, then check with Python's `ipaddress` module (section 3).

<details><summary>1. How many addresses does a /27 contain, and how many are usable in AWS?</summary>

32 addresses. AWS reserves 5 per subnet, leaving 27 usable.

</details>

<details><summary>2. What are the network, broadcast, and host range for 10.1.2.130/25?</summary>

Network 10.1.2.128, broadcast 10.1.2.255, hosts 10.1.2.129 to 10.1.2.254.

</details>

<details><summary>3. Split 10.0.0.0/16 into /20 subnets. How many, and what are the first three?</summary>

16 subnets of 4,096 addresses: 10.0.0.0/20, 10.0.16.0/20, 10.0.32.0/20, and so on up to 10.0.240.0/20.

</details>

<details><summary>4. Is 172.31.5.10 a private address?</summary>

Yes. 172.16.0.0/12 covers 172.16.0.0 to 172.31.255.255.

</details>

<details><summary>5. Do 10.0.0.0/16 and 10.0.128.0/17 overlap?</summary>

Yes. The /17 (10.0.128.0 to 10.0.255.255) lies entirely inside the /16.

</details>

### Lab 2: watch a TCP handshake (basic)

1. In terminal 1: `sudo tcpdump -ni lo port 8080`.
2. In terminal 2: `python3 -m http.server 8080 --bind 127.0.0.1`.
3. In terminal 3: `curl -s http://127.0.0.1:8080/ -o /dev/null`.
4. Identify `[S]`, `[S.]`, `[.]`, the data packets, and the `[F.]` close in the capture.
5. Stop the server and curl again. Find the `[R.]` reset and match it to "connection refused".

### Lab 3: refused versus timeout (intermediate, disposable VM)

```bash
python3 -m http.server 9000 &
sudo iptables -A INPUT -p tcp --dport 9000 -j REJECT --reject-with tcp-reset
curl -m 5 http://$(hostname -I | awk '{print $1}'):9000/   # refused immediately
sudo iptables -D INPUT -p tcp --dport 9000 -j REJECT --reject-with tcp-reset
sudo iptables -A INPUT -p tcp --dport 9000 -j DROP
curl -m 5 http://$(hostname -I | awk '{print $1}'):9000/   # times out after 5 s
sudo iptables -D INPUT -p tcp --dport 9000 -j DROP; kill %1
```

Explain which one a security team would prefer for an internet-facing host, and which one makes debugging easier.

### Lab 4: follow DNS from the root (intermediate)

1. Run `dig +trace www.wikipedia.org` and identify the root, TLD, and authoritative steps.
2. Run `dig www.wikipedia.org` twice against your resolver and watch the TTL count down (the answer is cached).
3. Add `127.0.0.1 www.wikipedia.org` to `/etc/hosts`. Compare `getent hosts www.wikipedia.org` with `dig +short www.wikipedia.org`. Explain the difference, then remove the line.

### Lab 5: time a request (intermediate)

Use the curl timing command from section 17 against three sites (one nearby, one on another continent). Calculate how much of the total time is DNS, TCP, TLS, and server time. Repeat with the same URL twice in one curl command (`curl ... URL URL`) and observe connection reuse.

### Lab 6: build your own certificate authority (advanced)

```bash
mkdir -p /tmp/ca && cd /tmp/ca
openssl req -x509 -newkey rsa:2048 -nodes -keyout ca.key -out ca.crt -days 30 -subj "/CN=Lab Root CA"
openssl req -newkey rsa:2048 -nodes -keyout server.key -out server.csr -subj "/CN=lab.local"
printf "subjectAltName=DNS:lab.local,IP:127.0.0.1\n" > san.ext
openssl x509 -req -in server.csr -CA ca.crt -CAkey ca.key -CAcreateserial -out server.crt -days 7 -extfile san.ext
openssl verify -CAfile ca.crt server.crt                       # expect: server.crt: OK
openssl s_server -accept 8443 -cert server.crt -key server.key -www &
curl --cacert ca.crt https://127.0.0.1:8443/ -o /dev/null -w '%{http_code}\n'   # trusted: works
curl https://127.0.0.1:8443/ -o /dev/null                       # not trusted: fails
kill %1
```

Then issue a certificate *without* the IP in its SAN and observe the hostname-mismatch error.

### Lab 7: find a path MTU (advanced)

On a host with a VPN or tunnel interface (or two network namespaces from chapter 02 with the MTU of one veth set to 1400 via `ip link set DEV mtu 1400`), find the largest working size with `ping -M do -s SIZE` and compare it to `tracepath`.

## 25. Interview questions

<details><summary><b>1. (Basic) What is the difference between TCP and UDP?</b></summary>

TCP is connection-based and reliable: a handshake opens the connection, data arrives complete and in order, and lost packets are retransmitted, with flow and congestion control. UDP sends independent datagrams with no handshake, no retransmission, and no ordering, so it is faster and simpler but the application must handle loss. DNS, QUIC, and streaming media use UDP; most APIs, databases, and SSH use TCP.

</details>

<details><summary><b>2. (Basic) What does a /24 mean, and how many addresses does it have?</b></summary>

The first 24 bits identify the network and the last 8 identify hosts, giving 2^8 = 256 addresses. Traditionally 254 are usable (network and broadcast excluded); cloud providers reserve a few more per subnet.

</details>

<details><summary><b>3. (Basic) Explain the TCP three-way handshake.</b></summary>

The client sends SYN, the server answers SYN-ACK, the client replies ACK, and the connection is established. It costs one round trip before data can flow, which is why connection reuse and keep-alive improve latency.

</details>

<details><summary><b>4. (Basic) What is the difference between "connection refused" and "connection timed out"?</b></summary>

Refused means the SYN reached the host and it answered with a reset: nothing is listening on the port, or a firewall rejects. Timed out means no answer came back: something is dropping packets (firewall, security group, routing) or the host is down. Refused proves you reached the machine; a timeout means look at the path.

</details>

<details><summary><b>5. (Basic) What happens when you type a URL in a browser?</b></summary>

Cache check, DNS resolution (possibly to a CDN), route selection, TCP (or QUIC) handshake, TLS handshake with SNI and certificate validation, the HTTP request, processing at the CDN, load balancer, and application (which makes its own network calls), and the response back through each hop. Mention connection reuse and that each hop has its own timeouts (section 21).

</details>

<details><summary><b>6. (Intermediate) Why can a DNS change take longer than its TTL to take effect?</b></summary>

Several caches hold the old answer (application, OS, resolver), some clients ignore or extend TTLs, negative answers are cached separately, and existing TCP connections keep using the old IP regardless of DNS. Lower the TTL well before a planned change, and expect long-lived connections to need draining.

</details>

<details><summary><b>7. (Intermediate) A service works by IP address but fails by hostname. What do you check?</b></summary>

What the name resolves to *from the caller* (`getent hosts`), search domains and ndots, `/etc/hosts` overrides, IPv4 versus IPv6 answers, and whether the server needs the right Host header or SNI to route the request or pick the certificate. `curl --resolve` tests the hostname path against a known IP.

</details>

<details><summary><b>8. (Intermediate) What is TIME-WAIT and when is it a problem?</b></summary>

After closing a connection first, a host keeps the connection's address/port pair reserved for about 60 seconds on Linux so delayed packets cannot be mistaken for a new connection. Tens of thousands of TIME-WAIT entries come from many short-lived outbound connections and can exhaust ephemeral ports toward one destination. Fix with keep-alive and connection pooling rather than kernel hacks.

</details>

<details><summary><b>9. (Intermediate) What does a growing number of CLOSE-WAIT connections mean?</b></summary>

The remote side closed the connection, but the local application has not closed its socket. It is almost always an application bug: a connection leak in error paths. It eventually exhausts file descriptors. Find the process with `ss -tanp state close-wait` and fix the code.

</details>

<details><summary><b>10. (Intermediate) Why does "it works in my browser" not prove a certificate is correct?</b></summary>

Browsers can fetch missing intermediate certificates themselves and have their own trust stores, while curl, Java, Go, and Python clients usually do not. If the server does not send the intermediate, non-browser clients fail. Check with `openssl s_client -showcerts` and `openssl verify`.

</details>

<details><summary><b>11. (Advanced) What is SNI and why does it matter?</b></summary>

Server Name Indication is the hostname the client puts in the TLS ClientHello, so a server hosting many sites on one IP can present the right certificate. Without the right SNI you get the default certificate and a hostname mismatch. That is why `openssl s_client` needs `-servername` and why testing an IP directly can show the wrong certificate.

</details>

<details><summary><b>12. (Advanced) Large responses hang, but small requests work. What is your hypothesis?</b></summary>

A path MTU problem: a tunnel or overlay lowers the MTU, and ICMP "fragmentation needed" messages are blocked, so large packets are silently dropped. Test with `ping -M do -s 1472` and `tracepath`. Fix by allowing the ICMP messages, lowering the MTU on the tunnel, or clamping TCP MSS.

</details>

<details><summary><b>13. (Advanced) Why might a single TCP connection not use the full bandwidth of a fast long-distance link?</b></summary>

Throughput is limited by window size divided by round-trip time. Filling the link needs a window of bandwidth × RTT (the bandwidth-delay product), for example 12.5 MB for 1 Gbit/s at 100 ms. Small socket buffers, slow start, or packet loss with loss-based congestion control keep the window smaller. Tune buffers, consider BBR, or use parallel streams.

</details>

<details><summary><b>14. (Advanced) What is NAT port exhaustion and how do you fix it?</b></summary>

A NAT device maps many internal connections to one public IP by changing source ports. Too many simultaneous connections to the *same* destination run out of available ports, so new connections fail intermittently, worst at peak load. Fix with connection reuse (keep-alive, pools), additional NAT IPs, or private endpoints that avoid NAT.

</details>

<details><summary><b>15. (Senior) How would you design IP addressing for a company moving to the cloud?</b></summary>

Create a central address plan that never overlaps existing on-premises ranges, reserve blocks per region and environment with room for growth (including Kubernetes pod ranges), manage allocations in an IPAM tool, and document the routing model (hub-and-spoke or transit). Decide early on IPv6 and on how partner and acquisition networks will connect.

</details>

<details><summary><b>16. (Senior) A client has a 5-second deadline. Its request passes through a gateway, a service, and a database. How do you set timeouts and retries?</b></summary>

Give each inner hop a shorter timeout than its caller, so failures are reported before the client gives up, and propagate the remaining deadline downstream. Retry in only one layer, with backoff and jitter, and only for safe, idempotent operations. Otherwise retries multiply: three layers retrying three times turn one request into up to 27 during an outage, which makes it worse.

</details>

## 26. Cheat sheet

| Task | Command |
|---|---|
| Addresses and interfaces | `ip -br addr` |
| Routes / route for one IP | `ip route` / `ip route get IP` |
| ARP/neighbor cache | `ip neigh` |
| Listening sockets | `sudo ss -tulpn` |
| Connections by state | `ss -tan \| awk 'NR>1{print $1}' \| sort \| uniq -c` |
| Socket summary | `ss -s` |
| Resolve like programs do | `getent hosts NAME` |
| DNS query / specific server / trace | `dig NAME` / `dig @SERVER NAME` / `dig +trace NAME` |
| Reverse DNS | `dig -x IP` |
| TCP port test | `nc -vz -w 3 HOST PORT` |
| HTTP with details | `curl -v --max-time 10 URL` |
| Force IPv4 / IPv6 | `curl -4 URL` / `curl -6 URL` |
| Test against a specific IP | `curl --resolve HOST:443:IP https://HOST/` |
| Timing breakdown | `curl -o /dev/null -s -w '%{time_namelookup} %{time_connect} %{time_appconnect} %{time_starttransfer} %{time_total}\n' URL` |
| Certificate details | `openssl s_client -connect HOST:443 -servername HOST </dev/null \| openssl x509 -noout -dates -subject -ext subjectAltName` |
| Path and loss per hop | `mtr -rwzc 50 HOST` |
| TCP traceroute | `sudo traceroute -T -p 443 HOST` |
| MTU test | `ping -M do -s 1472 HOST` |
| Capture | `sudo tcpdump -ni eth0 host IP and port PORT` |
| Subnet math | `python3 -c "import ipaddress as i; print(i.ip_network('10.0.0.0/20').num_addresses)"` |

| Port | Service | Port | Service |
|---|---|---|---|
| 22 | SSH | 443 | HTTPS (TCP) and HTTP/3 (UDP) |
| 53 | DNS (UDP and TCP) | 853 | DNS over TLS |
| 80 | HTTP | 3306 | MySQL |
| 123 | NTP (UDP) | 5432 | PostgreSQL |
| 179 | BGP | 6379 | Redis |
| 389 / 636 | LDAP / LDAPS | 9092 | Kafka |

## References

- [RFC 791: Internet Protocol (IPv4)](https://www.rfc-editor.org/rfc/rfc791)
- [RFC 8200: IPv6 specification](https://www.rfc-editor.org/rfc/rfc8200)
- [RFC 1918: private address space](https://www.rfc-editor.org/rfc/rfc1918)
- [RFC 4632: CIDR](https://www.rfc-editor.org/rfc/rfc4632)
- [RFC 9293: Transmission Control Protocol](https://www.rfc-editor.org/rfc/rfc9293)
- [RFC 1034: DNS concepts](https://www.rfc-editor.org/rfc/rfc1034)
- [RFC 1035: DNS implementation](https://www.rfc-editor.org/rfc/rfc1035)
- [RFC 2308: negative caching of DNS queries](https://www.rfc-editor.org/rfc/rfc2308)
- [RFC 8446: TLS 1.3](https://www.rfc-editor.org/rfc/rfc8446)
- [RFC 5280: X.509 certificates](https://www.rfc-editor.org/rfc/rfc5280)
- [RFC 9110: HTTP semantics](https://www.rfc-editor.org/rfc/rfc9110)
- [RFC 9000: QUIC](https://www.rfc-editor.org/rfc/rfc9000)
- [RFC 9114: HTTP/3](https://www.rfc-editor.org/rfc/rfc9114)
- [tcpdump manual](https://www.tcpdump.org/manpages/tcpdump.1.html)

---

[Index](../../README.md) · [← 02 Linux](../02-linux-operating-systems/README.md) · [04 Git →](../04-git-collaboration/README.md)

*Last reviewed 2026-12-04. Version-specific details: see [current guidance](../../about/CURRENT-STATUS.md).*
