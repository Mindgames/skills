# Operations-rooted sibling repository workspaces

Use this mode when the user starts `$agentsmd` in a worktree of an operations or control repository and asks one invocation to audit, update, and optionally deliver `AGENTS.md` files in independent sibling Git repositories.

The user-started operations task coordinates the run from its existing worktree. It is not a filesystem or Git ancestor of its siblings, so its `AGENTS.md` is not inherited automatically. Read every target repository's root instructions explicitly and keep every Git root as a separate mutation, validation, and delivery boundary.

The operations repository is always a first-class review and coordination root. Starting there does not by itself authorize an edit. Include it in mutation and delivery scope when the user explicitly requests operations-guide changes, workspace-wide ownership or redundancy alignment, or the configured end-to-end workspace workflow. If the user names only sibling mutation targets or requests an audit, keep the operations guide read-only. When operations changes are in scope, the main task owns its AGENTS-only edits, validation, branch, commit, and pull request or local-diff result. Sibling tasks must not edit it, and the main task must not edit a sibling repository.

Use separate visible Codex tasks with managed worktrees for sibling repository writes. Do not use ordinary subagents as sibling write owners and do not ask them to create manual Git worktrees. Reserve ordinary subagents for the final read-only review after all repository tasks have stopped writing.

## Verify the operations worktree

1. Resolve the current Git root and confirm that its instructions identify it as the operations or control repository for the requested workspace.
2. Use `git worktree list --porcelain`, `git rev-parse --git-dir`, and `git rev-parse --git-common-dir` to confirm that the current path is a linked worktree rather than the primary checkout. Read its root `AGENTS.md`, current status, branch or detached state, and configured remotes.
3. Keep the main task in this operations worktree. Do not hand it to a sibling checkout or turn a sibling into the coordination root.
4. If the requested workspace mode was not started in an operations worktree, stop before mutation and ask the user to start or hand off the task there.

## Read instructions before touching a sibling

For every candidate target path, read every applicable root `AGENTS.md` and `AGENTS.override.md` before running a Git command in that repository, inspecting its source, editing instructions, or dispatching work there. When the task expands to another repository, read that repository's root instructions before proceeding. Read nested instruction files only when their subtree is part of the requested instruction scope.

When the operations guide is in mutation scope and lacks a correct route, add or align a concise routing rule with these semantics:

> Before inspecting, editing, testing, running commands in, or dispatching work to a sibling repository, read that repository's root `AGENTS.md`. If the scope expands to another repository, read its root instructions before proceeding. The operations guide owns cross-repository coordination, shared runtime, shared safety, and external authority. The target guide owns its codebase, commands, tests, and completion gates. Stop and report a conflict instead of guessing.

Adapt the wording to verified repository terms. Do not copy this skill or a personal absolute path into the generated file.

## Resolve the workspace scope

1. Resolve the operations root and every target with `git rev-parse --show-toplevel`.
2. Take targets only from the user's explicit scope or one verified canonical sibling list in the operations guide. Do not scan adjacent directories or include worktrees, archives, generated copies, or similarly named repositories.
3. Reject duplicate resolved roots. If candidate lists conflict or the intended target set remains ambiguous, stop before sibling mutation and request the exact roots.
4. Resolve every target to its saved Codex project and verify that it is a Git repository before task creation. A similarly named folder or project is not sufficient.
5. Record current default-branch, `origin`, open-pull-request, access, and dirty-state evidence per repository. A detached worktree can contain stale instructions, so compare with live `origin` and existing review surfaces before deciding that a new change or pull request is needed.
6. If a target has no usable saved Git project or managed-worktree task capability, mark that repository blocked. Do not replace the missing boundary with a projectless task, an ordinary subagent, or a manually nested worktree unless the user explicitly changes the workflow.

## Build one shared ownership packet

Before dispatch, create a concise in-memory packet that every repository task receives. Do not add a coordination artifact to a product repository merely to carry this packet. Include:

1. The exact operations root and target root.
2. The operations `AGENTS.md` path, relevant base and head identity, and any proposed operations-guide delta that affects the target.
3. The verified cross-repository ownership split and the repository-specific responsibilities expected to remain local.
4. The requested transformation mode and delivery authority.
5. Known open pull requests, dirty-state constraints, access gaps, and required validation surfaces.
6. The required result: changed instruction files or a verified no-op, validation evidence, branch and commit when applicable, and a pull-request URL when delivery is authorized.

Write task prompts directly. State the task, scope, authority, evidence, constraints, and required outcome without requester identity framing.

## Dispatch sibling writes to managed worktree tasks

1. Keep operations-repository edits in the user-started operations worktree.
2. Create one separate visible Codex task for each sibling repository that might need a change. Target that repository's saved project and select a managed worktree based on its default branch. Never combine independent repositories in one worktree task.
3. Dispatch directly from the operations task. Do not route this workflow through a Controller or add another coordination layer.
4. Unless the user overrides the execution settings, use `gpt-5.6-sol` with `high` reasoning for every repository worktree task. If that exact combination is unavailable, report the mismatch instead of silently selecting another model or effort.
5. Give every task exclusive write ownership of only its target repository's applicable `AGENTS.md` and `AGENTS.override.md` files. It must read the shared ownership packet, the operations guide, and its target instruction hierarchy before inspecting source or editing.
6. Require every task to check live `origin`, existing pull requests, and repository-native evidence before mutation. A meaningful delta proceeds through validation and, when delivery is authorized, its own branch, commit, push, and pull request. A covered or unsupported delta returns a verified no-op and does not create an empty pull request.
7. Run independent repository tasks in parallel only after their write sets and shared ownership packet are stable. Wait for every task, answer needs-feedback questions, and retain its exact authorized terminal artifact: final commit and pull-request head, validated local-diff snapshot, or no-op evidence.
8. Do not accept a task summary as final proof. Read the returned diff or exact pull-request head and verify the declared checks before the holistic review.

An explicit instruction to run this configured workspace workflow end to end includes task creation and separate pull-request delivery for meaningful AGENTS-only deltas. It never authorizes merge. A later user instruction can narrow the run to audit, local diffs, or selected repositories.

## Assign each instruction to one owner

Use this ownership split when reviewing semantic duplication:

| Concern | Operations repository | Owning sibling repository |
| --- | --- | --- |
| Canonical sibling map and work routing | Full owner | Short route only when local work depends on it |
| Shared runtime, orchestration, observability, browser profile, and shared services | Full owner | Name the dependency or entrypoint only; do not copy the procedure |
| Shared external-mutation and environment authority | Full owner | Retain local protections that must apply before or without operations routing |
| Repository mission, path map, entrypoints, architecture, and durable state | Route to owner | Full owner |
| Languages, frameworks, package manager, coding rules, and generated boundaries | None unless operations code uses them | Full owner |
| Repository commands, tests, documentation gates, compatibility, and completion evidence | None unless they apply to operations code | Full owner |
| Nested package or feature differences | None | Nearest owning subtree |

Fixed methodology and canonical language blocks required by the deterministic template are shared contract text, not evidence that operations-owned repository detail should be copied into every sibling.

## Remove duplication semantically

Classify every repeated instruction as one of:

1. `operations-owned` — keep the complete rule in the operations guide and at most one concise route in a sibling.
2. `repository-owned` — keep it only in the repository whose code, command, state, or evidence it governs.
3. `required-local-safety` — retain it where an agent must see it before following an operations route or when working directly in that repository.
4. `fixed-contract` — retain exact template or selected canonical language text required by the validator.
5. `stale-or-redundant` — remove it only after its authority, scope, operands, and gate are proven equivalent to the retained owner.

Do not de-duplicate by matching prose alone. Similar wording can protect different repositories, credentials, state, or side effects. Never remove a valid prohibition, exclusive owner, authority gate, compatibility promise, or evidence requirement merely because another repository has a nearby rule. When two guides claim the same concern with different semantics, report the conflict and preserve both until the owner is verified.

## Execute and validate per Git root

For each resolved repository:

1. Build its own inventory, evidence map, and semantic-preservation ledger.
2. Select audit, full alignment, narrow edit, or no-op independently.
3. Change only authorized `AGENTS.md` and `AGENTS.override.md` files.
4. Preserve unrelated dirty state. Use the target's managed worktree and leave its saved checkout untouched.
5. Run the applicable structure validator, semantic delta audit, `git diff --check`, and repository-defined instruction or Markdown checks.
6. Re-read the complete applicable instruction chain inside that repository.

After the per-repository checks, compare the proposed workspace hierarchy once more for ownership conflicts and semantic duplication. Do not require every repository to change. A verified no-op is a successful result.

## Run the final whole-workspace subagent review

Start this gate only after every repository worktree task has stopped writing and the main task has collected the exact final `AGENTS.md` hierarchy, base and head commits or local-diff snapshot identity, diffs, validation evidence, and pull-request links, local-diff evidence, or no-op evidence for the complete workspace.

Materialize a temporary read-only review bundle outside every repository. Give it one directory per resolved Git root and a manifest that records repository identity, source path, base commit, exact reviewed head commit or local-diff snapshot, pull-request URL, local-diff state, or no-op state, every applicable instruction path, and validation evidence. Populate it with the complete final contents of every applicable root and nested instruction file in scope, including unchanged applicable nested files whose rules can interact with a changed ancestor or descendant. Use the verified operations-worktree snapshot for unpushed content and commit-addressed content for delivered changes. Do not use task summaries or diffs as substitutes for the full files.

Spawn two independent read-only subagents in parallel. Use `gpt-5.6-sol` with `high` reasoning and give both reviewers the review-bundle path, complete workspace packet, and final file set, not only selected diffs or summaries. If that model and effort are unavailable, report the mismatch and keep the review gate blocked instead of silently substituting another configuration:

1. **Whole-workspace ownership reviewer:** Read the operations guide and every final applicable root and nested instruction file, including unchanged files in the applicable hierarchy. Build a concern-to-owner map and identify semantic duplication, contradictory routing, missing sibling-entry rules, misplaced operations detail, and codebase-specific guidance that was incorrectly centralized.
2. **Evidence and safety reviewer:** Read the same complete instruction set plus the owning repository evidence and semantic-preservation ledgers. Check commands, paths, architecture, compatibility, completion gates, portability, local standalone safety, and preserved prohibitions or authority boundaries.

The reviewers must not edit files, create worktrees, push, comment, approve, merge, or otherwise mutate GitHub or repository state. They must return only actionable findings with repository, file, claim, evidence, severity, and recommended owner. Do not give them the intended conclusion or ask them to confirm that the work is correct.

Wait for both reviewers and reconcile their findings against primary evidence. Route every accepted fix back to the visible task that owns that repository; the reviewers do not fix their own findings. Re-run affected repository validation. For delivered work, update the existing pull request rather than creating a replacement. For a local-only run, refresh the validated local-diff snapshot and review bundle without pushing or creating a pull request.

After fixes, send the exact updated content and updated head commits or local-diff snapshot identities back to the same reviewers for focused confirmation, or use equivalent replacement reviewers if those threads are unavailable. Finish only when both review lanes have no unresolved material finding. Report any accepted low-risk limitation or access gap explicitly instead of claiming full alignment.

## Keep delivery separate

Branches, commits, pushes, and pull requests belong to their owning Git repositories. Never combine sibling changes into one commit. Never merge as part of this workflow.

Report for every resolved root: instruction hierarchy read, changed files or no-op reason, operations-owned detail removed or retained, repository-specific detail added or retained, validation results, branch and commit when applicable, clickable pull-request link or validated local-diff state when applicable, dirty or access gaps, and remaining gate. Also report both whole-workspace reviewer verdicts and any finding that remains unresolved.
