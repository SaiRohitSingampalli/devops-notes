# 16 · Infrastructure as code: Terraform, OpenTofu, and lifecycle

[Index](../../README.md) · [← 15 GitOps](../15-gitops/README.md) · [17 Ansible and Packer →](../17-ansible-packer/README.md)

> **In short:** Infrastructure as code means you describe servers, networks, databases, and permissions in reviewed files, and a tool creates and updates them for you. This chapter teaches Terraform and OpenTofu from the first resource to organization-wide use: the language, the plan and apply workflow, state and locking, modules, refactoring and importing, environments, CI/CD, testing and policy, drift, security, recovering from mistakes, and how to run IaC for many teams.

**Before you start:** Git (chapter 04), basic cloud concepts (chapter 18), and identity and access basics (chapter 22). No cloud account is needed for the core labs.  
**Related topics:** [04 Git](../04-git-collaboration/README.md) · [11 CI/CD design](../11-ci-cd-design/README.md) · [17 Ansible and Packer](../17-ansible-packer/README.md) · [18 Cloud foundations](../18-cloud-architecture/README.md) · [19 AWS](../19-aws/README.md) · [22 IAM and secrets](../22-iam-secrets/README.md) · [24 Policy and governance](../24-policy-security-governance/README.md) · [36 FinOps](../36-finops-sustainability/README.md)

**Who needs this chapter:**

| Role | Priority | What to focus on |
|---|---|---|
| DevOps engineer | Core | Writing and running Terraform or OpenTofu safely |
| SRE | Useful | Safe changes, drift, and recovering from bad applies |
| Platform engineer | Core | Module catalogs and self-service infrastructure |

## Contents

- [1. What infrastructure as code is](#1-what-infrastructure-as-code-is)
- [2. Terraform and OpenTofu](#2-terraform-and-opentofu)
- [3. The language: building blocks](#3-the-language-building-blocks)
- [4. The everyday workflow](#4-the-everyday-workflow)
- [5. State: how Terraform remembers](#5-state-how-terraform-remembers)
- [6. Dependencies and the resource graph](#6-dependencies-and-the-resource-graph)
- [7. Creating many resources: `count`, `for_each`, and `dynamic`](#7-creating-many-resources-count-for_each-and-dynamic)
- [8. Lifecycle rules, conditions, and checks](#8-lifecycle-rules-conditions-and-checks)
- [9. Variables, outputs, and handling secrets](#9-variables-outputs-and-handling-secrets)
- [10. Modules: reusable building blocks](#10-modules-reusable-building-blocks)
- [11. Refactoring safely and adopting existing resources](#11-refactoring-safely-and-adopting-existing-resources)
- [12. Environments and state layout](#12-environments-and-state-layout)
- [13. Providers, versions, and the lock file](#13-providers-versions-and-the-lock-file)
- [14. Running IaC in CI/CD](#14-running-iac-in-cicd)
- [15. Testing and policy](#15-testing-and-policy)
- [16. Drift: when reality changes behind your back](#16-drift-when-reality-changes-behind-your-back)
- [17. Security of infrastructure as code](#17-security-of-infrastructure-as-code)
- [18. Dangerous operations and recovering from mistakes](#18-dangerous-operations-and-recovering-from-mistakes)
- [19. IaC at organization scale (for senior engineers)](#19-iac-at-organization-scale-for-senior-engineers)
- [20. Troubleshooting guide](#20-troubleshooting-guide)
- [21. Practice labs](#21-practice-labs)
- [22. Interview questions](#22-interview-questions)
- [23. Cheat sheet](#23-cheat-sheet)
- [References](#references)

---

**How to read this chapter.** Sections 1–4 explain the idea, the tools, the language, and the everyday workflow. Sections 5–11 cover the topics every practitioner must master: state, dependencies, many resources, lifecycle rules, variables and secrets, modules, and refactoring. Sections 12–18 cover running IaC for real: environments, providers, CI/CD, testing, drift, security, and recovery. Section 19 is for senior engineers designing IaC for an organization. Sections 20–24 are for practice.

## 1. What infrastructure as code is

**What it is.** Infrastructure as code (IaC) means describing infrastructure (networks, virtual machines, databases, DNS records, permissions) in text files kept in version control, and using a tool to create, change, and delete the real resources to match those files.

**Why it matters.**
- **Repeatable**: the same files build the same environment every time, so staging really looks like production.
- **Reviewable**: changes go through pull requests; reviewers see exactly what will change before it happens.
- **Auditable**: Git history shows who changed what, when, and why.
- **Recoverable**: after a disaster you can rebuild from code instead of from memory.
- **Self-documenting**: the code is an accurate description of what exists.

**Declarative versus imperative.**

| Style | You write | Example tools |
|---|---|---|
| Declarative | *What* should exist; the tool works out the steps | Terraform, OpenTofu, CloudFormation, Bicep, Crossplane, Kubernetes manifests |
| Imperative | *The steps* to perform, in order | Shell scripts, cloud CLIs, most of Ansible |
| General-purpose language driving a declarative engine | Code (TypeScript, Python, Go) that produces a desired state | Pulumi, AWS CDK, CDK for Terraform |

**Three related jobs** that are often confused:

| Job | Question it answers | Typical tools |
|---|---|---|
| Provisioning | Which cloud resources exist and how are they connected? | Terraform, OpenTofu, CloudFormation, Bicep, Pulumi |
| Configuration management | What is installed and configured *inside* a machine? | Ansible, Chef, Puppet, Salt (chapter 17) |
| Image building | What does the starting machine or container image contain? | Packer, Dockerfiles (chapters 07 and 17) |

This chapter is about provisioning with Terraform and OpenTofu, the most widely used multi-cloud tools.

## 2. Terraform and OpenTofu

**Terraform** was created by HashiCorp (now part of IBM). In 2023 its license changed from the open-source MPL 2.0 to the Business Source License (BUSL) for new versions. **OpenTofu** is a fork of the last MPL-licensed Terraform version, maintained in the open under the Linux Foundation. Both use the same language (HCL), the same workflow, and mostly the same providers.

| | Terraform | OpenTofu |
|---|---|---|
| Command | `terraform` | `tofu` |
| License | BUSL 1.1 (source-available) | MPL 2.0 (open source) |
| Public registry | registry.terraform.io | registry.opentofu.org (lists most of the same providers and modules) |
| Hosted service | HCP Terraform and Terraform Enterprise (the `cloud` block, Stacks) | Third-party platforms (Spacelift, env0, Scalr, Harness, and others) |
| Notable features of its own | `terraform query` with list resources and the `actions` block (1.14, November 2025) | Client-side state and plan encryption (1.7), variables in backend and module source settings (1.8), provider `for_each` (1.9), OCI registries for providers and modules (1.10), the `enabled` meta-argument (1.11) |

Both have added import blocks, `moved` and `removed` blocks, a built-in test framework, and ephemeral values with write-only arguments (Terraform 1.10 and 1.11; OpenTofu 1.11). Version numbers here are history; check each project's release notes for what is current.

**How to choose and use them:**
- Treat them as **two separate products** that share ancestry. Features, file formats, and state details can differ more over time.
- Use **one engine per state**. Never alternate between `terraform` and `tofu` on the same state without a planned migration (section 18).
- Commands in this chapter use `terraform`; replace it with `tofu` if OpenTofu is your engine. Everything in sections 3–17 applies to both unless noted.
- Record the choice and the reasons (license, hosted platform, features) in an architecture decision record.

## 3. The language: building blocks

Terraform configuration is written in **HCL** in files ending in `.tf`. All `.tf` files in one folder form one **module**; the folder where you run commands is the **root module**.

```hcl
terraform {
  required_version = ">= 1.6.0"
  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = "~> 6.0"
    }
  }
}

provider "aws" {
  region = var.region
  default_tags {
    tags = local.common_tags
  }
}

variable "region" {
  type        = string
  description = "AWS region to deploy into"
  default     = "eu-west-1"
}

variable "environment" {
  type        = string
  description = "Environment name"
  validation {
    condition     = contains(["dev", "staging", "prod"], var.environment)
    error_message = "The environment must be dev, staging, or prod."
  }
}

locals {
  name = "shop-${var.environment}"
  common_tags = {
    service     = "shop"
    environment = var.environment
    managed_by  = "terraform"
  }
}

data "aws_caller_identity" "current" {}

resource "aws_s3_bucket" "assets" {
  bucket = "${local.name}-assets-${data.aws_caller_identity.current.account_id}"
}

resource "aws_s3_bucket_versioning" "assets" {
  bucket = aws_s3_bucket.assets.id
  versioning_configuration {
    status = "Enabled"
  }
}

output "assets_bucket" {
  description = "Name of the assets bucket"
  value       = aws_s3_bucket.assets.bucket
}
```

| Block | What it does |
|---|---|
| `terraform` | Settings: required engine version, required providers, backend (section 5) |
| `provider` | Configures a plugin that talks to an API (AWS, Azure, Google Cloud, Kubernetes, GitHub, Datadog, and thousands more) |
| `variable` | An input, with type, description, default, and validation |
| `locals` | Named values computed inside the module, to avoid repetition |
| `data` | **Reads** something that already exists (an account ID, an image, a DNS zone) |
| `resource` | Something Terraform **creates and manages** |
| `output` | A value exposed after apply, to people or to other configurations |

**Addresses.** Every resource has an address: `aws_s3_bucket.assets` (type and name). The address is its identity in state; changing it carelessly makes Terraform think you deleted one resource and created another (section 11).

**Expressions you will use daily:**

| Expression | Example |
|---|---|
| Reference | `aws_s3_bucket.assets.id`, `var.region`, `local.name` |
| String template | `"${local.name}-logs"` |
| Conditional | `var.environment == "prod" ? 3 : 1` |
| For expression | `[for s in var.subnets : s.cidr]`, `{ for k, v in var.users : k => v.email }` |
| Splat | `aws_instance.web[*].id` |
| Functions | `merge()`, `lookup()`, `cidrsubnet()`, `jsonencode()`, `try()`, `coalesce()`, `templatefile()` |

Try expressions interactively with `terraform console`:

```bash
terraform console
> cidrsubnet("10.0.0.0/16", 8, 2)
"10.0.2.0/24"
> [for n in ["a", "b"] : upper(n)]
[
  "A",
  "B",
]
```

## 4. The everyday workflow

```bash
terraform fmt -recursive          # format files
terraform init                    # download providers and modules, configure the backend
terraform validate                # check syntax and internal consistency
terraform plan -out=tfplan        # compare code, state, and reality; save the proposal
terraform show tfplan             # read the saved plan carefully
terraform apply tfplan            # apply exactly what you reviewed
terraform output                  # read outputs
terraform plan -destroy -out=destroy.tfplan   # review a destroy like any other change
```

**How a plan is made.** Terraform reads your configuration (what you want), reads the state (what it created last time), **refreshes** by asking the provider APIs what really exists now, and then proposes the operations to make reality match the configuration.

**Reading a plan.**

| Symbol | Meaning | Check |
|---|---|---|
| `+` | Create | Expected new resources only |
| `-` | Destroy | Every destroy deserves a reason |
| `~` | Update in place | Which attributes change |
| `-/+` | Destroy, then create a replacement | **Data loss and downtime risk.** Look for the `# forces replacement` comment that names the attribute |
| `+/-` | Create the replacement first, then destroy the old one | Happens with `create_before_destroy` |
| `<=` | Read a data source during apply | Usually harmless |
| `(known after apply)` | The value comes from the API after creation | Normal for IDs and addresses |

The last line summarizes: `Plan: 2 to add, 1 to change, 0 to destroy.` In production, read every destroy and replacement before approving.

**Saved plans.** `plan -out` saves the exact proposal, and `apply tfplan` executes it without re-planning, so what you reviewed is what happens. If the configuration, state, or environment changed after the plan was saved, Terraform refuses the stale plan. Saved plans can contain secrets: protect them and delete them after use.

**Exit codes for automation.** `terraform plan -detailed-exitcode` returns 0 when there are no changes, 1 on error, and 2 when changes are present. This is the basis of drift detection (section 16).

## 5. State: how Terraform remembers

**What it is.** The **state** file (JSON) maps each resource address in your code to a real object (for example `aws_s3_bucket.assets` → bucket `shop-prod-assets-111122223333`), stores the last known attributes, and records dependencies.

**Why it is needed.** Cloud APIs do not know which objects belong to which configuration. Without state, Terraform could not tell whether a bucket is "the one it made" or someone else's, nor what to delete when you remove code.

**State contains secrets.** Database passwords, private keys, and tokens set or returned by resources are stored in **plain text** in state. Marking a value `sensitive` only hides it from CLI output; it is still in the state file. Treat state like a secret: restricted access, encryption at rest, versioning, and never in Git.

### Remote state and locking

Local state (`terraform.tfstate` in the folder) is fine for learning. Teams need a **remote backend** that is shared, access-controlled, encrypted, versioned, and **locked**, so two people cannot apply at the same time and corrupt it.

```hcl
terraform {
  backend "s3" {
    bucket       = "REPLACE_WITH_PRECREATED_STATE_BUCKET"
    key          = "prod/network/terraform.tfstate"
    region       = "eu-west-1"
    encrypt      = true
    use_lockfile = true      # lock with a lock object in the bucket
  }
}
```

| Backend | Locking | Notes |
|---|---|---|
| AWS S3 | Native lock file (`use_lockfile = true`) | DynamoDB-based locking is deprecated in recent versions; enable bucket versioning and encryption; block public access |
| Azure Storage (`azurerm`) | Blob lease, built in | Use Entra ID authentication rather than storage keys where possible |
| Google Cloud Storage (`gcs`) | Built in | Enable object versioning |
| HCP Terraform / Terraform Enterprise | Built in | Also runs plans and applies remotely |
| Kubernetes, PostgreSQL, HTTP | Supported | Check each backend's documentation |

Create the state bucket itself **separately** (by hand with a documented procedure, or with a small bootstrap configuration), because a configuration cannot store its state in a bucket it has not created yet.

### State commands

| Command | Use |
|---|---|
| `terraform state list` | Every address in state |
| `terraform state show ADDRESS` | Recorded attributes of one resource |
| `terraform state mv OLD NEW` | Rename an address (prefer `moved` blocks, section 11) |
| `terraform state rm ADDRESS` | Forget a resource **without** destroying it (prefer `removed` blocks) |
| `terraform state pull > backup.tfstate` | Download a copy; do this before any state surgery |
| `terraform state push FILE` | Overwrite remote state. Dangerous; last resort |
| `terraform force-unlock LOCK_ID` | Remove a stuck lock, **only** after proving no run is active |

### Sharing values between configurations

One configuration often needs values from another (the network configuration's subnet IDs, for the application configuration).

| Method | Trade-off |
|---|---|
| Data sources that look the resource up (by tag or name) | Loose coupling; requires stable naming or tags |
| A parameter store (AWS SSM Parameter Store, Azure App Configuration, Consul) written by the producer | Explicit contract; works across tools |
| `terraform_remote_state` data source reading the other state's outputs | Simple, but the reader needs read access to that **whole** state, including its secrets |

## 6. Dependencies and the resource graph

Terraform builds a **dependency graph** from references. When `aws_s3_bucket_versioning.assets` refers to `aws_s3_bucket.assets.id`, Terraform knows to create the bucket first and to destroy it last.

- Independent resources are created **in parallel** (10 at a time by default; change it with `-parallelism=N`).
- Destroy order is the reverse of create order.
- Use **`depends_on`** only for dependencies Terraform cannot see, such as an application that needs an IAM policy to be attached before it starts:

```hcl
resource "aws_iam_role_policy_attachment" "app_s3" {
  role       = aws_iam_role.app.name
  policy_arn = aws_iam_policy.app_s3.arn
}

resource "aws_lambda_function" "app" {
  function_name = "${local.name}-app"
  role          = aws_iam_role.app.arn
  runtime       = "python3.13"
  handler       = "app.handler"
  filename      = "build/app.zip"

  depends_on = [aws_iam_role_policy_attachment.app_s3]   # permissions must exist before first run
}
```

Visualize the graph with `terraform graph | dot -Tsvg > graph.svg` (needs Graphviz). A **cycle** error means two resources depend on each other; break it by splitting one resource into two (for example a security group and a separate security group rule).

## 7. Creating many resources: `count`, `for_each`, and `dynamic`

### `count` versus `for_each`

```hcl
variable "bucket_names" {
  type    = list(string)
  default = ["logs", "backups", "exports"]
}

# count: instances are numbered 0, 1, 2
resource "aws_s3_bucket" "by_index" {
  count  = length(var.bucket_names)
  bucket = "${local.name}-${var.bucket_names[count.index]}"
}

# for_each: instances are keyed by name
resource "aws_s3_bucket" "by_name" {
  for_each = toset(var.bucket_names)
  bucket   = "${local.name}-${each.key}"
}
```

Remove `"backups"` from the middle of the list:
- With **`count`**, `by_index[1]` now means "exports", so Terraform plans to **replace** `by_index[1]` (backups → exports) and **destroy** `by_index[2]`. Data in two buckets is at risk.
- With **`for_each`**, only `by_name["backups"]` is destroyed. The others keep their addresses.

**Rule:** use `for_each` with stable keys for collections. Use `count` for "zero or one" (an optional resource) or for truly identical copies.

```hcl
resource "aws_cloudwatch_dashboard" "main" {
  count          = var.create_dashboard ? 1 : 0
  dashboard_name = local.name
  dashboard_body = jsonencode({ widgets = [] })
}
```

### Maps of objects with `for_each`

```hcl
variable "queues" {
  type = map(object({
    visibility_timeout = optional(number, 30)
    fifo               = optional(bool, false)
  }))
  default = {
    orders   = { fifo = true }
    emails   = {}
    invoices = { visibility_timeout = 120 }
  }
}

resource "aws_sqs_queue" "this" {
  for_each                   = var.queues
  name                       = each.value.fifo ? "${local.name}-${each.key}.fifo" : "${local.name}-${each.key}"
  fifo_queue                 = each.value.fifo
  visibility_timeout_seconds = each.value.visibility_timeout
}
```

Addresses look like `aws_sqs_queue.this["orders"]`. The keys must be known at plan time: you cannot use an attribute that is only "known after apply" as a `for_each` key.

### One resource per item, instead of a long inline list

Many providers model list-like settings as separate resources. That makes each item its own address, so adding or removing one item changes only that item. Security group rules on AWS are a good example:

```hcl
resource "aws_security_group" "web" {
  name   = "${local.name}-web"
  vpc_id = var.vpc_id
}

resource "aws_vpc_security_group_ingress_rule" "web" {
  for_each          = toset(["80", "443"])
  security_group_id = aws_security_group.web.id
  cidr_ipv4         = "10.0.0.0/8"
  ip_protocol       = "tcp"
  from_port         = tonumber(each.key)
  to_port           = tonumber(each.key)
}
```

### `dynamic` blocks

A `dynamic` block repeats a **nested block** inside one resource:

```hcl
variable "expire_after_days" {
  type = map(number)
  default = {
    app   = 30
    audit = 365
  }
}

resource "aws_s3_bucket_lifecycle_configuration" "logs" {
  bucket = aws_s3_bucket.logs.id

  dynamic "rule" {
    for_each = var.expire_after_days
    content {
      id     = "expire-${rule.key}"
      status = "Enabled"
      filter {
        prefix = "${rule.key}/"
      }
      expiration {
        days = rule.value
      }
    }
  }
}
```

Inside `content`, `rule.key` and `rule.value` refer to the current item (the iterator is named after the block). Use dynamic blocks sparingly: they make code harder to read. If the list is short and fixed, write the blocks out.

## 8. Lifecycle rules, conditions, and checks

### `lifecycle` meta-argument

| Setting | Effect | Typical use |
|---|---|---|
| `create_before_destroy = true` | Build the replacement before removing the old object | Certificates, launch templates, anything referenced by live traffic |
| `prevent_destroy = true` | Any plan that would destroy this resource fails | Production databases, state buckets, key material |
| `ignore_changes = [attr]` | Ignore differences in listed attributes | Attributes changed by something else (autoscaling desired count, tags added by another system) |
| `replace_triggered_by = [ref]` | Replace this resource when another changes | Recreate instances when their launch configuration changes |

```hcl
resource "aws_db_instance" "main" {
  identifier                  = "${local.name}-db"
  engine                      = "postgres"
  instance_class              = "db.t4g.medium"
  allocated_storage           = 50
  username                    = "app"
  manage_master_user_password = true           # AWS keeps the password in Secrets Manager, not in state
  deletion_protection         = true           # the cloud API itself refuses deletion
  skip_final_snapshot         = false
  final_snapshot_identifier   = "${local.name}-db-final"
  backup_retention_period     = 14

  lifecycle {
    prevent_destroy = true                     # Terraform refuses plans that destroy it
  }
}
```

Defense in depth for important data: `prevent_destroy` stops Terraform, `deletion_protection` stops the cloud API, backups and final snapshots protect against everything else. Note that `prevent_destroy` does not help if someone deletes the whole resource block from the code; then the protection is gone too. Policy checks on the plan (section 15) catch that case.

### Preconditions and postconditions

Fail early with a clear message when assumptions break:

```hcl
data "aws_ami" "app" {
  most_recent = true
  owners      = ["self"]
  filter {
    name   = "name"
    values = ["shop-app-*"]
  }
}

resource "aws_instance" "app" {
  ami           = data.aws_ami.app.id
  instance_type = var.instance_type

  lifecycle {
    precondition {
      condition     = data.aws_ami.app.architecture == "arm64"
      error_message = "The selected image must be built for arm64 instances."
    }
    postcondition {
      condition     = self.private_ip != ""
      error_message = "The instance did not receive a private IP address."
    }
  }
}
```

### `check` blocks

A `check` block validates something about the running system and reports a **warning** (not an error) in every plan and apply:

```hcl
check "app_health" {
  data "http" "health" {
    url = "https://shop.example.com/healthz"
  }

  assert {
    condition     = data.http.health.status_code == 200
    error_message = "The shop health endpoint did not return 200."
  }
}
```

## 9. Variables, outputs, and handling secrets

### Types and defaults

```hcl
variable "instance_count" {
  type    = number
  default = 2
}

variable "subnets" {
  type = map(object({
    cidr   = string
    public = optional(bool, false)
  }))
}

variable "db_password" {
  type      = string
  sensitive = true       # hidden in CLI output; still stored in state if a resource uses it
}
```

Types: `string`, `number`, `bool`, `list(T)`, `set(T)`, `map(T)`, `object({...})`, `tuple([...])`, and `any`. Use `optional(type, default)` inside objects. Add `description` to every variable and `validation` where wrong values are likely.

### Where values come from (lowest to highest priority)

1. The `default` in the variable block
2. Environment variables `TF_VAR_name`
3. `terraform.tfvars` and `terraform.tfvars.json`
4. `*.auto.tfvars` and `*.auto.tfvars.json`, in alphabetical order
5. `-var` and `-var-file` on the command line, in the order given

Commit per-environment variable files (`prod.tfvars`) when they contain no secrets. Never commit secrets in `.tfvars` files.

### Secrets: from worst to best

| Approach | Problem or benefit |
|---|---|
| Secret written in a `.tf` or `.tfvars` file in Git | Leaked to everyone with repository access, forever |
| Secret passed as a variable from CI | Not in Git, but stored in **plain text in state** if a resource argument uses it |
| Let the service generate and manage the secret (for example `manage_master_user_password` for Amazon RDS) | Secret never passes through Terraform |
| Read the secret with an **ephemeral** resource and pass it to a **write-only** argument | Never stored in state or plan files (Terraform 1.11+ or OpenTofu 1.11+, and a provider that supports it) |
| Store only a **reference** (secret name or ARN) and let applications fetch the value at run time | The secret lives in one place: the secret manager (chapters 22 and 60) |

```hcl
ephemeral "aws_secretsmanager_secret_version" "db" {
  secret_id = "prod/shop/db-admin"
}

resource "aws_db_instance" "reporting" {
  identifier          = "${local.name}-reporting"
  engine              = "postgres"
  instance_class      = "db.t4g.medium"
  allocated_storage   = 20
  username            = "admin_user"
  password_wo         = ephemeral.aws_secretsmanager_secret_version.db.secret_string
  password_wo_version = 1          # increase to push a new password
  skip_final_snapshot = true
}
```

Write-only arguments are never stored, so Terraform cannot tell when the value changes; that is why a separate `_version` argument exists: you increase it when you want the new value applied.

### Outputs

Outputs are the module's public interface. Mark secret outputs `sensitive = true`. Read outputs in scripts with `terraform output -json` or `terraform output -raw NAME`.

## 10. Modules: reusable building blocks

**What it is.** A module is a folder of `.tf` files with inputs (variables) and outputs. You call it from another configuration:

```hcl
module "network" {
  source  = "terraform-aws-modules/vpc/aws"
  version = "~> 6.0"

  name            = local.name
  cidr            = "10.20.0.0/16"
  azs             = ["eu-west-1a", "eu-west-1b", "eu-west-1c"]
  private_subnets = ["10.20.1.0/24", "10.20.2.0/24", "10.20.3.0/24"]
  public_subnets  = ["10.20.101.0/24", "10.20.102.0/24", "10.20.103.0/24"]
}

module "service" {
  source = "../../modules/ecs-service"      # a local module in the same repository

  name       = "shop-api"
  subnet_ids = module.network.private_subnets
  image      = var.image
}
```

**Module sources:**

| Source | Example | Pinning |
|---|---|---|
| Local path | `../../modules/ecs-service` | Versioned with the repository |
| Registry | `terraform-aws-modules/vpc/aws` | `version = "~> 6.0"` |
| Git | `git::https://github.com/example-org/tf-modules.git//vpc?ref=v2.3.1` | A tag, or better a full commit SHA |
| OCI registry (OpenTofu 1.10+) | `oci://registry.example.com/modules/vpc?tag=2.3.1` | Tag or digest |

**A well-made module looks like this:**

```text
modules/ecs-service/
├── README.md          # purpose, example, inputs, outputs, owner
├── main.tf
├── variables.tf       # every input with type, description, validation
├── outputs.tf
├── versions.tf        # required_version and required_providers (no provider configuration)
├── examples/basic/    # a runnable example, used in tests
└── tests/             # terraform test files (section 15)
```

**Design guidance:**
- A module should be a **product with an interface**: a few meaningful inputs, safe defaults (encryption on, public access off), useful outputs, documentation, an owner, and a changelog.
- Do not wrap a single resource in a module just to rename its arguments; that adds a layer and no value.
- Keep nesting shallow (root → service modules → a few building blocks). Deep module trees are hard to debug.
- Reusable modules declare `required_providers` but do **not** contain `provider` blocks; the caller passes providers in.
- Version modules and follow semantic versioning: breaking interface changes mean a new major version, with `moved` blocks and upgrade notes.
- Review public modules before use like any dependency, and pin versions.

## 11. Refactoring safely and adopting existing resources

### Rename or move with `moved` blocks

Changing an address without telling Terraform causes destroy-and-recreate. A `moved` block tells Terraform the object is the same:

```hcl
# The resource was renamed from "files" to "assets"
moved {
  from = aws_s3_bucket.files
  to   = aws_s3_bucket.assets
}

# A resource was moved into a module
moved {
  from = aws_s3_bucket.logs
  to   = module.logging.aws_s3_bucket.this
}

# A resource switched from count to for_each
moved {
  from = aws_s3_bucket.by_index[0]
  to   = aws_s3_bucket.by_name["logs"]
}
```

The plan then shows `has moved to` with no destroy. Keep `moved` blocks for a while (especially in shared modules, until all callers have upgraded), then remove them.

### Bring existing resources under management with `import` blocks

```hcl
import {
  to = aws_s3_bucket.legacy_reports
  id = "example-org-legacy-reports"
}
```

```bash
terraform plan -generate-config-out=generated.tf   # writes resource blocks for imports without configuration
# Edit generated.tf: remove defaults and noise, use variables and references, then:
terraform plan                                      # goal: the import plus no other changes
terraform apply
```

The goal of an import is a plan with **zero changes** besides the import itself. If the plan wants to modify the imported resource, your configuration does not yet match reality. Terraform 1.14 also added `terraform query` with list resources, to discover existing resources in bulk and generate import configuration (Terraform only; check which providers support it).

### Stop managing a resource without destroying it

```hcl
removed {
  from = aws_s3_bucket.handover_to_data_team

  lifecycle {
    destroy = false      # forget it; the bucket stays
  }
}
```

### Force a replacement

`terraform apply -replace=aws_instance.app` recreates a specific object (for example a broken virtual machine). It replaces the old `terraform taint` command.

## 12. Environments and state layout

### Separate directories per environment (recommended)

```text
infra/
├── modules/                    # reusable modules, versioned
│   ├── network/
│   └── ecs-service/
└── live/
    ├── dev/
    │   ├── network/            # each folder: its own state, backend key, variables
    │   └── shop/
    ├── staging/
    │   ├── network/
    │   └── shop/
    └── prod/
        ├── network/
        └── shop/
```

Each folder has its own backend key (and ideally its own cloud account, subscription, or project, with separate credentials). A mistake in `dev/shop` cannot touch `prod/network`.

### Workspaces

`terraform workspace new feature-x` creates another state for the **same** configuration. Workspaces are good for short-lived identical copies (a test environment per branch). They are **not** a good boundary between dev and prod: the code, backend, and credentials are shared, and it is easy to apply to the wrong workspace. (HCP Terraform "workspaces" are a different, richer concept: each has its own variables, permissions, and runs.)

### How to split state

| Split by | Why |
|---|---|
| Environment | Isolation and different approvals |
| Lifecycle | The network changes rarely; applications change daily; keep them apart so frequent changes do not plan rarely-touched resources |
| Ownership | One team owns one state; review and access follow the folder |
| Blast radius | A bad apply should damage as little as possible |
| Size | Very large states mean slow plans and API rate limits |

Too many tiny states create the opposite problem: many cross-state dependencies and a complicated apply order. Aim for states a team can understand and plan in a few minutes.

**Wrapper tools.** Terragrunt keeps backend and provider settings DRY across many folders and orders applies between them. HCP Terraform Stacks and platform tools (Spacelift, env0, Scalr) offer similar orchestration. Adopt one when you feel the pain of many states, not before.

## 13. Providers, versions, and the lock file

### Version constraints

| Constraint | Allows |
|---|---|
| `= 6.2.0` | Exactly 6.2.0 |
| `>= 6.2.0` | 6.2.0 and anything newer (including breaking major versions) |
| `~> 6.2` | 6.2 up to, but not including, 7.0 |
| `~> 6.2.0` | 6.2.0 up to, but not including, 6.3.0 |
| `>= 6.2.0, < 7.0.0` | Explicit range |

Root modules can be strict; reusable modules should allow a range (`>=` a minimum that has the features they need, `<` the next major).

### The dependency lock file

`terraform init` records the exact provider versions and their checksums in `.terraform.lock.hcl`. **Commit this file**: everyone and every pipeline then uses the same provider builds, and a tampered provider fails the checksum check.

```bash
terraform init -upgrade                       # move to newer versions allowed by the constraints
terraform providers lock \
  -platform=linux_amd64 -platform=linux_arm64 \
  -platform=darwin_arm64 -platform=windows_amd64   # record checksums for every platform your team uses
```

Upgrade providers in their **own pull request**, read the changelog, and plan every environment: provider upgrades can change defaults and produce unexpected diffs.

### Provider configuration and credentials

- Use **short-lived credentials**: OIDC federation from CI (chapter 12), assumed roles, workload identity. Avoid long-lived access keys.
- Use provider **aliases** for multiple regions or accounts:

```hcl
provider "aws" {
  alias  = "us_east_1"
  region = "us-east-1"     # CloudFront certificates must be in us-east-1
}

resource "aws_acm_certificate" "cdn" {
  provider          = aws.us_east_1
  domain_name       = "www.example.com"
  validation_method = "DNS"
}
```

- Pass aliased providers into modules with `providers = { aws = aws.us_east_1 }`.
- For private networks or air-gapped environments, configure a **provider mirror** in the CLI configuration (`provider_installation` with a network or file system mirror).

## 14. Running IaC in CI/CD

### The standard flow

```mermaid
flowchart LR
  PR[Pull request] --> C[fmt, validate, lint, security scan]
  C --> P[plan with read-only role]
  P --> R[Plan posted to the pull request for review]
  R --> M[Merge to main]
  M --> A[Apply with write role, after environment approval]
  A --> V[Post-apply checks and notifications]
```

**Principles:**
- **Plans run on every pull request** and are visible to reviewers (as a comment or a job summary).
- **Applies happen only from the protected branch** (or a locked pull request, below), never from laptops in normal operation.
- **Separate identities**: a read-only role for plans (it can run on pull requests from any branch) and a write role for applies, usable only from the protected branch or environment.
- **One run at a time per state**: state locking plus a CI concurrency group.
- **Approvals** for production applies, enforced by the CI environment protection rules.

**Two common models:**

| Model | How | Trade-off |
|---|---|---|
| Apply after merge | Merge, then CI plans again on `main` and applies after approval | Simple; the applied plan may differ slightly from the reviewed one, so show it again at approval time |
| Apply before merge (Atlantis style) | Comment `apply` on the pull request; the tool locks the state for that pull request, applies, then you merge | What you reviewed is what you apply; needs a tool that manages locks and ordering |

### Example: GitHub Actions with OIDC

```yaml
name: infra-prod
on:
  pull_request:
    paths: ["infra/live/prod/**"]
  push:
    branches: [main]
    paths: ["infra/live/prod/**"]

permissions:
  contents: read

concurrency:
  group: infra-prod            # never two runs against the same state
  cancel-in-progress: false

jobs:
  plan:
    if: github.event_name == 'pull_request'
    runs-on: ubuntu-latest
    permissions:
      contents: read
      id-token: write          # OIDC token for cloud federation
    defaults:
      run:
        working-directory: infra/live/prod
    steps:
      - uses: actions/checkout@REPLACE_WITH_REVIEWED_SHA          # pin the reviewed commit
      - uses: aws-actions/configure-aws-credentials@REPLACE_WITH_REVIEWED_SHA
        with:
          role-to-assume: arn:aws:iam::111122223333:role/terraform-plan-readonly
          aws-region: eu-west-1
      - uses: hashicorp/setup-terraform@REPLACE_WITH_REVIEWED_SHA
      - run: terraform fmt -check -recursive
      - run: terraform init -input=false
      - run: terraform validate
      - run: terraform plan -input=false -lock-timeout=5m -no-color -out=tfplan
      - run: terraform show -no-color tfplan >> "$GITHUB_STEP_SUMMARY"

  apply:
    if: github.event_name == 'push'
    runs-on: ubuntu-latest
    environment: production    # requires approval from the configured reviewers
    permissions:
      contents: read
      id-token: write
    defaults:
      run:
        working-directory: infra/live/prod
    steps:
      - uses: actions/checkout@REPLACE_WITH_REVIEWED_SHA
      - uses: aws-actions/configure-aws-credentials@REPLACE_WITH_REVIEWED_SHA
        with:
          role-to-assume: arn:aws:iam::111122223333:role/terraform-apply-prod
          aws-region: eu-west-1
      - uses: hashicorp/setup-terraform@REPLACE_WITH_REVIEWED_SHA
      - run: terraform init -input=false
      - run: terraform plan -input=false -lock-timeout=5m -out=tfplan
      - run: terraform apply -input=false tfplan
```

The cloud role trust policies must check the OIDC token's claims: the plan role trusts this repository's pull requests; the apply role trusts only the `production` environment (chapter 22). Writing the plan to the job summary is convenient, but redact or avoid it if your plans can show sensitive values.

**Dedicated tools.** Atlantis (self-hosted, pull-request driven), HCP Terraform, Spacelift, env0, Scalr, and Digger add plan comments, locking per pull request, policy checks, drift detection, and audit logs.

## 15. Testing and policy

| Layer | Tool | Catches |
|---|---|---|
| Formatting and syntax | `terraform fmt -check`, `terraform validate` | Style, typos, wrong references |
| Linting | TFLint (with provider plugins) | Invalid instance types, deprecated syntax, naming rules |
| Security and misconfiguration scanning | Checkov, Trivy (which absorbed tfsec), KICS | Public buckets, open security groups, missing encryption |
| Policy on the plan | OPA with Conftest, Sentinel or OPA in HCP Terraform | Organization rules: no deletions in prod without approval, required tags, allowed regions |
| Unit and contract tests | `terraform test` / `tofu test` | Module logic, input validation, outputs |
| Integration tests | `terraform test` with `command = apply`, or Terratest (Go) | Real resources actually work (in a sandbox account) |
| Cost | Infracost | Cost change of the pull request |

### `terraform test`

Test files end in `.tftest.hcl` and live next to the module or in `tests/`. This test belongs to the Project 4 configuration:

```hcl
# tests/service.tftest.hcl
variables {
  service_name = "field-guide-test"
}

run "uses_the_given_name" {
  command = plan

  assert {
    condition     = terraform_data.service.input.name == "field-guide-test"
    error_message = "The service name was not passed through."
  }
}

run "rejects_invalid_names" {
  command = plan

  variables {
    service_name = "Bad_Name"
  }

  expect_failures = [var.service_name]
}
```

```bash
terraform test          # runs every run block; plan-only tests create nothing
```

`command = apply` creates real resources, checks them, and destroys them at the end; run such tests in a sandbox account.

### Policy on the plan with Conftest

```bash
terraform plan -out=tfplan
terraform show -json tfplan > plan.json
conftest test plan.json --policy policy/
```

```rego
# policy/deletions.rego
package main

import rego.v1

deny contains msg if {
  some rc in input.resource_changes
  "delete" in rc.change.actions
  msg := sprintf("%s would be deleted or replaced; this needs an explicit approval", [rc.address])
}
```

A quick look at what a plan does, with `jq`:

```bash
terraform show -json tfplan |
  jq -r '.resource_changes[] | select(.change.actions != ["no-op"]) | "\(.change.actions | join("/"))  \(.address)"'
```

## 16. Drift: when reality changes behind your back

**What it is.** Drift is a difference between the real infrastructure and what the configuration and state say: someone changed a setting in the cloud console, an automated process modified a resource, or a resource was deleted.

**Detecting it.** Run a scheduled plan in CI for each state:

```bash
terraform plan -refresh-only -detailed-exitcode -input=false -lock-timeout=5m
# exit 0: no drift; exit 2: drift found (alert); exit 1: error
```

A `-refresh-only` plan shows what changed outside Terraform without proposing configuration changes. A normal plan shows both drift and pending code changes.

**Classifying and fixing it:**

| Kind of drift | Action |
|---|---|
| An emergency change you want to keep | Update the code to match, so the next apply does not undo it |
| An unauthorized or accidental change | Apply the code to restore the intended state, and find out how the change was possible |
| Noise from the provider or API (reordered lists, defaults) | Normalize the code (for example, generate JSON with `jsonencode` or a policy-document data source), use `ignore_changes` narrowly, or upgrade the provider |
| A resource deleted outside Terraform | Decide whether to recreate it (apply) or remove it from code and state |

`terraform apply -refresh-only` accepts the real values into state without changing infrastructure; use it deliberately.

**Preventing it.** Limit write access in the console to break-glass roles, send all changes through the pipeline, and use cloud guardrails (service control policies, Azure Policy, organization policies; chapter 24).

## 17. Security of infrastructure as code

| Risk | Control |
|---|---|
| Secrets in state and plan files | Encrypted, versioned, access-controlled backend; short retention for plan artifacts; ephemeral values and write-only arguments; services that manage their own secrets |
| Too-powerful pipeline credentials | Separate plan and apply roles; per-environment roles; OIDC instead of static keys; restrict which branches and environments can assume the apply role |
| A malicious pull request runs code during plan | Plans execute provider code and can run data sources such as `external`; run plans for untrusted forks without credentials, or not at all |
| Tampered providers or modules | Commit the lock file (checksums); pin module versions or commit SHAs; use a private registry or mirror for critical dependencies; review community modules |
| Misconfigurations (public storage, open ports, no encryption) | Scanners and policy checks as required pull-request checks |
| Unreviewed changes | Branch protection, CODEOWNERS per folder, required approvals for production |
| Provisioners leaking secrets | Avoid `local-exec` and `remote-exec` with secrets in commands; prefer images and configuration management (chapter 17) |

### OpenTofu state and plan encryption

OpenTofu can encrypt state and plan files on the client side before they reach the backend:

```hcl
terraform {
  encryption {
    key_provider "aws_kms" "main" {
      kms_key_id = "alias/tofu-state"
      region     = "eu-west-1"
      key_spec   = "AES_256"
    }

    method "aes_gcm" "main" {
      keys = key_provider.aws_kms.main
    }

    state {
      method = method.aes_gcm.main
    }

    plan {
      method = method.aes_gcm.main
    }
  }
}
```

If you lose the key, the state cannot be read: protect and back up key access. Encryption does not replace access control, backups, or reviews.

## 18. Dangerous operations and recovering from mistakes

### Changes that can destroy data

- Changing an attribute that **forces replacement** (a database identifier, an instance's subnet, a disk type on some services).
- Renaming a resource or module without a `moved` block.
- Switching `count` to `for_each` without `moved` blocks.
- Deleting a resource block, or a whole module call, from the code.
- `terraform destroy`, or applying in the wrong folder or workspace.

**Guards:** `prevent_destroy`, cloud-side deletion protection, plan policies that block deletions, reviewers who read every `-/+`, backups that are tested, and separate accounts per environment.

### `-target`

`terraform apply -target=ADDRESS` limits an operation to some resources. It exists for **recovery and emergencies**, not for normal work: it leaves the rest of the configuration unapplied and can hide problems. After using it, run a full plan and get back to zero differences.

### Common recovery procedures

| Situation | Procedure |
|---|---|
| A lock is stuck | Find the run holding it (CI job, a colleague's terminal). Only when you are sure it is dead: `terraform force-unlock LOCK_ID` |
| An apply failed halfway | State records what succeeded. Read the error, fix the cause, and run plan and apply again. Resources that were created but failed during creation are marked **tainted** and will be replaced |
| State deleted or corrupted | Stop all runs. Restore the previous version from the backend's object versioning or backups. Run a plan and expect no changes (or only known drift). Never apply against an empty state: Terraform would try to create everything again, causing conflicts or duplicates |
| "Resource already exists" on create | The object exists but is not in state: import it (section 11) |
| A resource was destroyed by mistake | Restore data from backups or snapshots; recreate with apply; write a postmortem and add the missing guard |
| Moving state to a new backend | Change the backend block, then `terraform init -migrate-state`; verify with a plan |

### Migrating between Terraform and OpenTofu

1. Read the official migration guide for the exact versions involved; check features you use that differ (section 2).
2. Back up the state (`terraform state pull > before-migration.tfstate`).
3. Run the new engine's `init` and `plan` in a non-production environment first. The goal is **no changes**.
4. Switch the pipeline for that state, then repeat for other environments.
5. Do not switch back and forth. Once the new engine has written the state (or encrypted it), the old one may not read it.

## 19. IaC at organization scale (for senior engineers)

| Topic | Guidance |
|---|---|
| Platform model | A platform team offers versioned, documented modules (golden paths: "a service", "a database", "a queue") and templates; product teams compose them in their own folders with their own reviews |
| Where Terraform fits | Foundations (accounts, networks, identity, shared clusters) are a strong fit. Very dynamic, per-application resources may fit better with Kubernetes-native tools (Crossplane, cloud operators) driven by GitOps (chapter 15) |
| Ownership | State boundaries follow team boundaries; CODEOWNERS per folder; the platform team reviews shared modules, not every application change |
| Governance | Policy as code on plans (required tags, allowed regions and instance types, no public storage), cloud guardrails underneath, cost estimates on pull requests |
| Dependency updates | Automated pull requests (Renovate, Dependabot) for providers and modules, with plans in every environment |
| Performance | Plans slow down with thousands of resources and API rate limits: split states by lifecycle, avoid giant `for_each` over everything, use `-refresh=false` only in carefully understood situations |
| Measurement | Lead time for infrastructure changes, failed applies, drift findings, percentage of resources managed by code, time to rebuild an environment |
| Tool choice | Document it: Terraform or OpenTofu (license, hosted platform, features), Pulumi (general-purpose languages), CloudFormation or Bicep (single cloud, native support), Crossplane (Kubernetes control plane) |
| Disaster recovery | Rebuild a full non-production environment from code regularly; time it; each manual step found is a gap to close |

**Tool comparison:**

| Tool | Strengths | Consider when |
|---|---|---|
| Terraform / OpenTofu | Multi-cloud, huge provider ecosystem, mature workflow | Default choice for most organizations |
| Pulumi | Real programming languages, testing with normal test tools | Teams strongly prefer code over HCL; complex logic |
| AWS CloudFormation / CDK | Native AWS service, no state to manage yourself, StackSets for many accounts | AWS-only organizations |
| Azure Bicep | Native Azure, simple syntax, no state file | Azure-only organizations |
| Crossplane | Kubernetes API for cloud resources, continuous reconciliation | Platform teams offering self-service resources through Kubernetes |

## 20. Troubleshooting guide

| Symptom | Likely cause | Fix |
|---|---|---|
| `Error acquiring the state lock` | Another run is active, or a crashed run left a lock | Wait (`-lock-timeout=5m`); find the holder; `force-unlock` only when sure it is dead |
| `the cached package ... does not match any of the checksums` | The lock file lacks checksums for this platform, or a provider changed | `terraform providers lock -platform=...` for all platforms; investigate if the checksum truly changed |
| `Backend configuration changed` | The backend block or its settings changed | `terraform init -reconfigure` (start fresh) or `-migrate-state` (move state) |
| Plan always shows changes for the same attribute | API normalization (JSON ordering, case, defaults) or another system changes it | Normalize with `jsonencode` or a policy-document data source; narrow `ignore_changes`; upgrade the provider |
| Unexpected `-/+` replacement | An attribute that forces replacement changed, or an address changed | Read `# forces replacement`; add `moved` blocks; avoid changing immutable attributes; plan a migration |
| `The "for_each" value depends on resource attributes that cannot be determined until apply` | Keys come from values only known after apply | Use keys from variables or static values; split into two applies only as a last resort |
| `Cycle:` error | Two resources depend on each other | Separate the circular part into its own resource (for example a separate rule resource) |
| `Provider produced inconsistent result after apply` | A provider bug or eventual consistency in the API | Re-run plan and apply; upgrade the provider; report the bug |
| `AccessDenied` / 403 | The role lacks a permission, or a guardrail policy denies it | Read the denied action in the error or audit logs; add the specific permission to the right role |
| Throttling or rate-limit errors | Too many API calls (large states, high parallelism) | Lower `-parallelism`; split the state; provider retry settings |
| `Error: ... already exists` | The object exists outside state | Import it, or choose a different name |
| `Unsupported argument` after an upgrade | The provider removed or renamed an argument in a new major version | Read the upgrade guide; update the code |
| Apply works locally but fails in CI | Different engine or provider versions, credentials, or variables | Pin versions, commit the lock file, compare environment variables and roles |

## 21. Practice labs

### Lab 1: the full lifecycle without a cloud account (basic)

Follow [Project 4](../../projects/04-iac/README.md): `init`, `validate`, `plan -out`, `show`, `apply`, inspect the state, change a variable, try an invalid value to see validation fail, and destroy with a reviewed destroy plan. Explain in two sentences the difference between configuration, state, and the real world.

### Lab 2: `count` versus `for_each` (basic)

In an empty folder, create `main.tf` (it uses only built-in resources):

```hcl
variable "names" {
  type    = list(string)
  default = ["alpha", "beta", "gamma"]
}

resource "terraform_data" "by_index" {
  count = length(var.names)
  input = var.names[count.index]
}

resource "terraform_data" "by_key" {
  for_each = toset(var.names)
  input    = each.key
}
```

Apply it. Then run `terraform plan -var='names=["alpha","gamma"]'` and compare: how many changes does each style propose, and which addresses are affected? (`terraform_data` can update its input in place; a real bucket or database would be **replaced**, because its name cannot change.) Imagine each one were a database.

### Lab 3: rename without destroying (intermediate)

Continue in the Project 4 folder after applying it. Rename `terraform_data.service` to `terraform_data.app` (and update the output). Run `terraform plan` and see the destroy and create. Now add a `moved` block from the old to the new address and plan again: it should show only a move. Apply, then confirm `terraform state list`.

### Lab 4: write tests (intermediate)

Add the test file from section 15 to Project 4 as `tests/service.tftest.hcl` (if you renamed the resource in Lab 3, use `terraform_data.app` in the test) and run `terraform test`. Then add a third test that checks the output's `owner` value, and one that should fail; confirm you understand the failure message.

### Lab 5: see state locking work (intermediate)

Add this resource to a scratch configuration that uses the local backend:

```hcl
resource "terraform_data" "slow" {
  provisioner "local-exec" {
    command = "sleep 30"
  }
}
```

Run `terraform apply -auto-approve` in one terminal and, while it runs, `terraform plan` in a second terminal in the same folder. Read the lock error and the lock information it prints. (This works on Linux and macOS; on Windows use a PowerShell sleep command.)

### Lab 6: detect drift (intermediate)

```hcl
terraform {
  required_providers {
    local = {
      source  = "hashicorp/local"
      version = "~> 2.5"
    }
  }
}

resource "local_file" "motd" {
  filename = "${path.module}/out/motd.txt"
  content  = "Managed by Terraform. Do not edit.\n"
}
```

Apply it, then edit `out/motd.txt` by hand. Run `terraform plan -refresh-only -detailed-exitcode` and check the exit code (`echo $?`). Then run a normal plan and see Terraform propose to restore the file. Decide: would you keep the manual change (update the code) or revert it (apply)?

### Lab 7: a policy that blocks deletions (advanced)

With Lab 2 applied, create a plan that removes an item, export it as JSON, and run the Conftest policy from section 15 against it. Confirm that it fails with a clear message. Extend the policy so deletions are allowed for addresses starting with `terraform_data.by_key`.

### Lab 8: import an existing resource (advanced, needs a cloud sandbox)

In a sandbox account, create a storage bucket by hand in the console. Write an `import` block for it, run `terraform plan -generate-config-out=generated.tf`, clean up the generated configuration, and iterate until the plan shows only the import. Apply, then delete the bucket with Terraform to clean up.

### Lab 9: design an IaC layout (senior)

An organization has 4 product teams, a platform team, and dev, staging, and production in separate cloud accounts. Design the repository layout, the state boundaries, the module catalog, the CI/CD flow with plan and apply roles, the policy checks, and the drift process. Write it as a one-page decision record with the trade-offs you considered.

## 22. Interview questions

<details><summary><b>1. (Basic) What is Terraform state, and why does Terraform need it?</b></summary>

State maps each resource address in the code to the real object it manages, stores the last known attributes, and records dependencies. Terraform needs it to know which real objects belong to the configuration, what to change or delete, and in which order. It can contain secrets, so it must be stored remotely with encryption, access control, versioning, and locking.

</details>

<details><summary><b>2. (Basic) What do the symbols <code>+</code>, <code>~</code>, and <code>-/+</code> mean in a plan?</b></summary>

`+` creates, `~` updates in place, and `-/+` destroys the object and then creates a replacement, usually because an attribute that cannot be changed in place was modified. A `-/+` on a stateful resource is a data-loss and downtime risk and must be investigated before applying.

</details>

<details><summary><b>3. (Basic) When do you use <code>count</code> and when <code>for_each</code>?</b></summary>

`for_each` for collections, because instances are keyed by stable names and removing one item affects only that item. `count` for zero-or-one optional resources or truly identical copies. With `count` over a list, removing a middle element shifts indices and causes unrelated replacements.

</details>

<details><summary><b>4. (Basic) What is a module, and when should you create one?</b></summary>

A folder of Terraform files with inputs and outputs, called from other configurations. Create one when you have a repeated, meaningful unit (a service, a database with its alarms and backups) that deserves a stable interface, documentation, versioning, and an owner. Do not wrap single resources without adding value.

</details>

<details><summary><b>5. (Intermediate) How should a team store Terraform state?</b></summary>

In a remote backend with locking (S3 with lock files, Azure Storage, GCS, or HCP Terraform), encryption at rest, versioning for recovery, and access limited to the pipeline roles and a few administrators. One state per environment and component, with separate credentials per environment. Never in Git.

</details>

<details><summary><b>6. (Intermediate) The state file was deleted. What do you do?</b></summary>

Stop all runs so nobody applies against an empty state. Restore the latest good version from the backend's versioning or backups, then run a plan and expect no changes besides known drift. If no backup exists, rebuild state by importing each resource. Never apply from empty state, because Terraform would try to create everything again.

</details>

<details><summary><b>7. (Intermediate) How do you rename a resource or move it into a module without recreating it?</b></summary>

Add a `moved` block from the old address to the new one. The plan then shows a move with no destroy. `terraform state mv` does the same imperatively, but `moved` blocks are reviewed in code and work for every caller of a shared module.

</details>

<details><summary><b>8. (Intermediate) How do you bring existing, manually created infrastructure under Terraform?</b></summary>

Write `import` blocks with the target address and the real ID, generate a first draft of the configuration with `plan -generate-config-out`, clean it up, and iterate until the plan shows only the imports and no other changes. Then apply and remove manual change paths.

</details>

<details><summary><b>9. (Intermediate) How do you handle secrets in Terraform?</b></summary>

Keep them out of code and variable files. Remember that any secret used as a resource argument ends up in state, so protect state. Better: let services manage their own secrets, store only references for applications to fetch, or use ephemeral resources with write-only arguments so values never reach state or plans. OpenTofu can also encrypt state client-side.

</details>

<details><summary><b>10. (Intermediate) Directories or workspaces for environments?</b></summary>

Separate directories (or separate workspaces in a platform like HCP Terraform with their own variables and permissions) for long-lived environments, ideally with separate cloud accounts and credentials. CLI workspaces share code, backend, and credentials and make it easy to apply to the wrong one; they suit short-lived identical copies.

</details>

<details><summary><b>11. (Advanced) A plan shows that the production database will be replaced. What do you do?</b></summary>

Stop. Read the `# forces replacement` line to find the attribute. Usually it is an unintended change (a rename without `moved`, a changed immutable setting, a provider upgrade): fix the code until the plan shows an in-place update or nothing. If the change is truly needed, plan a migration (new database, data copy or restore, cutover) instead of letting Terraform replace it. `prevent_destroy` and deletion protection should already block it.

</details>

<details><summary><b>12. (Advanced) Design a CI/CD pipeline for Terraform.</b></summary>

On pull requests: format, validate, lint, security scan, and plan with a read-only role; post the plan for review; run policy checks on the plan JSON. On merge (or from a locked pull request): apply with a write role available only to the protected branch and environment, with approval for production, one run per state at a time, and short-lived OIDC credentials. Also run scheduled drift checks.

</details>

<details><summary><b>13. (Advanced) How do you detect and handle drift?</b></summary>

Schedule `plan -refresh-only -detailed-exitcode` per state and alert on exit code 2. Classify each finding: keep an emergency change by updating code, revert an unauthorized change by applying and fixing access, or remove noise by normalizing code or narrowing `ignore_changes`. Reduce drift by limiting console write access and routing changes through the pipeline.

</details>

<details><summary><b>14. (Advanced) Terraform or OpenTofu: how would you decide, and how would you migrate?</b></summary>

Compare license terms and your use case, the hosted platform you want, features you need (OpenTofu state encryption, Terraform's HCP features), and provider and module support. Migrate per state: back up state, run the new engine's plan in non-production expecting no changes, switch the pipeline, then continue to other environments; do not alternate engines on the same state.

</details>

<details><summary><b>15. (Senior) Plans for your main configuration take 25 minutes. What do you do?</b></summary>

Measure where time goes (refresh of thousands of resources, API throttling, heavy data sources, large modules). Split the state by lifecycle and ownership so frequent changes do not refresh rarely changed resources, remove unnecessary data sources, tune parallelism within API limits, and upgrade providers. Use `-refresh=false` only for understood cases, because it hides drift.

</details>

<details><summary><b>16. (Senior) How would you organize infrastructure as code for 50 teams?</b></summary>

A platform team publishes a versioned module catalog with safe defaults and documentation; teams own their folders and states, with CODEOWNERS and separate cloud accounts per environment. A standard pipeline provides plans, policy checks, approvals, and drift detection. Guardrails sit underneath (organization policies), dependency updates are automated, and success is measured by lead time, failed applies, and drift.

</details>

## 23. Cheat sheet

| Task | Command |
|---|---|
| Format / validate | `terraform fmt -recursive` / `terraform validate` |
| Initialize / upgrade providers | `terraform init` / `terraform init -upgrade` |
| Plan and save | `terraform plan -out=tfplan` |
| Read a saved plan / as JSON | `terraform show tfplan` / `terraform show -json tfplan` |
| Apply a reviewed plan | `terraform apply tfplan` |
| Drift check | `terraform plan -refresh-only -detailed-exitcode` |
| Force replacement | `terraform apply -replace=ADDRESS` |
| List / show state | `terraform state list` / `terraform state show ADDRESS` |
| Back up state | `terraform state pull > backup.tfstate` |
| Stuck lock | `terraform force-unlock LOCK_ID` (only when no run is active) |
| Generate config for imports | `terraform plan -generate-config-out=generated.tf` |
| Lock providers for all platforms | `terraform providers lock -platform=linux_amd64 -platform=darwin_arm64` |
| Run tests | `terraform test` |
| Try expressions | `terraform console` |
| Move state to a new backend | `terraform init -migrate-state` |

| Block | Purpose |
|---|---|
| `moved { from, to }` | Rename or move without destroying |
| `import { to, id }` | Adopt an existing object |
| `removed { from, lifecycle { destroy = false } }` | Stop managing without destroying |
| `lifecycle { prevent_destroy = true }` | Refuse plans that destroy the resource |
| `check { assert { } }` | Continuous validation warnings |
| `ephemeral` plus `*_wo` arguments | Secrets that never reach state |

## References

- [Terraform language documentation](https://developer.hashicorp.com/terraform/language)
- [Terraform CLI documentation](https://developer.hashicorp.com/terraform/cli)
- [Terraform S3 backend](https://developer.hashicorp.com/terraform/language/backend/s3)
- [Terraform: refactoring with moved blocks](https://developer.hashicorp.com/terraform/language/modules/develop/refactoring)
- [Terraform: import](https://developer.hashicorp.com/terraform/language/import)
- [Terraform: tests](https://developer.hashicorp.com/terraform/language/tests)
- [Terraform: dependency lock file](https://developer.hashicorp.com/terraform/language/files/dependency-lock)
- [OpenTofu documentation](https://opentofu.org/docs/)
- [OpenTofu: what's new](https://opentofu.org/docs/intro/whats-new/)
- [OpenTofu: state and plan encryption](https://opentofu.org/docs/language/state/encryption/)
- [OpenTofu: ephemeral resources](https://opentofu.org/docs/language/ephemerality/ephemeral-resources/)
- [OpenTofu: migration guide](https://opentofu.org/docs/intro/migration/)
- [TFLint](https://github.com/terraform-linters/tflint)
- [Conftest](https://www.conftest.dev/)
- [Checkov](https://www.checkov.io/)
- [Terratest](https://terratest.gruntwork.io/)
- [Atlantis](https://www.runatlantis.io/)

---

[Index](../../README.md) · [← 15 GitOps](../15-gitops/README.md) · [17 Ansible and Packer →](../17-ansible-packer/README.md)

*Last reviewed 2026-12-04. Version-specific details: see [current guidance](../../about/CURRENT-STATUS.md).*
