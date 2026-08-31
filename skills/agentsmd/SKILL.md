---
name: agentsmd
description: Audit, create, or rewrite AGENTS.md for one repository or an operations-rooted workspace of sibling Git repositories. Use when modernizing or standardizing agent instructions with verified repository maps, repository-specific ownership, managed worktree task dispatch, holistic subagent review, semantic de-duplication, and deterministic validation; do not use for ordinary implementation work that only reads AGENTS.md.
metadata:
  short-description: Align AGENTS.md from verified repository evidence
  version: 2.2.0
---

# AGENTSMD 2.2

Create a scoped, executable, portable repository contract. Fixed methodology and language text must remain identical across repositories. Repository topology, commands, ownership, compatibility, and authority rules must come from the repository itself. Structural validation is necessary but does not replace semantic claim verification.

A single invocation may coordinate instruction work across an operations repository and explicitly identified sibling Git repositories. The operations repository is the coordination entrypoint, not an instruction ancestor. Treat every sibling as a separate repository authority and validation unit. In the operations-rooted workflow, keep the user-started task in the operations worktree, give each sibling write set to a separate visible Codex task in that repository's managed worktree, and reserve ordinary subagents for the final read-only whole-workspace review.

## Mutation and authority boundary

- Audit and reporting requests are read-only. Edit only when the user asks to create, transform, modernize, standardize, or update AGENTS.md.
- Limit mutations to the applicable `AGENTS.md` and `AGENTS.override.md` files. Do not edit product code, CI, tool configuration, dependencies, or documentation merely to make an instruction true.
- Preserve valid safety, authorization, ownership, release, environment, and dirty-work constraints. Do not weaken them for consistency.
- Never invent commands, paths, supported compatibility promises, runtime evidence, or test requirements.
- Treat this global skill and its validator as authoring tools, not target-repository dependencies. Do not require `$agentsmd`, a personal global skill path, or another unavailable helper inside generated repository instructions unless the repository itself owns and exposes that dependency.
- Stop with no mutation when there is no meaningful durable instruction delta.

## Map the repository or sibling workspace and revalidate every claim

When the user invokes this skill from an operations or control repository and asks it to align sibling repositories, read [references/sibling-repository-workspaces.md](references/sibling-repository-workspaces.md) before inventory, task creation, or mutation. Resolve the exact target Git roots from the user's scope or one verified canonical sibling list in the operations guide. Do not infer targets from adjacent directories, worktrees, archives, or conflicting workspace lists. Run the inventory and evidence workflow separately for every resolved Git root. Do not use an ordinary subagent as the write owner for a sibling repository; a subagent spawn does not establish the required saved-project and managed-worktree boundary.

For every repository mode, read the applicable root and ancestor `AGENTS.md` and `AGENTS.override.md` files before running any repository command. Then run the instruction-only discovery, which enumerates names but does not read governed source or configuration content:

```bash
python3 <skill-dir>/scripts/inventory_repo.py \
  <repository-root> \
  --instructions-only \
  --format markdown
```

Read every discovered instruction file in hierarchy order before the full inventory. If discovery is truncated, do not run the full inventory until the instruction set is resolved by a narrower scope or a safely increased bound. If the scope later enters another instructed subtree, read its applicable instructions before inspecting or operating there.

After that instruction preflight, run the bounded read-only inventory for an unfamiliar repository:

```bash
python3 <skill-dir>/scripts/inventory_repo.py <repository-root> --format markdown
```

The helper prints bounded partial evidence and exits nonzero when either instruction discovery or the full inventory truncates. Do not ignore that status or claim complete coverage. Narrow the scope or safely increase the bound, then rerun before editing.

Then inspect the smallest owning sources needed to verify:

1. Reconcile the complete instruction hierarchy discovered during preflight and any additional instruction file introduced while the task was running.
2. Manifests, lockfiles, build wrappers, task runners, formatter, linter, type checker, test configuration, and CI workflows.
3. Contributor guidance, architecture references, public API or schema owners, migrations, documentation generators, and generated-file boundaries.
4. Available domain or repository skills, runbooks, wrappers, collectors, and sources that own logs or runtime evidence.
5. Maintained source languages in the requested scope. Ignore vendored, generated, built, cached, fixture-only, and incidental tooling files.

Do not infer a package manager or command from preference when a lockfile, wrapper, or CI invocation selects it.

Before editing, build a working evidence map for the complete applicable AGENTS.md hierarchy. Do not treat an AGENTS.md statement as evidence for itself. Extract and verify every factual or operational statement about:

- repository paths, ownership, architecture, entrypoints, and sources of truth;
- languages, framework or runtime versions, package managers, and dependency boundaries;
- setup, development, build, format, lint, type-check, test, documentation, migration, and release commands;
- working directories, prerequisites, environment variables, ports, services, profiles, generated files, and runtime behavior; and
- compatibility, security, deployment, Git, and external-mutation authority.

Resolve each statement against its current owning source and classify it as `verified`, `stale`, `unsupported`, or `access gap`. Keep verified statements. Correct or remove stale statements. Remove unsupported claims unless the file must explicitly prohibit them. Report an access gap instead of preserving an unverified claim.

Before drafting a replacement, create a semantic-preservation ledger for every existing prohibition, exclusive owner, authority gate, compatibility promise, and evidence claim. Each item needs an owning source, current status, and explicit final disposition. A full rewrite must not silently drop a valid `never`, `do not`, `must`, `only`, security boundary, identity restriction, or destructive-action gate merely because the new template phrases nearby concepts differently. Run `scripts/audit_agents_delta.py` before handoff to surface exact removed constraints and strong claims for manual reconciliation.

For every high-risk or cross-boundary workflow, trace the current path from entrypoint through validation and policy, durable state, scheduler or dispatcher, adapter or transport, external side effect, and reconciliation, retry, replay, or deletion. Name focused bridge, scheduler, and authority modules when current callers rely on them. Do not collapse a real owner into a nearby central entrypoint or omit it because it is small.

For commands, verify the exact wrapper, working directory, arguments, prerequisites, and material side effects. Use repository sources plus safe help, listing, dry-run, or focused execution when needed. Do not run expensive, destructive, externally billable, or unauthorized commands merely to validate prose. For runtime claims, distinguish source-verified design from current live behavior; code inspection alone does not prove runtime state.

## Read the relevant contract

- Read [references/openai-method.md](references/openai-method.md) for the OpenAI-derived design and review method.
- Read [references/agents-md-template.md](references/agents-md-template.md) before creating, rewriting, or claiming full alignment. It defines the exact root and nested section order, fixed versus repository-derived content, canonical language order, and validation contract.
- Read [references/sibling-repository-workspaces.md](references/sibling-repository-workspaces.md) for one operations-rooted run that dispatches independent sibling repositories to managed worktree tasks, avoids duplicated operations-owned guidance, delivers separate pull requests when authorized, and closes with holistic read-only subagent review.
- Read [references/log-observability.md](references/log-observability.md) when the repository has runtime behavior or log surfaces. It defines log-skill selection and the single task-scoped watcher lifecycle.
- Read [references/verification-and-docs.md](references/verification-and-docs.md) when writing repository commands, test gates, documentation rules, generated-artifact rules, CI evidence, or completion criteria.
- When the user requests current OpenAI parity, refresh only the official OpenAI sources listed in `openai-method.md`. If current access is unavailable, use the bundled synthesis and state its verification date.

## Select the transformation mode

- **Audit:** compare the existing hierarchy with the deterministic contract and report findings before a proposed replacement. Do not edit.
- **Full alignment:** use the root template for the repository root and the nested template only for subtrees with verified local differences.
- **Narrow instruction edit:** preserve the existing structure unless the user also asks for full alignment. Do not turn a local wording change into an unsolicited hierarchy rewrite.

For a sibling workspace, select the transformation mode independently for each Git root. One repository can require full alignment while another is a narrow edit or a verified no-op. Do not force identical changes across the workspace.

Do not create a nested file that merely repeats the root. Put cross-repository rules at the root and local language, ownership, command, generated-boundary, or safety differences in the nearest owning subtree.

## Apply the deterministic output contract

For full alignment, render the canonical scaffold before writing repository-derived content:

```bash
python3 <skill-dir>/scripts/render_agents_template.py \
  --mode root \
  --language <canonical-language-key> \
  --output <new-temporary-path>
```

Repeat `--language` for mixed-language scopes. The renderer inserts selected language blocks in canonical order and never overwrites an existing file.

Language selection is mandatory and evidence-based:

- If maintained JavaScript or TypeScript owns behavior in scope, select `typescript-javascript`. The entire `### TypeScript and JavaScript` block must appear exactly as stored in `assets/language-sections/typescript-javascript.md`.
- If maintained Python owns behavior in scope, select `python`. The entire `### Python` block must appear exactly as stored in `assets/language-sections/python.md`.
- Apply the same exact-block rule to every other selected language key listed by `render_agents_template.py --list-languages`.
- For mixed JavaScript/TypeScript and Python repositories, include both blocks exactly once, with TypeScript and JavaScript before Python.
- Put framework-specific and verified repository-specific additions only in the repository-derived coding subsection. Never edit a canonical block to make it local.

File counts identify candidates, not the final language set. Select a language when maintained code in that language is imported or executed by a supported runtime, build, deployment, migration, database, infrastructure, or operational path, or owns a durable contract. One small file can qualify when it controls a high-impact boundary. Do not select a language for examples, fixtures, generated output, optional personal utilities, or tooling that no supported path invokes. Record the exact owning files and caller, wrapper, workflow, or runbook that justify every selected language block.

Fill every remaining template slot from repository evidence. Do not add, remove, rename, merge, or reorder H2 sections. Do not paraphrase fixed text. Use H3 subsections inside the prescribed owner when more local structure is necessary.

The root log section is mandatory. Name the owning log skill by invocation name and keep operational detail in that skill or its maintained runbook. For Grais repositories, use `$grais-ops` as the log entry skill when it is available. The fixed baseline requires exactly one session-local, read-only recurring watcher for runtime-changing or runtime-diagnostic work; it reports semantic changes to the main agent and stops at handoff. It does not authorize scheduled automation, self-spawning successors, service mutation, browser control, deployment, or external writes.

The generated repository contract must remain executable without this personal global skill. Do not add `$agentsmd` to `Required Workflow Routing`, command ledgers, or mandatory change gates unless an exact repository-owned `agentsmd` skill or validator is committed and verified. The transformation agent still runs the global validator externally before handoff.

## Write repository-derived content

- Map each path to an owned responsibility and source of truth. Name the minimum sources an agent must read before changing that boundary.
- Verify ownership maps against current imports, callers, registered routes, task runners, deployment workflows, and durable-state access. Include focused schedulers, dispatchers, adapters, reconcilers, and authority bridges when they own a decision or side effect.
- Keep entrypoints focused on orchestration. Identify the modules that own validation, policy, state transitions, persistence, side effects, and public contracts.
- Replace vague wording such as “use best practices” or “test thoroughly” with a concrete decision rule, exact command, observable gate, or nothing.
- Record commands in a compact ledger with purpose, working directory, exact invocation, trigger, and material prerequisites or tracked-file effects. Prefer repository wrappers.
- Record the designated log skill, primary log sources, source-health proof, watcher scope, correlation identifiers, semantic-change reporting rule, bounded fallback, and closeout condition. Do not claim continuous coverage from a single read.
- Separate focused iteration checks from the broad post-review gate. Map gates to change classes instead of requiring every command for every edit.
- Identify authored documentation, generated outputs, release timing, and editorial, behavioral-content, and structural verification tiers.
- State the actual compatibility baseline, durable state, untrusted inputs, secrets owner, plan path, and Git or external-mutation authority. Report an access gap instead of guessing.
- Preserve verified negative contracts explicitly. Broad wording such as `stable IDs`, `supported data`, or `authorized payload` must not erase a narrower ban on identity, credentials, secrets, URLs, bytes, providers, or another protected category.
- Treat `immutable`, `idempotent`, `atomic`, `deterministic`, `read-only`, `exhaustive`, `exactly once`, `safe`, `complete`, and similar words as mechanism claims. Use them only when the owning implementation enforces the property; otherwise state the required caller behavior, limitation, or access gap.
- Preserve only rules that change a decision, identify ownership, establish authority, or define observable evidence. Remove stale, contradictory, duplicated, and unenforceable prose.

## Enforce scope discipline and complexity reset

The fixed template requires the narrowest supported behavior, one source of truth per concern, adaptation into existing pipelines before parallel paths, and validation before side effects.

A second related finding that would add another condition, state field, protocol hop, compatibility case, fallback, or test permutation is a mandatory design-reset signal. Stop patching, re-read the requirement, group findings by root cause, compare the complete diff with the real compatibility baseline, and replace branch-local machinery with a narrower design. Unreleased work is not a sunk cost.

Do not ban `if` statements. Use guard clauses for simple prerequisites, typed variants with exhaustive handling for closed alternatives, handler tables for stable dispatch, state machines or reducers for lifecycles, and linear result pipelines for ordered fallible work when those models reduce hidden state.

## Validate the result

Run the contract validator for every transformed file with the same mode and language selection used to render it:

```bash
python3 <skill-dir>/scripts/validate_agents_structure.py \
  <path-to-AGENTS.md> \
  --mode root \
  --language <canonical-language-key> \
  --log-skill '<exact-skill-invocation-or-none>'
```

Do not weaken the validator to accept hand-edited fixed text. Correct the file or, only when the user explicitly changes the global methodology, update the canonical assets and validator together.

For an existing Git-tracked instruction file, also run the semantic delta audit:

```bash
python3 <skill-dir>/scripts/audit_agents_delta.py <path-to-AGENTS.md>
```

The semantic audit is a review queue, not an automatic verdict. Reconcile every removed restrictive rule and verify every reported strong claim against its enforcing source. Structural success does not prove ownership completeness, security preservation, command portability, or runtime truth.

Before handoff:

1. Re-read the final instruction hierarchy from root through every changed subtree and resolve conflicts or duplicated rules.
2. Recheck every retained or added factual and operational statement against its owning source. Verify commands, paths, working directories, prerequisites, and side effects with safe help, listing, dry-run, or focused checks when useful.
3. Reconcile the semantic-preservation ledger and `audit_agents_delta.py` output. Confirm that every removed restriction has an explicit, evidence-backed disposition.
4. Run `git diff --check` in a Git repository.
5. Confirm each mandatory rule is portable, enforceable, observable, or tied to a concrete decision.
6. Confirm no non-instruction file changed and no placeholder remains.
7. Report alignment state, changed files, fixed language blocks selected with their ownership evidence, designated log skill, watcher contract, corrected or removed stale claims, command evidence, unresolved access gaps, risks, and remaining gates. Do not commit or push unless separately authorized.
8. For a sibling workspace, run one final ownership and redundancy review across all proposed files. Keep operations-owned orchestration and runtime detail in the operations repository; keep codebase-specific maps, commands, architecture, tests, documentation, compatibility, and completion gates in each owning repository.
9. For an operations-rooted managed-worktree run, wait for every repository task to reach its authorized terminal artifact: a verified pull request, a validated local-diff result, or a verified no-op. Then run the two independent read-only whole-workspace reviewers defined in the sibling-workspace reference. Route fixes back to the owning repository tasks and obtain final reviewer confirmation before handoff.

## Output standard

Lead with `aligned`, `partially aligned`, or `blocked`. For an audit, give findings before a proposed replacement. For an edit, summarize the instruction architecture and evidence; do not paste the complete AGENTS.md unless requested. For a sibling workspace, report a separate result for every resolved Git root, including explicit no-op results, and provide every created pull request as a clickable link.
