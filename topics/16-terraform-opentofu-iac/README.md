# Infrastructure as code: Terraform, OpenTofu, and lifecycle

[Repository index](../../README.md) · [Learning path](../../LEARNING-PATH.md) · [Projects](../../projects/README.md) · [Interview bank](../../interview/README.md)

**Prerequisites:** Cloud resource concepts, Git, and identity.  
**Reading levels:** understand the model first; practice the workflow next; use the tradeoffs and exercises for senior/principal preparation.  
**Edition:** 2026-11-29. See [source and version policy](../../CURRENT-STATUS.md).

## State, configuration, and reality

Configuration describes intent. State maps managed addresses to remote objects and records relevant attributes. Providers read and change remote APIs. A plan compares these sources and proposes operations; it is not a guarantee that the world will remain unchanged until apply.

Learn HCL, providers, resources, data sources, variables, outputs, locals, modules, dependency graphs, `for_each`, lifecycle rules, imports, moved blocks, and state operations. Resource addresses are identities: changing an address carelessly can produce replacement rather than a harmless rename.

## A disciplined workflow

```bash
terraform fmt -check -recursive
terraform init
terraform validate
terraform plan -out=reviewed.tfplan
terraform show reviewed.tfplan
# Apply only after reviewing the plan and verifying the target environment:
terraform apply reviewed.tfplan
```

These commands require a real configuration and appropriate credentials. Saved plans may contain sensitive information; protect them and limit retention. A plan made before a material source, state, or environment change must be reconsidered.

Pin compatible engine/provider constraints and commit the dependency lockfile. Split state by meaningful ownership and blast radius, not into thousands of tiny units without a dependency strategy. Workspaces alone do not provide account or IAM isolation.

## Remote state and locking

Use an access-controlled backend with recovery, encryption, and concurrency controls. In the reviewed Terraform S3 backend documentation, `use_lockfile = true` enables native S3 lock files and DynamoDB-based locking is deprecated. Backend permissions must cover the appropriate state and lock objects. [S3 backend reference](https://docs.hashicorp.com/terraform/language/backend/s3).

```hcl
terraform {
  backend "s3" {
    bucket       = "REPLACE_WITH_PRECREATED_STATE_BUCKET"
    key          = "sandbox/service.tfstate"
    region       = "us-east-1"
    use_lockfile = true
  }
}
```

This is a Terraform-specific illustrative backend, not the local project's configuration. Bootstrap the bucket separately, enable appropriate recovery controls, and use short-lived credentials. Never force-unlock until you have established that no legitimate writer is active.

## Terraform and OpenTofu

Treat the engines as distinct maintained products. Shared ancestry does not guarantee indefinite feature, provider, state, or licensing compatibility. Test migrations with backups and a no-unexpected-change plan. OpenTofu documents client-side state and plan encryption; key loss can make recovery impossible. Encryption does not replace backups, access control, or integrity review.

The local IaC project uses a provider-free `terraform_data` example to teach the workflow without creating billable resources. It does not prove compatibility of a production provider stack.

## Production judgment

Use modules as stable product interfaces: clear inputs, validation, outputs, examples, owners, and migration notes. Avoid wrapping every resource in an abstraction with no operational value. Provider upgrades deserve their own reviewed change when they could alter planning behavior.

Detect drift on a schedule and classify it: emergency change to preserve, unauthorized change to revert, or changed provider representation. Never equate every nonempty plan with a safe automatic apply.

## Practice and interview

In [Project 4](../../projects/04-iac/README.md), plan, apply, inspect state, change input, and destroy the local exercise. Explain how the procedure would change for a database with persistent data.

**Interview:** “The state file was deleted.” Stop concurrent writers, identify backend version history and backups, restore the correct state carefully, then refresh/plan and reconcile. Blindly applying from empty state may duplicate or conflict with real infrastructure.

## Official references and further study

- [Terraform language](https://developer.hashicorp.com/terraform/language)
- [Terraform S3 backend](https://docs.hashicorp.com/terraform/language/backend/s3)
- [OpenTofu state encryption](https://opentofu.org/docs/language/state/encryption/)
- [OpenTofu migration guidance](https://opentofu.org/docs/intro/migration/)

The explanations, examples, and exercises are original teaching material. References identify the governing documentation; consult the version matching your environment before using commands in production.
