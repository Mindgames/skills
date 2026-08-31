---
name: github-pull-request-review-resolve
description: Compatibility entrypoint for explicit $github-pull-request-review-resolve invocations. Treat an eyes reaction on the initial PR post as active review, wait until it is removed, then apply legitimate new PR fixes, resolve current review threads, and stabilize checks through github-review review-resolve mode. Thumbs-up or no reaction is non-blocking. Report merge readiness but never merge.
---

# GitHub Pull Request Review Resolve

Preserve the previous explicit skill name without duplicating its workflow.

1. Read and follow [GitHub Review](../github-review/SKILL.md).
2. Load its [review-resolve mode](../github-review/references/review-resolve-mode.md).
3. Treat this invocation as authority to implement legitimate feedback, push
   verified fixes, reply with evidence, resolve addressed threads, and repair
   CI until the pull request is green or genuinely blocked.
4. Inspect the initial PR post, not the latest comment. Read the root
   pull-request reactions through GitHub's issue reactions API. Any `eyes`
   (`👀`) reaction on that post means review is active and blocks completion
   or merge readiness. Do not add, remove, or replace reactions yourself.
5. While `👀` exists, do not merge or declare the pull request ready. Keep
   polling the initial-post reactions until every `👀` reaction is gone. Do
   not treat waiting for `👀` removal as a terminal blocker or exit solely
   because review is still active.
6. Once `👀` is gone, immediately refresh the current, non-outdated review
   threads, top-level and inline feedback, PR head, and checks. Verify every new
   finding against the current head; fix, validate, commit, and push valid
   findings. After a verified fix reaches the current PR head, reply on its
   specific inline thread with commit and validation evidence, resolve it in
   the same cycle, and refresh to confirm resolution. If the agent disagrees
   with a suggestion, reply with evidence on that specific thread and leave it
   unresolved for reviewer or maintainer disposition.
7. After every push, review event, thread resolution, or check transition,
   return to the reaction check before evaluating readiness. If `👀` appears
   again, resume waiting until it is removed, then refresh and process all new
   findings again.
8. Complete and report the pull request as ready to merge only when a fresh
   snapshot shows no `👀`, no unresolved current review thread, and no failing
   or pending required check. A `+1` (`👍`) reaction or no reaction is
   non-blocking when every other gate is clear.
9. Never merge. Merging remains a separate explicit authorization boundary.
