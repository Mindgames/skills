# Decision Matrix

Use this file when the issue is ambiguous, contested, or partially stale.

## Verdict Tests

Choose `GO` when all of these are mostly true:

- the problem still exists
- the target behavior is still desired
- the issue maps to current architecture
- the work is not already delivered elsewhere
- the issue is specific enough to plan

Choose `GO, BUT RESHAPE` when the work is still valid but one of these is true:

- the scope hides multiple deliverables
- the issue should be bundled with one or more adjacent issues
- the issue title or acceptance criteria point at the wrong boundary
- the real task is a split of correctness work and cleanup work

Choose `NOT NOW` when the work is real but timing is wrong:

- blocked by a known dependency
- priority is clearly lower than milestone-critical work
- missing product or architecture input prevents a safe plan
- the user already said the blocker will take time

Choose `NO-GO` when one or more of these are true:

- already merged or otherwise completed
- superseded by another issue, PR, or design shift
- no longer valuable enough to justify the churn
- not reproducible and lacks evidence
- too vague to be executable and no better scoped version survives review

## Bundling Rules

Bundle issues when:

- they share the same root cause
- they need the same rollout and validation path
- separate execution would duplicate testing or churn the same contract

Keep separate when:

- different repos or owners are involved
- one item is optional cleanup
- the work can land independently with lower risk
- acceptance criteria differ materially

## Plan Gate

Create or update the implementation plan only after the verdict is `GO` or `GO, BUT RESHAPE`.

For `NOT NOW` and `NO-GO`, stop at the recommendation unless the user explicitly asks for a salvage or rewrite plan.
