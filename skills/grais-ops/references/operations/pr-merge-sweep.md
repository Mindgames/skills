# Multi-Repository PR Sweep

Load this reference when an ask spans multiple Grais pull requests or repos.
Use focused GitHub workflows only after the queue has been narrowed.

## Authority surfaces

For every PR, refresh:

- live draft/review/merge state, labels, issue links, base/head refs, head SHA,
  required checks, and unresolved review threads;
- branch protection and strict up-to-date requirements;
- local branch/status and origin/main relationship without disturbing dirty
  worktrees;
- failing workflow logs and the exact remote head/runtime under evaluation; and
- product impact: user-facing, launch-blocking, documentation, dependency,
  manual/no-auto, stale, superseded, or conflicted.

## Sweep sequence

1. Declare whether the run is ranking-only, repair, merge, or mixed.
2. Build a cross-repo matrix before mutating anything.
3. Rank product activation, checkout, onboarding, and runtime work ahead of
   easy documentation hygiene, except where a low-risk merge unblocks the queue.
4. For behind branches, prefer the normal update-branch path and recheck CI.
5. For conflicts, inspect merge-tree/file evidence before editing.
6. For CI drift, reproduce on the exact PR head with the matching CI runtime.
7. Before every merge, refresh required checks, reviews, threads, draft state,
   protection, and merge state again.

When GitHub appears stale, compare the PR API head, remote branch SHA, and pull
ref before calling it a conflict. Any metadata refresh workaround needs
approval and fresh verification.

Preserve dirty worktrees. Branch updates, pushes, merges, closures, and local
main sync require explicit scope. Report the matrix, exact merge order, human
decisions, repairs, validation, and residual deployment/live-QA risk.
