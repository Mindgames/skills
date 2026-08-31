---
name: github-process-agent-issues
description: "Sweep GitHub issues labeled Agent across local repositories and process each as a dedicated PR with deterministic status labels and comments."
---

# Github Process Agent Issues

Use this skill to automate the manual review-and-fix cadence for GitHub issues tagged `Agent` in all git repositories discovered under the current working tree.

## Scope and triggers
- Use for requests involving:
  - "work through Agent issues"
  - "sweep issues labeled Agent"
  - "claim next Agent issue"
  - "submit PR for solved issue"
  - local repositories under the current folder or `projects/<slug>/` subfolders

Shortcut: `$github-process-agent-issues`

## Required companion skills
- `$github-delivery` branch, commit-push, and pull-request modes
- `$agent-browser` attached-Chrome mode when UI proof is required
- `$shell-glob-safe-paths` when paths include `[]`, `()`, `*`, `?`, or spaces.

## Preconditions
1. Confirm GitHub CLI authentication with `gh auth status`.
2. Confirm the active workspace contains cloned repos with remotes.
3. Confirm these companion skills are available: `$branch`, `$agent-browser-relay`, `$github-commit-push`, `$github-pull-request`.
4. Run with network access and write permission for these repos.
5. Resolve portable Python launcher once before using helper scripts:
   - `PYTHON_BIN="$(command -v python3 || command -v python || true)"; [ -n "$PYTHON_BIN" ] || { echo "No Python interpreter found" >&2; exit 1; }`
   - Never invoke raw `python ...`.
6. Apply `$shell-glob-safe-paths` before any shell command containing `?`, `&`, `[`, `]`, `(`, `)`, `*`, or spaces. This is required for `gh api` query strings and bracketed route paths.

## Core workflow
1. Find open `Agent` issues across all repos.
2. Process issues one at a time.
3. For each issue:
   - Inspect and claim the issue using `gh` commands.
   - Create a dedicated branch for the issue using `$github-delivery` branch mode.
   - Implement the fix on that branch.
   - Run all required checks/tests (at minimum local lint/tests/build where available).
   - If UI/frontend verification is needed, verify via `$agent-browser` attached-Chrome mode.
   - Commit, push, and create or update the PR through the matching `$github-delivery` modes.
   - Update issue and PR labels/comments with `gh` and stop if confidence is low.
4. Repeat until queue is empty.

## Mandatory behavior
- All GitHub operations must use the GitHub CLI (`gh`) or this skill's helper scripts that call `gh` under the hood.
- Use `gh` to:
  - list and inspect issues
  - add/remove issue labels
  - post issue comments and status updates
  - check and manage PR state
- Always follow a branch-first approach: do not solve an issue without creating or checking out a dedicated branch first.
- Only progress to the next issue after all required checks pass and PR is created/updated for the current issue.
- For approved issue outcomes, PR body must include explicit close keyword linkage (`Fixes #<issue>` / `Closes #<issue>` / `Resolves #<issue>`).
- For approved issue outcomes, verify linkage after PR create/update with:
  - `gh pr view <pr> --json closingIssuesReferences --jq '.closingIssuesReferences[].number'`
  - The target issue number must be present before merge.
- Do not bypass human confirmation on sensitive changes.
- Quote any literal path containing shell-glob characters before running shell commands:
  - `sed -n '1,120p' 'app/dashboard/[[...path]]/page.tsx'`
  - `sed -n '1,120p' 'app/research/[slug]/page.tsx'`

## Script entry points
The skill ships with:

- `$HOME/.agents/skills/github-portfolio/scripts/agent_issue_sweep.py`

Use `--help` on any command for full flags and defaults.

### 1) Discover Agent issues
```bash
"$PYTHON_BIN" "$HOME/.agents/skills/github-portfolio/scripts/agent_issue_sweep.py" discover \
  --root "." \
  --label "Agent"
```

This command scans every repo under `--root` and outputs issue rows grouped by repository.

### 2) Claim one issue for work context
```bash
"$PYTHON_BIN" "$HOME/.agents/skills/github-portfolio/scripts/agent_issue_sweep.py" claim \
  --root "." \
  --issue owner/repo#123 \
  --base-branch "main"
```

Use this only to discover the issue and set working context. The workflow must still explicitly create or confirm the dedicated issue branch through `$github-delivery` branch mode.

### 3) (Legacy helper for finalize) Finish one issue
```bash
"$PYTHON_BIN" "$HOME/.agents/skills/github-portfolio/scripts/agent_issue_sweep.py" finalize \
  --root "." \
  --issue owner/repo#123 \
  --result approved \
  --run-tests
```

This helper should be treated as a compatibility fallback. Primary required path is:
1) branch via `$branch`
2) verify and test
3) push via `$github-commit-push`
4) PR via `$github-pull-request`

If `finalize` is used for an approved outcome, it must still enforce and verify issue auto-close linkage before reporting success.

### 4) Required label and comment flow (via gh)
- Add/remove labels with `gh issue edit` and `gh pr edit`.
- Post final status on issue and PR with `gh issue comment` and `gh pr comment`.
- Apply labels:
  - `agent/in-progress` while working
  - `agent/resolved` for approved outcomes
  - `agent/blocking` for blocked/uncertain outcomes

## Mandatory certainty gate
- Default behavior requires full confidence (100) before finalizing.
- If confidence is below 100, pause and do not finalize the PR/issue; request explicit confirmation before continuing.

## Human handoff and in-depth checks
- You are still responsible for implementation quality in the branch.
- For human-verification gates (for example CAPTCHA), stop immediately, alert the user, and wait for explicit human confirmation before continuing.
