---
name: wrap
description: End-to-end GitHub delivery wrapper that chains commit/push, PR creation, PR review and CI stabilization, merge when clear, local switch to main, and github-sync. Use when the user asks to wrap up, ship, commit and push, open a PR, clear review feedback/checks, merge once clear, then return the local repo to main and sync it.
---

# Wrap

## Overview

Run the full delivery closeout in one disciplined loop:

1. `$github-commit-push`
2. `$github-pull-request`
3. `$github-pull-request-review-resolve`
4. merge only after the PR is genuinely clear
5. switch the local checkout to `main` or the PR base branch
6. `$github-sync`

Treat invocation of `$wrap` as explicit user permission to merge the PR handled by this run, but only after review threads and required checks are clean.

## Required Child Skills

Open and follow these skills in order, using the active session skill paths first:

- `$github-commit-push`: `/Users/mathiasasberg/.codex/skills/private/github-commit-push/SKILL.md`
- `$github-pull-request`: `/Users/mathiasasberg/.agents/skills/github-pull-request/SKILL.md`
- `$github-pull-request-review-resolve`: `/Users/mathiasasberg/.codex/skills/public/github-pull-request-review-resolve/SKILL.md`
- `$github-sync`: `/Users/mathiasasberg/.codex/skills/public/github-sync/SKILL.md`

If any child skill is unavailable, stop and report the missing path before approximating the workflow.

## Data Sources To Establish

Before mutating anything, identify and read or track the relevant sources for this repo:

- repository instructions: top-level `AGENTS.md` plus any local overrides it points to
- current git state: branch, status, upstream, staged and unstaged diff
- issue context: explicit issue from user, branch-derived issue, or linked PR issue
- PR context: existing PR for the branch, base/head refs, review decision, merge state, changed files
- review state: top-level comments, inline comments, GraphQL review threads, unresolved/outdated flags
- CI state: `gh pr checks`, recent workflow runs, failing logs when any check is red

Do not ask the user to repeat information that can be read from these sources.

## Workflow

1. Preflight repository state.
   - Resolve one repo root and keep commands scoped there.
   - Run `git status -sb` and `git branch --show-current`.
   - Stop on ambiguous repo, missing git root, dirty state outside the intended scope, or missing GitHub auth.

2. Commit and push.
   - Run `$github-commit-push` exactly as its skill specifies.
   - Use repo-native validation from `AGENTS.md` and required routed workflows.
   - If there are no local changes but the branch already has commits for a PR, skip the commit step and continue to PR handling with that fact stated.

3. Create or confirm the PR.
   - Run `$github-pull-request`.
   - Reuse an existing open PR for the current branch instead of creating a duplicate.
   - Ensure the PR body includes validation evidence and correct issue linkage.

4. Stabilize review and CI.
   - Run `$github-pull-request-review-resolve`.
   - Stay in the loop until all actionable review feedback is handled and all required checks are green, or until a real blocker is documented.
   - Do not leave unresolved actionable inline threads just because CI is pending.

5. Merge after clear.
   - Refresh PR state immediately before merge:
     - review threads are resolved or explicitly non-actionable
     - required checks are green
     - `reviewDecision` is not `CHANGES_REQUESTED`
     - `mergeStateStatus` is mergeable or otherwise acceptable for the repo
     - PR is not draft unless the user explicitly asks to merge a draft after converting it
   - Use the repo's established merge method when evident from project conventions or GitHub defaults.
   - Never force-push, rebase, bypass checks, or merge with unresolved blockers.
   - If merge strategy is ambiguous and the repo will not choose a default safely, ask before merging.

6. Switch main locally and sync.
   - After merge succeeds, switch to `main` unless the PR base branch is different and the user did not explicitly request `main`.
   - Run `$github-sync` for that branch.
   - Follow `$github-sync` safety gates exactly: clean worktree, fetch first, worktree occupancy gate, and `git pull --ff-only`.

## Reporting

Finish with:

- PR link and merge result
- commits pushed, if any
- review threads and CI status handled
- exact local validation commands run
- final local branch and `git status -sb`
- any blockers or residual risk

## Hard Rules

- Keep this skill as an orchestrator; do not duplicate the full child skill bodies here.
- Do not merge until the PR is objectively clear from fresh GitHub state.
- Do not treat pending CI as done.
- Do not auto-stash, reset, rebase, or rewrite history.
- Do not create wrapper issues unless a child skill's rules and the user's request justify it.
- Do not leave the local checkout on the feature branch after a successful merge and sync.
