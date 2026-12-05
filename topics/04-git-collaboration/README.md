# 04 · Git, collaboration, and repository governance

[Index](../../README.md) · [← 03 Networking, DNS, TLS](../03-networking-dns-tls/README.md) · [05 Scripting and automation →](../05-scripting-automation/README.md)

> **In short:** Git records every change to your code and lets many people work on it at once. This chapter teaches how Git stores work, the everyday commands, branching, merging, rebasing, undoing mistakes, team workflows and pull requests, repository protection, large repositories, and how to handle a leaked secret.

**Before you start:** Basic terminal use. Install Git and configure your name and email (section 3).  
**Related topics:** [06 Builds and artifacts](../06-builds-artifacts-dependencies/README.md) · [11 CI/CD design](../11-ci-cd-design/README.md) · [12 GitHub Actions](../12-github-actions/README.md) · [15 GitOps](../15-gitops/README.md) · [23 Supply-chain security](../23-devsecops-supply-chain/README.md)

**Who needs this chapter:**

| Role | Priority | What to focus on |
|---|---|---|
| DevOps engineer | Core | Branching, reviews, and repository protection |
| SRE | Useful | Reading change history and reverting safely during incidents |
| Platform engineer | Core | Repository standards, rulesets, and monorepo tooling |

## Contents

- [1. What Git is and why everyone uses it](#1-what-git-is-and-why-everyone-uses-it)
- [2. The places your work lives](#2-the-places-your-work-lives)
- [3. Everyday commands](#3-everyday-commands)
- [4. Writing good commits](#4-writing-good-commits)
- [5. Branches and HEAD](#5-branches-and-head)
- [6. Working with remotes](#6-working-with-remotes)
- [7. Merging and resolving conflicts](#7-merging-and-resolving-conflicts)
- [8. Rebase: rewriting your branch on top of another](#8-rebase-rewriting-your-branch-on-top-of-another)
- [9. Undoing things](#9-undoing-things)
- [10. Stash, cherry-pick, and bisect](#10-stash-cherry-pick-and-bisect)
- [11. Tags and releases](#11-tags-and-releases)
- [12. How Git stores data (advanced)](#12-how-git-stores-data-advanced)
- [13. Branching strategies](#13-branching-strategies)
- [14. Pull requests and code review](#14-pull-requests-and-code-review)
- [15. Protecting important branches](#15-protecting-important-branches)
- [16. Large repositories and monorepos](#16-large-repositories-and-monorepos)
- [17. Hooks and automated checks](#17-hooks-and-automated-checks)
- [18. Secrets in Git: prevention and cleanup](#18-secrets-in-git-prevention-and-cleanup)
- [19. .gitignore and .gitattributes](#19-gitignore-and-gitattributes)
- [20. Git at scale (for senior engineers)](#20-git-at-scale-for-senior-engineers)
- [21. Troubleshooting guide](#21-troubleshooting-guide)
- [22. Practice labs](#22-practice-labs)
- [23. Interview questions](#23-interview-questions)
- [24. Cheat sheet](#24-cheat-sheet)
- [References](#references)

---

**How to read this chapter.** Sections 1–11 are what you need every day. Sections 12–19 explain how Git works inside and how teams use it safely. Section 20 is for senior engineers who set repository standards. Sections 21–24 are for practice.

## 1. What Git is and why everyone uses it

**What it is.** Git is a **version control system**: it saves snapshots of your project over time, so you can see what changed, who changed it, why, and go back if needed. It is **distributed**: every clone contains the full history, so you can work offline and nothing depends on one server.

**Why it matters for DevOps.** Git is the starting point of almost everything: CI pipelines run on commits, deployments are triggered from branches and tags, infrastructure code and Kubernetes manifests live in Git (GitOps, chapter 15), and auditors ask Git who changed what.

**Git vs GitHub/GitLab.** Git is the tool on your machine. GitHub, GitLab, Bitbucket, and Azure Repos are hosting services that add pull requests, permissions, issues, and CI around Git.

## 2. The places your work lives

```mermaid
flowchart LR
  A[Working tree: files you edit] -->|git add| B[Staging area: next commit]
  B -->|git commit| C[Local repository: history]
  C -->|git push| D[Remote repository: GitHub or GitLab]
  D -->|git fetch| C
  C -->|git switch or git restore| A
```

| Place | What it holds | See it with |
|---|---|---|
| Working tree | The files as they are on disk right now | `git status`, `git diff` |
| Staging area (index) | Exactly what will go into the next commit | `git diff --staged` |
| Local repository | All commits and branches on your machine (in `.git/`) | `git log` |
| Remote repository | The shared copy others push to | `git log origin/main`, `git remote -v` |

Most Git confusion disappears once you ask: **which of these four places does this command change?**

## 3. Everyday commands

### One-time setup

```bash
git config --global user.name "Alice Example"
git config --global user.email "alice@example.com"
git config --global init.defaultBranch main
git config --global pull.rebase false     # or true: decide how 'git pull' integrates (section 6)
git config --global fetch.prune true      # remove references to deleted remote branches
```

### Start or get a repository

```bash
git init my-project          # new repository
git clone git@github.com:org/app.git   # copy an existing one (SSH)
git clone https://github.com/org/app.git   # or over HTTPS
```

### The basic loop

```bash
git status                   # what changed? what is staged?
git diff                     # unstaged changes, line by line
git add app.py               # stage one file
git add -p                   # stage chosen pieces of changes interactively
git diff --staged            # review exactly what you are about to commit
git commit -m "Add retry to payment client"
git log --oneline --graph --decorate -15   # recent history as a graph
```

### Look at history

```bash
git log -p app.py                 # every change to one file, with diffs
git log --author=alice --since=2.weeks
git show a1b2c3d                  # one commit in full
git blame -L 40,60 app.py         # who last changed lines 40-60, and in which commit
git log -S "max_retries"          # commits that added or removed this text
```

## 4. Writing good commits

**One logical change per commit.** "Fix login timeout" and "rename variables" belong in separate commits. Small, focused commits are easy to review, revert, and search.

**Write messages that explain why:**

```text
Retry payment requests on connection reset

The payment provider closes idle keep-alive connections after 30 s,
which our client reused and then failed with ECONNRESET. Retry once
on connection reset only; other errors still fail immediately.

Refs: INC-1423
```

- Subject line: short (about 50 characters), imperative mood ("Add", "Fix", not "Added").
- Blank line, then a body wrapped at about 72 characters explaining *why* and any side effects.

**Conventional Commits** is a widely used format that tools can read to build changelogs and pick version numbers:

| Prefix | Meaning | Effect on version (semantic versioning) |
|---|---|---|
| `fix:` | Bug fix | Patch: 1.4.2 → 1.4.3 |
| `feat:` | New feature | Minor: 1.4.2 → 1.5.0 |
| `feat!:` or a `BREAKING CHANGE:` footer | Incompatible change | Major: 1.4.2 → 2.0.0 |
| `docs:`, `test:`, `refactor:`, `ci:`, `chore:` | No user-facing change | None |

**Never commit:** secrets, `.env` files, build output, dependencies (`node_modules/`), local state (`*.tfstate`), or large binaries (use LFS, section 16).

## 5. Branches and HEAD

**What a branch is.** A branch is just a movable label pointing to a commit. Committing on a branch moves its label forward. Creating a branch is instant and free.

**What HEAD is.** `HEAD` points to the branch you are on (and through it, to the current commit).

```bash
git branch                     # list local branches; * marks the current one
git switch -c feature/retry    # create a branch and switch to it
git switch main                # go back to main
git branch -d feature/retry    # delete a merged branch
git branch -D feature/retry    # delete even if unmerged (careful)
```

**Detached HEAD.** If you check out a commit or tag directly (`git switch --detach v1.2.0`), HEAD points to a commit with no branch. You can look around, but new commits there are easy to lose. To keep them: `git switch -c keep-this-work`.

## 6. Working with remotes

```bash
git remote -v                       # where 'origin' points
git fetch origin                    # download new commits; does NOT change your branches or files
git status                          # "Your branch is behind 'origin/main' by 3 commits"
git pull                            # fetch + integrate (merge or rebase, per pull.rebase)
git push -u origin feature/retry    # publish a branch and remember the upstream
git branch -vv                      # each branch and the remote branch it tracks
```

- **`fetch` is always safe**: it only updates your view of the remote (`origin/main`).
- **`pull` changes your branch**: it is `fetch` plus a merge or a rebase. Choose one style for your team.
- **Remote-tracking branches** such as `origin/main` are your local, read-only snapshot of the remote as of the last fetch.

**Forks.** In open source you often push to your own fork (`origin`) and open pull requests to the original repository (`upstream`):

```bash
git remote add upstream https://github.com/project/app.git
git fetch upstream
git rebase upstream/main            # bring your branch up to date
```

**Force-pushing.** After rewriting your branch's history (rebase, amend), a normal push is rejected. Use `git push --force-with-lease`: it refuses if someone else pushed in the meantime, unlike plain `--force`, which silently overwrites their work. Never force-push shared branches such as `main`.

## 7. Merging and resolving conflicts

### Two kinds of merge

```mermaid
gitGraph
  commit id: "A"
  commit id: "B"
  branch feature
  commit id: "C"
  commit id: "D"
  checkout main
  commit id: "E"
  merge feature id: "M"
```

- **Fast-forward**: if `main` has not moved since the branch was created, Git simply moves the `main` label forward. No merge commit.
- **Three-way merge**: if both sides have new commits (E on main, C and D on the branch), Git combines them and records a **merge commit** (M) with two parents.

```bash
git switch main
git merge feature/retry            # fast-forward if possible, otherwise a merge commit
git merge --no-ff feature/retry    # always create a merge commit (keeps the branch visible)
```

### Resolving a conflict

A conflict happens when both sides changed the same lines. Git stops and marks the file:

```text
<<<<<<< HEAD
timeout_seconds = 5
=======
timeout_seconds = 30
>>>>>>> feature/retry
```

1. Run `git status` to list conflicted files.
2. Edit each file to the correct combined result. Understand **why** each side changed it; do not just pick one.
3. Remove the markers, then `git add FILE`.
4. Run the tests.
5. `git commit` (for a merge) or `git rebase --continue` (for a rebase). To give up: `git merge --abort` or `git rebase --abort`.

**Semantic conflicts.** Git can merge cleanly and still produce broken code: one branch renames a function while the other adds a new call to the old name. Only tests catch this, which is why CI runs on the *merged* result.

**Lockfile conflicts** (`package-lock.json`, `poetry.lock`): do not hand-edit them. Take one side, then regenerate the lockfile with the package manager and commit the result.

`git config --global rerere.enabled true` makes Git remember how you resolved a conflict and reapply it if the same conflict appears again (useful when rebasing long branches).

## 8. Rebase: rewriting your branch on top of another

**What it does.** Rebase takes your branch's commits and replays them, one by one, on top of another commit. History becomes a straight line, as if you had started your work from the latest `main`.

```bash
git switch feature/retry
git fetch origin
git rebase origin/main          # replay my commits on top of the latest main
# fix any conflicts, then:
git add FILE && git rebase --continue
git push --force-with-lease     # the branch's history changed
```

**Interactive rebase** cleans up your commits before review:

```bash
git rebase -i origin/main
```

Git opens a list; change the word in front of each commit:

| Word | Effect |
|---|---|
| `pick` | Keep the commit |
| `reword` | Keep it, edit the message |
| `edit` | Stop to change the commit's content |
| `squash` | Merge into the previous commit, combining messages |
| `fixup` | Merge into the previous commit, discarding this message |
| `drop` | Remove the commit |

Shortcut: `git commit --fixup a1b2c3d` creates a fix commit for an earlier one, and `git rebase -i --autosquash origin/main` folds it in automatically.

**The golden rule:** rebase only commits that nobody else has built on. Rebasing changes commit IDs; rewriting a shared branch forces everyone else to repair their copies.

| | Merge | Rebase |
|---|---|---|
| History | Shows the real branching, with merge commits | A straight line |
| Rewrites commits? | No | Yes (new commit IDs) |
| Safe on shared branches? | Yes | No |
| Typical use | Integrating a finished branch into `main` | Updating and tidying your own branch before review |

## 9. Undoing things

| I want to... | Command | Safe on pushed commits? |
|---|---|---|
| Discard unstaged changes to a file | `git restore app.py` | Yes (local only; changes are lost) |
| Unstage a file but keep the changes | `git restore --staged app.py` | Yes |
| Fix the last commit's message or add a forgotten file | `git add FILE && git commit --amend` | No (rewrites it) |
| Undo the last commit, keep its changes | `git reset --soft HEAD~1` | No |
| Throw away the last commit completely | `git reset --hard HEAD~1` | No (and destroys uncommitted work) |
| Undo a commit that is already pushed | `git revert a1b2c3d` | **Yes**: adds a new commit that reverses it |
| Undo a pushed merge | `git revert -m 1 MERGE_SHA` | Yes (`-m 1` keeps the main-line side) |
| Recover something "lost" after a reset or rebase | `git reflog`, then `git branch rescue SHA` | Local only |

**reset modes:**

| Mode | Moves the branch | Resets staging area | Resets files on disk |
|---|---|---|---|
| `--soft` | Yes | No | No |
| `--mixed` (default) | Yes | Yes | No |
| `--hard` | Yes | Yes | Yes |

**reflog is your safety net.** Git records every place `HEAD` has been for about 90 days by default:

```bash
git reflog
# 9fceb02 HEAD@{0}: reset: moving to HEAD~3
# 4b825dc HEAD@{1}: commit: Add retry logic      <- the commit you thought you lost
git branch rescue 4b825dc
```

The reflog is local and expires; it is not a backup.

**Reverting a merge has a catch.** After `git revert -m 1` of a merge, Git considers that branch's commits already merged. To bring the feature back later, revert the revert first.

## 10. Stash, cherry-pick, and bisect

### Stash: put work aside for a moment

```bash
git stash push -m "half-done retry"   # save uncommitted changes and clean the working tree
git stash push -u -m "with new files" # include untracked files
git stash list
git stash pop                         # reapply the latest stash and remove it
git stash apply stash@{1}             # reapply a specific one, keeping it in the list
```

### Cherry-pick: copy one commit to another branch

```bash
git switch release/1.4
git cherry-pick -x a1b2c3d     # -x adds "(cherry picked from commit ...)" to the message
```

Useful for backporting a fix to a release branch. Overuse creates duplicate commits that are hard to track.

### Bisect: find the commit that broke something

Git does a binary search through history: with 1,000 commits, about 10 tests find the culprit.

```bash
git bisect start
git bisect bad                  # the current commit is broken
git bisect good v1.3.0          # this release was fine
# Git checks out a middle commit; test it, then answer:
git bisect good                 # or: git bisect bad
# ...repeat until Git prints "<sha> is the first bad commit"
git bisect reset                # return to where you started
```

Fully automatic, if a script exits 0 for good and non-zero for bad:

```bash
git bisect start HEAD v1.3.0
git bisect run ./scripts/test-login.sh
git bisect reset
```

## 11. Tags and releases

A **tag** is a fixed label on one commit, used for releases.

```bash
git tag -a v1.4.0 -m "Release 1.4.0"   # annotated tag: has author, date, message (use for releases)
git tag v1.4.0-rc1                      # lightweight tag: just a name
git push origin v1.4.0                  # tags are not pushed automatically
git tag --list 'v1.*'
git describe --tags                     # e.g. v1.4.0-3-g9fceb02: 3 commits after v1.4.0
```

**Never move or reuse a release tag.** Pipelines, deployments, and other people trust that `v1.4.0` always means the same code. If a release is bad, publish `v1.4.1`. Even so, a tag can technically be moved, so production deployments should reference an immutable **artifact digest**, not a tag (chapter 06).

**Semantic versioning (SemVer):** `MAJOR.MINOR.PATCH`. Increase MAJOR for incompatible changes, MINOR for new compatible features, PATCH for compatible fixes.

## 12. How Git stores data (advanced)

Everything lives in `.git/objects`, addressed by a hash of the content:

| Object | Contains |
|---|---|
| **blob** | The contents of one file (no name) |
| **tree** | A directory listing: names, modes, and pointers to blobs and other trees |
| **commit** | A pointer to a top-level tree, parent commit(s), author, committer, date, message |
| **tag** | An annotated tag: a pointer to an object plus a message and tagger |

```bash
git cat-file -t HEAD          # commit
git cat-file -p HEAD          # tree <sha>, parent <sha>, author..., message
git cat-file -p 'HEAD^{tree}' # the directory listing
git rev-parse HEAD            # full commit ID
cat .git/HEAD                 # ref: refs/heads/main
```

**Why this matters:**
- A commit ID depends on the content *and* the parent. Change anything in history (amend, rebase) and every later commit gets a new ID. That is what "rewriting history" means.
- Identical files are stored once (same content, same hash).
- Branches are tiny files containing a commit ID (`.git/refs/heads/main`, or packed in `.git/packed-refs`).
- Git compresses objects into **packfiles** with deltas between similar versions; `git gc` and `git maintenance` keep this efficient.
- Git has used SHA-1 hashes historically; repositories using SHA-256 can be created (`git init --object-format=sha256`), but hosting and tool support for them is still limited.

## 13. Branching strategies

| Strategy | How it works | Good for | Costs |
|---|---|---|---|
| **Trunk-based development** | Short-lived branches (hours to 1–2 days) merged into `main` often; unfinished work behind feature flags | Continuous delivery, web services | Needs strong automated tests and feature flags |
| **GitHub flow** | Branch from `main`, open a PR, review, merge, deploy | Most teams deploying a single version | Little structure for supporting several releases |
| **Release branches** | Cut `release/1.4` for stabilization and hotfixes; development continues on `main` | Products where customers run several versions | Backporting fixes to each supported release |
| **GitFlow** | Long-lived `develop` and `main`, plus feature, release, and hotfix branches | Packaged software with formal release cycles | Heavy; long-lived branches cause merge pain; poor fit for continuous delivery |

**Choose by release obligations, not by habit.** A SaaS service that always runs one version is well served by trunk-based development. A product shipping on-premises releases that customers keep for years needs release branches.

## 14. Pull requests and code review

**A good pull request:**
- Does one thing, small enough to review carefully (a few hundred changed lines is a common upper guideline; split bigger work).
- Explains *what* and *why*, how it was tested, and how to roll it back.
- Includes tests and documentation changes with the code.
- Passes CI before asking for review.

**A pull request description template:**

```markdown
## What and why
Retry payment requests once on connection reset (INC-1423).

## How it was tested
Unit tests for retry and no-retry paths; ran against the provider sandbox.

## Risk and rollback
Low. Behind the `payments.retry_on_reset` flag; disable the flag to roll back.
```

**For reviewers:** check correctness, tests, security (input handling, secrets, permissions), operability (logs, metrics, failure handling), and naming and clarity. Comment on the code, not the person; separate blocking issues from suggestions ("nit:"). Review promptly: waiting for review is one of the biggest delays in delivery (chapter 01).

**Merge methods on hosting platforms:**

| Method | Result on `main` | Choose when |
|---|---|---|
| Merge commit | All branch commits plus a merge commit | You want the full branch history |
| Squash and merge | One commit containing the whole PR | You want one clean commit per change (common default) |
| Rebase and merge | The branch's commits replayed, no merge commit | You want linear history with individual commits |

## 15. Protecting important branches

Configure these on `main` (and release branches) in GitHub branch protection or rulesets, or GitLab protected branches:

| Setting | Why |
|---|---|
| Require a pull request before merging | No direct pushes; every change is reviewed |
| Require approvals (1–2) and dismiss stale approvals when new commits arrive | Review covers the final code |
| Require status checks to pass | Tests and scans must be green |
| Require branches to be up to date, or use a merge queue | Tests run on the result that actually lands |
| Block force pushes and deletion | History cannot be rewritten or lost |
| Require signed commits (optional) | Stronger evidence of who made a commit |
| Require review from code owners | The right experts review sensitive paths |

**CODEOWNERS** routes reviews automatically:

```text
# .github/CODEOWNERS (later lines win)
*                       @org/app-team
/infra/                 @org/platform-team
/.github/workflows/     @org/platform-team @org/security-team
/payments/              @org/payments-team
```

Protect the CI workflow files themselves: whoever can edit a workflow can often run code with the pipeline's credentials (chapter 12).

**Merge queues** test each pull request combined with the ones ahead of it, then merge in order, so `main` stays green even when many PRs merge per hour.

**Signed commits** prove which key made a commit. Git supports GPG keys, SSH keys (`git config gpg.format ssh` with `user.signingkey`), and keyless signing with Sigstore's gitsign. Signatures help attribution; they do not prove the code is safe.

## 16. Large repositories and monorepos

| Problem | Tool | How |
|---|---|---|
| Big binary files bloat the repository | **Git LFS** | `git lfs track "*.psd"` stores the files outside normal Git history; only pointers are committed |
| CI only needs the latest code | **Shallow clone** | `git clone --depth 1 URL` |
| Huge history, but you need full commits | **Partial clone** | `git clone --filter=blob:none URL` downloads file contents on demand |
| You only work in part of a monorepo | **Sparse checkout** | `git sparse-checkout set services/api libs/common` |
| You need two branches checked out at once | **Worktrees** | `git worktree add ../app-hotfix hotfix/1.4` |
| Including another repository | **Submodules** or **subtrees** | See below |

**Submodules vs subtrees:**

| | Submodule | Subtree |
|---|---|---|
| What is stored | A pointer to a commit in another repository | A copy of the other repository's files |
| Cloning | Needs `git submodule update --init --recursive` | Works with a normal clone |
| Updating | Explicit: move the pointer | Pull with `git subtree pull` |
| Common pain | Forgetting to init or update; detached HEADs inside | Larger repository; history mixed in |

Often a package manager or artifact (chapter 06) is simpler than either.

**Keep big repositories fast:** `git maintenance start` schedules background optimization; Microsoft's `scalar` tool sets up recommended options for very large repositories.

## 17. Hooks and automated checks

**Hooks** are scripts Git runs at certain moments (`pre-commit`, `commit-msg`, `pre-push`), stored in `.git/hooks/`. They are not shared through the repository, so teams use a framework such as **pre-commit** to version them:

```yaml
# .pre-commit-config.yaml (pin rev to a reviewed release of each hook repository)
repos:
  - repo: https://github.com/pre-commit/pre-commit-hooks
    rev: v5.0.0
    hooks:
      - id: trailing-whitespace
      - id: end-of-file-fixer
      - id: check-yaml
      - id: check-added-large-files
  - repo: https://github.com/gitleaks/gitleaks
    rev: v8.21.2
    hooks:
      - id: gitleaks
```

```bash
pip install pre-commit
pre-commit install            # run on every commit
pre-commit run --all-files    # run on the whole repository
```

Client-side hooks can be skipped (`git commit --no-verify`), so anything that **must** hold is enforced again on the server side: required CI checks, branch rules, and the hosting platform's secret scanning.

## 18. Secrets in Git: prevention and cleanup

**Prevention:**
- Keep secrets in a secret manager (chapter 22), never in the repository.
- Ignore secret files (`.env`, `*.pem`, `credentials.json`) in `.gitignore`.
- Run a secret scanner (gitleaks, trufflehog) in pre-commit and in CI.
- Turn on the hosting platform's secret scanning and push protection where available, which blocks pushes containing known secret formats.

**If a secret is committed (even for a minute):**

1. **Revoke or rotate the secret first.** Assume it is compromised. Removing it from Git does *not* un-leak it: forks, clones, CI logs, caches, and pull-request references may hold copies.
2. Check logs for misuse of the credential.
3. Then, if needed, remove it from history:

```bash
# Using git-filter-repo (install separately); work on a fresh mirror clone
git clone --mirror git@github.com:org/app.git
cd app.git
git filter-repo --path config/secrets.env --invert-paths     # delete a file from all history
# or replace the value everywhere:
printf 'AKIAEXAMPLEKEY123==>REDACTED\n' > ../replacements.txt
git filter-repo --replace-text ../replacements.txt
git push --force --mirror
```

4. Tell collaborators to re-clone (old clones still contain the secret), and ask the hosting provider about cached views if required.

Rotation is the real fix; history rewriting is cleanup.

## 19. .gitignore and .gitattributes

```text
# .gitignore
.env
*.log
__pycache__/
node_modules/
dist/
.terraform/
*.tfstate*
.DS_Store
```

```bash
git check-ignore -v build/output.txt   # which rule ignores this file?
git rm --cached secrets.env            # stop tracking a file that was committed (keeps it on disk)
```

`.gitattributes` controls how Git treats files:

```text
* text=auto              # normalize line endings in the repository
*.sh text eol=lf         # shell scripts always use LF (CRLF breaks them on Linux)
*.bat text eol=crlf
*.png binary
*.psd filter=lfs diff=lfs merge=lfs -text
```

Line endings cause "every line changed" diffs and `bad interpreter: /bin/bash^M` errors when Windows line endings reach Linux. Set rules in `.gitattributes` so they apply to everyone, rather than relying on each person's `core.autocrlf` setting.

## 20. Git at scale (for senior engineers)

### Governance

- Standardize repository settings with code (the hosting provider's API or Terraform provider): branch rules, required checks, CODEOWNERS, default permissions.
- Give the **minimum** permissions: most engineers need write access to their own repositories, not admin. Separate who can change CI workflows and deployment settings from who can merge application code.
- Use repository templates so every new service starts with a README, CODEOWNERS, CI, `.gitignore`, and security scanning.

### Monorepo or many repositories?

| | Monorepo | Many repositories (polyrepo) |
|---|---|---|
| Changes across services | One atomic pull request | Coordinated releases across repositories |
| Shared code | Easy to share and refactor | Published as versioned packages |
| Tooling needs | Build systems that only build what changed; sparse checkouts; CODEOWNERS | Simple per-repository tooling |
| Access control | Coarser (one repository) | Natural per-repository boundaries |
| Best fit | Teams that change shared code often | Independent teams and services |

Either works; the build and ownership tooling around it decides success (chapter 06).

### Backups and recovery

Git is distributed, but your hosting provider still holds things Git does not: pull requests, review comments, issues, permissions, CI settings, secrets, and LFS objects. Plan for:
- Regular mirrors: `git clone --mirror` of every repository to separate storage.
- Exports of metadata through the provider's API.
- A tested restore, including LFS and permissions.
- What happens to deployments if the provider is unavailable for a day.

### Supply chain

Record, for every release, the source commit, the artifact digest, how it was built, and who deployed it (chapter 23). Protect release tags and branches, and require reviews on build definitions.

## 21. Troubleshooting guide

| Problem | Why it happens | Fix |
|---|---|---|
| "You are in 'detached HEAD' state" | You checked out a commit or tag, not a branch | `git switch -c new-branch` to keep work, or `git switch main` |
| Push rejected: "non-fast-forward" | The remote has commits you do not have | `git pull` (or `git fetch` and `git rebase origin/main`), then push |
| Committed to `main` instead of a branch (not pushed) | Forgot to create a branch | `git branch feature/x && git reset --hard origin/main && git switch feature/x` |
| "Lost" commits after reset or rebase | The branch moved; commits still exist | `git reflog`, then `git branch rescue SHA` |
| Merge conflict in a lockfile | Both sides changed dependencies | Take one side, regenerate with the package manager, commit |
| Accidentally committed a large file | Not ignored, or LFS not set up | Remove from history with `git filter-repo --path FILE --invert-paths` (if pushed, coordinate) |
| `Permission denied (publickey)` | SSH key not loaded or not registered | `ssh -T git@github.com`, `ssh-add -l`, check the key in your account |
| Every line shows as changed | Line endings or file mode changed | `.gitattributes`; `git config core.fileMode false` on filesystems without permissions |
| Submodule folder is empty | Submodules not initialized | `git submodule update --init --recursive` |
| `refusing to merge unrelated histories` | Two repositories with no common commit | Usually a mistake; if intended: `git pull --allow-unrelated-histories` |
| "Your branch and origin/main have diverged" | Both have new commits | Rebase or merge deliberately; do not force-push shared branches |
| Clone is very slow | Huge history or large files | Partial clone, shallow clone, LFS |
| A secret was pushed | Mistake | Rotate first, then clean history (section 18) |

## 22. Practice labs

### Lab 1: see Git's objects (basic)

```bash
mkdir /tmp/objects-lab && cd /tmp/objects-lab && git init -q
echo "hello" > a.txt && git add a.txt && git commit -qm "first"
git cat-file -p HEAD                 # the commit points to a tree
git cat-file -p 'HEAD^{tree}'        # the tree points to a blob named a.txt
git cat-file -p "$(git rev-parse HEAD:a.txt)"   # the blob holds "hello"
git commit --amend -qm "first (renamed)" && git log --oneline   # new commit ID
```

**Explain:** why did amending only the message change the commit ID?

### Lab 2: create and resolve a conflict (basic)

1. In a new repository, commit `config.ini` containing `timeout = 5`.
2. Create branch `a` and change it to `timeout = 10`; commit.
3. Go back to `main`, change it to `timeout = 30`; commit.
4. Merge `a` into `main`, resolve the conflict to `timeout = 15` with a comment explaining why, and commit.
5. Look at `git log --graph --oneline` and find the merge commit.

### Lab 3: find a bug with bisect (intermediate)

```bash
mkdir /tmp/bisect-lab && cd /tmp/bisect-lab && git init -q
for i in $(seq 1 40); do
  if [ "$i" -lt 27 ]; then echo "ok" > status.txt; else echo "broken" > status.txt; fi
  echo "$i" > version.txt; git add -A; git commit -qm "change $i"
done
printf '#!/bin/sh\ngrep -q ok status.txt\n' > /tmp/check.sh && chmod +x /tmp/check.sh
git bisect start HEAD HEAD~39
git bisect run /tmp/check.sh          # should report "change 27" as the first bad commit
git bisect reset
```

Count how many steps bisect needed for 40 commits.

### Lab 4: rescue "lost" work (intermediate)

Make three commits on a branch, run `git reset --hard HEAD~3`, and recover all three using only `git reflog` and `git branch`.

### Lab 5: tidy a branch before review (intermediate)

Make five messy commits ("wip", "fix typo", "more wip"). Use `git rebase -i` to turn them into two clear commits, and use `git commit --fixup` plus `--autosquash` for one of them. Compare `git log` before and after.

### Lab 6: revert a merge and bring it back (advanced)

Merge a feature branch with `--no-ff`, revert the merge with `git revert -m 1`, then make one more fix on the feature branch and merge again. Observe that the original changes do not come back until you revert the revert. Write down why.

### Lab 7: stop a secret before it is committed (advanced)

Install pre-commit with the gitleaks hook (section 17), add a file containing a fake key such as `aws_secret_access_key = "wJalrXUtnFEMI/K7MDENG/bPxRfiCYEXAMPLEKEY"`, and confirm the commit is blocked. Then practice the cleanup procedure in section 18 on a throwaway repository.

## 23. Interview questions

<details><summary><b>1. (Basic) What is the difference between <code>git fetch</code> and <code>git pull</code>?</b></summary>

`fetch` downloads new commits and updates remote-tracking branches (such as `origin/main`) without touching your branches or files, so it is always safe. `pull` is a fetch followed by a merge or rebase into your current branch, so it changes your branch and can produce conflicts.

</details>

<details><summary><b>2. (Basic) What are the working tree, the staging area, and the repository?</b></summary>

The working tree is your files on disk. The staging area (index) holds exactly what will go into the next commit, filled with `git add`. The repository is the committed history in `.git`. Commands differ in which of these they change: `add` updates staging, `commit` updates the repository, `restore` updates the working tree or staging.

</details>

<details><summary><b>3. (Basic) What is a branch, technically?</b></summary>

A lightweight, movable pointer to a commit, stored as a small file with a commit ID. New commits on the branch move the pointer forward. HEAD points to the current branch. That is why creating a branch is instant and free.

</details>

<details><summary><b>4. (Basic) What does a merge conflict mean, and how do you resolve it?</b></summary>

Both branches changed the same lines (or one deleted a file the other changed), so Git cannot decide automatically. Open each conflicted file, understand both changes, write the correct combined version, remove the markers, `git add` the file, run tests, and finish the merge or rebase. Never resolve by blindly picking one side.

</details>

<details><summary><b>5. (Intermediate) Merge or rebase: when do you use each?</b></summary>

Rebase to update and clean up your own unpublished branch, producing a linear history. Merge to integrate finished work into shared branches, because it does not rewrite existing commits. Never rebase commits other people have based work on; it changes their IDs and forces everyone to repair their copies.

</details>

<details><summary><b>6. (Intermediate) Explain <code>reset --soft</code>, <code>--mixed</code>, and <code>--hard</code>.</b></summary>

All three move the current branch to another commit. `--soft` keeps your staging area and files, so the undone commit's changes stay staged. `--mixed` (the default) also resets the staging area, leaving the changes as unstaged edits. `--hard` also resets your files, discarding uncommitted work. Use them on local history; on pushed commits use `revert`.

</details>

<details><summary><b>7. (Intermediate) How do you undo a commit that is already on <code>main</code> and pushed?</b></summary>

`git revert SHA` creates a new commit that reverses it, keeping history intact and safe for everyone. For a merge commit, `git revert -m 1 SHA` reverts relative to the main-line parent. Avoid reset and force-push on shared branches.

</details>

<details><summary><b>8. (Intermediate) You ran <code>git reset --hard</code> and lost commits. Can you get them back?</b></summary>

Usually yes: the commits still exist until garbage collection. `git reflog` shows where HEAD has been; find the commit ID and run `git branch rescue SHA`. Uncommitted changes that were never staged or committed cannot be recovered this way.

</details>

<details><summary><b>9. (Intermediate) Why is <code>--force-with-lease</code> safer than <code>--force</code>?</b></summary>

`--force` overwrites the remote branch no matter what. `--force-with-lease` first checks that the remote is still at the commit you last fetched, and refuses if someone else pushed in the meantime, so you cannot silently delete their work.

</details>

<details><summary><b>10. (Advanced) How does <code>git bisect</code> work?</b></summary>

You mark one known-bad and one known-good commit; Git checks out the midpoint, you test it and mark it good or bad, and Git halves the range each time, finding the first bad commit in about log2(n) steps. With `git bisect run script`, it is fully automatic, using the script's exit code.

</details>

<details><summary><b>11. (Advanced) What does Git store when you commit, and why do commit IDs change after a rebase?</b></summary>

Git stores blobs (file contents), trees (directory listings), and a commit object pointing to the top tree, its parent(s), author, date, and message. The commit ID is a hash of all of that, including the parent ID. Rebasing gives commits new parents, so their content-addresses (IDs) change, and so do the IDs of every commit after them.

</details>

<details><summary><b>12. (Advanced) Someone committed an AWS key to a public repository. What do you do?</b></summary>

Immediately revoke or rotate the key, because it may already have been harvested (automated scanners find keys within minutes). Check cloud audit logs for misuse. Then remove it from history with git-filter-repo, force-push, ask collaborators to re-clone, and add prevention: secret scanning, push protection, and pre-commit hooks. Rotation is the fix; history cleanup is secondary.

</details>

<details><summary><b>13. (Advanced) Is Git a backup? Do we still need repository recovery?</b></summary>

Clones contain code history, but not pull requests, reviews, issues, permissions, CI configuration, secrets, or necessarily LFS objects. Hosting can also be unavailable or an account compromised. Keep mirrors and metadata exports in separate storage, and test restoring them.

</details>

<details><summary><b>14. (Senior) Which branching strategy would you choose for a SaaS product versus an on-premises product?</b></summary>

SaaS with one running version: trunk-based development or GitHub flow, with feature flags and continuous delivery. On-premises software with several supported versions: trunk-based development on `main` plus release branches for each supported version, with fixes made on `main` and cherry-picked back. GitFlow's long-lived branches mostly add merge cost.

</details>

<details><summary><b>15. (Senior) What repository controls would you require for a team handling payments?</b></summary>

Pull requests required for `main`, at least one approval from code owners (two for sensitive paths), required CI and security checks, no force pushes or deletion, merge queue or up-to-date requirement, CODEOWNERS on workflows and infrastructure, least-privilege permissions, secret scanning with push protection, and an audit trail linking commits to artifacts and deployments. Optionally require signed commits with a defined verification policy.

</details>

## 24. Cheat sheet

| Task | Command |
|---|---|
| Status / short status | `git status` / `git status -sb` |
| Stage all / interactively | `git add -A` / `git add -p` |
| Review staged changes | `git diff --staged` |
| Commit / amend | `git commit -m "msg"` / `git commit --amend` |
| History graph | `git log --oneline --graph --decorate --all -20` |
| New branch / switch | `git switch -c NAME` / `git switch NAME` |
| Update from remote | `git fetch origin` then `git rebase origin/main` or `git merge origin/main` |
| Publish branch | `git push -u origin NAME` |
| Safe force push | `git push --force-with-lease` |
| Merge branch | `git merge NAME` |
| Interactive cleanup | `git rebase -i origin/main` |
| Unstage / discard file changes | `git restore --staged F` / `git restore F` |
| Undo pushed commit | `git revert SHA` |
| Undo pushed merge | `git revert -m 1 SHA` |
| Undo local commit, keep changes | `git reset --soft HEAD~1` |
| Find lost commits | `git reflog` |
| Stash / restore | `git stash push -m msg` / `git stash pop` |
| Copy a commit | `git cherry-pick -x SHA` |
| Find the breaking commit | `git bisect start; git bisect bad; git bisect good TAG` |
| Annotated tag and push | `git tag -a v1.2.0 -m msg && git push origin v1.2.0` |
| Who changed this line | `git blame -L 10,20 FILE` |
| Search history for text | `git log -S "text"` |
| Why is a file ignored | `git check-ignore -v FILE` |
| Shallow / partial clone | `git clone --depth 1 URL` / `git clone --filter=blob:none URL` |
| Second working copy | `git worktree add ../dir BRANCH` |

## References

- [Pro Git book](https://git-scm.com/book/en/v2)
- [Git reference documentation](https://git-scm.com/docs)
- [Pro Git: Git internals](https://git-scm.com/book/en/v2/Git-Internals-Plumbing-and-Porcelain)
- [GitHub: about protected branches](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-protected-branches/about-protected-branches)
- [GitHub: about rulesets](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-rulesets/about-rulesets)
- [GitHub: about code owners](https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/customizing-your-repository/about-code-owners)
- [GitLab: protected branches](https://docs.gitlab.com/user/project/repository/branches/protected/)
- [git-filter-repo](https://github.com/newren/git-filter-repo)
- [Conventional Commits](https://www.conventionalcommits.org/en/v1.0.0/)
- [Semantic Versioning](https://semver.org/)
- [Git LFS](https://git-lfs.com/)
- [pre-commit framework](https://pre-commit.com/)
- [Gitleaks](https://github.com/gitleaks/gitleaks)

---

[Index](../../README.md) · [← 03 Networking, DNS, TLS](../03-networking-dns-tls/README.md) · [05 Scripting and automation →](../05-scripting-automation/README.md)

*Last reviewed 2026-12-04. Version-specific details: see [current guidance](../../about/CURRENT-STATUS.md).*
