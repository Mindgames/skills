---
name: issue-execution-gate
description: "Read-first audit of an issue, task, or proposed implementation to decide go, no-go, stale, done, blocked, or bundle. Use when asked whether work is still valid, sufficiently specified, worth doing, or ready for implementation. If the result is go, create or update a concrete implementation plan."
---

# Issue Execution Gate

## Overview

Use this skill to turn ambiguous issue intent into one of three outcomes: stop, reshape, or move forward with a plan.

Keep the first pass read-only. Create or update an implementation plan only after the issue survives legitimacy, stale-work, and bundling checks.

For a rough or deeply ambiguous issue, read
[deep-audit-mode.md](references/deep-audit-mode.md). It is a focused mode of
this gate, not a separate workflow.

## Boundaries

Use this skill when the center of gravity is:
- deciding whether an existing issue should still be implemented
- checking whether a task is stale, already done, blocked, or under-scoped
- deciding whether nearby issues should be bundled or split
- producing a concrete implementation plan for work that survives the gate

Do not use this skill as a generic code review skill.

Do not use this skill to publish a brand-new issue unless the user explicitly
wants issue creation. Use the deep-audit mode to shape rough intent, then hand
publication to `$github-issue`.

If the user already has code or a patch and wants review, prefer `$deep-review`. Use this skill only when the review needs to answer whether the underlying issue should proceed and how it should be planned.

## Tool Order

Prefer tools in this order:

1. Local repo guidance, issue artifacts, and adjacent docs
2. Native GitHub issue or PR context when relevant
3. Bounded sub-agent audits for codepath, stale-work, and bundling checks
4. Local synthesis and direct verification
5. `$implementation-plan` when the final decision is go
6. `$deep-review` only if implementation already exists or the user explicitly wants execution critique

## Non-Negotiable Rules

- Read local `AGENTS.md` first.
- Do not start coding just because the issue exists.
- Treat "should we still do this?" as a real gate, not a formality.
- Use sub-agents for first-pass evidence gathering when there are multiple relevant surfaces.
- Keep final legitimacy, bundling, and go/no-go decisions in the main thread.
- If the issue is stale, superseded, already done, too vague, or blocked by a known dependency, say so directly.
- If the issue should move forward, do not end on a summary alone; create or update the implementation plan before closing the skill unless the user explicitly asked for analysis only.
- Before any mutation starts, show the approval contract:
  - `project`
  - `target links`
  - `planned mutations`
  - `owner mode`
  - `why now`
  - `fallback`

## Workflow

### 1. Resolve The Target

- Determine whether the input is an existing issue, a task brief, or an implementation that claims to satisfy an issue.
- Resolve the repo or parent project.
- Read local `AGENTS.md` and any repo-local guidance it points to.

### 2. Rebuild Current Truth

- Read the issue body, comments, linked docs, linked PRs, and recent repo artifacts.
- Inspect the current code paths, tests, and nearby backlog items.
- Search for evidence that the work was already done, superseded, intentionally deferred, or blocked.

### 3. Audit Legitimacy

Ask these questions before any planning:

- Is the problem still real?
- Is the issue still aligned with current architecture and product direction?
- Was the work already completed under a different issue or PR?
- Is the issue blocked by a dependency the user already marked as slow or waiting?
- Is the issue executable as written, or does it need reshaping first?

Load [references/decision-matrix.md](references/decision-matrix.md) when the verdict is not obvious.

### 4. Run Bounded Sub-Agent Passes

Use 2-4 meaningful slices when there is parallel work. Good splits are:

- codepath and ownership map
- stale-work, duplicate, or already-done verification
- adjacent issue bundling and dependency analysis
- implementation risk and test-surface scan

Load [references/subagent-prompt-pack.md](references/subagent-prompt-pack.md) for prompt shapes.

Sub-agents should gather evidence, not make the final decision.

### 5. Decide The Path

Choose one explicit verdict:

- `GO`
- `GO, BUT RESHAPE`
- `NOT NOW`
- `NO-GO`

Use this bias:

- `GO`: still real, well-scoped enough, worth doing now
- `GO, BUT RESHAPE`: should move forward, but needs bundling, splitting, or rewritten scope first
- `NOT NOW`: real work, but timing is wrong because of dependencies, priority, or missing inputs
- `NO-GO`: stale, already solved, redundant, or no longer worth implementing

On `GO`, the work may hand to `$self-prompting-multi-agent-goal`, using its optional Verified mode when an independent exit gate is warranted. This skill remains the entry gate; the goal loop supplies the execution and evidence-backed closeout.

### 6. Decide Bundling

Only bundle issues when they share the same root cause, contract boundary, rollout surface, or validation path.

Keep issues separate when different repos, owners, rollout timing, or acceptance surfaces are involved. Do not bundle just because multiple items touch the same files.

If the user asked for bundling exploration, make that a first-class output instead of a side note.

### 7. Create Or Update The Plan

If the verdict is `GO` or `GO, BUT RESHAPE`, create or update a concrete implementation plan before ending.

Use `$implementation-plan` and follow repo-local conventions for plan location. If the repo has no stronger rule, use that skill's default path.

The plan should cover:

- scope and non-goals
- affected surfaces
- staging
- validation
- dependencies
- fallback or rollback notes

Do not finish with "ready to implement" unless the plan exists on disk or the user explicitly asked for analysis only.

### 8. Run Critic Passes When Execution Exists Or Is Approved

If the user explicitly wants implementation work in the same run, or if an implementation already exists and needs pressure-testing, run a fresh critic swarm before ending:

- use fresh sub-agents that did not inherit your conclusion unless required
- ask for prioritized risks, regressions, missing tests, and complexity drift
- verify the strongest claims locally before reporting them

Use `$deep-review` patterns for the critic pass.

## Output Contract

Default output order:

1. `Current understanding`
2. `Legitimacy verdict`
3. `Evidence`
4. `Bundling recommendation`
5. `Risks and unknowns`
6. `Approval contract` when mutation is needed
7. `Implementation plan path and summary` when the verdict is go
8. `Next step`

## Failure Modes

- Do not confuse backlog age with lack of legitimacy.
- Do not plan work that is already merged or made irrelevant.
- Do not bundle issues just because they share a folder.
- Do not let sub-agents make the final call for you.
- Do not skip the plan on a go decision.
- Do not ask the user to restate facts before searching repo artifacts, issue history, and adjacent docs.
