# Session Pattern

Source example: session `019d3fc5-139f-7a11-85cd-28879b925bdd`

## Pattern To Reuse

1. Read the repo and split the audit into parallel subsystem passes.
2. Inspect high-risk paths locally while sub-agents gather additional evidence.
3. Consolidate the findings into one prioritized audit.
4. Deduplicate overlapping findings.
5. Bundle findings into a small set of implementation-ready issues.
6. Run a quick duplicate pass before issue creation.
7. Create issues with titles that name the bottleneck and subsystem directly.

## What Was Good About The Example

- It did not stop at a raw audit report.
- It grouped findings by implementation surface instead of one issue per bullet.
- It kept correctness regressions separate from larger performance refactors.
- It preserved public contracts by default.
- It made the next step obvious: turn the created issues into an implementation plan.

## What To Preserve

- Parallel audit passes
- Evidence-backed severity ranking
- Small, coherent issue set
- Duplicate-aware issue creation
- Clear assumptions section in the final report

## Useful Bottleneck Shapes

- duplicate cold-start or mount-time fetches
- repeated startup sync or worker wake work
- full-history parse, sort, or serialization on hot paths
- render paths that rebuild large lists from scratch on every update
- recurring timers or alarms that magnify existing overhead
