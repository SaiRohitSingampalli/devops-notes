# 17 · Configuration management, Ansible, Packer, and machine images

[Index](../../README.md) · [← 16 Terraform and OpenTofu](../16-terraform-opentofu-iac/README.md) · [18 Cloud foundations →](../18-cloud-architecture/README.md)

> **In short:** Servers need software installed, settings applied, and patches kept up to date. This chapter explains configuration management and machine images: mutable versus immutable servers, Ansible from inventories and playbooks to roles, secrets, safe rolling changes, testing, and performance at scale, then Packer image pipelines, boot-time configuration with cloud-init, and patching a fleet.

**Before you start:** Linux administration and SSH (chapter 02), YAML, and the infrastructure-as-code workflow (chapter 16).  
**Related topics:** [02 Linux](../02-linux-operating-systems/README.md) · [05 Scripting and automation](../05-scripting-automation/README.md) · [07 Containers](../07-containers-docker/README.md) · [16 Terraform and OpenTofu](../16-terraform-opentofu-iac/README.md) · [22 IAM and secrets](../22-iam-secrets/README.md) · [47 Storage and backup](../47-storage-backup/README.md) · [50 On-prem, virtualization, Windows](../50-onprem-virtualization-windows/README.md)

**Who needs this chapter:**

| Role | Priority | What to focus on |
|---|---|---|
| DevOps engineer | Core | Configuring servers and building machine images |
| SRE | Useful | Fleet patching and drift correction |
| Platform engineer | Useful | Image pipelines and base images |

## Contents

- [1. Provisioning, configuration, and images](#1-provisioning-configuration-and-images)
- [2. Mutable versus immutable servers](#2-mutable-versus-immutable-servers)
- [3. How configuration management works](#3-how-configuration-management-works)
- [4. Ansible architecture](#4-ansible-architecture)
- [5. Inventory: describing your hosts](#5-inventory-describing-your-hosts)
- [6. Ad hoc commands](#6-ad-hoc-commands)
- [7. Playbooks](#7-playbooks)
- [8. Variables, facts, and precedence](#8-variables-facts-and-precedence)
- [9. Templates](#9-templates)
- [10. Control flow: conditions, loops, retries, and error handling](#10-control-flow-conditions-loops-retries-and-error-handling)
- [11. Idempotency: the habit that makes Ansible safe](#11-idempotency-the-habit-that-makes-ansible-safe)
- [12. Roles and collections](#12-roles-and-collections)
- [13. Secrets in Ansible](#13-secrets-in-ansible)
- [14. Rolling out changes safely](#14-rolling-out-changes-safely)
- [15. Testing Ansible code](#15-testing-ansible-code)
- [16. Ansible at scale](#16-ansible-at-scale)
- [17. Packer: building machine images](#17-packer-building-machine-images)
- [18. Image pipelines](#18-image-pipelines)
- [19. Boot-time configuration with cloud-init](#19-boot-time-configuration-with-cloud-init)
- [20. Patching and running a fleet](#20-patching-and-running-a-fleet)
- [21. Configuration strategy at scale (for senior engineers)](#21-configuration-strategy-at-scale-for-senior-engineers)
- [22. Troubleshooting guide](#22-troubleshooting-guide)
- [23. Practice labs](#23-practice-labs)
- [24. Interview questions](#24-interview-questions)
- [25. Cheat sheet](#25-cheat-sheet)
- [References](#references)

---

**How to read this chapter.** Sections 1–3 explain the ideas: provisioning versus configuration versus images, mutable versus immutable servers, and how configuration management works. Sections 4–16 teach Ansible from first command to large fleets. Sections 17–19 cover Packer, image pipelines, and boot-time configuration. Sections 20–21 cover patching and running fleets, including guidance for senior engineers. Sections 22–25 are for practice.

## 1. Provisioning, configuration, and images

Three different jobs work together to produce a running server:

| Job | Question | Typical tools | When it runs |
|---|---|---|---|
| **Image building** | What is on the disk when the machine first starts? | Packer, Dockerfiles, cloud image builders | Before deployment, in a pipeline |
| **Provisioning** | Which machines, networks, and permissions exist? | Terraform, OpenTofu, CloudFormation (chapter 16) | When infrastructure changes |
| **Configuration management** | What is installed and configured inside the machine right now? | Ansible, Chef, Puppet, Salt | At boot, on a schedule, or on demand |

```mermaid
flowchart LR
  P[Packer builds a patched image] --> T[Terraform creates instances from the image]
  T --> C[cloud-init applies per-instance settings at boot]
  C --> A[Ansible applies remaining or changing configuration]
  A --> R[Running, monitored server]
```

Not every organization uses all three. A team running only containers on Kubernetes may need little configuration management, but still needs images for nodes.

## 2. Mutable versus immutable servers

| | Mutable (update in place) | Immutable (replace) |
|---|---|---|
| How changes happen | Ansible or another tool changes running servers | Build a new image, start new servers, remove old ones |
| Strengths | Works for long-lived, stateful, or legacy servers; fast small changes | Every server is identical; easy rollback (old image); no drift |
| Weaknesses | Servers drift apart over time ("snowflakes"); failed changes leave half-configured hosts | Needs automation for building, testing, and rolling out images; slower for tiny changes |
| Good for | Databases, appliances, on-premises fleets, Windows servers with many applications | Stateless web and API tiers, Kubernetes nodes, autoscaling groups |

Most real fleets are **mixed**. That is fine, as long as the boundary is explicit: write down which tiers are immutable, which are managed in place, and who is allowed to change what. The worst case is claiming "everything is immutable" while people routinely patch servers by hand.

**"Bake" versus "fry".** Baking means putting configuration into the image; frying means applying it after boot. Bake what is the same everywhere and changes slowly; fry what differs per instance or changes often (section 19).

## 3. How configuration management works

**Desired state.** You describe the end state ("nginx installed, this config file present, service running"), not the commands to get there.

**Idempotency.** Running the same configuration twice gives the same result, and the second run changes nothing. This makes it safe to run repeatedly and on a schedule, which corrects drift.

**Convergence.** Each run moves the system closer to the desired state; a failed run can simply be run again.

**Push versus pull:**

| Model | How | Tools |
|---|---|---|
| Push | A control machine connects to servers (over SSH or WinRM) and applies changes | Ansible (default), Salt (also supports pull) |
| Pull | An agent on each server fetches its configuration from a server or Git and applies it regularly | Puppet, Chef, Salt minions, `ansible-pull` |

| Tool | Language | Agent | Notes |
|---|---|---|---|
| Ansible | YAML playbooks, Jinja2 templates | No agent (SSH or WinRM, Python on Linux targets) | Easy to start; good for orchestration (ordered rollouts across tiers) |
| Puppet | Puppet DSL | Agent | Strong model of desired state and reporting; common in large long-lived estates |
| Chef | Ruby DSL | Agent | Flexible; programming-heavy |
| Salt | YAML plus Jinja | Agent (or SSH) | Fast event-driven remote execution |

This chapter teaches Ansible, the most widely used of these in DevOps work.

## 4. Ansible architecture

| Part | What it is |
|---|---|
| **Control node** | The machine where you run `ansible` and `ansible-playbook` (a laptop, a CI runner, or an automation server) |
| **Managed nodes** | The servers being configured. Linux needs SSH and Python; Windows uses WinRM or SSH with PowerShell |
| **Inventory** | The list of managed nodes, organized in groups |
| **Modules** | Units of work (`package`, `template`, `service`, `user`, `uri`). Ansible copies a module to the target, runs it, and reads the result |
| **Plugins** | Extend Ansible itself: connections, inventory sources, lookups, filters, callbacks |
| **Collections** | Packages of modules, plugins, and roles, named `namespace.collection` (for example `ansible.builtin`, `community.general`, `amazon.aws`) |
| **Playbooks** | YAML files describing which tasks run on which hosts |
| **Roles** | Reusable bundles of tasks, templates, variables, and handlers |

**Packages.** `ansible-core` contains the engine and the `ansible.builtin` collection; the `ansible` package adds a curated set of community collections. Teams that need reproducible runs package Ansible, collections, and Python dependencies into a container image called an **execution environment** (built with `ansible-builder`, run with `ansible-navigator` or an automation platform).

**Use fully qualified names** (`ansible.builtin.copy`, not `copy`) so it is always clear which collection a module comes from.

## 5. Inventory: describing your hosts

### Static inventory

```ini
# inventories/prod/hosts.ini
[web]
web-01.example.internal
web-02.example.internal

[db]
db-01.example.internal postgres_role=primary
db-02.example.internal postgres_role=replica

[prod:children]
web
db

[prod:vars]
ansible_user=deploy
```

The same inventory in YAML:

```yaml
all:
  children:
    prod:
      vars:
        ansible_user: deploy
      children:
        web:
          hosts:
            web-01.example.internal:
            web-02.example.internal:
        db:
          hosts:
            db-01.example.internal:
              postgres_role: primary
            db-02.example.internal:
              postgres_role: replica
```

### Variables in files next to the inventory

```text
inventories/prod/
├── hosts.ini
├── group_vars/
│   ├── all.yml          # applies to every host
│   ├── web.yml          # applies to the web group
│   └── db.yml
└── host_vars/
    └── db-01.example.internal.yml
```

Keep one inventory folder per environment (`inventories/dev`, `inventories/prod`). Running against production then requires naming the production inventory explicitly.

### Dynamic inventory

In the cloud, servers come and go. Inventory plugins ask the cloud API which hosts exist:

```yaml
# inventories/prod/aws_ec2.yml (requires the amazon.aws collection)
plugin: amazon.aws.aws_ec2
regions:
  - eu-west-1
filters:
  tag:environment: prod
  instance-state-name: running
keyed_groups:
  - key: tags.role          # instances tagged role=web become group "role_web"
    prefix: role
hostnames:
  - private-ip-address
```

Similar plugins exist for Azure, Google Cloud, VMware, and others. Check what Ansible sees:

```bash
ansible-inventory -i inventories/prod --graph
ansible-inventory -i inventories/prod --host web-01.example.internal
```

## 6. Ad hoc commands

Ad hoc commands run one module against hosts, without writing a playbook. They are good for checks and quick investigation:

```bash
ansible -i inventories/prod web -m ansible.builtin.ping                  # can Ansible connect and run Python?
ansible -i inventories/prod all -m ansible.builtin.setup -a 'filter=ansible_distribution*'   # facts
ansible -i inventories/prod web -m ansible.builtin.command -a 'uptime'
ansible -i inventories/prod web -b -m ansible.builtin.command -a 'openssl version'   # -b: use sudo
ansible -i inventories/prod web --limit web-01.example.internal -m ansible.builtin.service_facts
```

For anything that **changes** systems, write a playbook: it is reviewed, repeatable, and recorded in Git.

## 7. Playbooks

A playbook contains one or more **plays**. Each play maps a group of hosts to a list of **tasks**; each task calls a module.

```yaml
- name: Configure web servers
  hosts: web
  become: true                      # run tasks with sudo
  vars:
    nginx_worker_connections: 1024
  tasks:
    - name: Install nginx
      ansible.builtin.package:
        name: nginx
        state: present

    - name: Deploy the nginx configuration
      ansible.builtin.template:
        src: templates/nginx.conf.j2
        dest: /etc/nginx/nginx.conf
        owner: root
        group: root
        mode: "0644"
        validate: nginx -t -c %s    # test the new file before replacing the old one
      notify: Reload nginx

    - name: Ensure nginx is enabled and running
      ansible.builtin.service:
        name: nginx
        state: started
        enabled: true

  handlers:
    - name: Reload nginx
      ansible.builtin.service:
        name: nginx
        state: reloaded
```

**Handlers** run only when a task that notifies them reports `changed`, and only once at the end of the play, however many tasks notified them. If nothing changed, nginx is not reloaded.

### Running playbooks

```bash
ansible-playbook -i inventories/prod site.yml --syntax-check
ansible-playbook -i inventories/prod site.yml --check --diff      # simulate and show differences
ansible-playbook -i inventories/prod site.yml --limit web-01.example.internal   # one host first
ansible-playbook -i inventories/prod site.yml --tags nginx         # only tasks tagged nginx
ansible-playbook -i inventories/prod site.yml --list-tasks         # what would run
ansible-playbook -i inventories/prod site.yml -v                   # more output (-vvv for connection debugging)
```

The **play recap** at the end shows per host: `ok` (tasks that ran), `changed` (tasks that changed something), `failed`, `unreachable`, `skipped`, `rescued`, and `ignored`. A second run of a good playbook shows `changed=0`.

## 8. Variables, facts, and precedence

### Where variables come from

- **Inventory**: `group_vars/`, `host_vars/`, or inline in the inventory.
- **Play**: `vars:`, `vars_files:`.
- **Roles**: `defaults/main.yml` (meant to be overridden) and `vars/main.yml` (internal).
- **Tasks**: `register:` saves a task's result; `ansible.builtin.set_fact` creates a variable.
- **Command line**: `-e key=value` or `-e @file.yml` (extra vars).

### Precedence (simplified, lowest to highest)

1. Role defaults
2. Inventory `group_vars/all`, then `group_vars/<group>`
3. Inventory `host_vars/<host>`
4. Facts gathered from the host
5. Play `vars` and `vars_files`
6. Role `vars`
7. Block and task `vars`, then `include_vars`
8. `set_fact` and registered variables
9. Role parameters
10. Extra vars (`-e`): **always win**

The full list has more than 20 levels. Keep it simple in practice: put tunable values in **role defaults**, environment differences in **group_vars**, host exceptions in **host_vars**, and avoid defining the same variable in many places.

### Facts

At the start of a play, Ansible gathers **facts** about each host (operating system, IP addresses, memory, disks). Use them through `ansible_facts`:

```yaml
- name: Install Debian-family packages
  ansible.builtin.apt:
    name: [curl, jq]
    state: present
    update_cache: true
    cache_valid_time: 3600
  when: ansible_facts['os_family'] == "Debian"
```

Turn fact gathering off (`gather_facts: false`) when a play does not need facts, or limit it with `gather_subset`, to save time on large fleets.

### Useful built-in variables

| Variable | Meaning |
|---|---|
| `inventory_hostname` | The host's name in the inventory |
| `groups['web']` | All hosts in the web group |
| `hostvars['db-01.example.internal']` | Variables and facts of another host |
| `ansible_check_mode` | True when running with `--check` |
| `ansible_play_hosts` | Hosts in the current play that are still active |

## 9. Templates

The `template` module renders a **Jinja2** template on the control node and copies the result to the host:

```jinja
{# templates/nginx.conf.j2 #}
# {{ ansible_managed }}
user www-data;
worker_processes {{ ansible_facts['processor_vcpus'] | default(2) }};

events {
    worker_connections {{ nginx_worker_connections }};
}

http {
    include /etc/nginx/mime.types;
{% for site in nginx_sites | default([]) %}
    server {
        listen 80;
        server_name {{ site.name }};
        root {{ site.root }};
    }
{% endfor %}
}
```

| Jinja feature | Example |
|---|---|
| Variable | `{{ nginx_worker_connections }}` |
| Filter | `{{ port \| default(8080) }}`, `{{ name \| upper }}`, `{{ data \| to_nice_json }}`, `{{ password \| mandatory }}` |
| Condition | `{% if tls_enabled %} ... {% endif %}` |
| Loop | `{% for site in nginx_sites %} ... {% endfor %}` |
| Comment | `{# not rendered #}` |

Always use `validate:` for files whose syntax a service can check (`nginx -t -c %s`, `visudo -cf %s`, `sshd -t -f %s`). A broken sudoers or SSH configuration can lock you out of a server.

## 10. Control flow: conditions, loops, retries, and error handling

```yaml
- name: Create application users
  ansible.builtin.user:
    name: "{{ item.name }}"
    groups: "{{ item.groups }}"
    shell: /bin/bash
  loop: "{{ app_users }}"
  loop_control:
    label: "{{ item.name }}"       # print only the name in the output

- name: Wait until the API answers
  ansible.builtin.uri:
    url: http://localhost:8080/healthz
    status_code: 200
  register: health
  until: health.status == 200
  retries: 20
  delay: 3
```

### Blocks with `rescue` and `always`

A block groups tasks. If a task in `block` fails, the `rescue` tasks run (like `try`/`catch`); `always` tasks run either way:

```yaml
- name: Release a new version with automatic rollback
  block:
    - name: Point the current symlink at the new release
      ansible.builtin.file:
        src: "/opt/shop/releases/{{ new_version }}"
        dest: /opt/shop/current
        state: link

    - name: Restart the service on the new release
      ansible.builtin.service:
        name: shop
        state: restarted

    - name: Check health
      ansible.builtin.uri:
        url: http://localhost:8080/healthz
      register: health
      until: health.status == 200
      retries: 10
      delay: 3

  rescue:
    - name: Point the symlink back at the previous release
      ansible.builtin.file:
        src: "/opt/shop/releases/{{ previous_version }}"
        dest: /opt/shop/current
        state: link

    - name: Restart the previous version
      ansible.builtin.service:
        name: shop
        state: restarted

    - name: Stop the rollout for this host
      ansible.builtin.fail:
        msg: "Release {{ new_version }} failed its health check and was rolled back."

  always:
    - name: Report the result
      ansible.builtin.debug:
        msg: "Release attempt for {{ new_version }} finished on {{ inventory_hostname }}"
```

### Controlling success and failure

| Keyword | Use |
|---|---|
| `changed_when: false` | A command that only reads should not report `changed` |
| `failed_when: "'ERROR' in result.stdout"` | Define failure yourself |
| `ignore_errors: true` | Continue after a failure. Use rarely; it hides real problems |
| `any_errors_fatal: true` | Stop the whole play on any host failure |
| `max_fail_percentage: 10` | Stop when more than 10% of the current batch fails |

## 11. Idempotency: the habit that makes Ansible safe

**Modules know the current state; shell commands usually do not.** The `ansible.builtin.package` module checks whether a package is installed before acting. A `shell` task runs every time and reports `changed` every time.

```yaml
# Bad: appends a line on every run and always reports "changed"
- name: Add the package repository
  ansible.builtin.shell: echo "deb https://packages.example.com/apt stable main" >> /etc/apt/sources.list

# Good: the module adds the line once
- name: Add the package repository
  ansible.builtin.lineinfile:
    path: /etc/apt/sources.list.d/example.list
    line: "deb https://packages.example.com/apt stable main"
    create: true
    mode: "0644"
```

When you must run a command, tell Ansible how to know whether it is needed:

```yaml
- name: Initialize the data directory only once
  ansible.builtin.command:
    cmd: /opt/shop/bin/init-db --data-dir /var/lib/shop
    creates: /var/lib/shop/initialized     # skip if this file exists

- name: Read the current schema version
  ansible.builtin.command: /opt/shop/bin/schema-version
  register: schema
  changed_when: false                      # reading changes nothing
  check_mode: false                        # safe to run even with --check, because it only reads
```

**Why a playbook is not automatically idempotent:** shell and command tasks without `creates` or `changed_when`, templates whose output changes every run (timestamps, random values, unordered data), tasks with external side effects (calling an API, sending a message), and downloads of "latest" versions all break it. Idempotency is a property of the whole playbook, and the test is simple: run it twice; the second run must show `changed=0`.

**Check mode limits.** `--check` asks modules to predict changes without making them. Modules that do not support check mode are skipped, tasks marked `check_mode: false` really run, and later tasks may fail because earlier simulated changes did not happen. `--diff` can print secrets from templates; disable it per task with `diff: false`. Check mode is a useful preview, not a guarantee.

## 12. Roles and collections

### Role structure

```text
roles/shop_web/
├── README.md
├── defaults/main.yml        # the role's tunable inputs (lowest precedence)
├── vars/main.yml            # internal constants (high precedence); rarely needed
├── tasks/main.yml           # entry point
├── handlers/main.yml
├── templates/               # Jinja2 templates
├── files/                   # static files
├── meta/main.yml            # dependencies and supported platforms
└── meta/argument_specs.yml  # validates the role's input variables
```

Create one with `ansible-galaxy role init roles/shop_web`. Use roles from a playbook:

```yaml
- name: Web tier
  hosts: web
  become: true
  roles:
    - role: base_hardening
    - role: shop_web
      vars:
        shop_web_port: 8080
```

**Name role variables with the role prefix** (`shop_web_port`), so roles do not overwrite each other's variables.

### Static and dynamic reuse

| Keyword | Type | Behavior |
|---|---|---|
| `import_tasks`, `import_role`, `import_playbook` | Static | Processed when the playbook is parsed; tags and `--list-tasks` see the tasks inside; cannot loop |
| `include_tasks`, `include_role` | Dynamic | Processed when reached at run time; can use loops and variables in the file name |

Prefer `import_*` unless you need run-time decisions.

### Dependencies with `requirements.yml`

```yaml
collections:
  - name: community.general
    version: ">=11.0.0,<12.0.0"      # example range: pin the versions you have tested
  - name: amazon.aws
    version: ">=10.0.0,<11.0.0"
roles:
  - name: example_org.base
    src: https://github.com/example-org/ansible-role-base.git
    scm: git
    version: v1.4.2
```

```bash
ansible-galaxy collection install -r requirements.yml -p ./collections
ansible-galaxy role install -r requirements.yml -p ./roles
```

Pin versions so that every run uses the same code, and update them through reviewed pull requests.

## 13. Secrets in Ansible

| Approach | How | Notes |
|---|---|---|
| **Ansible Vault** | Encrypt variable files or single values in Git | The vault password itself must come from somewhere safe (a secret manager, the CI secret store) |
| **Lookups from a secret manager** | Fetch values at run time from HashiCorp Vault, AWS Secrets Manager, Azure Key Vault, and others, using lookup plugins from collections such as `community.hashi_vault` or `amazon.aws` | Secrets never sit in the repository; access is audited by the secret manager |
| **Let the application fetch secrets itself** | Ansible deploys only a reference (secret name); the application reads the value with its own identity | Best for rotation (chapter 60) |

```bash
ansible-vault create inventories/prod/group_vars/db/vault.yml
ansible-vault edit inventories/prod/group_vars/db/vault.yml
ansible-vault encrypt_string --vault-id prod@prompt 'S3cr3t-value' --name 'db_password'
ansible-playbook -i inventories/prod site.yml --vault-id prod@/usr/local/bin/get-vault-pass
```

Protect secrets in output, too:

```yaml
- name: Write the database credentials file
  ansible.builtin.template:
    src: db.env.j2
    dest: /etc/shop/db.env
    owner: shop
    group: shop
    mode: "0600"
  no_log: true       # do not print task details, which may contain the secret
  diff: false        # do not show the file content in --diff output
```

A common convention: keep secret values in `vault.yml` as `vault_db_password`, and reference them from a plain `vars.yml` (`db_password: "{{ vault_db_password }}"`), so you can search for variable names without decrypting files.

## 14. Rolling out changes safely

Changing 500 servers at once turns one mistake into a full outage. Control the blast radius:

```yaml
- name: Rolling update of the web tier
  hosts: web
  become: true
  serial:
    - 1               # first batch: one host (canary)
    - "25%"           # then a quarter of the hosts at a time
    - "100%"          # then the rest
  max_fail_percentage: 0
  pre_tasks:
    - name: Take the host out of the load balancer
      ansible.builtin.uri:
        url: "https://{{ lb_admin_host }}/api/backends/{{ inventory_hostname }}/drain"
        method: POST
        status_code: 200
      delegate_to: localhost
      become: false

  roles:
    - role: shop_web

  post_tasks:
    - name: Wait until the application is ready
      ansible.builtin.uri:
        url: "http://{{ inventory_hostname }}:8080/readyz"
        status_code: 200
      register: ready
      until: ready.status == 200
      retries: 30
      delay: 2
      delegate_to: localhost
      become: false

    - name: Put the host back into the load balancer
      ansible.builtin.uri:
        url: "https://{{ lb_admin_host }}/api/backends/{{ inventory_hostname }}/enable"
        method: POST
        status_code: 200
      delegate_to: localhost
      become: false
```

| Keyword | Purpose |
|---|---|
| `serial` | Batch size: a number, a percentage, or a list of increasing sizes |
| `max_fail_percentage` | Stop the rollout when failures in a batch exceed this percentage |
| `delegate_to` | Run a task on another machine (here, from the control node to the load balancer API) on behalf of the host |
| `run_once: true` | Run a task once for the whole batch (a database migration, a notification) |
| `throttle: N` | Limit concurrency of one task (for example, at most 2 hosts restarting at once) |
| `ansible.builtin.meta: flush_handlers` | Run pending handlers now instead of at the end of the play |
| `order: shuffle` | Change host order (useful for spreading risk across zones) |

Always verify health **after each batch** and before continuing. A rollout that stops on the first failed batch, leaving the healthy hosts untouched, is working as designed.

## 15. Testing Ansible code

| Level | Tool | Checks |
|---|---|---|
| Syntax | `ansible-playbook --syntax-check` | Parses playbooks and roles |
| Lint | `ansible-lint`, `yamllint` | Bad practices: missing names, `shell` instead of modules, missing `mode` on files, non-FQCN modules |
| Simulation | `--check --diff` against a staging inventory | Predicted changes |
| Role tests | **Molecule**: creates test instances (containers or VMs), runs the role, runs it **again** to check idempotency, runs verification, and destroys the instances | Real behavior on supported platforms |
| Verification | Assertions in Ansible (`ansible.builtin.assert`), or tools such as Testinfra or Goss | The server really serves, listens, and has the right files |
| Staged rollout | Development, then staging, then canary hosts in production | Behavior with real data and traffic |

```bash
ansible-lint roles/shop_web
cd roles/shop_web && molecule test     # create, converge, idempotence, verify, destroy
```

Run lint and Molecule in CI on every pull request that changes a role.

## 16. Ansible at scale

### Performance settings

```ini
# ansible.cfg
[defaults]
inventory = inventories/dev
forks = 30                        # hosts handled in parallel (default 5)
interpreter_python = auto_silent
gathering = smart                 # gather facts only when not cached
fact_caching = jsonfile
fact_caching_connection = ~/.cache/ansible-facts
fact_caching_timeout = 3600
callback_result_format = yaml     # easier-to-read task results

[ssh_connection]
pipelining = True                 # fewer SSH operations per task (requires sudo without requiretty)
ssh_args = -o ControlMaster=auto -o ControlPersist=60s
```

| Problem | Remedy |
|---|---|
| Slow on hundreds of hosts | Raise `forks`; enable pipelining and SSH connection reuse; cache facts; skip fact gathering where not needed |
| One slow host holds back everyone | `strategy: free` lets each host run ahead independently (when order between hosts does not matter) |
| Long-running tasks (big upgrades) | `async` and `poll` to run in the background and check later |
| Huge loops over packages | Pass a list to the module once (`name: [a, b, c]`) instead of looping |

### Running Ansible centrally

Running from laptops does not scale: credentials spread, runs are not recorded, and nothing is scheduled. Options:
- **CI pipelines** that run playbooks on merge, with credentials from the CI secret store.
- **AWX** (open source) or **Red Hat Ansible Automation Platform**: a web interface and API with role-based access, stored credentials, schedules, job history, and approvals.
- **`ansible-pull`** on each host for pull-based configuration from Git on a timer.

### Windows hosts

Ansible manages Windows over WinRM or OpenSSH, using PowerShell-based modules from the `ansible.windows` and `community.windows` collections:

```yaml
- name: Configure Windows web servers
  hosts: windows_web
  tasks:
    - name: Install IIS
      ansible.windows.win_feature:
        name: Web-Server
        state: present

    - name: Ensure the application service is running
      ansible.windows.win_service:
        name: ShopService
        start_mode: auto
        state: started
```

Windows connections need their own inventory variables (`ansible_connection`, `ansible_shell_type`, authentication method). Chapter 50 covers Windows operations in more depth.

## 17. Packer: building machine images

**What it is.** Packer builds machine images (cloud images such as AWS AMIs, Azure images, Google Compute images, VMware templates, or container images) from a template. It starts a temporary machine from a base image, runs provisioners (shell scripts, Ansible), and saves the result as a new image.

### Template structure (HCL)

```hcl
packer {
  required_plugins {
    amazon = {
      source  = "github.com/hashicorp/amazon"
      version = "~> 1.3"
    }
    ansible = {
      source  = "github.com/hashicorp/ansible"
      version = "~> 1.1"
    }
  }
}

variable "region" {
  type    = string
  default = "eu-west-1"
}

variable "image_version" {
  type        = string
  description = "Version of this image, for example 2026.11.1"
}

locals {
  timestamp = regex_replace(timestamp(), "[- TZ:]", "")
}

source "amazon-ebs" "base" {
  region        = var.region
  instance_type = "t3.small"
  ssh_username  = "ubuntu"
  ami_name      = "shop-base-${var.image_version}-${local.timestamp}"

  source_ami_filter {
    filters = {
      name                = "ubuntu/images/hvm-ssd-gp3/ubuntu-noble-24.04-amd64-server-*"
      root-device-type    = "ebs"
      virtualization-type = "hvm"
    }
    owners      = ["099720109477"]   # Canonical's account
    most_recent = true
  }

  tags = {
    Name          = "shop-base"
    image_version = var.image_version
    source_ami    = "{{ .SourceAMI }}"
    built_by      = "packer"
  }
}

build {
  sources = ["source.amazon-ebs.base"]

  provisioner "shell" {
    inline = [
      "cloud-init status --wait",
      "sudo apt-get update",
      "sudo DEBIAN_FRONTEND=noninteractive apt-get -y upgrade",
    ]
  }

  provisioner "ansible" {
    playbook_file = "./ansible/base.yml"
  }

  provisioner "shell" {
    inline = [
      "sudo cloud-init clean --logs",
      "sudo rm -f /etc/ssh/ssh_host_*",
      "sudo truncate -s 0 /etc/machine-id",
    ]
  }

  post-processor "manifest" {
    output = "packer-manifest.json"
  }
}
```

| Part | Role |
|---|---|
| `packer { required_plugins }` | Which builder and provisioner plugins (and versions) the template needs |
| `source` | Where and how to build: base image, instance type, credentials, output name, tags |
| `build` | Which sources to build and the steps to run |
| Provisioners | `shell`, `file`, `ansible`, `powershell` (Windows), and more |
| Post-processors | Steps after the build: write a manifest, tag and push container images, upload to a registry |

Builder settings such as `tags` use Packer's template syntax (`{{ .SourceAMI }}`) to record build data; provisioners and post-processors use HCL syntax (`${build.SourceAMIName}`).

### Workflow

```bash
packer init .          # install the required plugins
packer fmt .           # format
packer validate -var 'image_version=2026.11.1' .
packer build -var 'image_version=2026.11.1' .
```

**Clean up at the end of the build.** The last provisioner above removes data that must be unique per machine: SSH host keys (regenerated at first boot), the machine ID (so each instance gets its own identity for logging and DHCP), and cloud-init state (so it runs again on first boot). Never leave credentials, build-time keys, or shell history in an image.

## 18. Image pipelines

An image is software: build it in a pipeline, test it, version it, promote it, and retire it.

```mermaid
flowchart LR
  T[Trigger: weekly schedule, new CVE, or template change] --> B[Packer build]
  B --> S[Scan: vulnerabilities, CIS benchmark]
  S --> X[Test: boot, agents report, service starts]
  X --> R[Publish: record ID and metadata, share to accounts and regions]
  R --> D[Roll out: instance refresh or node pool rotation]
  D --> O[Retire old images after the rollout]
```

| Practice | Why |
|---|---|
| **Layered images**: a base image (OS, hardening, agents), then role images built on top | Base patches flow to every role image; role builds are fast |
| **Version and record metadata**: version, base image, package list (SBOM), git commit, build time, test results | You can answer "which servers run the vulnerable library?" |
| **Rebuild regularly** (for example weekly) and on critical vulnerabilities | Patching a template does not patch running machines; only rollout does |
| **Test before publishing**: boot it, check that services start, monitoring and logging agents report in, disks and network work | A successful build is not a working image |
| **Publish through a registry or catalog** (tags, a parameter store entry, or HCP Packer channels) | Terraform finds "the current approved image" instead of hard-coding IDs |
| **Roll out gradually**: instance refresh in an autoscaling group, node pool rotation in Kubernetes, with health checks | Same blast-radius control as for application releases |
| **Retire old images** on a schedule (deprecate, then deregister) | Old, unpatched images are risky and cost money |

Terraform can look up the current approved image instead of using a fixed ID:

```hcl
data "aws_ssm_parameter" "shop_base_ami" {
  name = "/images/shop-base/approved"     # written by the image pipeline after tests pass
}

resource "aws_launch_template" "web" {
  name_prefix   = "shop-web-"
  image_id      = data.aws_ssm_parameter.shop_base_ami.value
  instance_type = "t3.medium"
}
```

## 19. Boot-time configuration with cloud-init

**cloud-init** runs at first boot on most Linux cloud images. It reads **user data** supplied when the instance is created (by Terraform, an autoscaling group, or a Kubernetes node pool):

```yaml
#cloud-config
hostname: shop-web
write_files:
  - path: /etc/shop/environment
    permissions: "0644"
    content: |
      ENVIRONMENT=prod
      REGION=eu-west-1
runcmd:
  - [systemctl, enable, --now, shop.service]
```

### What goes where

| Stage | What belongs there | Examples |
|---|---|---|
| **Image** (Packer) | Everything identical on all machines of this kind, changing slowly | OS patches, packages, hardening, monitoring and logging agents, the application binary for fully immutable tiers |
| **Boot** (cloud-init user data) | Per-instance or per-environment values that are not secret | Environment name, region, cluster to join, feature switches |
| **Run time** (secret manager, configuration service, configuration management) | Secrets and frequently changing settings | Database credentials fetched with the instance's cloud identity, certificates that renew, tuning values |

**Never put secrets in user data**: it is readable by anyone who can describe the instance and by processes on the machine through the metadata service. Give the instance a cloud identity (an IAM role, a managed identity, a service account) and let it fetch secrets at run time. On Windows, the equivalents are Sysprep for generalizing images and EC2Launch or similar agents for boot-time configuration.

## 20. Patching and running a fleet

### Patching strategies

| Strategy | How | Good for |
|---|---|---|
| Automatic in-place security updates | `unattended-upgrades` (Debian, Ubuntu), `dnf-automatic` (RHEL family) | Small fleets, low-risk packages; still needs reboot handling |
| Orchestrated in-place patching | Ansible playbooks, AWS Systems Manager Patch Manager, Azure Update Manager: batches, health checks, controlled reboots | Long-lived servers, databases, on-premises fleets |
| Rebuild and replace | New image from the pipeline, rolled out by replacing instances | Stateless tiers, autoscaling groups, Kubernetes nodes |

### Emergency patching (a critical vulnerability is announced)

1. **Find exposure**: which hosts and images contain the affected package and version (inventory facts, image SBOMs, vulnerability scanner results).
2. **Prioritize**: internet-facing and sensitive systems first.
3. **Patch a canary** group; verify the version and that services are healthy.
4. **Roll out in batches** with health checks (section 14) or by rolling out a rebuilt image.
5. **Handle restarts and reboots**: patching a library does not protect processes still using the old one in memory; restart services or reboot (`needs-restarting -r` on RHEL-family systems, `/var/run/reboot-required` on Ubuntu).
6. **Verify and report**: re-scan, track exceptions with owners and deadlines.

### Keeping a fleet healthy

| Practice | Why |
|---|---|
| Accurate inventory with owners (from cloud APIs, not spreadsheets) | You cannot patch or retire what you do not know about |
| Scheduled configuration runs or check-mode runs that report drift | Drift becomes visible before it causes incidents |
| Maintenance windows and change records for in-place changes | Users and on-call engineers know what is happening |
| Short-lived SSH access (an SSH certificate authority, or AWS Systems Manager Session Manager) instead of shared long-lived keys | Access is audited and easy to revoke |
| Retirement procedure: drain, back up, remove from inventory and monitoring, delete | No forgotten, unpatched servers |
| Test across every distribution, version, and architecture in the fleet | Package names, paths, and defaults differ |

## 21. Configuration strategy at scale (for senior engineers)

| Decision | Guidance |
|---|---|
| Immutable or mutable per tier | Default to immutable images for stateless tiers and node pools; use configuration management for stateful, legacy, or appliance-like systems; write the boundary down |
| Ownership | A platform team owns the base image and core roles (hardening, agents, users); service teams own their role images and service roles; changes go through pull requests and CI |
| Versioning | Version roles and collections and pin them; build execution environments so runs are reproducible |
| Central execution | Runs happen from CI or an automation platform with stored credentials, schedules, approvals, and logs, not from laptops |
| Measures | Patch latency (time from fix release to fleet coverage), share of the fleet on the latest image, drift findings, failed runs, mean image age |
| Security | Least-privilege `become` rules, short-lived access, signed or checksummed artifacts, secrets only from a secret manager, audit of who ran what |
| Moving from pets to cattle | Start with the stateless tier: build images, put instances behind autoscaling, make configuration declarative, then retire hand-built servers |

## 22. Troubleshooting guide

| Symptom | Likely cause | Fix |
|---|---|---|
| `UNREACHABLE! ... Failed to connect to the host via ssh` | Wrong address, user, key, or security group; host key not trusted | `ssh -v user@host` by hand; check inventory variables; `-vvvv` for connection details |
| `Missing sudo password` | `become` needs a password | Use `--ask-become-pass`, or configure passwordless sudo for the automation user with limited rules |
| `/usr/bin/python: not found` or interpreter warnings | No Python, or Python in an unusual path | Set `ansible_python_interpreter`; bootstrap Python with the `raw` module |
| A task reports `changed` on every run | Shell or command without `creates`/`changed_when`; template output varies | Use proper modules; add `changed_when`; make templates deterministic |
| Handler did not run | The notifying task did not change; name mismatch; the play failed before handlers ran | Check the task status and handler names; `--force-handlers`; `meta: flush_handlers` where needed |
| `The task includes an option with an undefined variable` | Variable defined at a different precedence level, a typo, or not defined for this host | `ansible-inventory --host HOST`; `debug: var=...`; use `default()` or `mandatory` deliberately |
| `Could not get lock /var/lib/dpkg/lock-frontend` | cloud-init or automatic updates still running | Wait for cloud-init (`cloud-init status --wait`); retry with `until`; schedule automatic updates around runs |
| Template error: `'dict object' has no attribute` | A missing key in your data | Check the data structure with `debug`; use `default()` |
| Very slow runs | Low `forks`, no pipelining, fact gathering on every play | Section 16 settings |
| Packer: `Timeout waiting for SSH` | Wrong `ssh_username`, the subnet lacks a route, or a security group blocks SSH | Check the user for the base image, network settings, and builder logs (`PACKER_LOG=1`) |
| Packer: build hangs during package installation | An interactive prompt | `DEBIAN_FRONTEND=noninteractive`, `-y`, preseeded answers |
| Packer: `AMI name is already in use` | The image name is not unique | Add a timestamp or build number to the name |
| New instances from a fresh image behave identically in a bad way (same host keys, same machine ID) | Build-time identity not cleaned | Remove host keys, machine ID, and cloud-init state at the end of the build |

## 23. Practice labs

### Lab 1: your first playbook, idempotency, and check mode (basic)

You only need Python and `pip install ansible-core`; the playbook configures your own machine, inside your home folder. Create `site.yml`:

```yaml
- name: Configure a pretend web service on this machine
  hosts: localhost
  connection: local
  gather_facts: true
  vars:
    app_root: "{{ lookup('ansible.builtin.env', 'HOME') }}/ansible-lab"
    app_port: 8080
    app_workers: 2
  tasks:
    - name: Create the application directories
      ansible.builtin.file:
        path: "{{ app_root }}/{{ item }}"
        state: directory
        mode: "0755"
      loop:
        - etc
        - log

    - name: Render the configuration file
      ansible.builtin.template:
        src: app.conf.j2
        dest: "{{ app_root }}/etc/app.conf"
        mode: "0644"
      notify: Restart app

  handlers:
    - name: Restart app
      ansible.builtin.debug:
        msg: "Pretend restart: the app would now reload {{ app_root }}/etc/app.conf"
```

And `templates/app.conf.j2`:

```jinja
# {{ ansible_managed }}
[server]
port = {{ app_port }}
workers = {{ app_workers }}
hostname = {{ ansible_facts['hostname'] }}
```

Then:

```bash
ansible-playbook site.yml                                  # first run: changed=2, the handler runs
ansible-playbook site.yml                                  # second run: changed=0, no handler
ansible-playbook site.yml -e app_workers=4 --check --diff  # shows the difference, changes nothing
ansible-playbook site.yml -e app_workers=4                 # applies it; the handler runs again
```

Explain why the handler ran only on the first and last runs.

### Lab 2: inventory and ad hoc commands against containers (basic)

```bash
ansible-galaxy collection install community.docker
docker run -d --name web1 python:3.13-slim sleep infinity
docker run -d --name web2 python:3.13-slim sleep infinity
```

Create `hosts.ini`:

```ini
[web]
web1
web2

[web:vars]
ansible_connection=community.docker.docker
```

Run `ansible-inventory -i hosts.ini --graph`, `ansible -i hosts.ini web -m ansible.builtin.ping`, and `ansible -i hosts.ini web -m ansible.builtin.setup -a 'filter=ansible_distribution*'`. Add `group_vars/web.yml` with a variable and print it with the `debug` module. Remove the containers when finished (`docker rm -f web1 web2`).

### Lab 3: break and fix idempotency (intermediate)

Add a `shell` task to Lab 1 that appends a line to `{{ app_root }}/log/notes.txt`. Run the playbook twice and look at the file and the recap. Rewrite the task with `ansible.builtin.lineinfile`, then write a `command` task that only runs when a file does not exist (`creates:`). Confirm a second run shows `changed=0`.

### Lab 4: a rolling update that stops on failure (intermediate)

Simulate four hosts on your own machine with `inventory.ini`:

```ini
[web]
web1 ansible_connection=local
web2 ansible_connection=local
web3 ansible_connection=local
web4 ansible_connection=local
```

And `rolling.yml`:

```yaml
- name: Roll out a new version in batches
  hosts: web
  gather_facts: false
  serial: 1
  max_fail_percentage: 0
  vars:
    broken_host: web2
  tasks:
    - name: Deploy the new version (pretend)
      ansible.builtin.debug:
        msg: "Deploying to {{ inventory_hostname }}"

    - name: Check health after the deploy
      ansible.builtin.command: /bin/true
      changed_when: false
      failed_when: inventory_hostname == broken_host
```

Run `ansible-playbook -i inventory.ini rolling.yml`. The rollout stops after `web2` fails, and `web3` and `web4` are never touched. Change `serial` to `2` and to `"50%"`, and `broken_host` to `web4`, and predict the result before each run.

### Lab 5: turn the playbook into a role (intermediate)

Run `ansible-galaxy role init roles/pretend_app`. Move the tasks, handler, and template from Lab 1 into the role, move the variables into `defaults/main.yml` with the prefix `pretend_app_`, and add `meta/argument_specs.yml` that requires `pretend_app_port` to be an integer. Call the role from a two-line playbook and check that passing `-e pretend_app_port=abc` fails with a clear message.

### Lab 6: secrets with Vault (intermediate)

Create an encrypted variable with `ansible-vault encrypt_string --name lab_secret 'not-a-real-secret'`, put it in a vars file, and render it into a file with mode `0600`. Run with `--ask-vault-pass` and `--diff`, and observe the secret in the diff. Add `no_log: true` and `diff: false` to the task and run again.

### Lab 7: test a role with Molecule (advanced)

Install Molecule with its Docker driver (`pip install molecule "molecule-plugins[docker]"`), create a scenario for the role from Lab 5, and run `molecule test`. Watch the **idempotence** step fail when you reintroduce the shell task from Lab 3, then fix it.

### Lab 8: build an image with Packer, without a cloud account (advanced)

With Docker and Packer installed, create `lab.pkr.hcl`:

```hcl
packer {
  required_plugins {
    docker = {
      source  = "github.com/hashicorp/docker"
      version = "~> 1.1"
    }
  }
}

source "docker" "ubuntu" {
  image  = "ubuntu:24.04"
  commit = true
  changes = [
    "ENTRYPOINT [\"/bin/bash\"]",
  ]
}

build {
  sources = ["source.docker.ubuntu"]

  provisioner "shell" {
    inline = [
      "apt-get update",
      "DEBIAN_FRONTEND=noninteractive apt-get install -y --no-install-recommends curl ca-certificates",
      "rm -rf /var/lib/apt/lists/*",
    ]
  }

  post-processor "docker-tag" {
    repository = "local/packer-lab"
    tags       = ["0.1.0"]
  }
}
```

Run `packer init .`, `packer fmt .`, `packer validate .`, and `packer build .`, then `docker run --rm local/packer-lab:0.1.0 -c "curl --version"`. (For real container images, Dockerfiles are usually simpler; this lab teaches the Packer workflow you would use for virtual machine images.)

### Lab 9: design an image pipeline (senior)

Write a one-page design for your organization: base and role images, triggers (schedule and vulnerabilities), tests, where image IDs are published, how Terraform or the node pools consume them, how rollout and rollback work, and when old images are retired. Include the metrics you would report monthly.

## 24. Interview questions

<details><summary><b>1. (Basic) What is the difference between provisioning, configuration management, and image building?</b></summary>

Provisioning creates infrastructure (machines, networks, permissions) with tools like Terraform. Configuration management sets up and maintains what is inside machines with tools like Ansible. Image building prepares the starting disk image with tools like Packer. Teams often combine them: Packer builds an image, Terraform launches instances from it, and Ansible or cloud-init applies the remaining configuration.

</details>

<details><summary><b>2. (Basic) What does idempotent mean, and why is an Ansible playbook not automatically idempotent?</b></summary>

Running it again produces the same result and changes nothing the second time. Modules check state before acting, but shell and command tasks without `creates` or `changed_when`, templates with changing output, tasks with external side effects, and "latest" downloads repeat changes. Idempotency is a property of the whole playbook; test it by running twice and expecting `changed=0`.

</details>

<details><summary><b>3. (Basic) What are handlers, and when do they run?</b></summary>

Tasks that run only when notified by a task that reported `changed`, typically to restart or reload a service. They run once, at the end of the play by default (or earlier with `meta: flush_handlers`), even if several tasks notified them.

</details>

<details><summary><b>4. (Basic) How do you organize inventory and variables for several environments?</b></summary>

One inventory folder per environment, each with `hosts` (static or a dynamic inventory plugin), `group_vars/` for group settings, and `host_vars/` for host exceptions. Role defaults hold tunable defaults. Running against production then requires choosing the production inventory explicitly.

</details>

<details><summary><b>5. (Intermediate) A variable is defined in role defaults, group_vars, and with <code>-e</code>. Which value wins?</b></summary>

The extra var from `-e`: extra vars have the highest precedence. Role defaults have the lowest, and group_vars are in between. Avoid relying on subtle precedence: define each variable in one obvious place.

</details>

<details><summary><b>6. (Intermediate) How do you roll out a configuration change to 500 servers safely?</b></summary>

Test in staging, then run in batches with `serial` (one canary host, then growing percentages), `max_fail_percentage` to stop on failures, draining from the load balancer before changing each host, health checks before re-enabling it, and monitoring between batches. Use `--check --diff` first and make sure the playbook is idempotent.

</details>

<details><summary><b>7. (Intermediate) How do you manage secrets with Ansible?</b></summary>

Encrypt them with Ansible Vault (with the vault password from a secret manager or CI secret store), or better, fetch them at run time from a secret manager with lookup plugins, or let applications fetch them with their own identity. Use `no_log` and `diff: false` on tasks that handle secrets, and restrict file permissions.

</details>

<details><summary><b>8. (Intermediate) What does check mode do, and what are its limits?</b></summary>

It asks modules to report what they would change without changing anything. Modules without check mode support are skipped, tasks with `check_mode: false` really run, and later tasks may behave differently because earlier changes did not happen. With `--diff` it can reveal secrets. It is a preview, not a guarantee.

</details>

<details><summary><b>9. (Intermediate) What is the difference between <code>import_tasks</code> and <code>include_tasks</code>?</b></summary>

`import_tasks` is static: tasks are inserted when the playbook is parsed, so tags and listings see them, but you cannot loop over the import. `include_tasks` is dynamic: the file is loaded when reached at run time, so it can loop and use variables in the file name, but tags apply to the include itself.

</details>

<details><summary><b>10. (Advanced) When would you choose immutable images over in-place configuration?</b></summary>

For stateless tiers and node pools where replacing instances is easy: images give identical servers, no drift, and simple rollback to the previous image. In-place configuration fits stateful, long-lived, or legacy systems where replacement is expensive. Most fleets mix both; the important thing is an explicit boundary and no untracked manual changes.

</details>

<details><summary><b>11. (Advanced) What must you remove or avoid when building a machine image?</b></summary>

Anything that must be unique per machine or secret: SSH host keys, the machine ID, cloud-init state, credentials or tokens used during the build, private keys, shell history, and environment-specific settings. Those are generated at first boot, supplied through user data (non-secret values), or fetched at run time with the instance's identity.

</details>

<details><summary><b>12. (Advanced) Ansible runs against 2,000 hosts take hours. What do you tune?</b></summary>

Raise `forks`, enable SSH pipelining and connection reuse, cache facts and gather only what is needed, pass lists to package modules instead of looping, use `async` for long tasks, use the `free` strategy where order does not matter, split playbooks so each run touches only what changed, and run from a well-connected central runner.

</details>

<details><summary><b>13. (Advanced) A critical OpenSSL vulnerability is published. How do you patch the fleet?</b></summary>

Find affected hosts and images from inventory facts, SBOMs, and scanners; prioritize exposed systems; patch a canary and verify; roll out in batches with health checks, or rebuild and roll out images for immutable tiers; restart services or reboot so processes load the fixed library; re-scan to confirm and track exceptions with owners and deadlines.

</details>

<details><summary><b>14. (Senior) Design an image pipeline for your company.</b></summary>

Layered images (base, then role images) built by Packer in CI on a schedule and on critical vulnerabilities; scanning and boot tests before publishing; metadata (version, base image, SBOM, commit) recorded; the approved image ID published to a catalog that Terraform and node pools read; gradual rollout with health checks and rollback to the previous image; automatic retirement of old images; and metrics such as patch latency and fleet share on the latest image.

</details>

<details><summary><b>15. (Senior) How do you prevent configuration drift in a long-lived fleet?</b></summary>

Remove routine manual access (short-lived, audited break-glass access only), route all changes through version-controlled playbooks run centrally, run configuration on a schedule or in check mode to report drift, alert on drift findings, and replace hosts that cannot be brought back to the desired state. Where possible, move tiers to immutable images.

</details>

## 25. Cheat sheet

| Ansible task | Command |
|---|---|
| Show inventory | `ansible-inventory -i INV --graph` |
| Test connectivity | `ansible -i INV all -m ansible.builtin.ping` |
| Show facts | `ansible -i INV HOST -m ansible.builtin.setup` |
| Syntax check | `ansible-playbook -i INV site.yml --syntax-check` |
| Dry run with diff | `ansible-playbook -i INV site.yml --check --diff` |
| One host or group | `--limit web-01.example.internal` |
| Only some tasks | `--tags nginx` / `--skip-tags slow` |
| Extra variables | `-e key=value` / `-e @vars.yml` |
| Vault | `ansible-vault create FILE`, `ansible-vault edit FILE`, `ansible-vault encrypt_string` |
| New role | `ansible-galaxy role init roles/NAME` |
| Install dependencies | `ansible-galaxy collection install -r requirements.yml` |
| Lint | `ansible-lint` |
| Role tests | `molecule test` |

| Keyword | Meaning |
|---|---|
| `become: true` | Run with privilege escalation (sudo) |
| `notify` / `handlers` | Restart or reload only when something changed |
| `when` / `loop` / `until` | Condition / repetition / retry |
| `block` / `rescue` / `always` | Try / catch / finally |
| `changed_when` / `failed_when` | Define change and failure yourself |
| `serial` / `max_fail_percentage` | Batch rollouts that stop on failure |
| `delegate_to` / `run_once` | Run elsewhere / run once per batch |
| `no_log` / `diff: false` | Hide secrets in output |

| Packer task | Command |
|---|---|
| Install plugins | `packer init .` |
| Format / validate | `packer fmt .` / `packer validate .` |
| Build | `packer build -var 'image_version=X' .` |
| Debug a build | `PACKER_LOG=1 packer build .` or `packer build -on-error=ask .` |

## References

- [Ansible documentation](https://docs.ansible.com/projects/ansible/latest/index.html)
- [Ansible: playbook guide](https://docs.ansible.com/projects/ansible/latest/playbook_guide/index.html)
- [Ansible: using variables and precedence](https://docs.ansible.com/projects/ansible/latest/playbook_guide/playbooks_variables.html)
- [Ansible: check mode and diff mode](https://docs.ansible.com/projects/ansible/latest/playbook_guide/playbooks_checkmode.html)
- [Ansible: inventory guide](https://docs.ansible.com/projects/ansible/latest/inventory_guide/index.html)
- [Ansible: Vault guide](https://docs.ansible.com/projects/ansible/latest/vault_guide/index.html)
- [ansible-lint](https://github.com/ansible/ansible-lint)
- [Molecule](https://github.com/ansible/molecule)
- [AWX](https://github.com/ansible/awx)
- [Packer documentation](https://developer.hashicorp.com/packer/docs)
- [Packer: Amazon EBS builder](https://developer.hashicorp.com/packer/integrations/hashicorp/amazon/latest/components/builder/ebs)
- [Packer: Docker builder](https://developer.hashicorp.com/packer/integrations/hashicorp/docker/latest/components/builder/docker)
- [cloud-init documentation](https://cloudinit.readthedocs.io/en/latest/)

---

[Index](../../README.md) · [← 16 Terraform and OpenTofu](../16-terraform-opentofu-iac/README.md) · [18 Cloud foundations →](../18-cloud-architecture/README.md)

*Last reviewed 2026-12-04. Version-specific details: see [current guidance](../../about/CURRENT-STATUS.md).*
