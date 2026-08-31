# Sub-Agent Prompt Pack

Use these as starting shapes. Keep prompts task-local and avoid leaking your conclusions.

## Codepath And Ownership Map

```text
Read-only audit. Map the codepaths, owners, and tests most relevant to this issue.
Focus on where the behavior actually lives today, what modules would need to change, and any obvious hidden dependencies.
Return prioritized findings only with concrete file references and short rationale.
```

## Stale Or Already-Done Check

```text
Read-only verification. Determine whether this issue still represents undone work.
Check current code, nearby tests, and linked artifacts for signs the behavior is already implemented, superseded, or blocked.
Return evidence only, with concrete references and confidence notes.
```

## Bundling And Dependency Scan

```text
Read-only backlog audit. Inspect adjacent issues, linked docs, and nearby code surfaces to decide whether this issue should stay standalone or be bundled with related work.
Optimize for shared root cause, rollout surface, and validation overlap.
Return a short recommendation with evidence paths.
```

## Implementation Critic Pass

```text
Fresh-eyes review. Inspect this implementation or patch and identify prioritized risks, regressions, missing tests, and complexity drift.
Do not assume the issue should have been implemented; judge the implementation on its actual behavior and boundaries.
Return findings only with concrete file references.
```
