# Configuration management, Ansible, Packer, and machine images

[Repository index](../../README.md) · [Learning path](../../LEARNING-PATH.md) · [Projects](../../projects/README.md) · [Interview bank](../../interview/README.md)

**Prerequisites:** Linux, SSH, and infrastructure lifecycle.  
**Reading levels:** understand the model first; practice the workflow next; use the tradeoffs and exercises for senior/principal preparation.  
**Edition:** 2026-11-29. See [source and version policy](../../CURRENT-STATUS.md).

## Provisioning and configuration are related but different

Provisioning creates infrastructure. Configuration management brings operating systems and applications toward an intended state. Image building prepares a reusable machine baseline. Teams often combine all three: IaC creates resources, Packer produces images, and Ansible configures selected runtime details.

Choose mutable servers when ongoing in-place changes are necessary and controlled. Choose immutable replacement when rebuilding and replacing nodes is operationally simpler. Most estates are mixed; make the boundary explicit instead of claiming everything is immutable while routinely patching hosts by hand.

## Ansible essentials

Understand inventories, groups, variables and precedence, facts, playbooks, roles, collections, handlers, templates, tags, privilege escalation, and connection methods. Prefer purpose-built modules over arbitrary shell commands because modules can model desired state and report changes more accurately.

```yaml
- name: Prepare a disposable Debian-family web host
  hosts: lab
  become: true
  tasks:
    - name: Ensure the web server package is present
      ansible.builtin.apt:
        name: nginx
        state: present
        update_cache: true
    - name: Ensure the service is enabled and running
      ansible.builtin.service:
        name: nginx
        enabled: true
        state: started
```

This changes target hosts and assumes a valid inventory, access, and a Debian-family distribution. Review package lifecycle and configuration before adapting it. A second run should normally report no unnecessary changes, but that is not proof that the system is fully correct.

## Validation and rollout

Use syntax checks, linting, a disposable target, and limited batches before broad rollout. Check mode is a simulation with module-dependent support; tasks can explicitly opt out and still change systems. Diff mode can expose secrets. Review the playbook before assuming `--check --diff` is harmless.

Use `serial` or another explicit rollout strategy for availability-sensitive fleets. Handlers can coordinate restarts after configuration changes. Verify service health after each batch and stop when the failure threshold is reached. Do not hide all errors with broad ignore rules.

## Image pipelines

A Packer template defines sources, builders, provisioners, and output artifacts. Record the source image, package versions, hardening profile, tests, build identity, and resulting image ID. Patch by rebuilding and rolling out a new image; maintaining the template without replacing running machines leaves the old risk in place.

Separate image-time and boot-time configuration. Avoid embedding machine-specific secrets, host keys, or environment identities into reusable images. Test boot, identity enrollment, disk layout, telemetry, and shutdown—not only successful image creation.

## Fleet operations

Maintain inventory accuracy, ownership, patch windows, emergency access, and retirement procedures. Track configuration drift and decide which changes should be reverted or incorporated. Different distributions, Windows versions, architectures, and package repositories require deliberate compatibility testing.

**Practice:** Configure two disposable hosts, intentionally fail one, and verify that the rollout stops without losing the healthy host. Re-run the playbook and explain each changed task.

**Interview:** Why is an Ansible playbook not automatically idempotent? Shell tasks, external effects, unstable templates, and weak state checks can repeat changes; idempotency is a property of the whole operation.

## Official references and further study

- [Ansible playbooks](https://docs.ansible.com/ansible/latest/playbook_guide/index.html)
- [Ansible check and diff modes](https://docs.ansible.com/projects/ansible/latest/playbooks_checkmode.html)
- [Packer documentation](https://developer.hashicorp.com/packer/docs)

The explanations, examples, and exercises are original teaching material. References identify the governing documentation; consult the version matching your environment before using commands in production.
