---
name: project-skill-audit
description: Compare a project's recurring Codex workflows with its local and global skills to recommend evidence-backed keeps, updates, merges, retirements, or new skills. Use for project skill audits; do not use for generic skill brainstorming.
---

# Project Skill Audit

## Outcome

Identify the smallest high-value skill surface justified by real project history. Prefer updating or consolidating an existing skill over creating a duplicate.

This is read-only by default. Do not create, rewrite, move, or delete skills unless the user separately authorizes implementation.

## Evidence Order

1. Establish the repository root and read applicable `AGENTS.md`, project guidance, validation docs, plans, and current workflow authority.
2. Use the memory summary already in context when available.
3. Resolve the memory base from `$CODEX_HOME`, falling back to `~/.codex`; search `memories/MEMORY.md` by repo name, basename, exact `cwd`, and distinctive paths.
4. Open only the 1-3 most relevant files under `memories/rollout_summaries/`.
5. Search raw `sessions/` JSONL only when exact prompts, commands, errors, or diffs are missing from summaries.
6. Treat memory as historical routing evidence; verify drift-prone claims against current repository truth.

## Skill Inventory

Scan project-local surfaces before global ones:

- `.agents/skills/*/SKILL.md`
- `.codex/skills/*/SKILL.md`
- `skills/*/SKILL.md`
- corresponding `agents/openai.yaml` files

Then compare with installed global skills under `$CODEX_HOME/skills`, `~/.agents/skills`, and exposed plugin/runtime skills available in the session. Record trigger, scope, authority paths, validation contract, overlap, last observed evidence, and repository ownership.

## Analysis Workflow

1. Extract recurring procedures, not merely recurring topics.
   - Repeated validation sequences, failure shields, ownership boundaries, root causes, authority surfaces, and rediscovered commands are strong evidence.
   - A one-off bug or theme is not a skill candidate.

2. Compare history to current skills.
   - Identify stale triggers, paths, commands, governance, metadata, output contracts, and missing safeguards.
   - Check whether `SKILL.md` and `agents/openai.yaml` disagree.
   - Flag entrypoints that are tutorial-heavy, oversized, broken, or semantically overlapping.

3. Classify each recommendation.
   - `keep`: current, distinct, and repeatedly useful.
   - `update`: right scope, but evidence shows drift or missing guardrails.
   - `merge`: two entrypoints represent one operational workflow.
   - `retire`: obsolete authority, superseded capability, broken route, or no defensible maintenance value.
   - `new`: repeated project-specific workflow not covered by an existing local or global skill.

4. Rank by value.
   - Weight recurrence, severity avoided, time saved, context uniqueness, confidence, maintenance cost, and blast radius.
   - Distinguish observed zero use in the inspected window from lifetime-never-used.

## Evidence Standard

- Cite the session/rollout count and date window behind usage claims.
- Name the current repo artifact that confirms or contradicts historical guidance.
- State uncertainty when retained session history is incomplete or pruned.
- Never invent recurrence, and never treat memory-only facts as confirmed current.
- Include whether each proposed edit touches a Git repository and which one.

## Output

Return a compact audit:

1. Scope, sources, date window, and evidence limitations.
2. Existing skill inventory with repository ownership and observed use.
3. Ranked `update`, `merge`, and `retire` recommendations with evidence and highest-value change.
4. New-skill recommendations only where no existing skill can cleanly own the workflow.
5. Recommended execution order, expected reduction in exposed surface, and Git/non-Git impact.

## Deferred Reference

Read [references/legacy-guide.md](references/legacy-guide.md) only when the expanded search checklist, naming guidance, or historical recommendation rules are useful. Do not inherit its former mandatory memory-write routine.
