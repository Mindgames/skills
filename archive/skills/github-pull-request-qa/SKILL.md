---
name: github-pull-request-qa
description: Create and post a plain-language GitHub PR QA comment that separates agent-runnable checks from human-only verification and gives non-technical testers exact surfaces, actions, and expected results.
---

# GitHub Pull Request QA

## Path Resolution (avoid missing-skill errors)

- Always open this skill using the absolute path from the active session skills list: `/Users/mathiasasberg/.codex/skills/public/github-pull-request-qa/SKILL.md`.
- Do not try repo-relative paths for this skill.

## Required companion skill

- Use [`$agent-browser-relay`](/Users/mathiasasberg/.agents/skills/agent-browser-relay/SKILL.md) when browser validation can be performed safely by an agent before asking for human sign-off.

## Workflow

1. Resolve the target PR
   - If the user gives a PR number, use it.
   - Otherwise detect from current branch:
     - `BRANCH=$(git branch --show-current)`
     - `gh pr list --head "$BRANCH" --state open --json number,url,title`
   - If no open PR is found, stop and ask for the PR number.
2. Gather context in plain language
   - Read PR metadata and description:
     - `gh pr view <number> --json title,body,url,baseRefName,headRefName`
   - Inspect changed files:
     - `gh pr diff <number> --name-only`
   - Extract user-visible behavior changes, impacted product surfaces, and setup constraints.
3. Classify QA work before drafting the comment
   - For each candidate check, classify it as either `Agent-runnable first` or `Human-only`.
   - Default to `Human-only` for Chrome extension popup/sidebar flows, permissions, onboarding auth handoffs, content-script behavior, and Grais flows that happen inside an active conversation.
   - Default to `Agent-runnable first` for website route rendering, navigation, copy checks, basic CTA/link behavior, and other browser checks that can be observed safely through [`$agent-browser-relay`](/Users/mathiasasberg/.agents/skills/agent-browser-relay/SKILL.md).
   - If the PR uses internal terms such as `agent-page entrypoint`, rewrite them into tester-facing surface names. If you cannot tell which surface is meant, ask the PR author before posting.
4. Run agent checks first when feasible
   - If the required browser context is available, run the `Agent-runnable first` checks with [`$agent-browser-relay`](/Users/mathiasasberg/.agents/skills/agent-browser-relay/SKILL.md).
   - Summarize what the agent already verified in the QA comment.
   - If relay setup or tab access is unavailable, note that agent prechecks were not run and continue with the human checklist.
5. Draft the QA comment
   - Write for a non-expert tester.
   - Keep short sentences, no jargon, no unexplained acronyms.
   - Include these sections in this order:
     - `## GitHub Pull Request QA`
     - `### What changed (plain language)`
     - `### Why we are testing this`
     - `### What the agent already verified`
     - `### What still needs a human`
     - `### Before you start`
     - `### Test steps`
     - `### Acceptance criteria`
     - `### If something fails`
6. Build checklist steps correctly
   - Every test step must be a checkbox item.
   - Every step must name the exact product surface, such as `Website page`, `Grais Chrome extension popup`, `Grais Chrome sidebar`, or `Grais inside a conversation`.
   - Every step must state the starting point, the action, and the expected result in plain language.
   - Use clear pass/fail language such as `you should see...` and `this should not happen...`.
7. Handle access details safely
   - Never post passwords, tokens, or secrets in the PR body or PR comment.
   - Internal environment notes and non-secret account identifiers are allowed when they are needed for QA.
   - If testers need credentials, point them to the approved internal source instead of posting them in the comment.
8. Post the comment on the PR
   - Always use a body file to avoid shell-escaping mistakes:
     - `BODY_FILE=$(mktemp)`
     - `cat > "$BODY_FILE" <<'EOF'` ... `EOF`
     - `gh pr comment <number> --body-file "$BODY_FILE"`
     - `rm -f "$BODY_FILE"`
9. Confirm in the final response
   - Return the PR link and tell the tester what surface they should open first.

## Comment Template

```markdown
## GitHub Pull Request QA

### What changed (plain language)
- ...

### Why we are testing this
- ...

### What the agent already verified
- ...

### What still needs a human
- ...

### Before you start
- Environment: ...
- Account or role needed: ...
- Feature flag or config: ...
- Access details: retrieve any required credentials from the approved internal source.

### Test steps
- [ ] 1. Human. Surface: Website page `/pricing`. Start at the signed-in dashboard. Click the pricing link in the header.
  - Expected result: you should land on `/pricing`, and the page should render without layout breakage.
- [ ] 2. Human. Surface: Grais Chrome extension popup. Start with the popup already open. Sign in with the QA account and open the onboarding action.
  - Expected result: you should stay inside the extension flow unless this PR explicitly changes the experience.
- [ ] 3. Human. Surface: Grais inside a conversation. Start from an existing supported conversation. Open Grais and send the first message.
  - Expected result: you should see the new state in the conversation surface, and this should not redirect you to a different product surface unless the PR says it should.

### Acceptance criteria
- [ ] Core flow works from start to finish.
- [ ] No visible regressions in related flow.
- [ ] Error state (if relevant) shows clear feedback.

### If something fails
- Comment on this PR with:
  - Step number
  - Product surface
  - What happened
  - What you expected
  - Screenshot or screen recording (if possible)
```

## Hard Rules

- Never post a QA comment without `What changed` and `Why we are testing this`.
- Never post steps without an exact surface, action, and expected result.
- Never assume the tester can read code, logs, or internal shorthand.
- Never post passwords, tokens, or secrets in the PR comment.
- If expected behavior or surface location is unclear, ask the PR author before posting the checklist.
