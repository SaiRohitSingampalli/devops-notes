# AWS operations and architecture

[Repository index](../../README.md) · [Learning path](../../LEARNING-PATH.md) · [Projects](../../projects/README.md) · [Interview bank](../../interview/README.md)

**Prerequisites:** Cloud foundations, IAM, networking, and IaC.  
**Reading levels:** understand the model first; practice the workflow next; use the tradeoffs and exercises for senior/principal preparation.  
**Edition:** 2026-11-29. See [source and version policy](../../CURRENT-STATUS.md).

## Learn the platform by responsibility

Start with Organizations and accounts, IAM roles and policies, VPC routing, security groups, compute, S3, managed databases, CloudWatch, CloudTrail, and KMS. Learn regional and zonal scope for each service you choose. Product catalogs are large; depth in the services behind your workload matters more than memorizing every name.

Use account boundaries for environment and ownership isolation. Federate human access and prefer short-lived workload credentials. Review resource policies, identity policies, organization restrictions, and encryption-key policies together when diagnosing access.

## A small production architecture

A stateless application can run on managed containers, virtual machines, or functions behind an appropriate entry point. Keep persistent state in a deliberately chosen database or storage service. Use multiple availability zones where the workload requires zonal resilience, and retain capacity and dependency designs that actually support failure.

ECS can be suitable when AWS-integrated container orchestration meets the need. EKS provides Kubernetes APIs with corresponding workload and add-on responsibilities. Lambda changes execution and scaling assumptions. EC2 gives OS control with explicit host-lifecycle work. Choose based on constraints and operating skill, not prestige.

## Network and data design

Know public/private subnet routing, internet gateways, NAT, VPC endpoints, security-group behavior, network ACLs, and load-balancer health. A subnet label such as “private” does not determine its effective connectivity; routes and policies do.

For RDS or Aurora, examine the selected engine and deployment's failover, replica, backup, and maintenance behavior. For DynamoDB, understand access patterns, partition keys, consistency options, hot partitions, and capacity mode. For S3, distinguish versioning, replication, retention controls, lifecycle, and application-level deletion semantics.

## Daily operations

```bash
aws sts get-caller-identity
aws configure list
aws ec2 describe-regions --query 'Regions[].RegionName' --output table
```

These require an authorized identity; even read operations can be restricted. Confirm account and region before mutation. Avoid credentials in source, command history, and shared configuration files.

| Signal | Operational question |
|---|---|
| CloudTrail events | Who changed the resource or policy? |
| CloudWatch metrics/logs | What changed in application or infrastructure behavior? |
| Quota utilization | Can failover or scaling allocate enough capacity? |
| Billing and cost allocation | Which workload caused the increase? |
| Backup/restore results | Can the service recover within its objective? |

## Failure and recovery

An AccessDenied error may come from several policy layers; identify the exact action, resource, principal, and context before broadening permissions. A private workload unable to reach a service may lack DNS resolution, route, endpoint policy, or egress capacity.

Test recovery without assuming the same region's control plane, key, registry, or identity path remains available. Cross-region data movement and dormant recovery capacity have cost and operational consequences.

## Practice and interview

Use the cloud-design capstone before creating resources. Produce an account model, data-flow diagram, permission map, recovery plan, and cost estimate using current regional pricing.

**Interview:** Why might “multi-AZ” still fail during a zone outage? Dependencies, insufficient remaining capacity, zonal storage, connection behavior, or manual failover steps may defeat the intended design.

## Official references and further study

- [AWS Well-Architected reliability](https://docs.aws.amazon.com/wellarchitected/latest/framework/reliability.html)
- [IAM policy evaluation](https://docs.aws.amazon.com/IAM/latest/UserGuide/reference_policies_evaluation-logic.html)
- [Amazon VPC documentation](https://docs.aws.amazon.com/vpc/latest/userguide/what-is-amazon-vpc.html)
- [AWS shared responsibility](https://aws.amazon.com/compliance/shared-responsibility-model/)

The explanations, examples, and exercises are original teaching material. References identify the governing documentation; consult the version matching your environment before using commands in production.
