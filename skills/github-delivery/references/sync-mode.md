---
name: github-sync
description: "Safely sync a local Git repository with its remote using direct git commands. Use to update a repo before work, fast-forward a default or named branch from origin, confirm local and remote alignment, or prepare a current base branch without wrapper scripts."
---

# GitHub Sync

## Overview

Use direct `git` commands run by the coding agent. Do not call repo-local or skill-local shell/Python helpers for sync.

Prefer `origin` unless the user explicitly asks for another remote. Use `git pull --ff-only`; a bare `git pull` is too permissive because it can create a merge commit.

## Target Repo Root Gate (Mandatory)

Before any sync command, resolve and pin one canonical repo root:

```bash
TARGET_REPO_ROOT="${TARGET_REPO_ROOT:-$(git rev-parse --show-toplevel 2>/dev/null || true)}"
[ -n "$TARGET_REPO_ROOT" ] || { echo "No repo root resolved." >&2; exit 1; }
git -C "$TARGET_REPO_ROOT" rev-parse --is-inside-work-tree >/dev/null || {
  echo "Not a git repo: $TARGET_REPO_ROOT" >&2
  exit 1
}
```

If a command uses `git -C <path>`, `<path>` must be validated first and then replaced by `"$TARGET_REPO_ROOT"` for all subsequent git commands in the run.

## Worktree Branch Occupancy Gate (Mandatory)

Before any `gits switch <branch>` or `gits switch -c <branch> --track origin/<branch>`, preflight whether that branch is already checked out in another worktree:

```bash
branch_in_other_worktree() {
  local target="$1"
  git -C "$TARGET_REPO_ROOT" worktree list --porcelain | awk -v b="refs/heads/$target" -v root="$TARGET_REPO_ROOT" '
    $1=="worktree" { wt=$2 }
    $1=="branch" && $2==b && wt!=root { print wt; exit }
  '
}
```

Use it as a hard gate:

```bash
occupied_path="$(branch_in_other_worktree "$branch")"
[ -z "$occupied_path" ] || {
  echo "Branch '$branch' is already checked out in another worktree: $occupied_path" >&2
  echo "Use that worktree, detach there, or choose another branch before sync." >&2
  exit 1
}
```

## First Non-Repo Failure Hard Stop (Mandatory)

If any git call returns `not a git repository` in the run:

```bash
pwd
git rev-parse --show-toplevel 2>/dev/null || true
```

Then stop and realign repo root before any retry. Do not rerun the same bare git command in the same cwd after this failure.

After `TARGET_REPO_ROOT` is validated, pin one scoped runner and use it for every git command:

```bash
gits() { git -C "$TARGET_REPO_ROOT" "$@"; }
```

Do not switch back to bare `git ...` calls for the rest of the sync run.

## Workflow

1. Check whether the user wants the remote default branch, a specific branch, or the currently checked out branch.
2. Confirm git context and remote (hard gate):

   ```bash
   gits rev-parse --is-inside-work-tree >/dev/null
   gits rev-parse --show-toplevel
   gits remote get-url origin
   ```

3. Inspect the current branch and worktree before any branch switch:

   ```bash
   gits branch --show-current
   gits status --porcelain
   ```

4. Refresh remote refs first (without pruning/deleting refs):

   ```bash
   gits fetch origin
   ```

5. Sync using direct commands:

   Default branch from `origin/HEAD`:

   ```bash
   branch="$(gits symbolic-ref --quiet --short refs/remotes/origin/HEAD)"
   branch="${branch#origin/}"
   occupied_path="$(branch_in_other_worktree "$branch")"
   [ -z "$occupied_path" ] || { echo "Branch '$branch' is already checked out in another worktree: $occupied_path" >&2; exit 1; }
   gits switch "$branch"
   gits pull --ff-only origin "$branch"
   ```

   Specific branch:

   ```bash
   occupied_path="$(branch_in_other_worktree "<branch>")"
   [ -z "$occupied_path" ] || { echo "Branch '<branch>' is already checked out in another worktree: $occupied_path" >&2; exit 1; }
   gits switch <branch>
   gits pull --ff-only origin <branch>
   ```

   If the local branch does not exist yet:

   ```bash
   occupied_path="$(branch_in_other_worktree "<branch>")"
   [ -z "$occupied_path" ] || { echo "Branch '<branch>' is already checked out in another worktree: $occupied_path" >&2; exit 1; }
   gits switch -c <branch> --track origin/<branch>
   ```

   Current branch:

   ```bash
   gits pull --ff-only origin "$(gits branch --show-current)"
   ```

6. After a successful sync, use `gits status -sb` when the user wants explicit verification.

## Branch Selection

- Default branch: resolve the target from `origin/HEAD`, then switch to that branch if needed and run `git pull --ff-only origin <branch>`.
- Specific branch: switch to the named branch if needed, creating a tracking branch from `origin/<branch>` when it does not already exist, then run `git pull --ff-only origin <branch>`.
- Current branch: stay on the checked out branch and run `gits pull --ff-only origin "$(gits branch --show-current)"`.

## Hard Rules

- Never auto-stash, reset, rebase, or create a merge commit as part of sync.
- Never delete branches (local, remote, or remote-tracking) as part of sync. Do not use `git branch -d/-D`, `git push --delete`, `git fetch --prune`, or `git remote prune`.
- Always fetch first and always use `git pull --ff-only`.
- Never use repo-local sync scripts, skill-local scripts, Python helpers, or manual ref manipulation when this skill is active.
- If `origin/HEAD` is unavailable and no explicit branch was provided, stop and ask which branch to sync.
- If the requested remote branch does not exist, stop and report the missing branch clearly.
- If `git status --porcelain` is non-empty, stop before any `git pull --ff-only`.
- When dirty, report remediation options (commit, stash, or sync a clean branch) and continue only after the tree is clean.
- If the repo is in detached HEAD and the user asks to sync the current branch, stop and report that there is no current branch to pull.
- If the repo-context gate fails, run no bare `git` commands in that cwd.
- Resolve one child repo root once (for example `find "$PWD" -maxdepth 4 -name .git -type d | head -n 1 | sed 's#/.git$##'`), set `TARGET_REPO_ROOT`, and switch all git calls to `git -C "$TARGET_REPO_ROOT" ...`.
- On first `not a git repository` failure, run one root-alignment probe and hard-stop retries in that cwd/path until `TARGET_REPO_ROOT` is corrected.
- Maintain an `INVALID_GIT_C_PATHS` denylist for the run; if a `git -C <path>` repo validation fails once, never retry that path in the same run.
- For repo-bound `gh` commands, pass explicit `--repo owner/name` after root validation.
- Do not mix repo roots in one sync run. Resolve one `TARGET_REPO_ROOT` and keep all git commands scoped to it.
- Before any branch switch, run the worktree-occupancy gate and stop when the target branch is already checked out elsewhere.
- This skill must not write Satcom control-plane files (`/Users/mathiasasberg/Projects/satcom/**`); it is sync-only.
- For branch-creation workflows that must branch from updated `main`, run:

  ```bash
  gits fetch origin
  gits switch main
  gits pull --ff-only origin main
  ```
