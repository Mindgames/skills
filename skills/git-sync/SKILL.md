---
name: git-sync
description: Safely leave a completed Git branch and return its repository to an up-to-date main branch. Use when the user asks to sync Git, finish or leave the current branch, switch back to main, update main from its remote, or explicitly invokes $git-sync.
---

# Git Sync

Return one repository to a clean, current `main` branch without changing or publishing unfinished work.

## Workflow

1. Resolve the current repository root and inspect:
   - `git status --short --branch`
   - `git branch --show-current`
   - the configured upstream for `main`, when present
2. Require the current branch to have no staged, unstaged, or untracked changes. Treat an empty porcelain status as the proof that all working-tree work is committed.
3. If the repository is dirty, stop. Report the exact changed paths and ask whether the user wants them committed, discarded, or otherwise handled. Do not commit, stash, reset, clean, or discard automatically.
4. If `HEAD` is detached, stop and report it. Do not guess which branch owns the commit.
5. Switch to local `main`. If local `main` does not exist but `origin/main` does, create a tracking branch with `git switch --track -c main origin/main`. Otherwise stop and report the missing branch.
6. Update `main` from its configured upstream with `git pull --ff-only`. If `main` has no upstream and `origin/main` exists, configure that upstream and then run the fast-forward-only pull.
7. Verify and report:
   - the active branch is `main`
   - the worktree is clean
   - the upstream and ahead/behind state
   - the pull result

## Safety Rules

- Operate only on the Git repository that contains the current working directory unless the user names another exact repository.
- Preserve the completed branch and its commits. Do not delete, merge, rebase, push, or open a pull request.
- Never use an unrestricted pull that could create a merge commit; require `--ff-only`.
- Do not hide conflicts, divergence, missing remotes, authentication failures, or dirty state. Stop with the smallest exact next decision.
- Do not claim the branch is published or merged. This skill establishes only committed local work and an updated local `main`.
