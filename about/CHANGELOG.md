# Changelog

[Home](../README.md)

## 2026-12-04: Rewritten edition for DevOps, SRE, and platform engineering roles

**Chapters**

- Rewrote all 50 original chapters so each one teaches a single topic from the basics to senior level in plain language, with every subtopic covered in one place.
- Added 10 chapters: 51 Kubernetes networking; 52 Kubernetes security and multi-tenancy; 53 autoscaling; 54 operators and CRDs; 55 load balancers and proxies; 56 network security and zero trust; 57 security operations and incident response; 58 compliance and audit evidence; 59 Linux performance tuning; 60 PKI, certificates, and secrets platforms.
- Every chapter now has the same structure: In short, Before you start, Who needs this chapter, Contents, numbered topic sections, a section for senior engineers, a troubleshooting guide, practice labs from basic to senior, interview questions with answers, a cheat sheet, and references.

**Roles**

- Every chapter has a role table showing how important it is for DevOps engineers, SREs, and platform engineers, and what each role should focus on.
- The README topic index has DevOps, SRE, and platform columns.
- `LEARNING-PATH.md` has three role tracks, each with four phases, a skills checklist, and matching projects.
- Added 60 role-specific interview questions (101–160) with typical interview stages and practical exercises for each role.
- The project index shows which roles each project suits.

**Practice and reference**

- Rewrote interview questions 001–100 and the 12 scenario drills in plain language, each linked to the chapter that teaches it.
- The glossary now has 194 terms, grouped by letter, each linked to its chapters.
- The cheat-sheet page links to every chapter's cheat sheet and adds common diagnostic commands and formulas.
- Moved administrative pages into `about/`. `about/SOURCES.md` lists 628 references by chapter.

**Checks**

- `scripts/check_docs.py` now expects 60 chapters and 160 uniquely numbered questions, and checks that every chapter has a role table and a cheat sheet and is linked from the README and the learning paths.
- See [VALIDATION.md](VALIDATION.md) for what was executed for this edition.

## 2026-11-29: Initial edition

- 50 topic pages, eight projects, 100 interview questions, 12 scenario drills, six runbooks, seven templates, a glossary, and a quick reference.
- Local documentation checks and a GitHub Actions workflow.
