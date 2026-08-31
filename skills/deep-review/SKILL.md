---
name: deep-review
description: Findings-first code and architecture review with general, branch-readiness, strict-maintainability, triage, refactor, closeout, and feedback-verification modes. Use for code review, risky-diff triage, maintainability audits, refactor review, or local branch readiness. Use github-review when the outcome is primarily GitHub PR threads or CI state.
---

# Deep Review

## Purpose

Run a read-only, findings-first review for bug risk, regressions, brittle patches, architectural drag, overengineering, and missed simplification. Use parallel sub-agents when the surface partitions cleanly, then verify every surviving finding against the source.

Stay read-only unless the user explicitly asks for fixes.

## Modes

Choose one primary mode and state it:

- **General audit:** review a subsystem, codebase, PR, or supplied diff for correctness and design risk.
- **Branch readiness:** compare the current branch with its real base and decide whether it is ready to ship.
- **Strict maintainability:** apply an unusually demanding structural bar, including code-judo simplification, ownership, file growth, branching, abstraction, and type-contract quality.
- **Feedback verification:** use a fresh pass to decide whether earlier findings were actually fixed and whether the fixes introduced regressions.

Combine Branch readiness and Strict maintainability when the user asks for a harsh review of current changes. Do not make strict tone a separate skill.

Load a focused legacy mode only when it is central to the request:

- Read [triage-mode.md](references/triage-mode.md) for bounded read-only bug or race triage.
- Read [refactor-mode.md](references/refactor-mode.md) for structural refactoring thresholds.
- Read [closeout-mode.md](references/closeout-mode.md) for branch-versus-main closeout checks.

## Common Workflow

1. Read the relevant `AGENTS.md`, subtree guidance, repository docs, and user criteria.
2. Establish the exact review surface and authority sources.
3. Map changed or risky areas locally before delegating.
4. Split broad surfaces into 2-4 read-only subsystem audits when this improves coverage.
5. Keep the riskiest path local; do not wait idly for sub-agents.
6. Consolidate overlapping claims and reopen the code to verify exact lines.
7. Drop speculative findings and run the smallest relevant checks.
8. Report findings first, ordered by severity and confidence.

Good subsystem splits include runtime/data flow, UI/rendering/accessibility, platform integration, tests/contracts/docs, and operational tooling. Each sub-agent should return prioritized findings with concrete file references and rationale, not a general summary.

## Branch Readiness Mode

Identify the current branch, dirty state, base ref, merge base, and changed files. Use repository-appropriate variants of:

```bash
git status --short --branch
git merge-base HEAD origin/main
git diff --stat <base>...HEAD
git diff --name-status <base>...HEAD
git diff <base>...HEAD
```

If `origin/main` is not the correct base, infer the real base and state it. Read complete changed source files plus adjacent tests, contracts, and docs when the diff alone hides context.

Check for:

- behavioral regressions and broken contracts
- missing tests or documentation for changed behavior
- partial migrations and stale compatibility paths
- framework, platform, or repository-native APIs replaced by bespoke glue
- dirty-tree interactions or generated artifacts that affect ship readiness
- validation gaps between local evidence and CI/runtime truth

Consult current official documentation when a finding depends on framework, platform, SDK, or library behavior. Recommend the native documented path only when the source supports it.

Branch-readiness output must also include `Better Direction`, `Docs Checked`, `Validation`, `Residual Risk`, and `Sub-Agent Coverage`.

## Strict Maintainability Mode

Judge whether the change makes the codebase smaller, clearer, more direct, and easier to reason about—not merely whether it works.

Ask for every meaningful change:

- Can a model or ownership change make branches disappear?
- Is the logic in the canonical layer and file?
- Does an abstraction remove concepts, or only add indirection?
- Are flags, nullable modes, casts, fallbacks, timers, or wrappers hiding a missing invariant?
- Did the change delete the old path, or layer a new path on top?
- Can related state changes be atomic and independent work remain simple?

Flag aggressively when evidence supports it:

- incidental complexity preserved despite a simpler restructuring
- god-components, god-hooks, god-classes, or oversized orchestration files
- a changed file crossing 1,000 lines without a compelling ownership reason
- feature-specific logic leaking into shared or lower-level paths
- repeated conditionals exposing a missing model, policy, state machine, or dispatcher
- duplicate state owners, migration scaffolding, compatibility shims, or watchdog layers in hot paths
- broad DOM or query fallbacks that can silently select the wrong target
- thin wrappers, casts, or generic handlers that obscure a simple contract
- higher-layer patches that massage bad state instead of fixing its producer or boundary

The 1,000-line threshold is a high-signal decomposition check, not an automatic finding. Verify whether the branch caused the crossing and whether a cohesive split exists.

Prefer remedies that delete behavior, state, branches, layers, or special cases without losing capability. Recommend focused modules, pure helpers, typed dispatchers, policy objects, or state machines only when they reduce concepts and clarify ownership.

Be direct and demanding without being rude. Do not fill a strict review with cosmetic nits when structural problems exist.

## Root-Cause Standard

Prefer fixing the source of truth over manipulating bad data higher up. Reject symptom patches unless the lower layer cannot change, compatibility requires the transformation, or the transformation belongs at an explicit boundary.

Necessary complexity can be justified by extension lifecycles, hostile host DOMs, backward compatibility, or platform constraints. Still ask whether ownership is explicit and the obsolete path was removed.

## Feedback Verification Mode

Use a fresh reviewer when possible. Give it the updated artifact and verification objective, not the earlier conclusion.

Check:

- whether the claimed fix is present
- whether it addresses the root cause rather than the symptom
- whether complexity moved elsewhere
- whether new regressions appeared
- whether required tests, contracts, or docs remain missing

Cross-check the fresh pass locally. Do not let the original diagnosis bias unsupported findings.

## Severity and Evidence

- `P1`: likely correctness failure, architectural drag, or expensive future-change hazard
- `P2`: meaningful maintainability or complexity problem with real drift risk
- `P3`: localized cleanup with concrete value

Every finding needs:

- short title and severity
- absolute file reference
- issue and impact
- root cause
- better direction
- verification evidence

Merge observations that share one root cause. Downgrade or delete claims that do not survive direct verification.

## Output Contract

Lead with findings. Then list open questions or assumptions, validation performed, systemic patterns, and residual risk.

If no finding survives verification, say so explicitly and list remaining test, documentation, runtime, or coverage gaps. Never invent weak findings to make the review look substantial.

## Delegation Guardrails

- Split by subsystem or risk, never arbitrary file count.
- Keep sub-agents read-only unless fixes were explicitly requested and write ownership is disjoint.
- Do not merely relay sub-agent output.
- Use at least one fresh pass for consequential feedback verification when a slot is available.
- Prefer a few strong, source-backed findings over many weak ones.
