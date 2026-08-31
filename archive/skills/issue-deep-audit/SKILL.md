---
name: issue-deep-audit
description: Use when Codex should deeply audit a rough task or GitHub issue before implementation or issue creation. Runs read-only, grounds scope in repo/GitHub evidence, checks duplicates and stale assumptions, uses sub-agents for evidence and critic passes, and adds current research only when freshness can change the issue shape.
---

# Issue Deep Audit

Use this skill when the right next step is issue exploration, not implementation.

Default outcome:
1. Resolve the target and constraints.
2. Audit the task in read-only mode.
3. Propose the smallest correct issue set.
4. Create issues only after explicit user acceptance.

## Hard Rules

- Read local `AGENTS.md` first.
- Stay read-only: no code edits, branches, commits, PRs, labels, or board changes while auditing.
- Prefer native evidence first: repo files, local plans, `git`, tests, and GitHub issue/PR metadata.
- Do not ask the user for facts that can be recovered from local or GitHub sources.
- Challenge weak, stale, duplicate, or over-bundled framing directly.
- Use current external research only when freshness can change whether the issue exists, how it splits, or which native solution is best.
- Use sub-agents for non-trivial multi-surface audits, including at least one critic pass before finalizing a non-trivial issue set.
- Keep final synthesis and issue-boundary decisions in the main thread.
- Run a duplicate/stale-work pass before proposing or creating any new issue.
- Create issues only after explicit acceptance of the proposed issue set.
- Resolve personal skill docs through absolute paths from the skill registry; if a related-skill read fails with `No such file or directory`, retry once with the absolute home-scoped path and continue.

## Evidence Checklist

Establish access to the relevant sources before synthesis:
- repo instructions and nearest `AGENTS.md`
- project docs, plans, tasks, and recent dated notes
- relevant codepaths, tests, schemas, and runtime boundaries
- local `git` state and recent commits when freshness matters
- GitHub issues, PRs, labels, milestones, and comments for the target repo
- external primary sources only when the task depends on fast-moving tooling, APIs, models, libraries, platform rules, or vendor capabilities

## Sub-Agent Pattern

Use sub-agents only for bounded parallel work. Good slices:
- evidence scout: codepaths, ownership, dependencies, adjacent work
- duplicate/stale scout: existing issues, PRs, already-done proof
- freshness scout: narrow current-source check when external change matters
- critic: attack the proposed split, assumptions, and missing constraints

Do not delegate the final issue decomposition decision.

## Workflow

1. Resolve target shape:
   - existing GitHub issue
   - rough task request
   - bug report or exploration prompt
2. Build the investigation plan:
   - likely implementation surfaces
   - ownership and rollout boundaries
   - tests and missing coverage
   - stale, duplicate, or already-done risks
   - external assumptions that require current verification
3. Run the read-only audit:
   - inspect local files and GitHub state
   - use sub-agents where useful
   - keep unresolved facts explicit
   - run narrow `$research-ops` only when it can change the decision
4. Consolidate:
   - current understanding
   - relevant surfaces
   - risks and unknowns
   - duplicate or stale-work check
   - proposed issue set
   - recommendation
5. Gate issue creation:
   - stop after the proposal unless the user explicitly approves creation
   - after approval, run one more duplicate check and create implementation-ready issues

## Tool Routing

- `$research-ops`: only for decision-shaping current research; request exact dates and primary sources.
- `$github-issue`: only after the user accepts the proposed issue set.
- `$agent-browser`: only when browser evidence is genuinely required.

## Issue Proposal Contract

For each proposed issue, include:
- title
- repo
- goal
- scope
- why it is bundled or separate
- key evidence paths or links
- dependency and freshness notes
- whether it assumes a native solution, existing dependency, or newly viable external capability

If a critic or research pass changed the recommendation, say what changed and why.

## References

- [workflow-matrix.md](references/workflow-matrix.md)
- [output-pattern.md](references/output-pattern.md)
