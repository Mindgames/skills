# Satcom Cycle Write-Back

Use this contract only after the planning run has current-enough evidence and a real parent-run identifier.

## Canonical paths

Write the report pair under the Satcom operator control plane:

- `/Users/mathiasasberg/Projects/satcom/operator/daily_notes/project-cycle-sync/<YYYY-MM-DD>-<project-slug>-milestone-cycle-sync.md`
- `/Users/mathiasasberg/Projects/satcom/operator/daily_notes/project-cycle-sync/<YYYY-MM-DD>-<project-slug>-milestone-cycle-sync.json`

Use the parent project slug, such as `grais`, rather than a child repository slug. Do not write cycle reports under `projects/*/reports/` or a product repository.

If Satcom is unavailable, report that the canonical write-back is blocked. Do not invent a fallback authority or publish a repo-local report that could be mistaken for canonical Satcom state.

## Write gates

Before the first write:

1. Confirm the latest priority sync is no older than seven days or label the report conservative/stale.
2. Confirm live GitHub and board evidence is fresh enough for every proposed mutation.
3. Resolve the real current parent session/thread identifier.
4. Confirm the report represents a material current run rather than silently reusing an older same-day artifact.
5. Keep subagents read-only for shared Satcom outputs; the parent run owns both files.

Do not invent provenance values or use placeholders such as `manual-local-run`.

## Required Markdown sections

- `Sources And Freshness`
- `Parent Scope`
- `Milestones`
- `Issue And PR Reconciliation`
- `Cycle Load`
- `AI-Ready Queue`
- `Proposed GitHub Mutations`
- `Risks And Blocked Decisions`
- `Approval Contract`
- `Next Step (Do This Now)`
- `Provenance`

## Required JSON fields

```json
{
  "artifact_date": "YYYY-MM-DD",
  "project_slug": "string",
  "repos": ["owner/repo"],
  "sources": [{"path_or_url": "string", "observed_at": "ISO-8601", "fresh": true}],
  "milestones": {
    "current": {"name": "string", "target": "YYYY-MM-DD", "done_when": ["string"]},
    "next": {"name": "string", "target": "YYYY-MM-DD", "done_when": ["string"]}
  },
  "reconciliation": {
    "resolved_by_pr": [],
    "partially_covered": [],
    "unlinked_progress": [],
    "needs_human_review": []
  },
  "cycle_load": {"capacity": "number|string", "planned": "number|string", "slack": "number|string"},
  "proposed_github_mutations": [],
  "approval_contract": {
    "project": "string",
    "target_links": [],
    "planned_mutations": [],
    "owner_mode": "Agent|Human|Hybrid",
    "why_now": "string",
    "fallback": "string"
  },
  "provenance": {
    "producer_thread_id": "string",
    "producer_run_timestamp_utc": "ISO-8601"
  }
}
```

## Completion gate

A planning run is complete when both files reflect the current run and the user-facing summary matches them. If a write gate fails, return a blocked report and do not make GitHub mutations.
