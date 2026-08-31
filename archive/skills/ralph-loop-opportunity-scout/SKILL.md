---
name: ralph-loop-opportunity-scout
description: Identify where Ralph Loop and autoresearch-style constrained optimization should be applied in your stack. Use when scouting implementation opportunities, scoring closed-loop candidates, defining fixed harness + bounded mutation surfaces + keep/revert criteria, and producing approval-gated pilot recommendations before any execution.
---

# Ralph Loop Opportunity Scout

Use this skill to find the highest-value places to apply Ralph/autoresearch loops in product and ops systems without drifting into autonomy theater.

## Quick Start
1. Resolve target workspace root from current context (`pwd`, git root, or explicit user-provided path).
2. Read:
- `references/ralph-autoresearch-theory.md`
- `references/opportunity-scorecard-template.md`
3. Load theory/evidence sources available in the target stack:
- `research/autoresearch/*` if present
- architecture docs, runbooks, and ADRs
- eval specs, trace schemas, and regression harness docs
4. Load only needed stack evidence:
- active project planning docs
- task/backlog artifacts
- recent ops notes and incident/reliability artifacts
- target repo issues/PRs when required
5. Produce ranked opportunities and one approval-gated next pilot.

## Theory Anchor
Treat Ralph/autoresearch as constrained optimization, not open-ended autonomy.

Required invariants:
- fixed harness
- bounded mutation surface
- explicit reward metric
- external stop condition
- keep/revert rule
- iteration and cost caps
- provenance per run

If any invariant is missing, classify as `not-ready` or `needs-instrumentation`.

## Workflow
1. Build candidate list
- Find repeated workflows where output quality matters and outcomes are measurable.
- Prefer surfaces with existing traces, event logs, or deterministic tests.

2. Run Ralph-fit gate (all required)
- `surface_isolated`: mutable scope can be tightly bounded.
- `harness_stable`: evaluator can remain fixed during pilot.
- `signal_reliable`: feedback metric is objective enough to drive keep/revert.
- `stop_external`: pass/fail is verified outside the worker model.
- `budget_enforced`: iteration/time/token caps are enforceable.
- `rollback_defined`: safe revert path is explicit.

3. Run practicality gate
- Pilot can start in <= 2 weeks.
- Touches <= 3 repos/systems unless explicitly approved.
- Baseline metric exists or can be instrumented quickly.
- Safety/privacy/compliance boundaries are explicit.

4. Score opportunities
- Use `references/opportunity-scorecard-template.md`.
- Score each candidate 0-5 on:
  - impact
  - signal quality
  - harness readiness
  - mutation isolation
  - safety controllability
  - delivery speed
  - evidence strength
  - dependency debt (inverse)
- Rank by weighted score, then by readiness.

5. Design pilot contract for top candidates
- Define:
  - mutable surface
  - frozen harness
  - reward metric
  - stop rule
  - keep/revert rule
  - cap values
  - guardrails
  - rollback trigger

6. Produce approval-gated recommendation
- Include mandatory approval contract fields:
  - `project`
  - `target links`
  - `planned mutations`
  - `owner mode`
  - `why now`
  - `fallback`
- End with one unambiguous `Next Step (Do This Now)`.

## Hard Rules
- Keep this planning-first by default. Do not mutate code, issues, PRs, milestones, labels, or boards without explicit approval.
- Do not mark anything as Ralph-ready when the stop condition is model self-grading.
- Do not accept vague rewards such as "looks better"; require measurable outcome or deterministic rubric.
- Prefer one small pilot with high observability over broad multi-surface rollout.
- Challenge proposals that optimize elegance instead of learning velocity.

## Output Contract
Return sections in this order:
1. `Loop Opportunity Verdict`
2. `Ranked Opportunities`
3. `Top Pilot Contract`
4. `Approval Contract`
5. `Next Step (Do This Now)`

`Ranked Opportunities` must include per candidate:
- id
- loop type
- target surface(s)
- reward signal
- weighted score
- readiness status (`ready`, `needs-instrumentation`, `blocked`)
- key blocker

## Resources
- `references/ralph-autoresearch-theory.md`
- `references/opportunity-scorecard-template.md`
- `research/autoresearch/LLM_Continuous_Improvement_Patterns.md` when present
- `research/autoresearch/CIP_Evaluator_Prompt_System.md` when present
- project-specific opportunity maps, audit reports, and telemetry docs
