---
name: github-commit-push
description: Run repo-native verification and required routed workflows before committing and pushing, then optionally create a PR via GitHub CLI. Use when a user asks to commit/push changes or requests a pre-push verification workflow.
---

# Github Commit Push

## Overview

Provide a repeatable commit-and-push workflow that runs repo-native checks and required routed CI-gate workflows first, then optionally creates a PR with GitHub CLI.

## Path Resolution (avoid missing-skill errors)

- Always open this skill using the exact path from the active session skills list (normally `~/.agents/skills/github-delivery/SKILL.md`).
- Do not try repo-relative `.codex/skills/...` paths unless the session explicitly lists that exact path.

## Workflow

1. Preflight
   - Run `git status -sb` and `git branch --show-current`; confirm branch and scope.
   - Determine the issue number to auto-close in PR:
     - Detect issue number from branch name patterns such as `issue-123`, `feature/issue-123-*`, `fix/123-*`, `gh-123`, `#123`, `23-*`.
     - If no issue can be derived automatically, ask the user for the issue number before creating the PR.
     - Keep the issue number only if a single, confirmed target exists.
   - If the user wants only specific files, confirm the file list before staging; otherwise default to all changes.
2. Verify
   - Read the repository-local `AGENTS.md` first (and any project-local overrides it points to).
   - Build the verification plan from both:
     - the repo’s documented pre-commit checklist / commands in `AGENTS.md`
     - any `Required Workflow Routing` rules in `AGENTS.md`
   - Treat matching routed workflows as mandatory verification before commit/push, not optional follow-up work.
   - Determine whether a routed workflow is triggered from the actual diff (`git diff --name-only`, staged diff, and branch changes), not just from the user summary.
   - When a routed workflow points to a repo-local skill or local instructions, load and follow that resource before continuing.
   - Resolve repo-local skill paths from the active repository root, even when they live under repo-relative paths such as `.codex/skills/...` or `skills/...`.
   - For `docs-sync` specifically:
     - If `AGENTS.md` declares a `docs-sync` routed workflow and the diff plausibly touches behavior/contract/config surfaces, load the repo-local docs-sync skill/path and run the repo’s local docs-sync verification before commit/push.
     - Prefer a repo-provided wrapper command such as `pnpm docs:sync:check` when documented; otherwise run the exact repo-local command documented in the linked docs-sync skill or `AGENTS.md` (for example `bash scripts/docs_sync_check.sh origin/main`).
     - Report explicitly whether docs-sync was triggered, which command was run, and whether it passed.
   - Run only those repo-native verification commands and routed workflow checks.
   - If `AGENTS.md` is missing, or it defines neither usable checks nor usable routed workflow instructions, stop and ask before guessing broad commands.
   - If any command fails, stop and report the error.
3. Commit
   - Stage all changes: `git add -A`.
   - Summarize staged diff: `git diff --stat --cached`.
   - If no commit message is provided, generate a concise one based on the staged diff and proceed without asking.
   - Commit with `git commit -m "message"`.
4. Push
   - Push the current branch with `git push` (default behavior when nothing else is specified).
   - If no upstream is set, use `git push -u origin <branch>`.
5. PR (optional)
   - Ask whether to create a PR.
   - If yes and `gh` is available/authenticated:
     - Default to one implementation issue plus one PR. Do not create a separate release-tracking or delivery-wrapper issue unless the user explicitly asks for it or the work has distinct remaining non-code or post-merge tasks.
     - If a separate tracker is justified, check for an existing open tracker tied to the same implementation issue, branch, or title pattern before creating anything new. Reuse the existing tracker instead of creating duplicates.
     - Never create a wrapper issue that only restates the implementation issue for board visibility. Use the implementation issue, project status, or a true sub-issue instead.
     - Include issue closure metadata in the PR body using `Fixes #<issue-number>` (or `Closes #<issue-number>`) so merge will auto-close the issue.
     - Build a detailed PR body that follows the repository template (create `.github/pull_request_template.md` if missing).
     - Fill the template sections (Summary, Why, What changed, How, Testing, Notes, Checklist).
     - Add an explicit heading in the PR body such as:
       - `## Related issue`
       - `Fixes #<issue-number>`
     - Include test results and any warnings in Testing/Notes.
     - Never use inline `--body "<...>"` for multiline Markdown.
     - Write the PR body to a temp file with a quoted heredoc and use `--body-file`:
       - `BODY_FILE=$(mktemp)`
       - `cat > "$BODY_FILE" <<'EOF'` ... `EOF`
       - `gh pr create --title "<branch>: <summary>" --body-file "$BODY_FILE"` (add `--draft` if requested)
       - `rm -f "$BODY_FILE"`
     - Share the PR link.
     - Verify linkage is active before reporting success:
       - `gh pr view <pr-number> --json closingIssuesReferences --jq '.closingIssuesReferences[].number'`
       - Confirm `<issue-number>` is present.
    - If the issue must stay open, replace `Fixes` with `Refs` and clearly state why it is non-closing.
    - If `gh` is unavailable, explain how to proceed or skip PR creation.

## Hard rules

- Never hardcode one toolchain’s checks across all repos.
- Always derive verification commands and routed workflow checks from the active repo’s `AGENTS.md` instructions.
- Never bake repo-specific docs-sync behavior into this shared skill; keep repo-specific trigger details and commands in repo-local `AGENTS.md` files or repo-local docs-sync skills.
- If `AGENTS.md` declares required workflow routing, evaluate it during commit/push verification even when the workflow is not listed in the pre-commit checklist.
- Never invent a release-tracking wrapper issue by default; only allow one when it has distinct remaining work that the implementation PR will not close.
- Never use unquoted heredocs (`<<EOF`) for Markdown payloads.
- Never place Markdown backticks inside double-quoted shell variables when composing PR text.
