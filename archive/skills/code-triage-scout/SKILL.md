---
name: code-triage-scout
description: Read-only triage for bugs, regressions, risky diffs, failing tests, code smells, duplication, races, and structural debt. Seed from pointed paths or branch changes, inspect connected code, and return evidence-ranked ownership, blast radius, verification, and next actions.
---

# Code Triage Scout

Use this skill to decide what is real, how severe it is, where it is owned, what is connected, and what should happen next. Default to read-only; edit only when the user explicitly asks for a fix.

## Modes

- `Behavior triage` (default): bugs, incidents, regressions, flaky behavior, suspicious diffs, failing tests, and release risk.
- `Structural audit`: messy or poorly factored code, low cohesion, high coupling, weak boundaries, dead code, duplication, concurrency hazards, or architectural debt. Read [references/structural-mode.md](references/structural-mode.md) completely before this mode.
- `Fix follow-through`: after evidence identifies an owner boundary and the user authorizes implementation.

## Source Map First

Establish information access before conclusions:

- Repo and nested instructions, relevant project docs, and ownership files.
- `git status --short --branch`; pointed paths or the best-base branch diff.
- Runtime entrypoints: routes, jobs, CLI, components, services, config, migrations, and stores.
- Nearest tests, fixtures, mocks, logs/repro evidence, and repo-native verification commands.
- Exclude vendor, generated, and build outputs unless explicitly in scope.

## Inventory

Run the bundled helper before a non-trivial audit:

```bash
python3 "$HOME/.codex/skills/code-triage-scout/scripts/triage_inventory.py" --root .
```

For pointed targets:

```bash
python3 "$HOME/.codex/skills/code-triage-scout/scripts/triage_inventory.py" --root . --paths path/to/file.ts path/to/folder
```

Treat helper output as a checklist, never proof. Use targeted `rg` for unresolved symbols and open the code bodies yourself.

## Connected-Code Boundary

1. Inspect every function, class, method, and top-level side effect in each seed file.
2. Follow direct local imports/exports and inbound callers/importers far enough to establish ownership and blast radius.
3. Inspect connected tests, fixtures, config, routes, jobs, migrations, package scripts, and data boundaries.
4. Check duplicate bodies/side-effect sequences and shared-state, async, job, storage, and non-atomic write paths.
5. Continue one extra hop only when first-hop code delegates relevant behavior; record every cutoff.
6. Separate direct facts from hypotheses. Do not claim completeness or severity without inspected evidence.

## Parallel Inspection

For non-trivial scope, use distinct bounded sub-agents when available; the lead owns the source map, inventory, synthesis, and verification plan.

- Evidence: symptom, logs/repro, failing tests, and direct path.
- Blast radius/ownership: callers, contracts, runtime boundaries, and affected users/jobs.
- Regression: branch changes, tests, fixtures, mocks, and historical compatibility paths.
- Duplicate/race: repeated implementations, state transitions, and possible timing interleavings.

Each finding must include severity, confidence, `file:line`, direct evidence, owner boundary, blast radius, smallest verification step, and next action. If a slice fails, inspect it locally or list it as a cutoff.

## Classification

Labels: `Confirmed bug`, `Likely bug`, `Regression risk`, `Flaky or timing risk`, `Duplicate implementation`, `Ownership mismatch`, `Missing test coverage`, `Blocked by evidence`, or `Noise`. Structural mode adds the labels in its reference.

- `P0`: active production/data/security outage or corruption.
- `P1`: high-impact user break, release blocker, or likely data loss.
- `P2`: meaningful regression/structural risk or costly brittleness.
- `P3`: low-risk debt or hygiene.
- Confidence: `High` for direct proof, `Medium` with one missing proof step, `Low` for a hypothesis.

## Output Contract

Return findings first, ordered by severity and confidence:

```markdown
## Triage Verdict
- Status / highest severity / primary owner

## Connected Surface
- Seeds / imports / callers / tests / runtime / duplicates / races / cutoffs

## Findings
- [P1][High] Title
  Label / File / Evidence / Ownership / Blast radius / Verification / Next action

## Not Findings
- Inspected noise or expected behavior

## Verification Plan
1. Smallest local proof
2. Broader regression check only if needed
```

For an authorized fix, patch only the selected owner boundary, preserve unrelated work, and run the smallest relevant local checks.
