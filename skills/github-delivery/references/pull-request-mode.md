---
name: github-pull-request
description: "Use when the user asks to create a pull request. Build a complete PR with structured change context, validation evidence, risks, rollback notes, and issue linkage while keeping manual QA in a separate companion skill."
---

# GitHub Pull Request

## Path Resolution (avoid missing-skill errors)

- Always open this skill using the absolute path from the active session skills list (for example `the active `github-delivery` pull-request mode`).
- Do not try repo-relative `.codex/skills/...` or `.agents/skills/...` paths unless the session explicitly lists that exact path.
- If you hit a missing-skill error from an old codex path, immediately re-open this skill from `the active `github-delivery` pull-request mode` and continue (do not retry repo paths).

## Optional Companion Skill (explicit only)

- Use `$github-review` QA-comment mode only when the user explicitly requests a QA handoff comment.
- Do not auto-invoke the QA companion as part of normal PR creation.

## Workflow

1. Confirm branch and scope
   - Run `git branch --show-current`.
   - If branch looks wrong for the requested work, ask for correction.
2. Gather change context
   - Run `git status -sb`.
   - Run `git diff --stat origin/$(git rev-parse --abbrev-ref @{upstream}..HEAD)` when upstream exists.
   - If no upstream exists, use `git diff --stat` and `git diff` against the likely target branch.
3. Decide PR title
   - Follow `type(scope): short imperative summary` format.
   - Keep title under 72 chars where possible.
4. Build PR body from required sections
   - Summary
   - Why this change
   - What changed (bullets grouped by feature/file area)
   - Files changed
   - Validation (exact commands + outcomes)
   - Risk and impact
   - Rollback plan
   - Related issues
   - Checklist
5. Identify related issue(s)
   - Prefer explicit issue from user/task context; use branch parsing only as fallback (examples: `issue-123`, `fix/123-...`, `feature/issue-123-*`).
   - For issue-driven PRs that should auto-close on merge, add exactly one explicit close line in the PR body: `Fixes #<issue>` (or `Closes/Resolves`).
   - If the issue should stay open, use `Refs #<issue>` and state why it is intentionally non-closing.
6. Push branch if needed
   - If branch has no upstream, run `git push -u origin <branch>`.
7. Pre-create guards (avoid `gh pr create` hard failures)
   - Check whether an open PR already exists for this branch:
     - `gh pr list --head <branch> --state open --json number,url`
     - If one exists, stop and report the existing PR link instead of creating a duplicate.
   - Check commit delta against intended base branch before create:
     - `git rev-list --count <base>..HEAD`
     - If count is `0`, stop and report "no commits to open PR against `<base>`" with next action:
       - verify current repo/branch, or
       - push the intended commits, or
       - switch to the correct branch.
8. Create PR
   - If the user requested draft, pass `--draft`.
   - Write the PR body to a temp file and use `--body-file` to avoid shell quoting/interpolation bugs with Markdown/backticks.
   - Preferred pattern:
     - `BODY_FILE=$(mktemp)`
     - `cat > "$BODY_FILE" <<'EOF'` ... `EOF`
     - `gh pr create --title "<title>" --body-file "$BODY_FILE"`
     - `rm -f "$BODY_FILE"`
   - Do not pass Markdown fragments with backticks through double-quoted shell variables or function args before writing the body file.
   - If `gh` auth is unavailable or the user is not in a GitHub environment, output the prepared title and body text for manual submission.
9. Verify issue auto-close linkage (issue-driven PRs only)
   - Run:
     - `gh pr view <number> --json closingIssuesReferences --jq '.closingIssuesReferences[].number'`
   - If the target issue number is missing, edit PR body and re-check before reporting completion.
10. QA handoff (explicit-only)
   - Do not auto-invoke `$github-review` QA-comment mode during PR creation.
   - Invoke it only if the user explicitly asks for a QA comment.
   - Never add QA checklist/test-step sections to the PR body.
11. Report back
   - Include PR link if created, target branch, and review expectations.
   - Ask explicitly what should be prioritized in review.

## PR body template

```markdown
## Summary
- ...

## Why
- ...

## What changed
- ...

## Files changed
- ...

## Validation
- Command: `...` - Result: ...
- Command: `...` - Result: ...

## Risks and impacts
- ...

## Rollback plan
- ...

## Related issues
- Fixes #123 (required for issue-driven auto-close PRs)

## Checklist
- [ ] Validation commands documented
- [ ] No obvious regressions found in automated checks
- [ ] Documentation updated where needed
- [ ] Rollback path documented
```

## Hard rules

- Never submit a PR without a validation section.
- Never submit an issue-driven PR without explicit issue linkage in `## Related issues`.
- Never claim an issue will auto-close unless `closingIssuesReferences` contains that issue number.
- Keep the PR body limited to deterministic validation evidence, not manual QA instructions.
- Never use unquoted heredocs (`<<EOF`) for PR body Markdown content.
- Never auto-invoke `$github-review` QA-comment mode; only run it on explicit user request.
- Never claim tests passed without listing exact commands and outputs.
- Do not include secrets, credentials, or internal URLs in the PR description.
- Ask before adding reviewers or labels if they were not provided.
- Never merge a PR automatically; only merge when the user explicitly instructs it.

## Optional metadata enrichment with gh

- Use `gh pr create` and `gh pr view` for consistency checks.
- If labels are requested, add them after creation:
  - `gh pr edit <number> --add-label <label>`
- If reviewers are requested:
  - `gh pr edit <number> --add-reviewer <users>`
