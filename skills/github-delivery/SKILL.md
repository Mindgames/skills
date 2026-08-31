---
name: github-delivery
description: Deliver approved repository changes through safe local synchronization, branch setup, verification, commit, push, and pull-request creation. Use when the requested outcome crosses one or more Git or GitHub delivery boundaries. Do not use for issue authoring, portfolio planning, or review-only work.
---

# GitHub Delivery

## Select the requested boundary

Load only the reference for the operation the user requested:

- Synchronize a local branch: [sync-mode.md](references/sync-mode.md)
- Create an issue branch: [branch-mode.md](references/branch-mode.md)
- Verify, commit, and push: [commit-push-mode.md](references/commit-push-mode.md)
- Create a pull request: [pull-request-mode.md](references/pull-request-mode.md)
- Execute an approved repository task end to end: [repository-task-mode.md](references/repository-task-mode.md)
- Chain delivery through review stabilization: [end-to-end-mode.md](references/end-to-end-mode.md)

Stop at the requested boundary. Load `$github-review` only when review or CI
stabilization is requested. Load `$github-portfolio` only for issue sweeps,
milestones, or cross-repository planning.

## Core contract

1. Read repository instructions and current Git state before mutation.
2. Preserve dirty and unowned work. Never stash, reset, force-push, or rewrite
   history without explicit authority.
3. Establish the exact remote, base, branch, and GitHub authentication before
   a network mutation.
4. Run repository-native validation proportional to the change and report exact
   commands and outcomes.
5. Treat commit, push, pull-request creation, review resolution, and merge as
   separate authorization boundaries.
6. Never merge unless the user explicitly requests it.
