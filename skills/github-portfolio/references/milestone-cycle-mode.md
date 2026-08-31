---
name: github-milestone-cycle-ops
description: Plan current and next GitHub milestones across one parent project, reconcile issue and PR state, size cycle load, and produce approval-gated actions. Default to planning only; mutate GitHub only in a separate explicitly approved run.
---

# GitHub Milestone Cycle Ops

Use this skill for parent-project cycle planning across one or more repositories. It is a planning front door, not a product implementation workflow.

## Authority and mode

1. Read the current repo instructions and `/Users/mathiasasberg/Projects/satcom/operator/RUNBOOK.md` plus `operator/AGENTS.md` when Satcom is available.
2. Resolve the parent project from `projects/<slug>/PROJECT.md`; plan child repositories together unless a child has an explicit independent charter.
3. Read current priority sync and portfolio-control artifacts before ranking work.
4. Treat live GitHub issue, PR, milestone, and board state as execution truth.
5. Lock the default run to `planning_only`:
   - no product-code edits, builds, tests, dependency changes, commits, or implementation PRs
   - no GitHub milestone, issue, label, comment, or board mutation
   - only provenance-gated local cycle-report writes are allowed

If priority sync is older than seven days, GitHub/board evidence is stale, or the parent scope cannot be resolved, stay conservative and report the missing refresh instead of publishing a fresh-looking plan.

## Command guards

- Bind every `gh` command explicitly to `owner/repo`; never rely on ambient cwd in a multi-repo pass.
- The installed CLI has no supported `gh milestone` command. Use quoted `gh api` patterns from `references/github-commands.md`.
- Quote endpoints containing `?`, `&`, brackets, parentheses, wildcards, or spaces.
- Never close an issue from title similarity or inference. Require explicit merged-PR or issue-timeline evidence.

## Workflow

1. **Resolve scope and priorities**
   - Load the latest priority sync, active parent `PROJECT.md`, current portfolio-control output, and live GitHub state.
   - Capture the top outcomes, constraints, execution overrides, and stale-source blockers.
2. **Reconcile execution state**
   - Map open issues to open and merged PRs.
   - Classify each candidate as resolved by explicit PR evidence, partially covered, unlinked progress, or no evidence.
   - Propose alignment actions; do not apply them in the planning run.
3. **Shape current and next milestones**
   - Use one milestone name and date across repositories in the parent project.
   - Define outcome-based done criteria and clear dependencies.
   - Keep only current and next horizons visible.
4. **Check issue readiness**
   - Require a problem, testable acceptance criteria, non-goals, dependencies, effort/impact hints, and owner mode.
   - Route unclear work to proposed `Needs-Spec`; do not load vague work into the active cycle.
5. **Size the cycle**
   - Plan 70-85% of realistic capacity and reserve 15-30% slack.
   - Bias toward core value delivery, then enabling work, then optional bets. Use `references/cycle-load-model.md` for detail.
6. **Produce the approval batch**
   - List exact milestone, issue, label, comment, closure, and board mutations with full links and rationale.
   - Keep proposed mutations separate from observations and recommendations.
7. **Write the cycle report**
   - Follow `references/satcom-writeback.md`.
   - The parent run owns the write; subagents are analysis-only.

## Output contract

Return:

- sources and freshness
- parent scope and repositories
- current and next milestone with done criteria
- issue/PR reconciliation results
- capacity, planned load, and slack
- AI-ready queue and specification gaps
- exact proposed GitHub mutations
- risks and blocked decisions
- approval contract
- one `Next Step (Do This Now)` containing action, why now, target link, 3-6 checks, done-when, owner mode, ETA, and fallback

Every issue, PR, milestone, board, and repo reference must be a full link. Explain each recommended task in plain language.

## Approved mutation run

Only apply GitHub planning changes when the user separately approves the exact project, target links, mutations, owner mode, reason, and fallback. Re-read live state immediately before writing, apply only the approved batch, and report any drift instead of widening scope.

## References

- `references/satcom-writeback.md` - canonical report path and provenance contract
- `references/github-commands.md` - deterministic GitHub reads and writes
- `references/issue-spec.md` - AI-ready issue contract
- `references/cycle-load-model.md` - capacity model
- `references/milestone-patterns.md` - naming and done criteria
- `references/priority-sync-template.md` - priority intake shape
