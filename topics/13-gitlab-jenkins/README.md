# 13 · GitLab CI/CD, Jenkins, and delivery-platform choices

[Index](../../README.md) · [← 12 GitHub Actions](../12-github-actions/README.md) · [14 Release engineering →](../14-release-engineering/README.md)

> **In short:** GitLab CI/CD and Jenkins are two of the most widely used delivery platforms besides GitHub Actions. This chapter teaches GitLab pipelines (rules, DAGs, environments, components, runners) and Jenkins (controllers, agents, Jenkinsfiles, shared libraries, configuration as code, safe operation), then compares platforms and explains how to migrate between them.

**Before you start:** CI/CD design (chapter 11). GitHub Actions (chapter 12) helps for comparison but is not required.  
**Related topics:** [04 Git](../04-git-collaboration/README.md) · [07 Containers](../07-containers-docker/README.md) · [11 CI/CD design](../11-ci-cd-design/README.md) · [12 GitHub Actions](../12-github-actions/README.md) · [22 IAM and secrets](../22-iam-secrets/README.md) · [23 Supply-chain security](../23-devsecops-supply-chain/README.md)

**Who needs this chapter:**

| Role | Priority | What to focus on |
|---|---|---|
| DevOps engineer | Core if your organization uses them | Pipelines in GitLab CI and Jenkins |
| SRE | Optional | Reading pipelines that deploy your services |
| Platform engineer | Useful | Choosing and operating CI platforms |

## Contents

- [1. Choosing a delivery platform](#1-choosing-a-delivery-platform)
- [2. GitLab CI/CD concepts](#2-gitlab-cicd-concepts)
- [3. A first pipeline](#3-a-first-pipeline)
- [4. Controlling when jobs run: rules](#4-controlling-when-jobs-run-rules)
- [5. Faster pipelines: DAGs, parallel jobs, and matrices](#5-faster-pipelines-dags-parallel-jobs-and-matrices)
- [6. Artifacts, reports, and caches](#6-artifacts-reports-and-caches)
- [7. Environments, review apps, and deployment control](#7-environments-review-apps-and-deployment-control)
- [8. Variables and secrets](#8-variables-and-secrets)
- [9. Reuse: include, extends, components, and child pipelines](#9-reuse-include-extends-components-and-child-pipelines)
- [10. GitLab Runners and security](#10-gitlab-runners-and-security)
- [11. Jenkins concepts](#11-jenkins-concepts)
- [12. A declarative Jenkinsfile](#12-a-declarative-jenkinsfile)
- [13. Agents on Kubernetes, shared libraries, and configuration as code](#13-agents-on-kubernetes-shared-libraries-and-configuration-as-code)
- [14. Operating Jenkins safely](#14-operating-jenkins-safely)
- [15. Comparing platforms and migrating (for senior engineers)](#15-comparing-platforms-and-migrating-for-senior-engineers)
- [16. Troubleshooting guide](#16-troubleshooting-guide)
- [17. Practice labs](#17-practice-labs)
- [18. Interview questions](#18-interview-questions)
- [19. Cheat sheet](#19-cheat-sheet)
- [References](#references)

---

**How to read this chapter.** Sections 1–10 cover GitLab CI/CD from a first pipeline to runners and security. Sections 11–14 cover Jenkins from concepts to safe operation. Section 15 compares platforms and explains migrations (for senior engineers). Sections 16–19 are for practice.

## 1. Choosing a delivery platform

| Platform | What it is | Strengths | Costs |
|---|---|---|---|
| **GitLab CI/CD** | Pipelines built into GitLab (SaaS or self-managed) alongside repositories, registry, and security scanning | One integrated product; strong pipeline language; good for self-hosting | Tied to GitLab; self-managed GitLab is a sizable system to operate |
| **Jenkins** | A self-hosted automation server with thousands of plugins | Extremely flexible; runs anywhere; huge ecosystem | You operate, secure, and upgrade it; plugin sprawl; older design |
| **GitHub Actions** | Pipelines built into GitHub (chapter 12) | Large marketplace; tight GitHub integration | Tied to GitHub |
| Others | Azure Pipelines, CircleCI, Buildkite, Tekton, Argo Workflows | Varied | Varied |

Any of them can implement a disciplined pipeline, or an insecure pile of scripts. Choose by integration needs, who will operate it, security isolation, and exit cost, not by feature lists (section 15).

## 2. GitLab CI/CD concepts

| Concept | Meaning |
|---|---|
| `.gitlab-ci.yml` | The pipeline definition at the repository root |
| **Pipeline** | One run, triggered by a push, merge request, schedule, tag, API call, or another pipeline |
| **Stage** | An ordered phase (`build`, `test`, `deploy`); jobs in a stage run in parallel |
| **Job** | A named unit of work with a `script` |
| **Runner** | An agent that picks up and executes jobs |
| **Executor** | How a runner runs a job: in a Docker container, a Kubernetes pod, a VM, or the runner's shell |
| **Artifacts** | Files kept from a job for later jobs and download |
| **Cache** | Files reused between pipelines to save time |
| **Environment** | A deployment target with history (`staging`, `production`, review apps) |
| **Variables** | Predefined (`CI_COMMIT_SHA`) and user-defined settings and secrets |

## 3. A first pipeline

```yaml
# .gitlab-ci.yml
stages: [test, build, deploy]

default:
  image: python:3.12-slim
  interruptible: true            # newer pipelines on the same branch can cancel this one
  timeout: 15 minutes

workflow:
  rules:
    - if: $CI_PIPELINE_SOURCE == "merge_request_event"
    - if: $CI_COMMIT_BRANCH && $CI_OPEN_MERGE_REQUESTS
      when: never                # avoid a duplicate branch pipeline while an MR is open
    - if: $CI_COMMIT_BRANCH

unit-tests:
  stage: test
  script:
    - python -m unittest discover -s projects/01-local-service/app -v

build-image:
  stage: build
  image: docker:27
  services: [docker:27-dind]     # Docker-in-Docker needs a privileged runner (section 10)
  rules:
    - if: $CI_COMMIT_BRANCH == $CI_DEFAULT_BRANCH
  script:
    - echo "$CI_REGISTRY_PASSWORD" | docker login -u "$CI_REGISTRY_USER" --password-stdin "$CI_REGISTRY"
    - docker build -t "$CI_REGISTRY_IMAGE:$CI_COMMIT_SHORT_SHA" projects/01-local-service/app
    - docker push "$CI_REGISTRY_IMAGE:$CI_COMMIT_SHORT_SHA"

deploy-staging:
  stage: deploy
  rules:
    - if: $CI_COMMIT_BRANCH == $CI_DEFAULT_BRANCH
  environment:
    name: staging
    url: https://staging.example.com
  resource_group: staging        # one deployment to staging at a time
  script:
    - echo "deploying $CI_REGISTRY_IMAGE:$CI_COMMIT_SHORT_SHA to staging"
```

Pin images to approved versions or digests for controlled use. Check your file with the **pipeline editor** or the **CI Lint** tool in GitLab before pushing.

Useful predefined variables:

| Variable | Value |
|---|---|
| `CI_COMMIT_SHA`, `CI_COMMIT_SHORT_SHA` | The commit being built |
| `CI_COMMIT_BRANCH`, `CI_COMMIT_TAG`, `CI_COMMIT_REF_NAME` | Branch, tag, or ref name |
| `CI_DEFAULT_BRANCH` | Usually `main` |
| `CI_PIPELINE_SOURCE` | `push`, `merge_request_event`, `schedule`, `web`, `api`, `trigger`, `parent_pipeline`... |
| `CI_MERGE_REQUEST_IID` | The merge request number (in MR pipelines) |
| `CI_REGISTRY`, `CI_REGISTRY_IMAGE` | The project's container registry |
| `CI_JOB_TOKEN` | A short-lived token for this job to call GitLab APIs and registries |
| `CI_ENVIRONMENT_NAME` | The environment of a deploy job |

## 4. Controlling when jobs run: rules

- **`workflow: rules`** decides whether a **pipeline** is created at all.
- **Job `rules`** decide whether each **job** is added to the pipeline, and how (`when: manual`, `when: delayed`, `allow_failure`).
- Rules are evaluated **top to bottom; the first match wins.** A broad rule early in the list makes later rules unreachable.

```yaml
integration-tests:
  stage: test
  rules:
    - if: $CI_PIPELINE_SOURCE == "schedule"
      when: always
    - if: $CI_PIPELINE_SOURCE == "merge_request_event"
      changes:
        - services/api/**/*
        - .gitlab-ci.yml
    - when: never
  script:
    - ./scripts/integration-tests.sh
```

**Merge request pipelines versus branch pipelines.** A push to a branch with an open merge request can create two pipelines (one for the branch, one for the MR) unless `workflow: rules` prevents it, as in section 3. The older `only` and `except` keywords still work but cannot be combined with `rules`; prefer `rules`.

## 5. Faster pipelines: DAGs, parallel jobs, and matrices

**`needs`** lets a job start as soon as the jobs it depends on finish, ignoring stage order:

```yaml
lint:
  stage: test
  script: [ruff check .]

unit-tests:
  stage: test
  script: [python -m unittest discover -s tests]

build:
  stage: build
  needs: [unit-tests]          # starts when unit-tests passes, without waiting for lint
  script: [./scripts/build.sh]
```

**Parallel and matrix jobs:**

```yaml
test-shards:
  stage: test
  parallel: 4                  # 4 copies; CI_NODE_INDEX and CI_NODE_TOTAL tell each its share
  script:
    - ./scripts/run-tests.sh --shard "$CI_NODE_INDEX" --of "$CI_NODE_TOTAL"

compat:
  stage: test
  parallel:
    matrix:
      - PYTHON: ["3.11", "3.12", "3.13"]
        DB: ["postgres16", "postgres17"]
  image: python:$PYTHON-slim
  script:
    - ./scripts/test.sh --db "$DB"
```

`interruptible: true` lets a newer pipeline on the same branch cancel jobs that are still running (when auto-cancel is enabled); keep deploy jobs non-interruptible.

## 6. Artifacts, reports, and caches

```yaml
unit-tests:
  stage: test
  script:
    - python -m pytest --junitxml=reports/junit.xml
  artifacts:
    when: always               # keep reports even when tests fail
    expire_in: 14 days
    paths: [reports/]
    reports:
      junit: reports/junit.xml # shown in the merge request's test summary
  cache:
    key:
      files: [requirements.txt]  # new cache when dependencies change
    paths: [.cache/pip]
    policy: pull-push
```

- **Artifacts** are results: passed to later jobs and downloadable. Set `expire_in` so storage does not grow forever, but keep release artifacts.
- **Report artifacts** (JUnit, coverage, security scanner results) appear in merge request widgets.
- **Caches** speed things up and may disappear; `policy: pull` for jobs that only read the cache avoids slow uploads. Runners on different machines share caches only if you configure a distributed cache (for example in object storage).

## 7. Environments, review apps, and deployment control

```yaml
deploy-review:
  stage: deploy
  rules:
    - if: $CI_PIPELINE_SOURCE == "merge_request_event"
  environment:
    name: review/$CI_COMMIT_REF_SLUG
    url: https://$CI_COMMIT_REF_SLUG.review.example.com
    on_stop: stop-review
    auto_stop_in: 2 days       # clean up abandoned review apps
  script: [./scripts/deploy-review.sh]

stop-review:
  stage: deploy
  rules:
    - if: $CI_PIPELINE_SOURCE == "merge_request_event"
      when: manual
  environment:
    name: review/$CI_COMMIT_REF_SLUG
    action: stop
  script: [./scripts/delete-review.sh]

deploy-production:
  stage: deploy
  rules:
    - if: $CI_COMMIT_BRANCH == $CI_DEFAULT_BRANCH
      when: manual             # a person clicks to deploy
  allow_failure: false         # the pipeline waits for the manual job instead of passing
  environment:
    name: production
    url: https://shop.example.com
  resource_group: production   # serialize production deployments
  script: [./scripts/deploy.sh production]
```

- **Review apps** give each merge request its own temporary environment (chapter 45).
- **`resource_group`** ensures only one job deploys to an environment at a time.
- **Protected environments** (a GitLab setting) restrict who may deploy and can require approvals.
- `when: manual` with `allow_failure: false` makes the pipeline wait for the manual action, so "pipeline passed" does not mean "deployed".

## 8. Variables and secrets

| Kind | Where defined | Notes |
|---|---|---|
| Predefined | GitLab | `CI_*` variables (section 3) |
| In `.gitlab-ci.yml` | `variables:` | Never for secrets: anyone who can read the repository sees them |
| Project, group, instance variables | Settings | Can be **protected** (only on protected branches and tags), **masked** (hidden in logs if the value meets masking rules), and **file** type (written to a temporary file; the variable holds the path) |
| External secrets | Vault or cloud secret managers | Fetched at job time; no copy stored in GitLab |

**OIDC to clouds.** GitLab can issue a signed ID token per job; a cloud exchanges it for temporary credentials (chapter 22):

```yaml
deploy-aws:
  stage: deploy
  image: amazon/aws-cli:latest
  id_tokens:
    AWS_OIDC_TOKEN:
      aud: sts.amazonaws.com
  rules:
    - if: $CI_COMMIT_BRANCH == $CI_DEFAULT_BRANCH
  script:
    - >
      export $(printf "AWS_ACCESS_KEY_ID=%s AWS_SECRET_ACCESS_KEY=%s AWS_SESSION_TOKEN=%s"
      $(aws sts assume-role-with-web-identity
      --role-arn "$DEPLOY_ROLE_ARN" --role-session-name "gitlab-$CI_JOB_ID"
      --web-identity-token "$AWS_OIDC_TOKEN" --duration-seconds 900
      --query 'Credentials.[AccessKeyId,SecretAccessKey,SessionToken]' --output text))
    - aws sts get-caller-identity
```

The cloud's trust policy should check the token's `sub` claim, which looks like `project_path:mygroup/myproject:ref_type:branch:ref:main`, so only the intended project and branch can assume the role.

**Protected variables are empty on unprotected branches.** That is the point: feature branches and merge requests from forks must not receive production secrets.

## 9. Reuse: include, extends, components, and child pipelines

| Mechanism | Use |
|---|---|
| `include: local / project / remote / template` | Pull YAML from another file, another project, a URL, or GitLab's built-in templates |
| `extends` | Inherit configuration from a hidden job (name starting with `.`) |
| `!reference [.job, script]` | Reuse one section (such as a script) from another job |
| YAML anchors (`&name`, `<<: *name`) | Reuse within a single file |
| **CI/CD components** | Versioned, reusable pipeline building blocks with typed inputs, published in a project and discoverable in the CI/CD Catalog |
| Parent-child pipelines | Split a big pipeline into child pipelines (for example one per monorepo service) |
| Multi-project pipelines | Trigger a pipeline in another project (for example deploy after a library releases) |

```yaml
.python-job:
  image: python:3.12-slim
  before_script:
    - pip install -r requirements.txt

lint:
  extends: .python-job
  script: [ruff check .]

include:
  - project: platform/ci-templates
    ref: v3.2.0                  # pin to a tag or commit
    file: /templates/security.yml
  - component: $CI_SERVER_FQDN/platform/components/container-scan@1.4.0
    inputs:
      image: $CI_REGISTRY_IMAGE:$CI_COMMIT_SHORT_SHA

trigger-api:
  stage: test
  trigger:
    include: services/api/.gitlab-ci.yml
    strategy: depend             # parent waits for and reflects the child's status
  rules:
    - changes: [services/api/**/*]
```

**Pin includes and components to versions.** An include from another project's `main` branch means that project's next commit changes your pipeline.

## 10. GitLab Runners and security

**Executors:**

| Executor | Isolation | Use |
|---|---|---|
| Docker | A container per job | The common default |
| Kubernetes | A pod per job | Autoscaling on a cluster |
| Instance / Docker autoscaler | A cloud VM per job or pool of VMs | Strong isolation, autoscaling (replacing the older docker-machine executor) |
| Shell | **None**: jobs run directly as the runner's user | Avoid for anything shared or untrusted |

```bash
# Register a runner (newer GitLab versions: create the runner in the UI first to get its glrt- token)
sudo gitlab-runner register --url https://gitlab.example.com --token "$RUNNER_TOKEN" \
  --executor docker --docker-image python:3.12-slim
```

Key settings in the runner's `config.toml`: `concurrent` (jobs at once), `[runners.docker] privileged` (keep `false` unless required), allowed images, pull policy, and volume mounts.

**Runner security rules:**
- **Tags** route jobs to runners (`tags: [docker, linux]`); they are scheduling metadata, not a security boundary.
- **Protected runners** only run jobs from protected branches and tags: use them for deployments.
- Separate runners for untrusted work (forks, public projects) from runners with access to internal networks or production.
- **Privileged mode is effectively root on the runner host.** Docker-in-Docker needs it. Prefer building images without privileges: rootless BuildKit or Buildah. (Kaniko was long the popular unprivileged option; its upstream maintenance status changed in 2025, so verify before adopting it.)
- Keep the runner and GitLab updated, and limit which projects can use shared runners.
- `CI_JOB_TOKEN` access to other projects is controlled by an allowlist; keep it narrow.

GitLab also offers built-in security scanning templates (SAST, secret detection, dependency and container scanning), included with `include: template:` or as components, with results shown in merge requests (feature availability depends on the tier).

## 11. Jenkins concepts

| Concept | Meaning |
|---|---|
| **Controller** | The Jenkins server: web UI, configuration, scheduling, build history (in `JENKINS_HOME`) |
| **Agent** | A machine or container that runs builds; connects over SSH, inbound (WebSocket or TCP), or is created on demand (Kubernetes, cloud plugins) |
| **Executor** | A build slot on an agent |
| **Job types** | Freestyle (legacy, UI-configured), **Pipeline** (Jenkinsfile), **Multibranch Pipeline** (a job per branch and pull request), Organization Folder (scans a whole GitHub or Bitbucket organization) |
| **Plugins** | Nearly every feature: Git, credentials, Kubernetes agents, pipelines themselves |
| **Credentials** | Stored secrets (passwords, tokens, SSH keys, certificates, files) injected into builds |
| **Shared library** | Reusable pipeline code loaded from a Git repository |

**Rule one: do not run builds on the controller.** Set the built-in node's executors to 0. A build running on the controller can read every credential and job configuration on it.

## 12. A declarative Jenkinsfile

```groovy
// Jenkinsfile: declarative pipeline (requires the Pipeline and Lockable Resources plugins)
pipeline {
  agent none                                  // allocate agents per stage, not for the whole run

  options {
    timeout(time: 30, unit: 'MINUTES')
    buildDiscarder(logRotator(numToKeepStr: '30'))
    disableConcurrentBuilds()
  }

  environment {
    APP = 'field-guide'
  }

  stages {
    stage('Test') {
      agent { label 'linux' }
      steps {
        sh 'python3 -m unittest discover -s projects/01-local-service/app -v'
      }
    }

    stage('Build') {
      when { branch 'main' }
      agent { label 'linux' }
      steps {
        withCredentials([usernamePassword(credentialsId: 'registry-push',
                                          usernameVariable: 'REG_USER',
                                          passwordVariable: 'REG_PASS')]) {
          // Single quotes: the shell expands the variables, so Groovy never interpolates the secret.
          sh 'echo "$REG_PASS" | docker login -u "$REG_USER" --password-stdin registry.example.com'
          sh 'docker build -t registry.example.com/${APP}:${GIT_COMMIT} projects/01-local-service/app'
          sh 'docker push registry.example.com/${APP}:${GIT_COMMIT}'
        }
      }
    }

    stage('Approve production') {
      when { branch 'main' }
      steps {
        // No agent is held while waiting for a person.
        input message: 'Deploy to production?', ok: 'Deploy'
      }
    }

    stage('Deploy production') {
      when { branch 'main' }
      agent { label 'deploy' }
      steps {
        lock(resource: 'production-deploy') {   // one production deployment at a time
          sh './scripts/deploy.sh production "${GIT_COMMIT}"'
        }
      }
    }
  }

  post {
    failure {
      echo "Build failed: ${env.BUILD_URL}"
    }
  }
}
```

Key points:
- **`agent none` at the top** with per-stage agents means waiting for approval does not hold an executor or a pod.
- **Use single-quoted `sh` strings for secrets** so the shell, not Groovy, expands them. Double-quoted Groovy strings interpolate the secret into the command text, which can leak it; Jenkins warns about this.
- `post` blocks run after stages: `always`, `success`, `failure`, `unstable`, `cleanup`. Publish test reports (for example with the JUnit plugin's `junit` step) in `post { always { ... } }`.
- `stash`/`unstash` move files between stages on different agents; `archiveArtifacts` keeps build outputs.

**Scripted pipelines** (`node { ... }`) are plain Groovy and more flexible, but harder to read and validate. Prefer declarative, and keep real logic in shell or Python scripts that the pipeline calls.

## 13. Agents on Kubernetes, shared libraries, and configuration as code

### Kubernetes agents

The Kubernetes plugin creates a pod per build and deletes it afterward, which gives clean, isolated, autoscaled agents:

```groovy
pipeline {
  agent {
    kubernetes {
      yaml '''
        apiVersion: v1
        kind: Pod
        spec:
          containers:
            - name: python
              image: python:3.12-slim
              command: ["sleep"]
              args: ["infinity"]
      '''
      defaultContainer 'python'
    }
  }
  stages {
    stage('Test') {
      steps { sh 'python3 --version' }
    }
  }
}
```

### Shared libraries

```text
platform-pipeline-library/
├── vars/
│   └── standardPython.groovy     # a global step: standardPython(...)
├── src/org/example/Build.groovy  # classes
└── resources/                    # files the library can load
```

```groovy
// vars/standardPython.groovy
def call(Map config = [:]) {
  pipeline {
    agent { label 'linux' }
    stages {
      stage('Test') {
        steps { sh "python3 -m unittest discover -s ${config.get('testDir', 'tests')} -v" }
      }
    }
  }
}
```

```groovy
// Jenkinsfile in an application repository
@Library('platform-pipeline-library@v2.3.0') _
standardPython(testDir: 'projects/01-local-service/app')
```

**Pin library versions** (`@v2.3.0`). Libraries configured as trusted global libraries run **outside the Groovy sandbox** with full controller access, so changes to them need the same review as changes to Jenkins itself.

### Configuration as code

Configure the controller from version-controlled files instead of clicking through the UI:

- **JCasC** (Configuration as Code plugin): a `jenkins.yaml` describing security, authorization, agents and clouds, tools, and credentials (sourced from a secret store, never written in the file).
- **Plugins as a list**: a `plugins.txt` with pinned versions, installed at image build time with `jenkins-plugin-cli --plugin-file plugins.txt`.
- **Jobs as code**: Multibranch Pipelines or Organization Folders discover Jenkinsfiles automatically; Job DSL "seed jobs" generate other jobs.
- Build the controller as an **immutable container image** with Jenkins, plugins, and JCasC baked in, tested in CI, and rolled out like an application.

## 14. Operating Jenkins safely

### Security hardening

| Area | Do |
|---|---|
| Builds | No executors on the controller; agents separated by trust level |
| Authentication | Single sign-on (SAML or OIDC plugins); no self-signup |
| Authorization | Matrix or role-based permissions; very few administrators |
| Script console and script approval | The script console is full control of the controller; restrict it to administrators. Review sandbox approvals carefully |
| Jenkinsfiles and libraries | Who can change them can run code with the job's credentials; protect with code review |
| Credentials | Folder-scoped where possible; prefer short-lived tokens and OIDC-style federation via plugins over static keys |
| Plugins | As few as possible; update promptly when security advisories are published |
| Network | Controller not directly on the internet; agents connect inward; CSRF protection on (the default) |

### Plugins and upgrades

Jenkins publishes a weekly line and a **Long-Term Support (LTS)** line, with a new LTS baseline about every 12 weeks. Run LTS in production, upgrade regularly, and test upgrades on a staging controller restored from a production backup: plugin dependency conflicts are the classic cause of a broken Jenkins after an upgrade. Keep the plugin list pinned and minimal.

### Backups and recovery

Back up `JENKINS_HOME`, and especially the `secrets/` folder: **without the controller's encryption keys, backed-up credentials cannot be decrypted.** Also keep `plugins.txt`, JCasC files, and job definitions in Git. Prove a restore on an isolated controller. Open-source Jenkins has no built-in active-active high availability; recovery means restoring or rebuilding the controller quickly.

### Performance

- Discard old builds (`buildDiscarder`) so the controller does not drown in history.
- Keep heavy work on agents; keep pipeline Groovy simple. Pipeline code runs in a special interpreter (CPS) that saves state so builds survive restarts; complex Groovy hits errors such as `NotSerializableException` and is slow. Move logic into scripts.
- Size the JVM heap, watch the build queue length and executor utilization, and scale agents automatically.

## 15. Comparing platforms and migrating (for senior engineers)

| Concern | GitHub Actions | GitLab CI/CD | Jenkins |
|---|---|---|---|
| Hosting | SaaS (or GitHub Enterprise Server) | SaaS or self-managed | Self-managed |
| Configuration | YAML workflows | YAML pipeline | Groovy Jenkinsfile plus UI and plugins |
| Reuse | Reusable workflows, actions | Includes, components, extends | Shared libraries |
| Runners | Hosted, larger, self-hosted, ARC on Kubernetes | Shared and self-managed runners, autoscaling executors | Agents, Kubernetes and cloud plugins |
| Cloud auth | OIDC built in | OIDC ID tokens built in | Via plugins |
| Operating burden | Low (SaaS) | Low (SaaS) to high (self-managed) | High |
| Typical risk | Third-party actions, privileged triggers | Privileged runners, unprotected variables | Plugin sprawl, controller compromise, upgrade breakage |

**A migration that works:**

1. **Inventory** every pipeline: triggers, stages, credentials, agents, plugins or actions used, and deployment targets.
2. **Group by pattern** (Python service, Java service, infrastructure, mobile) and build one well-tested template per pattern in the target platform.
3. **Keep logic in scripts**, so most of the migration is changing the orchestration file, not rewriting build logic.
4. **Pilot** with a few representative repositories; run old and new pipelines in parallel and compare results.
5. **Switch required checks and deployments** repository by repository; migrate credentials to OIDC and secret managers rather than copying static keys.
6. **Decommission** the old jobs and revoke their credentials.

Conversion tools exist, for example GitHub's Actions Importer for moving from Jenkins, GitLab, and others to GitHub Actions. Treat their output as a first draft to review.

## 16. Troubleshooting guide

### GitLab

| Symptom | Likely cause | Fix |
|---|---|---|
| "This job is stuck because ... no active runners online with any of these tags" | No runner matches the job's tags, or runners are offline or not enabled for the project | Check runner tags and project runner settings |
| Two pipelines per push | Branch and merge request pipelines both created | `workflow: rules` from section 3 |
| A job is missing from the pipeline | Its `rules` did not match (first match wins) | Check rule order and variables; view the pipeline's rule evaluation |
| Protected variable is empty | The branch or tag is not protected | Expected for feature branches; protect release branches |
| `needs` error: job not in pipeline | The needed job was excluded by rules | Mark the dependency `optional: true` or align the rules |
| Cache not restored on another runner | Local caches are per runner | Configure a distributed cache |
| Artifact missing in a later stage | Expired, wrong path, or the job did not declare it | Check `artifacts:paths` and `expire_in` |
| Docker-in-Docker TLS or connection errors | Service and variables misconfigured, or runner not privileged | Follow the DinD configuration exactly, or switch to rootless builds |
| Include or YAML syntax error | Invalid YAML or a missing included file | Pipeline editor or CI Lint |

### Jenkins

| Symptom | Likely cause | Fix |
|---|---|---|
| Builds wait in the queue | No free executors with the required label | Add or autoscale agents; check labels |
| `Scripts not permitted to use method ...` | Groovy sandbox blocked a call | Avoid the call or review the approval carefully |
| `NotSerializableException` | Non-serializable objects held across pipeline steps | Use `@NonCPS` helpers or move logic into scripts |
| Everything broke after a plugin update | Incompatible plugin versions | Restore, then upgrade with tested pinned versions |
| Agents disconnect | Network, resource limits on agent pods, inbound connection settings | Agent logs; resource requests; WebSocket connections |
| Controller disk full | Build history, artifacts, workspaces | `buildDiscarder`; artifact storage outside Jenkins; workspace cleanup |
| A secret appeared in a log | Groovy string interpolation or `echo` | Single-quoted `sh` strings; never echo secrets; rotate the secret |
| Controller slow | Too many builds kept, heavy Groovy, too many plugins | Discard builds, simplify pipelines, remove plugins, size the heap |

## 17. Practice labs

### Lab 1: a GitLab pipeline for the sample service (basic)

On GitLab.com (free tier) or a test instance, add the pipeline from section 3 (without the image job if you have no privileged runner). Open a merge request and confirm only one pipeline runs. Look at the JUnit report in the merge request after adding the artifacts block from section 6.

### Lab 2: rules and DAGs (intermediate)

Add three jobs where `build` needs only `unit-tests`. Add a job that runs only when `services/api/**` changes, then push a commit that touches only documentation and confirm it is skipped. Add a manual production job with `resource_group` and confirm the pipeline waits for it.

### Lab 3: a reusable component (intermediate)

Create a project with a component that runs `ruff` with an input for the target folder, tag it `1.0.0`, and include it from another project pinned to that version.

### Lab 4: Jenkins as code (advanced)

Run Jenkins in Docker with a pinned LTS image, install plugins from a `plugins.txt` (`configuration-as-code`, `workflow-aggregator`, `git`, `lockable-resources`), and configure it with a JCasC file that disables executors on the built-in node and defines one local agent. Create a Pipeline job from the Jenkinsfile in section 12 (simplified for your agent) and run it.

### Lab 5: a shared library (advanced)

Create the `standardPython` step from section 13 in a Git repository, configure it as a global library pinned to a tag, and use it from two Jenkinsfiles. Change the library, tag a new version, and update only one consumer.

### Lab 6: the same pipeline on three platforms (senior)

Port the sample service's test-and-build pipeline to GitHub Actions, GitLab CI, and Jenkins. Write down what stayed the same (the scripts) and what changed (triggers, credentials, runners, approvals, artifacts), and draft a migration plan using section 15.

## 18. Interview questions

<details><summary><b>1. (Basic) What is a GitLab runner, and what is an executor?</b></summary>

A runner is the agent process that picks up and runs jobs from GitLab. The executor determines how: in a Docker container, a Kubernetes pod, an autoscaled VM, or directly in the runner's shell. The executor determines isolation; the shell executor gives none.

</details>

<details><summary><b>2. (Basic) What is the difference between <code>workflow: rules</code> and job <code>rules</code>?</b></summary>

`workflow: rules` decides whether a pipeline is created at all; job `rules` decide whether each job is included and how (manual, delayed, allowed to fail). Rules evaluate top to bottom and the first match wins.

</details>

<details><summary><b>3. (Basic) What are the controller and agents in Jenkins?</b></summary>

The controller hosts the UI, configuration, scheduling, and build history. Agents run builds in executors. Builds should never run on the controller, because a build there can access every credential and configuration Jenkins holds.

</details>

<details><summary><b>4. (Intermediate) How do you prevent duplicate pipelines in GitLab?</b></summary>

With `workflow: rules` that create a pipeline for merge request events, skip branch pipelines when the branch has an open merge request (`$CI_COMMIT_BRANCH && $CI_OPEN_MERGE_REQUESTS` → `when: never`), and otherwise create branch pipelines.

</details>

<details><summary><b>5. (Intermediate) How does <code>needs</code> speed up a GitLab pipeline?</b></summary>

It turns stages into a dependency graph: a job starts as soon as the jobs it lists finish instead of waiting for the entire previous stage, shortening the critical path.

</details>

<details><summary><b>6. (Intermediate) What are protected variables and protected runners?</b></summary>

Protected variables are injected only into pipelines on protected branches and tags, so feature branches and forks never see production secrets. Protected runners only run jobs from protected refs, so deployment infrastructure is used only by reviewed code.

</details>

<details><summary><b>7. (Intermediate) Why use single quotes for <code>sh</code> steps containing secrets in Jenkins?</b></summary>

With double quotes, Groovy interpolates the secret into the command string before the shell runs, which can expose it in logs or process listings and bypass masking. With single quotes, the shell expands the environment variable injected by `withCredentials`, and the secret never becomes part of the pipeline's text.

</details>

<details><summary><b>8. (Advanced) Why is Docker-in-Docker on CI runners risky, and what are the alternatives?</b></summary>

It needs privileged containers, which effectively give root on the runner host, so a malicious job can escape and access other jobs or the host. Alternatives: rootless BuildKit or Buildah, remote build services, or dedicated, isolated build runners for privileged work.

</details>

<details><summary><b>9. (Advanced) A Jenkins plugin upgrade broke all releases. How do you recover and prevent it?</b></summary>

Recover by restoring the controller (or rolling back its image) to the last known good state, including `secrets/`. Prevent it with a pinned `plugins.txt`, JCasC, an immutable controller image built and tested in CI, a staging controller restored from production backups for upgrade tests, fewer plugins, and an alternative path to release during the outage.

</details>

<details><summary><b>10. (Advanced) What should a Jenkins backup contain?</b></summary>

`JENKINS_HOME` configuration and job definitions, the `secrets/` folder with the encryption keys (without them credentials cannot be decrypted), credentials data, the pinned plugin list, and JCasC files. Build history is optional. Test the restore on an isolated controller.

</details>

<details><summary><b>11. (Senior) How would you choose between GitHub Actions, GitLab CI, and Jenkins?</b></summary>

Start from where the code lives and integration needs, then compare who operates the platform, security isolation for untrusted builds, OIDC and secret support, reuse mechanisms, compliance needs, cost, and exit cost. SaaS options remove operating work; Jenkins offers flexibility at a high operating and security cost. Keep build logic in scripts to stay portable.

</details>

<details><summary><b>12. (Senior) How do you migrate 300 Jenkins jobs to another platform?</b></summary>

Inventory and group them by pattern, build a template per pattern, keep logic in scripts, pilot with representative repositories, run old and new in parallel, switch checks and deployments repository by repository, replace static credentials with OIDC and secret managers, and decommission old jobs with credential revocation. Measure progress and failures throughout.

</details>

<details><summary><b>13. (Senior) What makes a CI platform itself a security risk?</b></summary>

It runs code from many contributors with access to secrets, artifact publishing, and deployment rights. Risks include privileged or persistent runners, unreviewed pipeline or library changes, broad credentials, third-party plugins and actions, and weak access control on the platform. Treat it as a tier-0 system with isolation, least privilege, review, patching, and audit logging.

</details>

## 19. Cheat sheet

| GitLab | Syntax |
|---|---|
| Stages | `stages: [test, build, deploy]` |
| Default image and timeout | `default: { image: ..., timeout: 15 minutes }` |
| Pipeline creation rules | `workflow: { rules: [...] }` |
| Job rules | `rules: [{ if: '$CI_COMMIT_BRANCH == $CI_DEFAULT_BRANCH' }]` |
| Run when files change | `rules: [{ changes: [path/**/*] }]` |
| DAG | `needs: [job-a]` |
| Parallel / matrix | `parallel: 4` / `parallel: { matrix: [...] }` |
| Artifacts and reports | `artifacts: { paths: [...], reports: { junit: ... }, expire_in: 14 days }` |
| Cache by lockfile | `cache: { key: { files: [lockfile] }, paths: [...] }` |
| Environment | `environment: { name: production, url: ... }` |
| Serialize deploys | `resource_group: production` |
| Manual gate | `when: manual` with `allow_failure: false` |
| OIDC token | `id_tokens: { TOKEN_NAME: { aud: ... } }` |
| Reuse | `include`, `extends`, `!reference`, components |
| Child pipeline | `trigger: { include: path.yml, strategy: depend }` |

| Jenkins | Syntax |
|---|---|
| Declarative skeleton | `pipeline { agent ...; stages { stage('x') { steps { ... } } } }` |
| Per-stage agents | `agent none` at top; `agent { label 'linux' }` per stage |
| Conditions | `when { branch 'main' }` |
| Timeout and history | `options { timeout(...); buildDiscarder(logRotator(numToKeepStr: '30')) }` |
| Credentials | `withCredentials([usernamePassword(credentialsId: 'id', ...)]) { sh '...' }` |
| Approval | `input message: 'Deploy?'` |
| Lock | `lock(resource: 'production-deploy') { ... }` |
| Shared library | `@Library('lib@v1.2.3') _` |
| Plugins as code | `jenkins-plugin-cli --plugin-file plugins.txt` |

## References

- [GitLab CI/CD YAML reference](https://docs.gitlab.com/ci/yaml/)
- [GitLab: workflow rules](https://docs.gitlab.com/ci/yaml/workflow/)
- [GitLab: CI/CD components](https://docs.gitlab.com/ci/components/)
- [GitLab: OpenID Connect ID tokens](https://docs.gitlab.com/ci/secrets/id_token_authentication/)
- [GitLab Runner executors](https://docs.gitlab.com/runner/executors/)
- [GitLab Runner security](https://docs.gitlab.com/runner/security/)
- [Jenkins Pipeline documentation](https://www.jenkins.io/doc/book/pipeline/)
- [Jenkins: extending with shared libraries](https://www.jenkins.io/doc/book/pipeline/shared-libraries/)
- [Jenkins controller isolation](https://www.jenkins.io/doc/book/security/controller-isolation/)
- [Securing Jenkins](https://www.jenkins.io/doc/book/security/)
- [Jenkins Configuration as Code](https://www.jenkins.io/projects/jcasc/)
- [Jenkins LTS release line](https://www.jenkins.io/download/lts/)
- [GitHub Actions Importer](https://docs.github.com/en/actions/migrating-to-github-actions/automated-migrations/automating-migration-with-github-actions-importer)

---

[Index](../../README.md) · [← 12 GitHub Actions](../12-github-actions/README.md) · [14 Release engineering →](../14-release-engineering/README.md)

*Last reviewed 2026-12-04. Version-specific details: see [current guidance](../../about/CURRENT-STATUS.md).*
