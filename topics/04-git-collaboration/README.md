# Git, collaboration, and repository governance

[Repository index](../../README.md) · [Learning path](../../LEARNING-PATH.md) · [Projects](../../projects/README.md) · [Interview bank](../../interview/README.md)

**Prerequisites:** Basic terminal use.  
**Reading levels:** understand the model first; practice the workflow next; use the tradeoffs and exercises for senior/principal preparation.  
**Edition:** 2026-11-29. See [source and version policy](../../CURRENT-STATUS.md).

## The object model

Git stores a history of snapshots. Commits refer to trees and parent commits; branches and tags name points in that history. Your working tree, staging area, local history, and remote-tracking references are different states. Most confusion disappears when you identify which state a command changes.

```bash
git status --short
git diff
git diff --staged
git log --oneline --graph --decorate -15
git fetch origin
git switch -c docs/networking-notes
```

A fetch updates remote-tracking information; it does not merge changes into your branch. A pull combines a fetch with an integration strategy, which depends on configuration.

## Build reviewable changes

Prefer one coherent change per pull request, with a concrete reason, relevant validation, and recovery considerations. Include generated lockfile changes when they belong to the change. Keep secrets, local environments, caches, build artifacts, and infrastructure state out of the repository.

Trunk-based development uses short-lived branches and frequent integration. Long release branches can be appropriate for multiple maintained product versions, but they create backporting and testing costs. Choose a branching model around release obligations rather than diagram aesthetics.

## Merge, rebase, revert, reset

| Operation | Effect | Appropriate use |
|---|---|---|
| Merge | Integrates histories, possibly with a merge commit | Preserving shared branch history |
| Rebase | Replays commits with new identities | Cleaning private work before integration |
| Revert | Creates a compensating commit | Undoing a published change with an audit trail |
| Reset | Moves a reference; flags may also change index/files | Deliberate local history repair |
| Cherry-pick | Applies a selected commit as a new commit | Controlled backporting |

Rewriting shared history requires coordination. `--force-with-lease` adds a guard against overwriting an unexpected remote state; it is not a substitute for agreement. `git reflog` can help recover local reference movements while entries and objects remain available. Do not treat it as durable backup.

For conflicts, understand both intended behaviors. Do not blindly select one side. Run the tests that cover the combined result, especially when a clean textual merge can still create a semantic conflict.

## Governance and supply chain

Protect important branches with appropriate review rules and required checks. Separate the authority to modify workflows from the authority to deploy sensitive environments where practical. CODEOWNERS can route review, but permissions and enforcement settings determine its actual effect.

Signed commits and tags can improve attribution when signatures are verified against a trusted identity policy. They do not establish that code is safe. Record release source commit, artifact digest, build provenance, and deployment identity together.

If a credential is committed, revoke or rotate it first. Removing the current file does not remove its history or copies in forks, logs, caches, and developer clones. Coordinate history cleanup only after containment.

## A reliable team workflow

1. Fetch current history and create a narrowly scoped branch.
2. Make the change with tests or evidence appropriate to its risk.
3. Inspect the complete diff, including generated and hidden files.
4. Open a pull request explaining behavior and validation.
5. Resolve review and required checks, then merge through repository policy.
6. Trace the resulting artifact into an environment and observe the outcome.

## Practice and interview

Create a local repository with two branches that change the same setting. Resolve the conflict and explain the resulting behavior. Then revert the merge in a disposable clone and learn why reverting a merge requires choosing the mainline parent.

**Interview:** “Git is a backup, so do we need repository recovery?” Discuss credentials, hosting availability, branch protection, LFS objects, issues and settings outside Git, mirrors, and tested restore procedures.

## Official references and further study

- [Pro Git: branching and rebasing](https://git-scm.com/book/en/v2/Git-Branching-Rebasing)
- [Git command documentation](https://git-scm.com/docs)
- [GitHub protected branches](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-protected-branches/about-protected-branches)

The explanations, examples, and exercises are original teaching material. References identify the governing documentation; consult the version matching your environment before using commands in production.
