# Workflow Matrix

## Audit Scope

| Situation | Action |
|---|---|
| Single repo with one dominant runtime surface | Use 2-3 sub-agent slices max |
| Parent project with multiple repos or runtimes | Audit by repo or subsystem, then consolidate centrally |
| User gave a narrow scope | Stay inside that scope unless an adjacent bottleneck is impossible to ignore |

## Sub-Agent Split

| Situation | Action |
|---|---|
| Backend and frontend or extension both matter | Split them into separate sub-agent passes |
| Cross-cutting startup, network, cache, or sync paths exist | Give one sub-agent explicit cross-cutting ownership |
| Small repo with one clear hot path | Keep most work local and use at most one sidecar audit pass |

## Issue Bundling

| Situation | Action |
|---|---|
| Several findings share one root bottleneck | Bundle them into one issue |
| Duplicate fetches, redundant startup sync, and recurring wakeups hit the same surface | Usually bundle them into one startup-performance issue |
| Full parse, sort, and reserialize work all come from the same persistence shape | Usually bundle them into one storage or history hot-path issue |
| Duplicate mount fetches and heavy render work compound on the same UI open path | Usually bundle them into one popup or render-performance issue |
| Findings require different repos or rollout paths | Split into separate issues |
| Correctness regression is entangled with a broader performance refactor | Usually split it into its own issue |
| Findings are weak, duplicate, or not implementation-ready | Do not create issues yet |

## Duplicate Handling

| Situation | Action |
|---|---|
| Existing issue covers the same implementation surface | Reuse it |
| Existing issue is adjacent but too broad or vague | Create a sharper issue only if it materially improves executability |
| Duplicate status is unclear | Report the overlap and ask before creating noisy issues |

## Output Mode

| Situation | Action |
|---|---|
| User asked for audit and issues | Audit, bundle, duplicate-check, then create issues |
| User asked for audit only | Stop after the deduplicated issue-candidate set |
| Evidence is incomplete | Report the highest-confidence findings and clearly mark the gaps |
