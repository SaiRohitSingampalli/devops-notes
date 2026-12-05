# Contributing and editorial standards

[Home](../README.md)

The aim of every chapter is to teach clearly: a reader should be able to explain the topic, use it, and fix it when it breaks. Explain how something works, show an example, name the common mistakes, and say how to check the result. Add depth where it is missing rather than adding lists of tool names.

## Writing style

- Plain language and short paragraphs. Define a term the first time it appears, or link to the [glossary](../GLOSSARY.md).
- One topic per chapter, and each subtopic covered from the basics to advanced use in one place.
- Tables for comparisons and troubleshooting; fenced code blocks with a language tag.
- Original explanations. Do not copy vendor documentation, and do not claim experience you do not have.

## Content rules

- Prefer official documentation, standards, project repositories, and original research.
- Separate facts from sources, engineering judgment, assumptions, and measured results.
- Name the version and date for anything that changes quickly, and record it in [CURRENT-STATUS.md](CURRENT-STATUS.md).
- Label examples that are incomplete or need a specific environment. Never invent hashes, benchmark results, prices, or compatibility guarantees.
- Keep examples free of real credentials, customer data, and accidental public exposure.
- Say clearly when an example costs money or destroys data.

## Chapter structure

Keep the structure every chapter shares, so readers always know where to look:

1. In short, Before you start, Related topics, and **Who needs this chapter** (the role table).
2. Contents, then numbered topic sections from basics to advanced.
3. A section for senior engineers.
4. Troubleshooting guide, practice labs (basic to senior), interview questions with answers, a numbered **Cheat sheet** section, and references.

## Adding or renaming a chapter

Update these together:

- The chapter's role table, and its row in the README topic index (DevOps, SRE, and platform columns).
- Its place in each role track in [LEARNING-PATH.md](../LEARNING-PATH.md).
- Its entry in `about/topics.json`, and its references in [SOURCES.md](SOURCES.md).
- The cheat-sheet index and any glossary terms it introduces.

`scripts/check_docs.py` fails if a chapter lacks a role table or cheat sheet, or is missing from the README or the learning paths.

## Checks before you submit

1. Run `python3 scripts/check_docs.py` and the commands in [VALIDATION.md](VALIDATION.md).
2. Add or change tests only where they check meaningful behavior.
3. For external tools, record the version, environment, commands, and observed result.
4. Update [CHANGELOG.md](CHANGELOG.md) for significant changes.

The checker confirms local structure and links. It does not check remote URLs, technical correctness, or rendering in every Markdown viewer.

## Review questions

Does this help a reader explain, operate, or decide? Are the prerequisites clear? Does a successful command really prove what is claimed? Are recovery and ownership covered? Is every "latest" claim backed by a current primary source?
