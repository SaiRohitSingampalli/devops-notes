# Build systems, dependencies, and artifact management

[Repository index](../../README.md) · [Learning path](../../LEARNING-PATH.md) · [Projects](../../projects/README.md) · [Interview bank](../../interview/README.md)

**Prerequisites:** Git and basic scripting.  
**Reading levels:** understand the model first; practice the workflow next; use the tradeoffs and exercises for senior/principal preparation.  
**Edition:** 2026-11-29. See [source and version policy](../../CURRENT-STATUS.md).

## A build is a transformation with inputs

A build transforms source, dependencies, compiler/runtime, configuration, and environment into an artifact. If those inputs are unknown, reproducing a production release becomes guesswork. Record the source commit, dependency graph, toolchain, build recipe, and resulting digest.

Distinguish **repeatable** builds in one controlled environment from **reproducible** builds that independent parties can verify produce identical output. Timestamps, locale, archive ordering, generated paths, and downloaded dependencies can defeat reproducibility.

## Package-manager literacy

| Ecosystem | Learn |
|---|---|
| Python | Virtual environments, package indexes, wheels, hashes, dependency resolution |
| Node.js | Package manifest vs lockfile, deterministic installation, lifecycle scripts |
| Java | Maven/Gradle dependency graphs, repositories, transitive conflicts |
| Go | Modules, checksums, toolchain selection, private-module access |
| OS packages | Repository signatures, security updates, package pinning and lifecycle |

Lockfiles constrain resolution but do not prove that a dependency is trustworthy. A dependency update process must combine timely maintenance with tests and review. Permanent pins without an update owner create accumulated security and compatibility debt.

## Build once, promote the same artifact

Compile and package in a controlled build stage. Publish to an artifact repository using immutable identity. Promote that exact digest through test and production instead of rebuilding separately per environment. Supply environment configuration at deployment or runtime unless the application explicitly requires a different build.

Attach metadata: source commit, build ID, software bill of materials (SBOM), provenance, scan results, and retention policy. An SBOM is an inventory; a vulnerability scan is an assessment against a changing knowledge base. Neither alone proves exploitability or safety.

## Caches and repositories

Caches accelerate a build but should not define its correctness. Design keys around relevant lockfiles, toolchains, platform, and build inputs. Do not let untrusted pull requests poison privileged build caches. Keep artifacts separate from caches: losing a cache should cost time, while losing a release artifact can block rollback.

Artifact repositories need access control, retention rules, availability monitoring, backup where appropriate, and garbage-collection policies that preserve deployed digests. Private package namespaces should be configured explicitly to reduce dependency-confusion risks.

## Production workflow

1. Resolve declared dependencies through approved sources.
2. Build in an isolated environment with bounded resources.
3. Run tests and static checks; capture results linked to the commit.
4. Generate the artifact, digest, dependency inventory, and provenance.
5. Verify policy and publish to an immutable release location.
6. Deploy by digest and retain enough prior releases for recovery.

Prefer short-lived build credentials. Build-time secrets should be injected through a mechanism that does not write them into image layers or logs. Separate publishing permission from ordinary test permission.

## Tradeoffs and troubleshooting

A monorepo can simplify shared changes but requires selective builds and ownership rules. Multiple repositories provide boundaries but can multiply release coordination. Remote execution and build caching help large codebases only after inputs and dependency relationships are modeled correctly.

For “works locally, fails in CI,” compare architecture, toolchain, dependency resolution, environment variables, locale, timezone, filesystem case sensitivity, permissions, and network access. For a flaky build, first distinguish nondeterministic tests from nondeterministic dependency acquisition.

## Practice and interview

Build the same commit twice in clean environments. Compare digests and explain every difference. Then delete caches and prove the build still succeeds. Create a release manifest that connects one artifact digest to its source and test evidence.

**Interview:** Why is rebuilding the same Git tag for production risky? Tags may move, dependencies may resolve differently, build environments may differ, and the new output is not the artifact that passed earlier checks.

## Official references and further study

- [Reproducible Builds documentation](https://reproducible-builds.org/docs/)
- [SLSA specifications](https://slsa.dev/spec/)
- [npm clean installation](https://docs.npmjs.com/cli/commands/npm-ci)
- [Python packaging guide](https://packaging.python.org/en/latest/)

The explanations, examples, and exercises are original teaching material. References identify the governing documentation; consult the version matching your environment before using commands in production.
