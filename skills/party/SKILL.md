---
name: party
description: "Plan and coordinate an approved repository task through Luna and Terra workers, integrated verification, GitHub delivery, review, CI stabilization, and merge-ready reporting. Use only for explicit $party issue-to-PR execution. Never merge without an explicit request."
---

# Party

Drive one approved repository task through the full issue-to-PR path. Keep the
workflow in this file. Do not load another global delivery, branching, commit,
pull-request, or review skill.

Read the target repository's `AGENTS.md` before acting. Treat repository-local
instructions as stricter than this file.

## Authority

Treat explicit `$party` invocation as authority to perform the approved task,
including local edits, an issue-linked branch, required issue status updates,
verification, commit, push, pull-request creation, and fixes required to clear
existing review feedback or CI.

Do not treat `$party` as authority to:

- create a new issue when none exists
- merge a pull request
- deploy or mutate production outside the repository's normal merge pipeline
- force-push, rebase, reset, stash, delete branches, or rewrite history
- add unrequested reviewers, labels, milestones, or project-board changes
- include unrelated working-tree changes in a commit

Obtain explicit approval for those actions. Do not ask again for actions already
covered by the user's exact request unless new ambiguity or risk appears.

Before the first mutation, show this concise approval contract:

- `project`
- `target issue or task`
- `planned repository and GitHub mutations`
- `owner mode: agent, hybrid, or human`
- `why now`
- `fallback or stop condition`

## Hard Rules

- Establish current authority from the repository, issue, pull request, checks,
  review threads, and runtime evidence that can change the decision.
- Preserve dirty, shared, and unrelated work. Never hide or overwrite it.
- Resolve one canonical repository root and use it for every Git command.
- Do not guess GitHub state. Inspect it or report the access gap.
- Stop before switching or synchronizing branches when the worktree is dirty.
- Stop before staging when unexpected files are changed.
- Derive validation from `AGENTS.md`, repository scripts, and the actual diff.
- Use maintained project capabilities before building duplicate functionality.
- Fix the root cause with the smallest durable change. Remove obsolete paths
  when the approved change replaces them.
- Report implemented, locally tested, runtime-verified, and user-confirmed as
  separate states.
- Never merge unless the user explicitly requests the exact pull request merge.

## Mandatory Job Plan

Plan the job before implementation. Build the plan only after the repository,
issue, worktree, and acceptance surfaces are current. Do not ask for approval of
the plan when the existing `$party` request already authorizes it; pause only
when planning exposes a new material ambiguity, risk, or authority boundary.

Show a concise coordination plan that contains:

- outcome and explicit acceptance criteria
- current owning code, tests, documentation, runtime, and configuration surfaces
- dependencies and shared interfaces that must be fixed before parallel work
- implementation work packages with one measurable outcome each
- package owner, owned files or module boundary, and out-of-scope files
- selected model and why that package fits it
- package-specific validation and evidence requirements
- dependency order, parallel execution waves, and integration order
- final integrated checks, runtime proof, and stop conditions

Write a durable plan file only when `AGENTS.md` or the task requires one.
Otherwise keep the plan visible in the task and update it at material changes.
Do not create artificial work packages only to increase agent count or use both
models. Keep tightly coupled work in one package.

## Model Routing

Use only Luna and Terra for Party sub-agents. Inspect the models exposed by the
current sub-agent tool before dispatch.

Use `gpt-5.6-luna` with `reasoning_effort: medium` for bounded, low-risk work
with an exact contract, such as:

- isolated leaf-module implementation
- mechanical refactors inside an owned file set
- focused tests, fixtures, documentation, or generated mappings
- repetitive changes that have deterministic acceptance checks

Use `gpt-5.6-terra` with `reasoning_effort: high` for work that needs stronger
judgment, such as:

- architecture and shared-interface changes
- ambiguous code-path or root-cause work
- security, authorization, privacy, schema, migration, concurrency, or data loss
- cross-module integration, runtime diagnosis, and regression review

If a Luna package becomes ambiguous or crosses a risk boundary, stop that
package and reassign it to Terra. If a selected model is not available in the
current sub-agent tool, do not silently claim it was used. Assign the package to
Terra when safe and report the model-availability substitution. Stop when the
substitution would materially change cost, quality, or the user's intent.

## Implementation Worker Contract

For every worker, provide all of:

- exact objective and acceptance criteria
- explicit owned files, module boundary, or read-only responsibility
- relevant current evidence and required repository instructions
- dependencies and stable interfaces from the job plan
- allowed mutations and actions that remain coordinator-only
- required tests and the evidence to return
- explicit out-of-scope behavior and stop conditions
- shared-worktree warning: other agents are active; preserve their edits, never
  revert unrelated work, and adjust to compatible concurrent changes

Set `fork_turns: "none"` or the smallest positive bounded fork count that gives
the worker the required task context. Workers must not stage, commit, push,
create or edit issues or pull requests, switch branches, clean the worktree, or
spawn their own sub-agents unless the coordinator explicitly authorizes it.

Each worker must return:

- outcome and status
- changed files
- exact checks run and outcomes
- assumptions, unresolved risks, and integration notes

## Coordinator Contract

Keep the main Party agent as coordinator and integration owner. It must:

1. Freeze shared interfaces and resolve cross-package decisions before dispatch.
2. Assign non-overlapping file or module ownership. Do not run parallel workers
   on the same mutable surface.
3. Spawn up to the available concurrency limit. Prefer two or three workers for
   a genuinely divisible non-trivial task; keep a small or tightly coupled task
   local and state why delegation would add risk or delay.
4. Continue coordinator-owned work while agents run: inspect shared surfaces,
   prepare integration checks, monitor blockers, and keep the plan current.
5. Use follow-up instructions when evidence changes a package. Interrupt or
   reassign work that is stale, overlapping, or outside scope.
6. Inspect every worker's actual diff and evidence. Never accept an agent summary
   as proof and never overwrite a worker's changes to simplify integration.
7. Resolve conflicts at the design boundary first, then make the smallest
   integration edit required for coherent end-to-end behavior.
8. Reconcile the complete worktree before staging. The coordinator alone owns
   integrated verification, Git staging, commit, push, PR creation, review-thread
   mutation, and merge-ready reporting.

For a non-trivial task with two or more independent implementation packages,
delegated implementation is the default. Before coding, use a bounded Terra
pass for issue validity or architecture only when primary evidence is not
already sufficient. Do not spend all concurrency on discovery and leave no
capacity for implementation.

After implementation, assign an independent Terra review of the integrated diff
and a Luna validation-gap or targeted-test pass when those are distinct useful
jobs and the models are available. Reviewers must not receive the coordinator's
expected verdict. Fix legitimate findings before staging.

## Repository And Access Gate

1. Restate the requested outcome in repository terms. Challenge a materially
   weaker path and state the tradeoff before proceeding.
2. Resolve and pin the repository root:

   ```bash
   git rev-parse --show-toplevel
   git -C <repo-root> rev-parse --is-inside-work-tree
   ```

3. Read `AGENTS.md` and any instructions it directly requires for the changed
   surface.
4. Inspect the complete local state:

   ```bash
   git -C <repo-root> status --short --branch
   git -C <repo-root> branch --show-current
   git -C <repo-root> remote get-url origin
   git -C <repo-root> worktree list --porcelain
   ```

5. Establish GitHub access using the environment's authorized GitHub method.
   Confirm the authenticated user and target repository. Treat authentication,
   DNS, transport, Keychain, and sandbox failures as different conditions.
6. Inspect the target issue. Confirm that it is open, current, not already
   satisfied, and not owned by a conflicting pull request or branch.
7. Stop if the repository, issue, base branch, intended outcome, or ownership is
   ambiguous enough to change the result.

If a Git command reports `not a git repository`, run `pwd` and
`git rev-parse --show-toplevel`, then stop using that path until the canonical
root is corrected.

## Base Synchronization And Branch

Use `origin` unless the user specifies another remote. Use the repository's
actual default branch. If local instructions require `main`, require
`origin/main`; otherwise resolve the default from `origin/HEAD`.

1. Require a clean worktree before switching or pulling.
2. Fetch without pruning or deleting refs:

   ```bash
   git -C <repo-root> fetch origin
   ```

3. Check whether the base branch is already checked out in another worktree.
   Use that worktree or stop; do not force the switch.
4. Switch to the base and fast-forward only:

   ```bash
   git -C <repo-root> switch <base>
   git -C <repo-root> pull --ff-only origin <base>
   ```

5. Create an issue-linked branch from the updated base. Prefer:
   `type/issue-<number>-<scope>-<short-description>`.
6. If the repository requires issue execution state, add only the required
   in-progress label or comment and include the branch name. Do not make
   optional board or metadata changes without authority.

If no issue exists, search for a suitable existing issue. If none exists, draft
the proposed issue from repository evidence and request approval before creating
it. Resume only after the issue target is exact.

## Discovery And Implementation

1. Map the smallest set of owning code, tests, documentation, runtime, and
   configuration surfaces that can change the acceptance decision.
2. Confirm the issue remains the correct unit of work. Stop or propose a bundle
   when the real change crosses materially different outcomes.
3. Produce the mandatory job plan, freeze shared interfaces, and assign the
   first implementation wave using the model-routing and worker contracts.
4. Coordinate workers through each dependency wave. Inspect their live changes,
   respond to blockers, and integrate completed packages before releasing work
   that depends on them.
5. Implement only the approved outcome. Preserve unrelated local changes.
6. Prefer existing maintained libraries and repository capabilities when they
   meet the requirement with lower complexity or risk.
7. Update tests and documentation when behavior, contracts, configuration, or
   operational procedures change.
8. Run independent integrated review and validation-gap passes, fix legitimate
   findings, and rerun affected package checks.
9. Continue through the full scope. Treat intermediate stages as verification
   checkpoints, not handoff points.

## Verification

Build the verification plan from:

- `AGENTS.md` and repository-local required workflow routing
- the actual changed files and behavior
- the issue acceptance criteria
- relevant runtime, browser, schema, migration, or integration boundaries

Run the smallest sufficient repository-native checks. Do not invent generic
commands when the repository defines its own checks. If instructions provide no
usable checks, inspect package or build configuration and state the selected
checks before running them.

Package-level checks prove only the owned package. After all worker changes are
integrated, rerun the required end-to-end checks from the complete worktree and
verify cross-package behavior. Treat worker checks as supporting evidence, not
the coordinator's final acceptance proof.

Stop and fix legitimate failures. Do not weaken tests, lint rules, type checks,
security gates, or CI to make the change pass. Record exact commands and results.

Before staging:

```bash
git -C <repo-root> status --short --branch
git -C <repo-root> diff --check
git -C <repo-root> diff --stat
```

Review the full diff. Stop if changed files fall outside the approved scope or
ownership is uncertain.

## Commit And Push

1. Stage only the approved files. Use `git add -A` only when every changed file
   is confirmed in scope.
2. Inspect the staged result:

   ```bash
   git -C <repo-root> diff --cached --stat
   git -C <repo-root> diff --cached
   ```

3. Generate a concise commit message from the verified staged diff when the user
   did not provide one.
4. Commit without bypassing hooks.
5. Push the current branch. If it has no upstream, use:

   ```bash
   git -C <repo-root> push -u origin <branch>
   ```

Never amend, rebase, force-push, or rewrite published history without explicit
authority.

## Pull Request

Before creation:

1. Confirm the intended base, current head, and non-zero commit delta.
2. Search for an existing open pull request from the branch. Reuse it instead
   of creating a duplicate.
3. Build a title in the repository's required format or use
   `type(scope): imperative summary`, preferably under 72 characters.
4. Build the body with:
   - Summary
   - Why
   - What changed
   - Files changed
   - Validation with exact commands and outcomes
   - Risks and impacts
   - Rollback plan
   - Related issue
   - Checklist
5. Add exactly one closing line such as `Fixes #<issue>` when merge must close
   the issue. Use `Refs #<issue>` and explain why when it must stay open.
6. Write multiline Markdown to a temporary file with `apply_patch`, then pass
   it with `gh pr create --body-file`. Do not put Markdown with backticks into
   an inline double-quoted shell argument.
7. Do not include secrets, credentials, private logs, or internal-only URLs.
8. Create a draft only when requested or when the repository requires it.
9. Verify the created pull request's head, base, URL, and closing issue linkage.
   Never claim auto-close behavior without current linkage evidence.

## Review And CI Stabilization

Stay in the same run until the pull request is merge-ready or a real blocker
requires human action.

1. Refresh the exact pull-request head and read:
   - PR metadata and merge state
   - top-level discussion
   - all inline review comments
   - all unresolved review threads, with pagination when required
   - all required checks and recent failed workflow logs
2. Classify each review item as:
   - fix now
   - address with a different implementation
   - explain with evidence and hold
3. Verify feedback against the current head and base. Implement legitimate
   fixes, update tests, rerun relevant validation, commit, and push.
4. Reply with concrete file, behavior, or test evidence. Resolve a thread only
   after the fix is pushed and verified or an evidence-backed response makes it
   non-actionable.
5. Inspect each failing check. Reproduce it locally when possible, apply the
   smallest durable fix, validate, push, and watch the next run.
6. When checks are pending, keep polling until they settle. Waiting for CI is
   not a completion state.
7. After every push or review event, refresh checks and review threads because
   new feedback can arrive.
8. Do not request a new automated review. Consume existing review output and
   report a stale review as a remaining gate when applicable.

Exit the loop only when all actionable feedback is handled and required checks
are green, or when a specific blocker cannot be resolved safely in the run.

## Merge And Final Synchronization

Report merge-ready status with current evidence and wait for explicit merge
authority. When the user explicitly requests the exact merge:

1. Refresh the head commit, unresolved review threads, required checks, draft
   state, approvals, and mergeability.
2. Merge only when every required gate is objectively clear.
3. Use the repository's required merge method.
4. Switch to the base branch only from a clean worktree and after checking
   worktree branch occupancy.
5. Fetch and run `git pull --ff-only origin <base>`.
6. Do not delete local or remote branches unless explicitly requested.

## Grais Runtime Evidence

For a Grais runtime task, activate a one-hour log watcher only when post-change
runtime evidence is relevant to delivery and the target repository's
`AGENTS.md` defines that watcher contract. Do not start it for non-Grais work,
documentation-only work, or ordinary log questions. Use the shortest bounded
one-shot query in those cases.

For browser evidence, distinguish relay reachability, extension connection,
attached-tab readiness, and target-create permission. Do not launch a duplicate
relay server or Chrome profile. Stop when required connection or permission is
missing.

## Stop And Ask

Stop and ask one concise question when:

- the target repository, issue, base branch, or outcome is materially ambiguous
- a dirty worktree blocks safe synchronization or checkout
- a target branch is occupied by another worktree
- unexpected files appear before staging
- issue creation, history rewriting, branch deletion, production mutation, or
  merge authority is required
- remaining work needs human review, approval, credentials, or browser action
- a repository instruction conflicts with the requested path

## Final Report

Lead with the outcome. Include only:

- issue and pull-request links
- branch and exact head commit
- implemented scope
- implementation plan, worker packages, and actual Luna or Terra assignments
- exact verification commands and outcomes
- current review-thread and CI state
- runtime evidence, when required
- residual risk and the next remaining gate

Never report completion from an agent summary alone. Verify the owning
acceptance surface first.
