---
name: performance-audit
description: "Run an evidence-backed performance audit across one or more repositories, using parallel subsystem review. Use for backend, frontend, extension, worker, storage, network, rendering, or startup bottlenecks when prioritized findings and implementation-ready issues are required."
---

# Performance Audit

## Overview

Use this skill for read-first performance investigation that ends in decisions, not vague advice.

The default outcome is:

1. A prioritized audit with impact and evidence
2. A deduplicated set of implementation-ready GitHub issues

Do not implement fixes unless the user explicitly asks for that after the audit.

## Tool Order

Prefer tools in this order:

1. Local repo inspection and repo-native commands
2. Local `AGENTS.md` and repo-local instructions
3. Sub-agents for bounded parallel audit slices
4. Native GitHub functions for repo and issue context
5. `$github-issue` when creating issues
6. [`$agent-browser`](/Users/mathiasasberg/.agents/skills/agent-browser/SKILL.md) only when browser-based evidence is actually needed
7. `$agent-browser` attached-Chrome mode only when attached-tab verification is required

## Non-Negotiable Rules

- Read local `AGENTS.md` first.
- Treat this as an audit skill, not an implementation skill.
- Prefer evidence over guesswork.
- Use sub-agents for the initial review when the target has distinct subsystems or enough surface area to parallelize.
- Keep the main thread responsible for final synthesis, deduplication, severity ranking, and issue bundling.
- Do not create one issue per finding by default. Bundle related findings into the smallest set of implementation-ready issues that can reasonably ship.
- Separate correctness regressions from broader performance refactors when they should ship independently.
- Run a quick duplicate pass before creating any GitHub issue.
- Explain each issue boundary in one sentence so the user can see why findings were bundled or split.
- When human input is required, stop at the decision boundary, ask one concise
  question, and wait for the answer. Do not add a generic alert step to routine
  responses.

## Workflow

### 1. Scope The Audit

- Resolve the repo or parent project.
- Read local `AGENTS.md` and follow repo-local constraints.
- Determine the real audit surface:
  - backend or API hot paths
  - frontend or render pipeline
  - extension, worker, popup, or content scripts
  - storage, caching, sync, or persistence paths
  - network, messaging, streaming, or startup paths
- If the user already narrowed the scope, honor it. If not, audit the highest-risk runtime surfaces first.

### 2. Build The Parallel Audit Plan

- Split the audit into bounded slices that can be reviewed independently.
- Good sub-agent slices are:
  - backend request or storage hot paths
  - frontend render or hydration paths
  - extension worker, popup, or messaging paths
  - cross-cutting startup, caching, network, or sync overhead
- Give each sub-agent a disjoint review ownership and require evidence-backed findings with severity, impact, and file references.
- Keep the synthesis local. Do not ask sub-agents to decide the final issue structure.

### 3. Collect Local Evidence

- In parallel with sub-agents, inspect the highest-risk files locally.
- Prefer concrete evidence such as:
  - duplicated cold-start or mount-time fetches
  - duplicate startup routines that repeat storage, network, or sync work
  - repeated full-history or O(n) work on hot paths
  - full parse, full sort, or full reserialize work when only a tail slice or append is needed
  - duplicated startup work and recurring timers
  - storage read or write amplification
  - network or auth activity on cold-open paths
  - excessive message passing or serialization overhead
  - render paths that rebuild large lists or stringify large payloads on every render
  - whole-tree render work before virtualization or memoization boundaries
  - avoidable blob downloads, parsing, or cache misses
- When profiling or browser validation is required, use repo-native tooling first. Use browser tools only if local code inspection is insufficient.

### 4. Consolidate Findings

- Merge sub-agent output with local evidence.
- Remove duplicates and collapse near-identical findings that describe the same root cause.
- Rank findings by user-visible or system-visible impact:
  - `High`
  - `Medium-High`
  - `Medium`
  - `Low`
- Each finding must include:
  - short bottleneck statement
  - impact
  - evidence with file references
  - notes on scope boundaries or assumptions when relevant

### 5. Convert Findings Into Issue Candidates

- Group findings by implementation surface, not by file count.
- Prefer a small number of meaningful issues over fragmented tickets.
- Split issues when:
  - the work belongs in different repositories
  - the fixes have different rollout risk
  - a correctness regression should ship separately from a larger performance refactor
  - the work items are too large to execute coherently in one branch
- Keep contracts stable by default unless the performance gain clearly requires an interface change.
- Good default bundles:
  - one issue for a shared root cause such as blob-format amplification across read and write paths
  - one issue for startup or wake-budget churn inside the same worker or extension surface
  - one issue for popup or render hot paths when duplicate fetches and heavy rendering compound each other

### 6. Duplicate Pass

- Before creating issues, run a quick duplicate pass against existing open issues in the target repo or repos.
- Check for overlap by title, subsystem, branch of code, and described bottleneck.
- Reuse an existing issue when it already covers the same implementation surface closely enough.
- Create a new issue only when the work is genuinely new or materially sharper than the existing issue.

### 7. Create Implementation-Ready Issues

- Use `$github-issue` or an equivalent `gh issue create` flow.
- Each created issue should include:
  - `## Goal`
  - `## Background`
  - `## Scope`
  - `## Requirements`
  - `## Acceptance Criteria`
  - `## Constraints`
  - `## Out of Scope`
  - `## Done When`
- Write issues so another engineer or agent can implement them without redoing the audit from scratch.
- Prefer issue titles that name the bottleneck and the affected subsystem directly.

### 8. Final Output

- Return:
  - the consolidated audit summary
  - the created or reused issue links
  - the bundling rationale
  - any assumptions or unresolved measurement gaps
- If the user asked for audit only, stop before issue creation and return the issue candidates as a dry run.

## Issue Candidate Standard

When returning dry-run issue candidates, include for each candidate:

- proposed title
- root bottleneck
- why the grouped findings belong together
- key evidence paths
- whether it should stay separate from adjacent correctness work

## Default Output Shape

- Start with the top findings ordered by severity.
- Then show the bundled issue set with one line explaining why each issue boundary exists.
- Close with assumptions and the next useful action, usually issue planning or first implementation slice selection.

## Decision Matrix

Read [workflow-matrix.md](references/workflow-matrix.md) when the right behavior depends on repo shape, audit scope, duplicate risk, or issue bundling boundaries.

Read [session-pattern.md](references/session-pattern.md) for the concrete audit-to-issue pattern taken from session `019d3fc5-139f-7a11-85cd-28879b925bdd`.
