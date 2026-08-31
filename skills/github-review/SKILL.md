---
name: github-review
description: Audit GitHub pull requests, inspect review threads and checks, publish QA evidence, apply authorized fixes, resolve addressed feedback, and stabilize CI. Use for PR audits, review-comment resolution, failing GitHub Actions checks, or review-closeout work. Review-only requests do not authorize code or GitHub mutations.
---

# GitHub Review

## Select the mode

Load only the reference that owns the requested outcome:

- Read and address review comments: [address-comments-mode.md](references/address-comments-mode.md)
- Diagnose or fix failing CI: [fix-ci-mode.md](references/fix-ci-mode.md)
- Perform an evidence-backed PR audit: [pr-audit-mode.md](references/pr-audit-mode.md)
- Publish a plain-language QA comment: [qa-comment-mode.md](references/qa-comment-mode.md)
- Drive authorized feedback resolution to green: [review-resolve-mode.md](references/review-resolve-mode.md)

Use the bundled scripts for deterministic collection when applicable. Prefer
the GitHub plugin's current read APIs when available; do not duplicate its
entrypoints or patch plugin caches.

## Core contract

1. Read repository instructions, PR metadata, diff, review threads, and checks
   before reaching a verdict.
2. Separate findings from fixes. A review request is read-only unless the user
   authorizes implementation or the requested mode explicitly includes it.
3. Verify each finding against the current branch; stale comments are not
   authority.
4. For a change request, resolve the thread only after a pushed, verified
   change addresses it. If the agent disagrees with an inline finding, reply
   with evidence on that specific thread and leave it unresolved.
5. Never claim green checks from local tests alone, and never merge without
   explicit user authority.
6. Report actionable findings first, then validation and remaining gates.
7. Consume existing review feedback. Never request or create a Codex GitHub
   review, and never post `@codex review`; review invocation is outside this
   skill.
