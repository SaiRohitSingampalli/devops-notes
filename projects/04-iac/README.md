# Project 4 — Learn the IaC lifecycle without cloud resources

[All projects](../README.md) · [Terraform/OpenTofu chapter](../../topics/16-terraform-opentofu-iac/README.md)

**Goal:** understand validation, plans, state, changes, and destruction.  
**Needs:** a maintained Terraform or OpenTofu version compatible with `main.tf`. The `terraform_data` resource uses built-in functionality and creates no cloud resources. Commands below use Terraform; substitute `tofu` consistently if that is your chosen engine. Do not alternate engines on the same state without a migration exercise.

## 1. Inspect and initialize

```bash
cd projects/04-iac
terraform version
terraform fmt -check
terraform init
terraform validate
terraform plan -out=lab.tfplan
terraform show lab.tfplan
```

Expected: one local state-managed `terraform_data.service` resource is proposed. Read the input and output. The version constraint states a feature floor and major boundary, not a claim that every version in that range was tested.

## 2. Apply the reviewed plan

```bash
terraform apply lab.tfplan
terraform state list
terraform output -json
terraform plan
```

Expected: the output contains `name: field-guide` and `owner: learning-team`; a subsequent unchanged plan proposes no changes. Inspect the local state in this synthetic exercise and explain why real state can contain sensitive values.

## 3. Change intent

```bash
terraform plan -var='service_name=field-guide-demo' -out=changed.tfplan
terraform show changed.tfplan
terraform apply changed.tfplan
```

Predict the output change before applying. Then run a plan without the variable and explain why it proposes returning to the default. To persist intended input, use reviewed configuration or an appropriate variables file rather than relying on an undocumented CLI history.

Try an invalid service name and confirm validation rejects it. Do not weaken the validation simply to make the example pass.

## 4. Discuss production extensions

Design a remote backend with locking, access controls, version recovery, and short-lived credentials. Explain how state boundaries map to owners and failure impact. Describe import, moved addresses, drift detection, and module upgrades.

The backend example in the topic chapter is intentionally separate. Do not add a cloud backend just to complete this free local exercise.

## Acceptance and cleanup

Retain a sanitized plan summary and your explanation of state versus real infrastructure. State and saved plans are ignored by the repository.

```bash
terraform plan -destroy -out=cleanup.tfplan
terraform show cleanup.tfplan
terraform apply cleanup.tfplan
```

Confirm the plan contains only this local `terraform_data` resource. Destruction here removes the state-managed exercise. In a real configuration the same workflow can delete infrastructure and data, so the reviewed target and plan are essential.

Return to the repository root with `cd ../..`. This lab was supplied and reviewed but not executed in the authoring environment because neither engine was installed.
