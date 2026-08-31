# Skill Selection

Choose a skill from the user's primary requested operation. Do not load a skill
because GitHub, a pull request, an issue, or a runtime is mentioned only as
context. When one operation naturally follows another, load the next skill only
when that operation is requested or required by the governing repository.

## GitHub Workflow Boundaries

| Primary operation | Skill | Boundary |
| --- | --- | --- |
| Fast-forward a local repository safely | `github-sync` | Stops after synchronization; it does not create a branch or deliver changes. |
| Create a local issue branch and begin issue work | `branch` | Owns branch setup; it does not create the issue or final pull request. |
| Create one implementation-ready issue | `github-issue` | Owns issue structure and publication, not portfolio planning. |
| Manage issues, milestones, boards, or sub-issues across a project | `project-github-issues` | Use instead of `github-issue` when multi-repository planning metadata is part of the outcome. |
| Plan or operate a current or next milestone cycle | `github-milestone-cycle-ops` | Owns cycle load and planning state, not individual issue implementation. |
| Classify open issues for autonomous execution | `github-label-agent-issues` | Labels and clarifies candidates; it does not implement them. |
| Implement a sweep of issues already labeled `Agent` | `github-process-agent-issues` | Owns the multi-issue implementation loop and dedicated pull requests. |
| Commit and push verified local changes | `github-commit-push` | Owns pre-push checks and delivery; pull-request creation is optional only when explicitly included. |
| Create a pull request | `github-pull-request` | Owns PR construction and publication, not later review resolution. |
| Audit one or more pull requests and publish a verdict | `gh-pr-audit` | Review-first; does not imply permission to implement findings. |
| Apply legitimate PR feedback, resolve threads, and repair CI | `github-pull-request-review-resolve` | Mutation is expected because review resolution is the requested outcome. |

## Monitoring Boundary

Use `codex-log-monitor` only for an explicitly requested or repository-mandated
independent live-log lane. A request to inspect one error, read a bounded log
window, or mention observability does not require recurring monitoring.

## Ownership Boundary

- Edit published skills in this repository and reinstall them through the
  documented package flow.
- Edit project-local skills in their owning project repository.
- Treat installed global copies as deployment outputs, not authoring sources.
- Treat `codex-agents-backup` as recovery state, not canonical source.
- Report system or plugin-cache problems upstream; never patch managed caches.
