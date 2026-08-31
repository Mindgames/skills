# Deterministic AGENTS.md output contract 2.0

Use this contract when creating, rewriting, or claiming full OpenAI-style alignment of an AGENTS.md hierarchy. For an audit, report deviations from the contract without mutating files. A narrowly requested local rule edit does not authorize a full rewrite unless the user also requests alignment.

The fixed text is output content, not optional guidance. Do not paraphrase, shorten, reorder, or merge it. Repository-derived slots must contain verified facts from the target scope. The validator enforces both parts.

## Contract modes

- Use `assets/AGENTS.template.md` for the repository-root file.
- Use `assets/AGENTS.nested.template.md` only when a subtree has a real difference in language, ownership, commands, generated boundaries, safety, or completion evidence.
- Do not create a nested file that merely repeats the root. If an existing nested file has no durable local difference, report it as redundant; remove it only when the user's mutation scope permits that deletion.

Render a working scaffold with the exact fixed text and selected language blocks:

```bash
python3 <skill-dir>/scripts/render_agents_template.py \
  --mode root \
  --language typescript-javascript \
  --language python \
  --output <new-temporary-path>
```

The renderer never overwrites an existing file. Fill every remaining `{{REPOSITORY_DERIVED_SLOT}}` from repository evidence, apply the result to the target with the normal editing mechanism, then validate it.

## Root section order and ownership

The root file must contain exactly these H2 sections, in this order. Do not add another H2; use an H3 inside the owning section.

| Order | Exact heading | Content owner |
| --- | --- | --- |
| 1 | `## Scope and Precedence` | Fixed verbatim by the root template |
| 2 | `## Repository Map and Sources of Truth` | Repository-derived |
| 3 | `## Required Workflow Routing` | Repository-derived |
| 4 | `## Logs and Continuous Evidence` | Fixed watcher baseline, then a repository-derived log contract |
| 5 | `## Scope Discipline and Complexity Reset` | Fixed verbatim by the root template |
| 6 | `## Coding Standards` | Fixed shared rules, exact selected language blocks, then repository-derived rules |
| 7 | `## Architecture and Ownership` | Repository-derived |
| 8 | `## Tests and Verification` | Fixed test principles, then repository-derived commands and change-class gates |
| 9 | `## Documentation` | Fixed documentation principles, then a repository-derived documentation contract |
| 10 | `## Compatibility, Security, and Durable State` | Fixed baseline, then repository-derived boundaries |
| 11 | `## Plans and Sustained Work` | Fixed planning baseline, then a repository-derived plan contract |
| 12 | `## Git and External Mutation Authority` | Fixed authority baseline, then repository-derived local rules |
| 13 | `## Completion Standard` | Fixed verbatim by the root template |

The H1 is exactly `# Repository Agent Guide`.

## Nested section order and ownership

A necessary nested file must contain exactly these H2 sections, in this order:

| Order | Exact heading | Content owner |
| --- | --- | --- |
| 1 | `## Scope and Precedence` | Fixed verbatim by the nested template |
| 2 | `## Local Sources and Ownership` | Repository-derived local differences only |
| 3 | `## Local Coding Standards` | Exact selected language blocks, then repository-derived local rules |
| 4 | `## Local Tests and Commands` | Repository-derived local commands and triggers |
| 5 | `## Local Logs and Runtime Evidence` | Repository-derived local differences or explicit root inheritance |
| 6 | `## Local Documentation and Generated Boundaries` | Repository-derived local differences |
| 7 | `## Local Completion Gates` | Repository-derived local evidence gates |

The H1 is exactly `# Local Agent Guide`. Parent rules remain inherited and must not be copied into the nested file.

## Canonical language selection

Select a language block when that language owns maintained implementation, presentation, database, or infrastructure behavior in the target scope. Ignore vendored, generated, built, cached, fixture-only, and incidental tooling files. A manifest alone is evidence to inspect, not proof that every language associated with the tool is an implementation language.

Counts are discovery evidence, not a selection rule. A language qualifies when current source in that language is imported or executed by a supported application, worker, build, CI, deployment, migration, database, infrastructure, or operational path, or owns a durable contract. One file can qualify when it controls a material boundary. Record the exact file and its caller, wrapper, workflow, or runbook. Examples, fixtures, generated output, optional personal utilities, and uninvoked convenience scripts do not qualify.

TypeScript and JavaScript share the exact `typescript-javascript` block. Python uses the exact `python` block. Never rewrite these blocks to match personal style or repository wording. Put verified repository-specific additions under `Repository-Specific Coding Rules` or `Local Repository-Specific Rules`.

Mixed-language scopes include every applicable canonical block exactly once in this fixed order:

1. TypeScript and JavaScript
2. Python
3. Rust
4. Go
5. Java and Kotlin
6. Swift
7. C# and .NET
8. C and C++
9. Ruby
10. PHP
11. Dart and Flutter
12. HTML, CSS, and Web Presentation
13. Shell
14. SQL and Database Changes
15. Infrastructure as Code

List the supported keys with:

```bash
python3 <skill-dir>/scripts/render_agents_template.py --list-languages
```

For a language without a bundled block, rely on the fixed shared rules and add only verified semantic differences under the repository-specific coding subsection. Do not invent a toolchain or copy rules from a superficially similar language.

## Repository-derived slot requirements

Every slot must be non-empty and must use verified repository facts. Use explicit access-gap language when the owning source cannot be read; do not fill a gap with a guess.

- `REPOSITORY_MAP_AND_SOURCES_OF_TRUTH`: name the smallest useful path map, authoritative schemas/configuration, generated sources, and where local instructions apply.
- `REQUIRED_WORKFLOW_ROUTING`: name required skills, scripts, runbooks, environment gates, or external-authority checks. A mandatory dependency must be repository-owned or have a verified portable location and explicit unavailable-path behavior. Do not require the personal global `$agentsmd` skill or a personal absolute path in generated instructions. If no routing exists, state that no additional repository-specific routing was verified.
- `REPOSITORY_LOG_CONTRACT`: name the designated log skill in backticks, primary sources, watcher scope, semantic-change reporting rule, bounded fallback, and closeout evidence. For Grais, use `$grais-ops` when available. If no skill was verified, include the exact sentence `No designated log skill was verified.` If no live log surface exists, state that fact and when the watcher rule becomes applicable.
- `REPOSITORY_SPECIFIC_CODING_RULES`: include only semantic rules or justified exceptions not already fixed in the template or language blocks.
- `ARCHITECTURE_AND_OWNERSHIP`: identify orchestration entrypoints, domain owners, state owners, schedulers, dispatchers, adapters, reconcilers, authority bridges, side-effect boundaries, public surfaces, and forbidden duplicate owners. Verify the map against current imports, callers, registrations, task runners, and deployment workflows.
- `REPOSITORY_COMMANDS`: provide a compact ledger with purpose, working directory, exact command, trigger, and material mutation or prerequisite notes. Use repository wrappers.
- `CHANGE_CLASS_GATES`: map runtime, test-only, dependency, public-contract, migration, build/CI, documentation, and instruction-only changes to the applicable gates. Omit a class only when it cannot occur in scope.
- `REPOSITORY_DOCUMENTATION_CONTRACT`: identify authored sources, generated outputs, exact checks, release-timing rules, and editorial, behavioral-content, and structural triggers. Call output immutable, deterministic, complete, or equivalent only when the owning tool enforces that property.
- `REPOSITORY_COMPATIBILITY_SECURITY_AND_STATE`: name the real compatibility baseline, untrusted inputs, secret/configuration owner, durable state, migrations, authorization boundaries, and every verified negative contract preserved from the prior instruction hierarchy.
- `REPOSITORY_PLAN_CONTRACT`: name the exact plan path and trigger. If the repository has no plan system, say so and retain the fixed planning baseline.
- `REPOSITORY_AUTHORITY_RULES`: preserve verified local rules for branches, commits, pushes, PRs, merges, releases, deployments, migrations, and other external writes.

Nested slots contain only the corresponding local differences. `LOCAL_LOGS_AND_RUNTIME_EVIDENCE` must name the local override or state that the root log contract is inherited. Do not use nested slots to restate the root.

## Validation

Validate each transformed file with the same language selection used to render it:

```bash
python3 <skill-dir>/scripts/validate_agents_structure.py \
  <path-to-AGENTS.md> \
  --mode root \
  --language typescript-javascript \
  --language python \
  --log-skill '$grais-ops'
```

Use `--mode nested` for a scoped child file. Validation fails when:

- fixed wording or spacing changes;
- an H2 is missing, added, renamed, duplicated, or reordered;
- a selected language block is missing, changed, duplicated, or out of order;
- an unselected canonical language block appears;
- the root log contract does not name the exact `--log-skill`, or does not state `No designated log skill was verified.` when `--log-skill none` is used;
- a repository-derived slot is empty; or
- a template placeholder remains; or
- `$agentsmd` is required without a repository-owned skill or validator.

Do not weaken the validator to accept a hand-edited variation. Change the canonical asset only when the user explicitly changes the global methodology.

The validator proves structure, fixed text, selected blocks, and the portable `$agentsmd` boundary. It cannot prove that language selection, ownership maps, security prohibitions, commands, or strong evidence claims are semantically correct. Run `scripts/audit_agents_delta.py`, reconcile its review queue, and verify those claims against owning sources before declaring alignment.
