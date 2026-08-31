# Workflow Matrix

## Target Shape

| Situation | Action |
|---|---|
| Existing GitHub issue with enough detail | Audit it directly and verify whether it should stay one issue |
| Rough task with no issue | Explore the codebase first, then propose issue candidates |
| Task appears stale, duplicate, or already solved | Surface the evidence before proposing new issues |

## Sub-Agent Split

| Situation | Action |
|---|---|
| One narrow codepath | Keep most work local and use at most one sidecar pass |
| Multiple subsystems or repos | Split by subsystem or repo |
| High ambiguity about done-state or duplication | Give one sub-agent explicit duplicate or stale-work ownership |

## Issue Splitting

| Situation | Action |
|---|---|
| Same root task and same rollout surface | Keep it as one issue |
| Different repos or ownership surfaces | Split into multiple issues |
| Correctness fix mixed with larger refactor | Usually split |
| One issue would be too vague or too large to execute | Split into staged issues |

## Creation Gate

| Situation | Action |
|---|---|
| User asked for exploration only | Stop after the proposed issue set |
| User asked for issue creation but has not explicitly accepted the issue set yet | Stop and ask for acceptance |
| User explicitly accepted the issue set | Run duplicate pass, then create issues |

## Duplicate Handling

| Situation | Action |
|---|---|
| Existing issue clearly covers the same implementation surface | Reuse it |
| Existing issue is adjacent but underspecified | Create a sharper issue only if it materially improves executability |
| Duplicate status is unclear | Report the overlap and ask before creating noisy backlog |
