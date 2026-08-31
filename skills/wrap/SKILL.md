---
name: wrap
description: "Compatibility entrypoint for explicit $wrap invocations. Run complete GitHub delivery closeout through github-delivery end-to-end mode: verify, commit, push, create or reuse the PR, wait while an eyes reaction marks active review, resolve findings after eyes is removed, require the PR to be out of draft, then merge when every substantive gate is objectively clear and sync the base branch. Thumbs-up or no reaction is non-blocking."
---

# Wrap

Preserve the previous explicit skill name without duplicating its workflow.

1. Read and follow [GitHub Delivery](../github-delivery/SKILL.md).
2. Load its [end-to-end mode](../github-delivery/references/end-to-end-mode.md).
3. Load [GitHub Review](../github-review/SKILL.md) and its
   [review-resolve mode](../github-review/references/review-resolve-mode.md)
   when review or CI stabilization is required.
4. Before merging, run the monitoring contract from
   `$github-pull-request-review-resolve`. Inspect the initial PR post through
   GitHub's issue reactions API. Any `eyes` (`👀`) reaction means review is
   active and is a hard no-merge gate. Do not add, remove, or replace reactions.
5. While `👀` exists, do not merge and do not exit solely because review is
   active. Keep polling until every `👀` reaction is removed. Then refresh
   the current PR head, top-level and inline feedback, non-outdated review
   threads, and checks; fix, validate, commit, and push every valid new finding.
   After a verified fix reaches the current PR head, reply on its specific
   inline thread with commit and validation evidence, resolve it in the same
   cycle, and refresh to confirm resolution. If the agent disagrees with a
   suggestion, reply with evidence on that specific thread and leave it
   unresolved for reviewer or maintainer disposition.
6. After every push, review event, thread resolution, or check transition,
   return to the initial-post reaction check. If `👀` appears again, wait for
   its removal and repeat the complete feedback and check refresh. A `+1`
   (`👍`) reaction or no reaction is non-blocking.
7. Treat explicit `$wrap` invocation as authority to merge the exact pull
   request handled by this run only after fresh review-thread, check, draft,
   required-proof, repository-rule, and mergeability gates are objectively
   clear. The same fresh snapshot must show no `👀`. If every substantive
   gate is clear, proceed to merge when the initial post has `👍` or no
   reaction.
8. Require fresh GitHub metadata to report `isDraft=false` immediately before
   merge. Never merge a draft pull request. If `isDraft=true`, keep the PR
   unmerged and report the exact remaining gate; do not treat `👍`, no
   reaction, or otherwise-clear checks as permission to bypass draft status.
9. Finish on the pull request base branch, fast-forward synchronized, and
   report the final Git and GitHub state.
