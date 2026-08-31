---
name: github-pull-request-review-resolve
description: "Drive a GitHub PR to review-clean and check-green. Use when asked to process review feedback, apply legitimate fixes, reply with evidence, resolve addressed threads, or repair failing checks before merge. Continue until actionable feedback and CI failures clear or a real blocker is documented."
---

# GitHub Pull Request Review & Resolve

## Workflow

1. Confirm PR context and access.
- Run `gh auth status`.
- Identify PR number from user input or current branch with `gh pr view --json number,url,headRefName,baseRefName,reviewDecision`.
- Stop and report clearly if no PR is associated with the branch.
- Apply `$shell-glob-safe-paths` before any shell command argument containing `?`, `&`, `[`, `]`, `(`, `)`, `*`, or spaces. This is mandatory for `gh api` endpoints, GraphQL payload wrappers, and bracketed route paths.

2. Build a full review and CI snapshot before changing code.
- Read PR metadata:
  - `gh pr view <pr> --json number,title,url,headRefName,baseRefName,reviewDecision,mergeStateStatus,statusCheckRollup,files`
- Read top-level discussion:
  - `gh pr view <pr> --comments`
- Read inline review comments (including resolved/outdated context):
  - `gh api repos/{owner}/{repo}/pulls/<pr>/comments --paginate`
- Read review threads and unresolved state via GraphQL:
  - First resolve owner/repo:
    - `OWNER_REPO=$(gh repo view --json owner,name -q '.owner.login + "/" + .name')`
    - `OWNER=${OWNER_REPO%/*}`
    - `REPO=${OWNER_REPO#*/}`
  - Then query:

```bash
gh api graphql -F owner="$OWNER" -F repo="$REPO" -F number=<pr> -f query='query($owner:String!,$repo:String!,$number:Int!){
  repository(owner:$owner,name:$repo){
    pullRequest(number:$number){
      reviewThreads(first:100){
        nodes{
          id
          isResolved
          isOutdated
          comments(first:20){
            nodes{
              author{login}
              body
              path
              line
              url
            }
          }
        }
      }
    }
  }
}'
```

3. Enter a PR stabilization loop and stay in it until the PR is genuinely clean.
- Treat the PR as an active queue, not a one-pass checklist.
- After every code change, push, new review event, or check transition, refresh thread state and check state again.
- "Refresh" means read the current PR metadata, review threads, and checks. It
  never means post a new review-request comment.
- Exit only when one of these is true:
  - all actionable review feedback is handled and all required checks are green
  - the remaining item is a real blocker that cannot be safely resolved in the current run, and that blocker is documented clearly

### Codex review ownership

- Consume the reviews Codex creates: inspect each finding, implement legitimate
  fixes, then reply with evidence and resolve each addressed thread immediately
  after the verified fix reaches the current PR head.
- Never post `@codex review` from this skill. Do not request a new Codex review
  after a code change, push, review event, check transition, completed review,
  `review-clean` request, `wrap` request, or merge request.
- Keep review invocation outside this workflow. If a prior review became stale
  after a push, finish existing feedback and CI work, then report the stale
  review as a remaining gate instead of triggering another review.

4. Process every inline review thread explicitly.
- Do not treat inline comments as secondary context. They are first-class work items.
- For each unresolved or newly updated inline thread, classify the correct action:
  - `fix now`: the reviewer identified a legitimate bug, regression risk, correctness issue, security concern, or meaningful maintainability problem
  - `address differently`: the concern is valid but the proposed fix is not the right implementation
  - `explain and hold`: the comment is stale, based on a misread, already addressed, or needs maintainer judgment
- Verify against the current head, the PR diff, and the base branch. Never assume a comment is still valid if the code moved.
- Reproduce behavior with targeted local commands whenever possible.
- Take the action that matches the classification:
  - implement the fix, add/update tests if behavior changed, validate locally, commit, and push
  - or reply with precise technical reasoning and file or behavior evidence when no code change is warranted
- After a verified fix commit is pushed to the current PR head, immediately
  reply on the specific inline thread with the commit and validation evidence,
  resolve that thread in the same stabilization cycle, and refresh it to
  confirm `isResolved=true`. Do not defer resolution until CI finishes or final
  closeout when the pushed fix already addresses the finding.
- If the agent disagrees with a suggestion, considers it invalid or stale, or
  declines the requested code change, reply with the evidence and reasoning on
  that specific inline thread and leave it unresolved. Do not resolve a
  contested thread based on the agent's own conclusion; report it as an open
  item for reviewer or maintainer disposition.
- Do not leave actionable inline threads untouched because checks are still running.

5. Keep CI and checks under active watch until they settle.
- List current outcomes:
  - `gh pr checks <pr> --json name,bucket,state,workflow,link`
- Inspect recent runs when anything fails:
  - `gh run list --branch "$(gh pr view <pr> --json headRefName -q .headRefName)" --limit 20`
  - `gh run view <run-id> --log-failed`
- When checks are pending or in progress, wait and poll again instead of exiting early.
- When a check fails, inspect the failure, reproduce locally whenever possible, implement the smallest robust fix, rerun relevant local validation, push, and continue the loop.
- If a failure cannot be reproduced locally, document the CI evidence, constrain the likely cause, apply the safest justified remediation, and continue watching the next run.
- Assume new feedback may arrive after each push. Refresh review threads again before deciding the loop is complete.

6. Resolve review threads only when resolution is justified and durable.
- For an implemented fix, reply on the specific inline thread with what changed
  and why, including the pushed commit and concrete file, test, or behavior
  evidence, before resolving it.
- Use GraphQL mutation when resolution is supported:

```bash
gh api graphql -F threadId='<thread-id>' -f query='mutation($threadId:ID!){
  resolveReviewThread(input:{threadId:$threadId}){
    thread{isResolved}
  }
}'
```

- If the correct action is a respectful disagreement, explain it with evidence
  on the specific inline thread and leave that thread unresolved. Do not
  silently dismiss reviewer feedback or resolve the disagreement yourself.
- If maintainer alignment is still needed, leave the thread open and report it as a blocker instead of pretending closure.

7. Report completion only after the loop reaches a real stop condition.
- Provide:
  - PR link
  - review threads handled and how each was closed
  - unresolved or contested points with rationale
  - checks fixed, current check status, and what was re-run locally
  - residual risks or blockers
- If blocked, state the exact blocker, why it prevents safe closure, and the next smallest action.

## Hard Rules

- Never merge a PR automatically; merge only when the user explicitly instructs it.
- Never exit while required checks are still pending unless the user explicitly asks you to stop or a real blocker prevents further progress.
- Never treat "waiting for CI" as a terminal state; keep polling, inspect transitions, and react until the PR is green or genuinely blocked.
- Never resolve a requested-code-change thread without a pushed fix, verification,
  and an evidence reply on that specific inline thread.
- Never resolve a thread when the agent disagrees with the suggestion or
  declines its requested change; comment on that specific thread and leave it
  open for reviewer or maintainer disposition.
- Never claim checks are fixed without showing exact verification commands and outcomes.
- Never force-push, rebase, or rewrite PR history unless explicitly instructed.
- Never dismiss reviewer feedback without documenting the technical reasoning.
- Never request or create a Codex GitHub review; this skill handles existing
  reviews only.
- Never leak secrets, tokens, or internal-only URLs in comments or PR updates.
