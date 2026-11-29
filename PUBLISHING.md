# Publish on GitHub

[Home](README.md)

The archive contains a normal repository directory and no Git history. Extract it, enter `devops-field-guide`, review the content, add your preferred author attribution and license, and create an empty GitHub repository with your chosen visibility.

## Validate locally

```bash
python3 scripts/check_docs.py
python3 -m unittest discover -s projects/01-local-service/app -v
python3 -m unittest discover -s projects/06-slo-incident -v
python3 projects/07-backup-restore/restore_lab.py
```

## Initialize and publish

Run only from this new extracted directory, not from an unrelated existing repository. Replace the account and repository placeholders with your actual destination.

```bash
git init -b main
git add .
git status --short
git diff --cached --stat
git commit -m "Add DevOps field guide, projects, and interview preparation"
git remote add origin https://github.com/YOUR_ACCOUNT/YOUR_REPOSITORY.git
git push -u origin main
```

Inspect the staged file list before committing. The included ignore rules exclude local databases, state, plans, caches, and environment files, but review remains necessary. Authenticate through your normal GitHub credential flow; do not paste tokens into remote URLs or source files.

If the remote already contains commits, follow your existing repository workflow rather than force-pushing this directory over it.

## Repository setup

- Set a concise description and relevant repository topics.
- Choose your license and attribution deliberately; this package does not assign an identity or license on your behalf.
- Review the included Actions workflow and Dependabot configuration before enabling them in your organization.
- The workflow uses read-only repository permission and a pinned checkout release; it performs documentation and Python checks, not cloud deployment.
- Review the first hosted run. It was not executed on GitHub during preparation.
- Add branch protection and review ownership appropriate to your collaboration model.

The main README provides relative navigation. Markdown and Mermaid content can be viewed directly on GitHub without a separate documentation site.
