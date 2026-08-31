# Workflow Matrix

Use this reference only when the situation is branchy enough that the main skill body is not precise enough.

## Issue State

| Situation | Action |
|---|---|
| Issue provided and still actionable | Inspect it, confirm target repo, continue to branching |
| Issue provided but stale, duplicate, or already solved | Surface the evidence, recommend reuse or closure path, ask before mutating |
| No issue provided | Draft issue from request and repo context, show approval contract, create issue, then branch |

## Worktree State

| Situation | Action |
|---|---|
| Clean tree before sync or branch switch | Proceed |
| Dirty tree before sync, base-branch switch, or post-merge cleanup | Stop and ask |
| Dirty tree only because of current intended implementation edits | Stay on branch and continue without syncing away from that work |

## File Scope Before Commit Or Push

| Situation | Action |
|---|---|
| Only intended files are changed | Confirm scope and proceed with verification, commit, push, and PR |
| Extra unrelated files are changed | Stop and ask the user what to do |
| Intended scope is unclear | Show the changed-file list and ask for explicit staging scope |

## GitHub Capability Choice

| Situation | Action |
|---|---|
| Native GitHub functions cover the read need | Use native GitHub functions first |
| Need to create issue, create PR body file, or resolve review thread | Use the relevant skill and `gh` only for the missing mutation path |
| Native path and `gh` both fail | Report the concrete failure and stop instead of improvising a weaker path |

## PR State

| Situation | Action |
|---|---|
| Checks passing, no actionable threads, no requested changes | Report merge-ready and wait for merge confirmation |
| Failing CI or checks | Run `github-pull-request-review-resolve`, reproduce locally when possible, push fix |
| Actionable review comments or requested changes | Run `github-pull-request-review-resolve`, reply with evidence, resolve only after fixes land |
| Waiting only on human review or approval | Report exact blocker and wait |

## Post-Merge Cleanup

| Situation | Action |
|---|---|
| User confirmed merge and tree is clean | Switch to `main` and `git pull --ff-only origin main` |
| User did not confirm merge yet | Do not assume merge happened |
| Merge confirmed but tree is dirty | Stop and ask before checkout or pull |
| Merge confirmed and local branch cleanup was not explicitly requested | Do not delete the branch or prune refs |
| Merge confirmed but `origin main` pull fails | Report the exact pull failure and stop |
