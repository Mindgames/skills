---
name: party
description: Use when Codex should drive an approved repository task or GitHub issue through local inspection, issue-linked branch work, verification, commit/push, PR creation, review/CI resolution, and merge-ready reporting while preserving worktree hygiene and approval gates.
---

# Party

Use this skill for the full issue-to-PR path. Read local `AGENTS.md` first and treat repo-local instructions as stricter than this skill.

## Hard Rules

- For every sub-agent spawned by Party, set `model: gpt-5.6-terra` and
  `reasoning_effort: high` explicitly. Do not use any GPT-5.4-family model or
  rely on inherited model defaults. Use `fork_turns: "none"` or the smallest
  positive bounded fork count that supplies the required task context.
- Challenge non-optimal requests and propose the better path with tradeoffs before proceeding.
- Show the approval contract before any code, issue, PR, label, milestone, or board mutation:
  - `project`
  - `target links`
  - `planned mutations`
  - `owner mode`
  - `why now`
  - `fallback`
- Never auto-stash, reset, rebase, force-push, delete branches, or merge unless explicitly requested.
- Never assume staging scope when extra changed files exist. Stop and ask.
- Do not guess GitHub state; inspect it or report that it is unavailable.

## Tool Order

Prefer:
1. local repo inspection and direct native commands
2. native GitHub functions or `gh` for issue, PR, and repo metadata
3. `$github-issue` when no suitable issue exists and creation is approved
4. `$github-sync` for sync behavior
5. `$branch` for issue-linked branch creation
6. `$github-commit-push` for verification, commit, and push
7. `$github-pull-request` for PR creation
8. `$github-pull-request-review-resolve` for review threads or failing checks
9. `$agent-browser` only when local/GitHub evidence is insufficient
10. `$agent-browser-relay` at `/Users/mathiasasberg/.agents/skills/agent-browser-relay/SKILL.md` only for live attached-tab validation after relay health and attach state are verified

Treat `context7` as optional. Use it only when the session exposes it.

## Workflow

1. Path check:
   - restate the requested outcome in repo terms
   - call out a better path if the request is weaker than the repo warrants
2. Repo gate:
   - resolve one canonical repo root
   - confirm `origin`
   - read local `AGENTS.md`
   - inspect branch and full worktree state
   - stop before sync or branch switch if the tree is dirty
3. Main sync:
   - use direct git commands
   - sync `main` with `git pull --ff-only origin main`
   - stop if the repo does not use `main`
4. Issue phase:
   - inspect a provided issue and verify it is still actionable
   - if no issue exists, draft one from repo evidence and create it only after approval
   - reuse an existing issue when it already covers the implementation surface
5. Branch phase:
   - create an issue-linked branch from updated `main`
   - mark the issue in progress when the repo workflow expects it
6. Discovery checkpoint:
   - use bounded sub-agents before coding for freshness, duplicate work, and codepath mapping when useful
   - keep implementation decisions in the main thread
7. Implementation:
   - edit locally within the approved scope
   - respect repo checks, docs-sync, and workflow gates
8. Audit checkpoint:
   - before staging, run independent bug/regression and validation/test-gap passes when the change is non-trivial
   - fix legitimate findings before commit or PR creation
9. Commit, push, PR:
   - inspect full worktree before staging
   - stop and ask if unrelated changes exist
   - run repo-native verification
   - commit, push, create PR, and verify closing issue linkage
10. Resolve loop:
   - stay in-session until the PR is merge-ready or blocked by a human-only step
   - resolve failing checks or review comments with exact evidence
11. Merge-ready and cleanup:
   - report merge-ready and wait for explicit merge confirmation
   - after confirmation, sync `main`
   - do no extra cleanup unless explicitly requested

## Grais Runtime Log Boundary

Activating `$party` authorizes the one-hour Grais log watcher only when the
Party target is a Grais runtime task and log or post-change runtime evidence is
relevant to delivery. In that case, follow the target `grais-ops/AGENTS.md` and
`$grais-log-status-orchestrator` contract.

Do not start the Grais watcher for non-Grais Party runs, docs-only Party work,
or ordinary log requests outside an active `$grais-ops` or Grais `$party`
workflow. Use the shortest bounded one-shot query instead.

## Stop And Ask

- target repo or issue is ambiguous
- repo does not use `main`
- sync, checkout, or cleanup would touch a dirty tree
- extra changed files exist before staging
- remaining blocker is human review, approval, or browser interaction
- relay setup, attach state, or CreateTab permission is missing for requested live-tab validation

## Reference

- [workflow-matrix.md](references/workflow-matrix.md)
