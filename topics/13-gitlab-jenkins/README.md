# GitLab CI/CD, Jenkins, and delivery-platform choices

[Repository index](../../README.md) · [Learning path](../../LEARNING-PATH.md) · [Projects](../../projects/README.md) · [Interview bank](../../interview/README.md)

**Prerequisites:** CI/CD architecture and identity boundaries.  
**Reading levels:** understand the model first; practice the workflow next; use the tradeoffs and exercises for senior/principal preparation.  
**Edition:** 2026-11-29. See [source and version policy](../../CURRENT-STATUS.md).

## Choose by operating requirements

GitLab integrates source, pipelines, runners, artifacts, and related workflows. Jenkins provides a highly extensible automation controller with a large plugin ecosystem. Both can implement disciplined delivery or an insecure collection of scripts. Evaluate identity integration, maintenance burden, auditability, runner isolation, portability, and recovery—not only feature lists.

## GitLab concepts

Understand `.gitlab-ci.yml`, jobs, stages, DAG execution through `needs`, artifacts, caches, environments, runners, protected refs, and pipeline sources. `workflow: rules` controls pipeline creation; job `rules` decides whether a job is added. Rules are evaluated in order, so a broad earlier rule can make later rules irrelevant.

```yaml
stages: [test]
workflow:
  rules:
    - if: '$CI_PIPELINE_SOURCE == "merge_request_event"'
    - if: '$CI_COMMIT_BRANCH == $CI_DEFAULT_BRANCH'
test:
  stage: test
  image: python:3.12-slim
  script:
    - python -m unittest discover -s projects/01-local-service/app -v
```

This teaching pipeline assumes a configured container-capable runner; resolve the image to an approved digest for controlled use. Confirm the tests are present in the checked-out repository. Artifacts preserve outputs for later use; caches accelerate work and should be disposable.

Review runner tags, access to protected variables, merge-request trust, and network reachability. Avoid duplicate branch and merge-request pipelines unless the extra work is intentional.

## Jenkins concepts

Learn controllers, agents, executors, credentials, pipeline-as-code, multibranch jobs, shared libraries, and plugin lifecycle. Keep ordinary builds off the controller's built-in node. Separate agents by trust and use disposable workers where practical. An agent label is scheduling metadata, not necessarily a security boundary.

A Jenkinsfile describes workflow logic; it can still execute powerful code. Review who can modify it, configure jobs, approve scripts, install plugins, or access credentials. Shared libraries are supply-chain dependencies and need versioning and review.

Back up controller configuration, credential-encryption material, plugin inventory, and essential state. Prove a restore on an isolated instance; a backup that cannot decrypt required configuration is incomplete.

## Platform comparison

| Concern | Ask before choosing |
|---|---|
| Integration | Which source, identity, registry, and deployment systems must connect? |
| Operations | Who patches controllers/runners and responds to outages? |
| Trust | Can untrusted builds reach sensitive networks or credentials? |
| Reuse | Are templates versioned, documented, and independently upgradeable? |
| Exit | Can build and deploy logic run outside proprietary pipeline syntax? |

Keep substantial build logic in tested repository scripts where practical. Pipeline configuration should orchestrate that logic, making local reproduction and platform migration easier.

## Practice and interview

Port the local service tests between GitHub Actions, GitLab, and Jenkins conceptually. List what stays unchanged and what changes: event model, credentials, runners, artifacts, approvals, and identity federation.

**Interview:** A Jenkins plugin upgrade broke all releases. Discuss a tested upgrade environment, compatibility inventory, backup/restore, release freeze scope, alternative execution path, and reduction of unnecessary plugin dependencies.

## Official references and further study

- [GitLab CI YAML reference](https://docs.gitlab.com/ci/yaml/)
- [GitLab runner security](https://docs.gitlab.com/runner/security/)
- [Jenkins controller isolation](https://www.jenkins.io/doc/book/security/controller-isolation/)
- [Jenkins Pipeline documentation](https://www.jenkins.io/doc/book/pipeline/)

The explanations, examples, and exercises are original teaching material. References identify the governing documentation; consult the version matching your environment before using commands in production.
