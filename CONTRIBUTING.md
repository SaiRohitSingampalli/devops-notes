# Contributing and editorial standards

[Home](README.md)

Keep chapters useful to an engineer making or operating a decision. Explain the mechanism, show an example, identify failure modes, and state how to verify it. Expand a chapter when depth is missing rather than padding it with tool-name lists.

## Content rules

- Prefer official documentation, standards, project repositories, and original research.
- Distinguish source-backed facts, engineering judgment, assumptions, and measured results.
- Date volatile claims and identify the relevant product/version.
- Write original explanations; do not copy vendor manuals or claim personal experience you do not have.
- Label incomplete/environment-specific examples. Never invent hashes, benchmark results, or compatibility guarantees.
- Keep examples free of real credentials, customer data, and unintended public exposure.
- Make cost and destructive effects clear where the example actually creates them.

## Changes and checks

1. Update the relevant topic README, references, and examples together.
2. Add or change tests only where they validate meaningful behavior.
3. Run `python3 scripts/check_docs.py` and the relevant local test commands in `VALIDATION.md`.
4. For external tools, record versions, environment, commands, and observed result.
5. Update `CURRENT-STATUS.md` for version-sensitive changes and `CHANGELOG.md` for material edits.

`reference/topics.json` contains the topic index and source map. Keep it consistent when renaming a chapter. The validator checks local navigation and structure, not live remote URLs, technical correctness, or GitHub rendering in every client.

## Review questions

Does this help a reader explain, operate, or decide? Are prerequisites explicit? Does a successful command prove the claimed outcome? Are recovery and ownership addressed? Is the latest claim actually supported by a current primary source?
