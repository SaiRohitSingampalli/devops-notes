# 19 · AWS operations and architecture

[Index](../../README.md) · [← 18 Cloud foundations](../18-cloud-architecture/README.md) · [20 Azure →](../20-azure/README.md)

> **In short:** AWS is the largest cloud provider, and most DevOps roles touch it. This chapter teaches the AWS services and habits that matter most in operations: accounts and the CLI, IAM and policy evaluation, VPC networking, compute choices (EC2, ECS, EKS, Lambda), load balancing and DNS, S3 and other storage, databases, messaging, monitoring and auditing, security services, reliability and disaster recovery, cost, and how large organizations run AWS.

**Before you start:** Cloud foundations (chapter 18), networking (chapter 03), and Linux basics (chapter 02). An AWS sandbox account with a budget alert is needed for the hands-on labs; several labs run without one.  
**Related topics:** [16 Terraform and OpenTofu](../16-terraform-opentofu-iac/README.md) · [18 Cloud foundations](../18-cloud-architecture/README.md) · [20 Azure](../20-azure/README.md) · [21 Google Cloud](../21-google-cloud/README.md) · [22 IAM and secrets](../22-iam-secrets/README.md) · [30 Resilience and DR](../30-resilience-disaster-recovery/README.md) · [36 FinOps](../36-finops-sustainability/README.md) · [37 Serverless](../37-serverless-event-driven/README.md) · [46 Multi-region and edge](../46-multiregion-edge/README.md)

**Who needs this chapter:**

| Role | Priority | What to focus on |
|---|---|---|
| DevOps engineer | Core if you use AWS | IAM, networking, compute, and data services |
| SRE | Core if you use AWS | Multi-AZ design, quotas, and AWS failure modes |
| Platform engineer | Core if you use AWS | Organizations, account vending, and data perimeters |

## Contents

- [1. How AWS is organized](#1-how-aws-is-organized)
- [2. IAM: identities and policies](#2-iam-identities-and-policies)
- [3. Accounts, regions, and access in practice](#3-accounts-regions-and-access-in-practice)
- [4. Networking: VPC](#4-networking-vpc)
- [5. Compute: choosing and running it](#5-compute-choosing-and-running-it)
- [6. Load balancing, DNS, and the edge](#6-load-balancing-dns-and-the-edge)
- [7. Storage](#7-storage)
- [8. Databases and caches](#8-databases-and-caches)
- [9. Messaging and integration](#9-messaging-and-integration)
- [10. Monitoring, logging, and auditing](#10-monitoring-logging-and-auditing)
- [11. Security services](#11-security-services)
- [12. Reliability and disaster recovery on AWS](#12-reliability-and-disaster-recovery-on-aws)
- [13. Cost on AWS](#13-cost-on-aws)
- [14. Infrastructure as code on AWS](#14-infrastructure-as-code-on-aws)
- [15. A reference architecture: a web service on AWS](#15-a-reference-architecture-a-web-service-on-aws)
- [16. AWS at organization scale (for senior engineers)](#16-aws-at-organization-scale-for-senior-engineers)
- [17. Troubleshooting guide](#17-troubleshooting-guide)
- [18. Practice labs](#18-practice-labs)
- [19. Interview questions](#19-interview-questions)
- [20. Cheat sheet](#20-cheat-sheet)
- [References](#references)

---

**How to read this chapter.** Sections 1–3 cover how AWS is organized, the CLI, and IAM, which everything else depends on. Sections 4–9 cover the core services: networking, compute, load balancing and DNS, storage, databases, and messaging. Sections 10–15 cover operating it: monitoring, security services, reliability, cost, infrastructure as code, and a reference architecture. Section 16 is for senior engineers running AWS at organization scale. Sections 17–20 are for practice.

## 1. How AWS is organized

**Accounts** are the main boundary for resources, permissions, quotas, and billing. **AWS Organizations** groups accounts into organizational units (OUs) with guardrails (chapter 18). **Regions** contain **Availability Zones (AZs)**.

| Scope | Examples | What it means for you |
|---|---|---|
| Global | IAM, Organizations, Route 53, CloudFront | One configuration for all regions; changes affect everything |
| Regional | S3 buckets (names are globally unique), DynamoDB tables, Lambda functions, VPCs, most managed services | Choose the region deliberately; disaster recovery needs a copy elsewhere |
| Zonal | EC2 instances, EBS volumes, subnets | Spread across AZs for resilience |

You work with AWS through the console, the **AWS CLI**, SDKs, and infrastructure as code (CloudFormation, CDK, Terraform). For anything repeated or production-facing, use code (section 14).

### The CLI and credentials

```bash
aws configure sso                       # set up a profile that signs in through IAM Identity Center
aws sso login --profile shop-dev
export AWS_PROFILE=shop-dev
aws sts get-caller-identity             # which account and role am I using? Run this first.
aws configure list                      # where the current credentials and region come from
aws ec2 describe-regions --query 'Regions[].RegionName' --output table
```

The CLI and SDKs look for credentials in a fixed order: command-line options, environment variables (`AWS_ACCESS_KEY_ID`, `AWS_PROFILE`), the shared config and credentials files (`~/.aws/`), and finally the role attached to the compute it runs on (instance profile, ECS task role, EKS Pod Identity). Prefer short-lived credentials from single sign-on for people and attached roles for workloads. Never commit `~/.aws/credentials` content anywhere.

**Habits that prevent incidents:**
- Run `aws sts get-caller-identity` and check the region before any change.
- Use separate profiles per account, with names that say what they are (`shop-prod-readonly`).
- Use `--query` (JMESPath) and `--output table` or `json` to read results; use `--dry-run` where supported (EC2).

## 2. IAM: identities and policies

### Identities

| Identity | Use |
|---|---|
| Root user | Only for the few tasks that require it. Hardware MFA, no access keys |
| IAM Identity Center users and groups | People. Single sign-on from your identity provider into **permission sets** (roles) in each account |
| IAM roles | Everything else: workloads (EC2 instance profiles, ECS task roles, Lambda execution roles, EKS Pod Identity), cross-account access, CI/CD through OIDC federation |
| IAM users with access keys | Avoid. Only for rare legacy integrations that cannot use roles, with rotation and monitoring |

A role has two policies that answer different questions:
- **Trust policy**: *who* may assume this role.
- **Permission policies**: *what* the role may do once assumed.

### Policy types

| Type | Attached to | Effect |
|---|---|---|
| Identity-based policy | A role, group, or user | Grants permissions to that identity |
| Resource-based policy | A resource (S3 bucket, KMS key, SQS queue, Lambda function) | Grants access to principals, including other accounts |
| Permissions boundary | A role or user | Maximum permissions that identity policies can grant (used to delegate role creation safely) |
| Service control policy (SCP) | An OU or account | Maximum permissions for principals in member accounts |
| Resource control policy (RCP) | An OU or account | Maximum permissions on resources in member accounts, for supported services |
| Session policy | A temporary session | Further limits a session when the role is assumed |

### Reading a policy

```json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Sid": "ReadWriteUploads",
      "Effect": "Allow",
      "Action": ["s3:GetObject", "s3:PutObject"],
      "Resource": "arn:aws:s3:::shop-prod-assets/uploads/*"
    },
    {
      "Sid": "ListOnlyUploads",
      "Effect": "Allow",
      "Action": "s3:ListBucket",
      "Resource": "arn:aws:s3:::shop-prod-assets",
      "Condition": {
        "StringLike": { "s3:prefix": ["uploads/*"] }
      }
    }
  ]
}
```

- **Action**: API operations (`service:Operation`, wildcards allowed).
- **Resource**: ARNs the statement applies to. Note that listing applies to the bucket ARN, and object actions to `bucket/*`.
- **Condition**: extra requirements, such as source network (`aws:SourceVpce`), organization (`aws:PrincipalOrgID`), MFA, region, or tags (attribute-based access control).

### How a request is evaluated

1. By default, everything is **denied**.
2. An explicit **Deny** in any applicable policy always wins.
3. SCPs (and RCPs, permission boundaries, and session policies, when present) must **allow** the action; they never grant it by themselves.
4. Within one account, an **Allow** in the identity policy *or* in the resource policy is enough.
5. **Across accounts**, both the caller's identity policy *and* the resource's policy must allow it. For encrypted data, the **KMS key policy** must also allow the caller.

### A trust policy for CI/CD without stored keys

GitHub Actions (or GitLab, chapter 13) can exchange its OIDC token for temporary AWS credentials:

```json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Effect": "Allow",
      "Principal": {
        "Federated": "arn:aws:iam::111122223333:oidc-provider/token.actions.githubusercontent.com"
      },
      "Action": "sts:AssumeRoleWithWebIdentity",
      "Condition": {
        "StringEquals": {
          "token.actions.githubusercontent.com:aud": "sts.amazonaws.com",
          "token.actions.githubusercontent.com:sub": "repo:example-org/shop:environment:production"
        }
      }
    }
  ]
}
```

The `sub` condition is what keeps other repositories, branches, or pull requests from assuming the production role. Never use a wildcard that matches every repository.

### Debugging `AccessDenied`

1. Read the whole message. It names the **principal**, the **action**, the **resource**, and often the **policy type** that caused the denial ("no identity-based policy allows", "explicit deny in a service control policy", "explicit deny in a resource-based policy").
2. Confirm who you really are (`aws sts get-caller-identity`) and the region.
3. Check every layer: identity policy, resource policy, KMS key policy, SCPs and RCPs, permission boundary, and VPC endpoint policy.
4. Some services return an encoded reason: `aws sts decode-authorization-message --encoded-message ...`.
5. Fix with the **specific** missing permission, not `*`.

**Tools:** IAM Access Analyzer (finds resources shared outside your organization, reports unused access, validates policies, and can generate a least-privilege policy from CloudTrail activity), the IAM policy simulator, and CloudTrail to see which calls a role actually made.

## 3. Accounts, regions, and access in practice

- One account per application environment (for example `shop-dev`, `shop-staging`, `shop-prod`), plus shared accounts for networking, logging, and security (chapter 18).
- People sign in through **IAM Identity Center** with permission sets such as `ReadOnly`, `Developer`, and `Administrator`, ideally with temporary elevation for powerful roles.
- Use **AWS Systems Manager Session Manager** instead of SSH keys and bastion hosts to reach instances: access is controlled by IAM and every session can be logged.
- Enable only the regions you use, and block the others with an SCP.

## 4. Networking: VPC

Chapter 18 explains virtual network concepts; these are the AWS details.

| Component | AWS behavior to know |
|---|---|
| Default VPC | Exists in each region with public subnets. Do not use it for real workloads |
| Subnet | Lives in one AZ. "Public" or "private" is decided by its **route table**, not its name |
| Internet gateway | Gives subnets with a route to it internet access (resources also need public IPs) |
| NAT gateway | Outbound internet for private subnets. Create one per AZ so an AZ failure does not cut outbound traffic for the others (costs more), or one shared (cheaper, less resilient) |
| Security group | Stateful, allow rules only, attached to network interfaces. Can reference other security groups ("allow from the ALB's security group") instead of IP ranges |
| Network ACL | Stateless, ordered allow and deny rules per subnet. Remember return traffic on ephemeral ports. Usually left open, with security groups doing the work |
| Gateway endpoints | Private access to S3 and DynamoDB through the route table. Free; reduce NAT costs |
| Interface endpoints (PrivateLink) | Private IPs for other AWS services and partner services. Hourly and per-GB cost; need private DNS enabled |
| Endpoint policies | Limit what can be done through an endpoint (for example, only your organization's buckets) |
| VPC Flow Logs | Records of accepted and rejected connections, for troubleshooting and security |
| Transit Gateway / Cloud WAN | Hub to connect many VPCs and on-premises networks |
| Route 53 Resolver | DNS inside VPCs; inbound and outbound endpoints and forwarding rules for hybrid DNS |
| VPC IPAM | Plans, tracks, and allocates address ranges across accounts |

**Reachability Analyzer** checks whether a path exists between two resources (for example, an instance and a database) and tells you which security group, route, or ACL blocks it.

```bash
aws ec2 describe-route-tables --filters Name=association.subnet-id,Values=subnet-0abc1234 \
  --query 'RouteTables[].Routes[]' --output table
aws ec2 describe-security-groups --group-ids sg-0abc1234 --query 'SecurityGroups[].IpPermissions'
```

## 5. Compute: choosing and running it

### The options

| Service | What you manage | Good for | Watch out for |
|---|---|---|---|
| **EC2** | The operating system and everything above | Full control, special software, steady workloads, licensed software | Patching, images, scaling, host lifecycle (chapter 17) |
| **ECS** (on Fargate or EC2) | Task definitions and services | Containers with deep AWS integration and little operational overhead | AWS-specific API; fewer ecosystem tools than Kubernetes |
| **EKS** | Kubernetes workloads, add-ons, upgrades, and (unless automated) nodes | Many services, Kubernetes skills, portability, a platform team | Cluster upgrades, add-on management, networking (chapters 08 and 09) |
| **Lambda** | Function code and configuration | Event-driven work, spiky traffic, glue between services | 15-minute maximum, cold starts, concurrency limits (chapter 37) |

Choose by constraints and team skills, not prestige. Many teams run ECS on Fargate for most services and reserve EKS for where Kubernetes adds real value.

### EC2 essentials

| Topic | What to know |
|---|---|
| Instance families | General purpose (M), compute optimized (C), memory optimized (R, X), burstable (T: uses CPU credits; sustained load exhausts them), storage optimized (I, D), accelerated (P, G, Inf, Trn) |
| Graviton | AWS's Arm-based processors; often better price-performance. Build multi-architecture images (chapter 07) |
| Purchasing | On-demand, Savings Plans and reserved instances (commitments), Spot (up to large discounts; a two-minute interruption notice) |
| Auto Scaling groups | Keep a number of instances healthy across AZs from a **launch template**. Use ELB health checks so instances failing the load balancer check are replaced; use **instance refresh** to roll out a new image |
| Instance metadata | Require **IMDSv2** (session tokens), which blocks a common credential-theft path. Containers on EC2 that need metadata need a hop limit of 2 |
| EBS volumes | gp3 by default (performance set independently of size); io2 for high, consistent IOPS; snapshots for backups; volumes are zonal |
| Instance store | Fast local disk that is **lost** when the instance stops |

### ECS essentials

- A **task definition** describes containers: image, CPU and memory, ports, environment, secrets (from Secrets Manager or Parameter Store), logging, and the **task role** (the application's permissions) and **execution role** (permissions to pull images and fetch secrets).
- A **service** keeps a desired number of tasks running behind a load balancer, with rolling deployments. Enable the **deployment circuit breaker** with rollback so a failing deployment reverts automatically.
- **Fargate** runs tasks without servers; **EC2 capacity providers** use your instances (cheaper at scale, more control).
- **Service Connect** or Cloud Map provides service discovery between services.

### EKS essentials

- AWS runs the Kubernetes control plane; you choose node management: managed node groups, **Karpenter** for flexible autoscaling (chapter 53), Fargate, or **EKS Auto Mode**, where AWS also manages nodes and core add-ons.
- Pods get AWS permissions through **EKS Pod Identity** (or the older IAM Roles for Service Accounts). Never put access keys in Kubernetes Secrets.
- The VPC CNI gives each pod a VPC IP address: plan subnet sizes, or use prefix delegation, or nodes will run out of addresses.
- Each Kubernetes version gets standard support for about 14 months and then paid extended support: plan regular upgrades (chapter 09).

### Lambda essentials

- Triggered by events (API Gateway, SQS, S3, EventBridge, streams). Memory setting also sets CPU share.
- **Concurrency**: each concurrent request needs an execution environment; account limits apply. **Reserved concurrency** guarantees and caps capacity for a function; **provisioned concurrency** keeps environments warm to avoid cold starts.
- Functions in a VPC need routes (NAT or endpoints) to reach AWS APIs and the internet.
- Use dead-letter queues or destinations for failed asynchronous events, and design handlers to be idempotent (events can be delivered more than once).

## 6. Load balancing, DNS, and the edge

### Elastic Load Balancing

| Type | Layer | Use |
|---|---|---|
| Application Load Balancer (ALB) | HTTP/HTTPS (layer 7) | Web apps and APIs: host and path routing, TLS termination, WebSockets, gRPC, authentication with OIDC |
| Network Load Balancer (NLB) | TCP/UDP/TLS (layer 4) | Very high throughput, static IPs, non-HTTP protocols, preserving client IPs, PrivateLink services |
| Gateway Load Balancer | Layer 3 | Inserting firewall and inspection appliances |

**Target groups** hold the targets (instances, IPs, Lambda functions) and their **health checks**. Make health checks reflect readiness (chapter 08), and set the **deregistration delay** so in-flight requests finish during deployments.

**ALB error codes:**

| Code | Meaning | Usual causes |
|---|---|---|
| 502 Bad Gateway | The target closed the connection or sent an invalid response | App crashes, keep-alive timeout on the target shorter than the ALB's idle timeout, TLS mismatch to the target |
| 503 Service Unavailable | No healthy or registered targets | Every target failing health checks, empty target group, scaling to zero |
| 504 Gateway Timeout | The target did not answer in time | Slow requests, the target unreachable (security group), database waits |

### Route 53

- **Hosted zones** (public and private) hold DNS records. **Alias records** point names at AWS resources (load balancers, CloudFront) at no query cost, even at the zone apex.
- **Routing policies**: simple, weighted (canary traffic shifting), latency-based, failover (with health checks), geolocation, geoproximity, IP-based, multivalue.
- Keep TTLs low on records you may need to change during incidents.

### Edge services

- **CloudFront**: CDN for static and dynamic content. Use **origin access control** so S3 buckets stay private and only CloudFront can read them.
- **AWS Certificate Manager (ACM)**: free public TLS certificates with automatic renewal for AWS-integrated services. Certificates for CloudFront must be created in `us-east-1`.
- **AWS WAF** and **Shield**: web application firewall rules and DDoS protection (chapter 56).
- **Global Accelerator**: static anycast IPs that route users to the nearest healthy regional endpoint.

## 7. Storage

### Amazon S3

| Topic | What to know |
|---|---|
| Model | Buckets hold objects addressed by keys; "folders" are only key prefixes |
| Consistency | Strong read-after-write consistency for all operations |
| Storage classes | Standard; Intelligent-Tiering (automatic tiering for unknown access patterns); Standard-IA and One Zone-IA (infrequent access, retrieval fees); Glacier Instant, Flexible, and Deep Archive (archive, increasing retrieval time); Express One Zone (single-AZ, very low latency) |
| Protection | **Block Public Access** (on by default for new buckets; also set at the account level), **versioning** (keeps old versions after overwrite or delete), **Object Lock** (write-once retention), replication to another region or account, **MFA delete** for versioned buckets |
| Encryption | All new objects are encrypted by default (SSE-S3). Use SSE-KMS when you need key-level access control and audit |
| Lifecycle rules | Move objects to cheaper classes and expire old versions automatically |
| Performance | Thousands of requests per second per prefix; spread hot workloads over prefixes; multipart upload for large files |
| Sharing | Presigned URLs for temporary access to one object, instead of public buckets |

```bash
aws s3 ls s3://shop-prod-assets/uploads/ --recursive --human-readable --summarize
aws s3 cp ./public s3://shop-prod-assets/static/ --recursive
aws s3api put-bucket-versioning --bucket shop-prod-assets --versioning-configuration Status=Enabled
aws s3api list-object-versions --bucket shop-prod-assets --prefix reports/
aws s3 presign s3://shop-prod-assets/reports/2026-11.pdf --expires-in 900
```

A bucket policy that refuses unencrypted (non-TLS) connections:

```json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Sid": "DenyInsecureTransport",
      "Effect": "Deny",
      "Principal": "*",
      "Action": "s3:*",
      "Resource": [
        "arn:aws:s3:::shop-prod-assets",
        "arn:aws:s3:::shop-prod-assets/*"
      ],
      "Condition": { "Bool": { "aws:SecureTransport": "false" } }
    }
  ]
}
```

**Deletion is not always deletion**: with versioning, deleting an object adds a delete marker and the old versions remain (and cost money) until lifecycle rules expire them. Without versioning, an overwrite or delete is permanent.

### Other storage

| Service | Use |
|---|---|
| EBS | Block disks for EC2, zonal, snapshot to S3 |
| EFS | Shared NFS file system across AZs |
| FSx | Managed Windows File Server, Lustre (high-performance computing), NetApp ONTAP, OpenZFS |
| AWS Backup | Central backup policies across services, with **vaults**, vault lock (immutable backups), and copies to other accounts and regions |

## 8. Databases and caches

### RDS and Aurora (relational)

| Feature | Behavior |
|---|---|
| Multi-AZ (instance) | A synchronous standby in another AZ; automatic failover, typically within one to two minutes; the DNS endpoint moves to the new primary. The standby does not serve reads |
| Multi-AZ DB cluster | One writer and two readable standbys in different AZs |
| Read replicas | Asynchronous copies for read scaling (and cross-region recovery); can lag behind |
| Aurora | Storage replicated six ways across three AZs; writer and reader endpoints; failover usually faster than standard RDS; Global Database for cross-region replication; Serverless v2 for variable load |
| Backups | Automated backups with point-in-time recovery (up to 35 days) plus manual snapshots; **test restores** |
| Maintenance | Maintenance windows and engine upgrades; **Blue/Green Deployments** to upgrade with a quick switchover |
| RDS Proxy | Connection pooling; reduces connection storms and failover impact for many short-lived clients (for example Lambda) |

Applications must **reconnect and retry** after a failover; DNS caching and connection pools that never refresh are common causes of long outages after a successful failover.

### DynamoDB (key-value and document)

- Design from **access patterns**: list every query the application needs, then choose keys. Data is spread by the **partition key**; items sharing a partition key are sorted by the **sort key**.

| Access pattern | Key design |
|---|---|
| Get a customer's orders, newest first | `pk = CUSTOMER#123`, `sk = ORDER#2026-11-29#A1B2`, query with `ScanIndexForward=false` |
| Find an order by its ID | A global secondary index (GSI) on `order_id` |

```bash
aws dynamodb query --table-name shop-orders \
  --key-condition-expression "pk = :c AND begins_with(sk, :p)" \
  --expression-attribute-values '{":c":{"S":"CUSTOMER#123"},":p":{"S":"ORDER#2026-11"}}'
```

- **Capacity**: on-demand (pay per request, scales automatically) or provisioned with autoscaling (cheaper for steady load).
- **Hot partitions**: one very busy key (one celebrity, one tenant) can be throttled even when the table has spare capacity. Spread load with better keys or write sharding.
- **Consistency**: reads are eventually consistent by default; strongly consistent reads are available on the table and local indexes (not on global indexes).
- Items are limited to 400 KB; store large blobs in S3. Use **TTL** to expire items, **Streams** for change events, **point-in-time recovery**, and **global tables** for multi-region.

### Caches

**ElastiCache** (Valkey, Redis OSS, Memcached) and **MemoryDB** (durable Redis-compatible). Plan for cache failure: the application must survive a cold or missing cache without overloading the database (chapter 32).

## 9. Messaging and integration

| Service | Model | Use |
|---|---|---|
| SQS | Queue (standard: at-least-once, best-effort order; FIFO: ordered, exactly-once processing within limits) | Decoupling and buffering work |
| SNS | Publish/subscribe | Fan-out to many subscribers (SQS queues, Lambda, HTTP, email) |
| EventBridge | Event bus with rules; Scheduler; Pipes | Routing events between services and SaaS; scheduled jobs |
| Kinesis Data Streams / MSK (managed Kafka) | Ordered, replayable streams | High-volume event streams, analytics |
| Step Functions | Workflow state machines | Multi-step processes with retries and compensation |

**SQS essentials:** consumers receive a message, process it, and delete it. If they do not delete it within the **visibility timeout**, it becomes visible again (so processing must be idempotent). After a number of failed receives, a **redrive policy** moves it to a **dead-letter queue**; alarm on that queue. Use long polling to reduce empty receives. Messages have a size limit: put large payloads in S3 and send a reference.

A common pattern: **SNS topic → several SQS queues**, so each consumer has its own buffer, retries, and dead-letter queue.

## 10. Monitoring, logging, and auditing

| Service | Answers |
|---|---|
| **CloudWatch metrics and alarms** | Is the service healthy? (built-in metrics per service, custom metrics, anomaly detection, composite alarms) |
| **CloudWatch Logs** | What did the application and AWS services log? Search with **Logs Insights** |
| Container Insights, Application Signals | Container and application performance views |
| **X-Ray** and the AWS Distro for OpenTelemetry | Where does request time go? (chapters 25 and 27) |
| **CloudTrail** | Who did what through the API, when, and from where? |
| **AWS Config** | What did this resource look like over time? Is it compliant with rules? |
| AWS Health | Is AWS having a problem that affects my resources? Scheduled maintenance events |
| Service Quotas | How close am I to limits? |

```bash
aws logs tail /ecs/shop-api --follow --since 10m
aws cloudwatch describe-alarms --state-value ALARM --query 'MetricAlarms[].[AlarmName,StateReason]' --output table
aws cloudtrail lookup-events --lookup-attributes AttributeKey=EventName,AttributeValue=AuthorizeSecurityGroupIngress --max-results 20
aws service-quotas get-service-quota --service-code ec2 --quota-code L-1216C47A   # running on-demand standard instances
```

A Logs Insights query that counts errors in five-minute buckets:

```text
fields @timestamp, @message
| filter @message like /ERROR/
| stats count(*) as errors by bin(5m)
| sort errors desc
```

**Common mistakes:**
- Log groups keep data **forever** by default. Set retention on every log group.
- Data events in CloudTrail (every S3 object read) are not logged by default and cost money when enabled; enable them deliberately for sensitive buckets.
- Alarms on averages hide tail problems; alarm on percentiles and on user-facing symptoms (chapter 28).

## 11. Security services

| Service | Purpose |
|---|---|
| **KMS** | Encryption keys. Key policies decide who can use each key; envelope encryption; automatic rotation; multi-region keys |
| **Secrets Manager** | Secrets with automatic rotation and cross-account sharing |
| Systems Manager **Parameter Store** | Configuration values, including encrypted `SecureString` parameters |
| **GuardDuty** | Threat detection from CloudTrail, VPC flow logs, DNS logs, and runtime monitoring |
| **Security Hub** | Security posture checks and a central view of findings across accounts |
| **Inspector** | Vulnerability scanning for EC2, container images in ECR, and Lambda |
| **Macie** | Finds sensitive data in S3 |
| **IAM Access Analyzer** | External and unused access; policy validation |
| **WAF**, **Shield**, **Network Firewall**, **Firewall Manager** | Network and application protection, managed across accounts |

Enable these organization-wide with a **delegated administrator** in the security account, so findings from every account arrive in one place (chapter 57).

**KMS and access**: reading an object encrypted with a customer-managed key requires permission on the object **and** `kms:Decrypt` on the key. Cross-account access to encrypted data fails most often because the key policy was forgotten.

## 12. Reliability and disaster recovery on AWS

### Multi-AZ, done properly

| Layer | Multi-AZ practice |
|---|---|
| Entry | ALB or NLB enabled in every AZ you use |
| Compute | Auto Scaling group, ECS service, or EKS node pools spread across at least three AZs, with enough capacity to lose one AZ **without scaling up** |
| Outbound | One NAT gateway per AZ, with each AZ's route table using its own |
| Data | RDS Multi-AZ or Aurora; DynamoDB and S3 are regional by design |
| Traffic control | **Zonal shift** in Application Recovery Controller moves load balancer traffic away from an impaired AZ |

**Why "multi-AZ" can still fail during a zone outage:** hidden zonal dependencies (one NAT gateway, a single-AZ cache, a self-managed service in one zone), not enough remaining capacity, zonal storage, clients holding connections to the failed zone, or failover steps that require a human or the control plane.

### Cross-region recovery tools

| Need | Services |
|---|---|
| Backups in another region and account | AWS Backup cross-region and cross-account copy, vault lock |
| Object data | S3 replication |
| Relational data | Aurora Global Database, cross-region read replicas |
| Key-value data | DynamoDB global tables |
| Servers | AWS Elastic Disaster Recovery |
| Traffic failover | Route 53 health checks and failover records, Application Recovery Controller, Global Accelerator |
| Testing | AWS Fault Injection Service for controlled experiments (chapter 30) |

Recovery plans must not depend on the failed region: keep images, container registries (replicate ECR), secrets, keys (multi-region KMS keys), and infrastructure code available in the recovery region, and check quotas there.

## 13. Cost on AWS

| Tool | Use |
|---|---|
| Cost Explorer | Explore costs by service, account, and tag |
| Data Exports (Cost and Usage Report) | Detailed billing data for analysis in your own tools |
| Budgets and Cost Anomaly Detection | Alerts on overspending and unusual changes |
| Compute Optimizer | Rightsizing recommendations |
| Savings Plans | Commitments (compute-wide or instance-family) for steady usage |

**Common savings:**
- Rightsize, and move suitable workloads to Graviton.
- Use Spot for fault-tolerant work: diversify instance types, use capacity-optimized allocation, and handle the interruption notice.
- Use gp3 instead of older gp2 volumes; delete unattached volumes and old snapshots.
- Add gateway endpoints for S3 and DynamoDB and interface endpoints for heavily used services to cut NAT processing charges.
- Set log retention; reduce noisy logs.
- Use S3 lifecycle rules or Intelligent-Tiering.
- Turn off non-production environments outside working hours.
- **Activate cost allocation tags** in the billing console; tags do not appear in cost reports until activated.

## 14. Infrastructure as code on AWS

| Tool | Notes |
|---|---|
| CloudFormation | AWS-native, no state file to manage; **change sets** preview changes; drift detection; **StackSets** deploy to many accounts and regions |
| AWS CDK | Write TypeScript, Python, Java, Go, or C#; produces CloudFormation |
| AWS SAM | CloudFormation extension for serverless applications |
| Terraform / OpenTofu | Multi-cloud, large ecosystem (chapter 16) |

Pick one primary tool per organization for foundations, and do not mix tools for the same resources.

## 15. A reference architecture: a web service on AWS

```mermaid
flowchart TB
  U[Users] --> R53[Route 53]
  R53 --> CF[CloudFront with WAF]
  CF --> ALB[Application Load Balancer, 3 AZs]
  CF --> S3A[S3: static assets, private, origin access control]
  ALB --> ECS[ECS on Fargate service, private subnets, 3 AZs]
  ECS --> AUR[(Aurora PostgreSQL, Multi-AZ)]
  ECS --> EC[(ElastiCache, Multi-AZ)]
  ECS --> SQS[SQS queue] --> W[Worker service] --> AUR
  ECS --> SM[Secrets Manager]
  ECS --> CW[CloudWatch logs, metrics, traces]
  AUR --> BK[AWS Backup vault in a separate account]
```

| Choice | Reason |
|---|---|
| Separate accounts for dev, staging, prod | Isolation and clear costs |
| CloudFront in front | Caching, TLS at the edge, WAF, protection of the origin |
| Fargate tasks in private subnets across three AZs | No servers to patch; survives an AZ failure with enough spare tasks |
| Aurora with automated backups and a backup copy in another account | Fast failover; protection against deletion and ransomware |
| SQS between the API and workers | Absorbs spikes; failures retry and land in a dead-letter queue |
| Secrets Manager and task roles | No credentials in code or images |
| Alarms on latency, error rate, queue age, and dead-letter queue depth | Symptom-based alerting (chapter 28) |

**Failure walkthrough:** an AZ fails → the ALB stops sending traffic there, the remaining tasks serve (pre-provisioned headroom), Aurora fails over if the writer was in that AZ, and the application reconnects. A bad deployment → the ECS circuit breaker rolls back. A region fails → the documented regional recovery plan applies (section 12), at the RTO the business agreed to pay for.

## 16. AWS at organization scale (for senior engineers)

| Topic | Guidance |
|---|---|
| Accounts | Control Tower or your own vending pipeline (for example Account Factory for Terraform); hundreds of accounts are normal; nothing runs in the management account |
| Network | Central IPAM, Transit Gateway or Cloud WAN, central egress with inspection, Route 53 Resolver rules shared through **Resource Access Manager**, interface endpoints centralized where it saves cost |
| Data perimeter | Combine SCPs, RCPs, resource policies, and VPC endpoint policies with conditions such as `aws:PrincipalOrgID`, `aws:ResourceOrgID`, and `aws:SourceVpce`, so that only your identities access your resources from expected networks |
| Security operations | Delegated administrators for GuardDuty, Security Hub, Inspector, and Config; findings routed to the security team's tools; automated response for clear-cut cases |
| Quotas and capacity | Quota requests through templates for new accounts; capacity reservations for critical events; quotas in recovery regions |
| Upgrades | Track EKS, RDS, and runtime end-of-support dates centrally; plan upgrades before extended-support charges start |
| Support | Enterprise support or equivalent for critical workloads; tested escalation paths; operational reviews with AWS for major events |
| Reviews | Well-Architected reviews for critical workloads; game days (chapter 30) |
| Cost | Central commitments, per-team showback or chargeback, anomaly detection, unit cost metrics (chapter 36) |

## 17. Troubleshooting guide

| Symptom | Likely cause | Fix |
|---|---|---|
| `Unable to locate credentials` | No profile, expired SSO session, or no role on the compute | `aws sso login`; set `AWS_PROFILE`; attach an instance or task role |
| `ExpiredToken` | Temporary credentials expired | Sign in again; let SDKs refresh role credentials automatically |
| `AccessDenied` mentioning an SCP | Organization guardrail | Use an allowed region or service; request an exception |
| `AccessDenied` reading an encrypted object | Missing `kms:Decrypt` on the key (especially cross-account) | Update the key policy and the caller's identity policy |
| ALB targets unhealthy | Security group does not allow the ALB, wrong health check path or port, app not ready | Allow the ALB's security group; check path and port; test the endpoint from inside the VPC |
| ALB 502 | Target keep-alive timeout shorter than the ALB idle timeout, app crash | Raise the app's keep-alive timeout above the ALB idle timeout; check app logs |
| ECS task stuck in `PENDING` or `CannotPullContainerError` | No route to ECR from private subnets, missing execution role permissions, no capacity | Add NAT or VPC endpoints for ECR, S3, and logs; fix the execution role; check capacity providers |
| Lambda in a VPC times out calling AWS APIs | No NAT or interface endpoint | Add endpoints or NAT; check security group egress |
| Lambda throttled | Account or reserved concurrency reached | Raise limits; reserved concurrency for critical functions; queue in front |
| `TooManyConnections` on RDS | Each client or function opens connections | Connection pooling; RDS Proxy; right-size `max_connections` |
| DynamoDB throttling with spare table capacity | Hot partition key | Redesign keys or shard writes |
| S3 `503 SlowDown` | Very high request rate to one prefix | Spread keys across prefixes; retry with backoff |
| EBS or instance slow after a burst | gp2 burst credits or T-instance CPU credits exhausted | Move to gp3 or non-burstable instances; monitor credit balances |
| NAT gateway `ErrorPortAllocation` | Too many connections to one destination | Spread across NAT gateways or use endpoints; reuse connections |
| EKS pods pending with IP errors | Subnets out of IP addresses with the VPC CNI | Larger subnets, prefix delegation, or custom networking |

## 18. Practice labs

### Lab 1: safe setup (basic)

In a new sandbox account: protect the root user with MFA, create a **budget with an email alert**, enable IAM Identity Center, create a permission set and a user, configure the CLI with `aws configure sso`, and run `aws sts get-caller-identity`. Explain each field of the output.

### Lab 2: think like the policy engine (basic, no AWS account needed)

```python
"""A simplified model of AWS policy evaluation, for learning only.

Real evaluation has more layers (permission boundaries, session policies,
resource control policies, conditions). This model keeps the core rules:
1. An explicit Deny anywhere wins.
2. Organization guardrails (SCPs) must allow the action (they grant nothing).
3. Same account: an Allow in the identity policy OR the resource policy is enough.
4. Cross account: the identity policy AND the resource policy must both allow.
5. Otherwise the request is implicitly denied.
"""
from fnmatch import fnmatchcase

def matches(statement, action, resource):
    actions = statement["Action"] if isinstance(statement["Action"], list) else [statement["Action"]]
    resources = statement["Resource"] if isinstance(statement["Resource"], list) else [statement["Resource"]]
    return any(fnmatchcase(action, a) for a in actions) and any(fnmatchcase(resource, r) for r in resources)

def effects(policy, action, resource):
    return {s["Effect"] for s in policy.get("Statement", []) if matches(s, action, resource)}

def evaluate(action, resource, identity, resource_policy=None, scp=None, cross_account=False):
    layers = [identity, resource_policy or {}, scp or {"Statement": [{"Effect": "Allow", "Action": "*", "Resource": "*"}]}]
    if any("Deny" in effects(p, action, resource) for p in layers):
        return "DENY (explicit deny)"
    if "Allow" not in effects(layers[2], action, resource):
        return "DENY (not allowed by SCP)"
    identity_allows = "Allow" in effects(identity, action, resource)
    resource_allows = "Allow" in effects(layers[1], action, resource)
    if cross_account:
        allowed = identity_allows and resource_allows
    else:
        allowed = identity_allows or resource_allows
    return "ALLOW" if allowed else "DENY (implicit: nothing allows it)"

app_role = {"Statement": [
    {"Effect": "Allow", "Action": ["s3:GetObject", "s3:PutObject"], "Resource": "arn:aws:s3:::shop-assets/uploads/*"},
]}
bucket_policy = {"Statement": [
    {"Effect": "Deny", "Action": "s3:DeleteObject", "Resource": "arn:aws:s3:::shop-assets/*"},
]}
scp = {"Statement": [
    {"Effect": "Allow", "Action": "*", "Resource": "*"},
    {"Effect": "Deny", "Action": "s3:PutBucketPolicy", "Resource": "*"},
]}

cases = [
    ("s3:GetObject", "arn:aws:s3:::shop-assets/uploads/a.png", False),
    ("s3:GetObject", "arn:aws:s3:::shop-assets/private/b.png", False),
    ("s3:DeleteObject", "arn:aws:s3:::shop-assets/uploads/a.png", False),
    ("s3:PutBucketPolicy", "arn:aws:s3:::shop-assets", False),
    ("s3:GetObject", "arn:aws:s3:::shop-assets/uploads/a.png", True),
]
for action, resource, cross in cases:
    result = evaluate(action, resource, app_role, bucket_policy, scp, cross_account=cross)
    where = "cross-account" if cross else "same account"
    print(f"{action:18} {resource.split(':::')[1]:28} {where:14} -> {result}")
```

Before running it, predict each result. Expected: allow, implicit deny, explicit deny (bucket policy), explicit deny (SCP), and implicit deny cross-account. Then change the bucket policy so the cross-account read is allowed, and explain what else real AWS would require if the object were encrypted with a customer-managed KMS key.

### Lab 3: validate policies with Access Analyzer (intermediate)

Save the identity policy from section 2 as `policy.json` and run `aws accessanalyzer validate-policy --policy-document file://policy.json --policy-type IDENTITY_POLICY`. Introduce a mistake (a wrong action name, an overly broad `Resource: "*"` with `iam:PassRole`) and read the findings.

### Lab 4: a VPC with private instances and no SSH (intermediate)

With Terraform (chapter 16), create a VPC with public and private subnets in two AZs, one NAT gateway, and an EC2 instance in a private subnet with an instance profile that allows Session Manager, and IMDSv2 required. Connect with `aws ssm start-session --target INSTANCE_ID`. Confirm that no security group allows port 22. Destroy everything afterward: NAT gateways cost money per hour.

### Lab 5: a containerized service behind an ALB (intermediate)

Push the sample application from [Project 1](../../projects/01-local-service/README.md) to ECR. Run it as an ECS service on Fargate behind an ALB with health checks on `/readyz` and the deployment circuit breaker with rollback enabled. Then deploy a task definition revision that can never become healthy (for example, one that references an image tag that does not exist) and watch the circuit breaker roll the service back to the previous revision. Clean up afterward.

### Lab 6: protect and recover S3 data (advanced)

In a sandbox bucket, enable versioning, upload a file, overwrite it, delete it, and restore the original version from `list-object-versions`. Add a lifecycle rule that expires non-current versions after 30 days. In a new bucket with Object Lock in governance mode, try to delete a locked version and read the error.

### Lab 7: investigate a change with CloudTrail (advanced)

Change a security group rule in the sandbox. Find the event with `aws cloudtrail lookup-events`, identify who made it, from which IP and role, and when. Write the steps as a short runbook for "who opened this port?".

### Lab 8: design a data perimeter (senior)

For an organization with 200 accounts, write the guardrails (in plain language and as policy sketches) so that: only organization identities can access organization S3 buckets and KMS keys, data can be accessed only from the organization's networks or AWS services acting on its behalf, and credentials stolen from a workload cannot be used from outside. List the exceptions you expect (third-party integrations, public websites) and how you would handle them.

## 19. Interview questions

<details><summary><b>1. (Basic) What is the difference between an IAM user and an IAM role?</b></summary>

A user is a long-lived identity with permanent credentials (password, access keys). A role is assumed to get temporary credentials and has a trust policy defining who may assume it. People should sign in through IAM Identity Center into roles, and workloads should use attached roles or OIDC federation, so that no long-lived keys exist.

</details>

<details><summary><b>2. (Basic) Security group versus network ACL?</b></summary>

Security groups are stateful, contain only allow rules, attach to network interfaces, and can reference other security groups. Network ACLs are stateless, apply to whole subnets, have ordered allow and deny rules, and require explicit rules for return traffic. Most designs rely on security groups and keep ACLs simple.

</details>

<details><summary><b>3. (Basic) What makes a subnet public?</b></summary>

Its route table has a route to an internet gateway. Resources in it also need public IP addresses to be reachable. The subnet's name means nothing; a "private" subnet with a route to an internet gateway is public.

</details>

<details><summary><b>4. (Basic) How do you give an application on EC2 or Lambda access to S3?</b></summary>

Attach a role (an instance profile or execution role) with a least-privilege policy for the specific bucket and prefix; the SDK picks up temporary credentials automatically. Never put access keys in code, images, or environment variables. On EC2, require IMDSv2.

</details>

<details><summary><b>5. (Intermediate) Explain AWS policy evaluation.</b></summary>

Default deny; any explicit deny wins; guardrails like SCPs, RCPs, permission boundaries, and session policies must allow the action but grant nothing; within an account an allow in the identity or resource policy suffices; across accounts both must allow; for encrypted data the KMS key policy must allow too.

</details>

<details><summary><b>6. (Intermediate) An ALB returns 502, 503, or 504. What does each mean?</b></summary>

502: the target closed the connection or returned an invalid response (crash, keep-alive timeout shorter than the ALB's idle timeout). 503: there are no healthy or registered targets. 504: the target did not respond in time (slow app, unreachable target, waits on dependencies). Check target health, security groups, app logs, and timeouts.

</details>

<details><summary><b>7. (Intermediate) RDS Multi-AZ versus read replicas?</b></summary>

Multi-AZ keeps a synchronous standby in another AZ for automatic failover; it is for availability, and in the classic form the standby serves no reads. Read replicas are asynchronous copies for read scaling or cross-region recovery and can lag. Many production setups use both.

</details>

<details><summary><b>8. (Intermediate) How do you choose between EC2, ECS, EKS, and Lambda?</b></summary>

By workload and team: Lambda for event-driven, short, spiky work; ECS (often on Fargate) for containerized services with low operational overhead; EKS when Kubernetes' ecosystem, portability, or many services justify running it; EC2 for full control, special software, or steady heavy workloads. Consider limits, cost at expected volume, and who will operate it.

</details>

<details><summary><b>9. (Intermediate) How do you design a DynamoDB table, and what is a hot partition?</b></summary>

List the access patterns first, then choose partition and sort keys (and secondary indexes) so each pattern is a key lookup or query, not a scan. A hot partition is a key receiving a disproportionate share of traffic; it gets throttled even when the table has spare capacity. Fix it with higher-cardinality keys or write sharding.

</details>

<details><summary><b>10. (Advanced) Why might a "multi-AZ" service still fail during a zone outage?</b></summary>

Hidden zonal dependencies (one NAT gateway, a single-AZ cache or self-managed component), too little capacity left in the other zones, zonal storage, clients holding connections to the failed zone, health checks that do not detect partial failure, or recovery steps that require humans or the control plane. Test with zonal shift or fault injection.

</details>

<details><summary><b>11. (Advanced) A Lambda function in private subnets cannot reach Secrets Manager. How do you debug it?</b></summary>

Check whether the subnets have a route to a NAT gateway or whether an interface endpoint for Secrets Manager exists with private DNS enabled; check the function's security group egress and the endpoint's security group; check the endpoint policy; check the execution role's permissions and any KMS key policy. Reachability Analyzer and VPC flow logs help.

</details>

<details><summary><b>12. (Advanced) Another account must read objects in your bucket, which uses a customer-managed KMS key. What is required?</b></summary>

The bucket policy must allow the other account's role for the actions and objects; that role's identity policy must allow the S3 actions; the KMS key policy must allow the role to use `kms:Decrypt` (and the role's policy must allow it too); and no SCP, RCP, or endpoint policy may deny it. Prefer granting to specific roles rather than the whole account.

</details>

<details><summary><b>13. (Advanced) You are asked to cut the AWS bill by 30%. How do you approach it?</b></summary>

Get visibility first (Cost Explorer by service, account, and tag). Then address the largest items: rightsizing and Graviton, commitments for steady usage, Spot for tolerant workloads, idle and orphaned resources, storage classes and lifecycle, data transfer and NAT charges (endpoints, architecture), and log retention. Assign owners and track unit cost so savings last.

</details>

<details><summary><b>14. (Senior) What is a data perimeter, and how would you build one?</b></summary>

A set of preventive guardrails ensuring only trusted identities access trusted resources from expected networks. Build it with SCPs (your identities can only access your organization's resources), RCPs and resource policies (your resources only accept your organization's identities), and VPC endpoint policies and network conditions (access only from your networks), using keys like `aws:PrincipalOrgID`, `aws:ResourceOrgID`, and `aws:SourceVpce`, with documented exceptions.

</details>

<details><summary><b>15. (Senior) Design disaster recovery for a critical application if a whole AWS region fails.</b></summary>

Agree on RTO and RPO; choose pilot light, warm standby, or active-active accordingly; replicate data (Aurora Global Database, DynamoDB global tables, S3 replication) and protect backups in another account; make images, registries, secrets, and keys available in the recovery region; pre-check quotas and capacity; use Route 53 or Application Recovery Controller for traffic; avoid control-plane dependencies in the failover path; rehearse and measure.

</details>

## 20. Cheat sheet

| Task | Command |
|---|---|
| Who am I? | `aws sts get-caller-identity` |
| Sign in with SSO | `aws sso login --profile NAME` |
| Credential source | `aws configure list` |
| List running instances | `aws ec2 describe-instances --filters Name=instance-state-name,Values=running --query 'Reservations[].Instances[].[InstanceId,Placement.AvailabilityZone]' --output table` |
| Shell on an instance | `aws ssm start-session --target i-...` |
| Follow logs | `aws logs tail LOG_GROUP --follow --since 10m` |
| Alarms firing | `aws cloudwatch describe-alarms --state-value ALARM` |
| Who changed it? | `aws cloudtrail lookup-events --lookup-attributes AttributeKey=EventName,AttributeValue=EVENT` |
| Decode an access error | `aws sts decode-authorization-message --encoded-message MSG` |
| Validate a policy | `aws accessanalyzer validate-policy --policy-document file://p.json --policy-type IDENTITY_POLICY` |
| Temporary download link | `aws s3 presign s3://BUCKET/KEY --expires-in 900` |

| Remember | Detail |
|---|---|
| Policy evaluation | Explicit deny wins; guardrails cap; same account: identity or resource allow; cross-account: both; KMS key policy for encrypted data |
| Public subnet | Route to an internet gateway |
| NAT per AZ | Avoid one AZ's NAT taking down outbound traffic for all |
| ALB codes | 502 bad response, 503 no healthy targets, 504 timeout |
| IMDSv2 | Require it on every instance |
| Log retention | Set it; the default is forever |
| Cost tags | Activate them in billing |

## References

- [AWS CLI user guide](https://docs.aws.amazon.com/cli/latest/userguide/cli-chap-welcome.html)
- [IAM policy evaluation logic](https://docs.aws.amazon.com/IAM/latest/UserGuide/reference_policies_evaluation-logic.html)
- [IAM Identity Center](https://docs.aws.amazon.com/singlesignon/latest/userguide/what-is.html)
- [IAM Access Analyzer](https://docs.aws.amazon.com/IAM/latest/UserGuide/what-is-access-analyzer.html)
- [Amazon VPC user guide](https://docs.aws.amazon.com/vpc/latest/userguide/what-is-amazon-vpc.html)
- [Amazon EC2: instance metadata service](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/configuring-instance-metadata-service.html)
- [Application Load Balancer troubleshooting](https://docs.aws.amazon.com/elasticloadbalancing/latest/application/load-balancer-troubleshooting.html)
- [Amazon S3 user guide](https://docs.aws.amazon.com/AmazonS3/latest/userguide/Welcome.html)
- [Amazon RDS Multi-AZ deployments](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/Concepts.MultiAZ.html)
- [DynamoDB best practices](https://docs.aws.amazon.com/amazondynamodb/latest/developerguide/best-practices.html)
- [Amazon SQS developer guide](https://docs.aws.amazon.com/AWSSimpleQueueService/latest/SQSDeveloperGuide/welcome.html)
- [CloudWatch Logs Insights query syntax](https://docs.aws.amazon.com/AmazonCloudWatch/latest/logs/CWL_QuerySyntax.html)
- [AWS Systems Manager Session Manager](https://docs.aws.amazon.com/systems-manager/latest/userguide/session-manager.html)
- [AWS Well-Architected reliability pillar](https://docs.aws.amazon.com/wellarchitected/latest/reliability-pillar/welcome.html)
- [Building a data perimeter on AWS](https://docs.aws.amazon.com/whitepapers/latest/building-a-data-perimeter-on-aws/building-a-data-perimeter-on-aws.html)
- [AWS shared responsibility model](https://aws.amazon.com/compliance/shared-responsibility-model/)

---

[Index](../../README.md) · [← 18 Cloud foundations](../18-cloud-architecture/README.md) · [20 Azure →](../20-azure/README.md)

*Last reviewed 2026-12-04. Version-specific details: see [current guidance](../../about/CURRENT-STATUS.md).*
