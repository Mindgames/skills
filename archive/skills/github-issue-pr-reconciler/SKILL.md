---
name: github-issue-pr-reconciler
description: Reconcile open GitHub issues against merged pull-request evidence and safely close stale issues only when closure proof is explicit. Use when issues remain open after merge, when running repo hygiene sweeps, or when you need a discover-first/apply-second reconciliation pass across one or many repositories.
---

# GitHub Issue/PR Reconciler

Run deterministic reconciliation for stale-open issues after PR merges.

## Root and Scope Guard (Mandatory)

1. Never run repo-bound git commands from an unvalidated parent folder.
2. If running from a parent folder, operate only on explicitly declared child repos.
3. For each child repo, resolve and validate one canonical repo root before any git usage:

```bash
TARGET_REPO_ROOT='<absolute-child-repo-path>'
git -C "$TARGET_REPO_ROOT" rev-parse --is-inside-work-tree >/dev/null || {
  echo "Not a git repo: $TARGET_REPO_ROOT" >&2
  exit 1
}
```

4. If repo-root validation fails, stop for that repo and do not retry the same failing path in the same run.

## GitHub Repo Binding Guard (Mandatory)

If any `gh` command is used for issue/PR reads or mutations, always include explicit repository binding:
- `gh issue ... --repo owner/name`
- `gh pr ... --repo owner/name`
- `gh api ... -R owner/name`

Do not rely on ambient cwd for repo selection.

## Shell Quoting Guard (Mandatory)

Apply `/Users/mathiasasberg/.codex/skills/private/shell-glob-safe-paths/SKILL.md` before executing any command argument that contains `?`, `&`, `[`, `]`, `(`, `)`, `*`, or spaces. This is required for `gh api` query strings, bracketed route paths, and git object specs.

## Workflow

1. Resolve scope first.
- Use `--repos owner/repo owner/repo` for explicit scope.
- Use `--root <path>` to auto-discover GitHub repos from local git remotes (global sweep mode).

2. Run discover mode first (no mutations).
```bash
repos=(Replypilot/grais-api Replypilot/grais-chrome)
for repo in "${repos[@]}"; do
  repo_slug="${repo##*/}"
  output_dir="/Users/mathiasasberg/Projects/satcom/projects/grais/reports/issue-pr-reconciler/${repo_slug}"
  mkdir -p "$output_dir"
  python3 scripts/reconcile_issues_prs.py discover \
    --repos "$repo" \
    --days 30 \
    --output-dir "$output_dir"
done
```

3. Review report classes before any close action.
- `close_ready`: high-confidence explicit closure evidence from a merged PR.
- `link_only`: issue is mentioned by a merged PR but no explicit closure directive.
- `needs_human_review`: ambiguous linkage.

4. Run apply mode only after approval.
```bash
repos=(Replypilot/grais-api Replypilot/grais-chrome)
for repo in "${repos[@]}"; do
  repo_slug="${repo##*/}"
  output_dir="/Users/mathiasasberg/Projects/satcom/projects/grais/reports/issue-pr-reconciler/${repo_slug}"
  mkdir -p "$output_dir"
  python3 scripts/reconcile_issues_prs.py apply \
    --repos "$repo" \
    --days 30 \
    --output-dir "$output_dir" \
    --yes
done
```

5. Use generated artifacts for auditability.
- `<timestamp>-issue-pr-reconcile.json`
- `<timestamp>-issue-pr-reconcile.md`
6. Fresh artifact rule:
- Every processed repo in a run must produce a fresh current-run timestamped artifact pair.
- Never treat an earlier same-day report as sufficient.
- If a project-level aggregate summary is produced, it must also be generated fresh for the current run.
- Current-run counts and summaries must be computed from the artifacts generated in the current run only.

## Safety Rules

- Never close from inference alone.
- Close only when merged-PR evidence is explicit and high-confidence.
- Keep ambiguous cases open and classify as `needs_human_review`.
- Default to discover mode.
- If confidence is below high, do not mutate issue state.
- Do not close, label, or comment in a repository unless that repository was explicitly declared in scope.
- Do not run reconciliation mutations against Satcom repo issues unless Satcom is explicitly included in `--repos`.

## Evidence Rules

`close_ready` requires merged PR evidence in one of these forms:
- PR body uses explicit close keywords referencing the issue (`fixes`, `closes`, `resolves`).
- Explicit same-repo issue URL with close keywords.

Anything else remains non-closing (`link_only` or `needs_human_review`).

## Output Contract

Every run should output:
- Scanned repos and date window.
- Counts for open issues, merged PRs scanned, and each class.
- Exact issue and PR URLs per decision.
- Whether mutations were performed.
- Whether the artifacts were freshly generated for the current run.

## Satcom Write Fence (Mandatory)

When writing local artifacts during reconciliation:
- Allowed Satcom write targets:
  - `/Users/mathiasasberg/Projects/satcom/projects/*/reports/issue-pr-reconciler/**`
- Allowed fallback when Satcom path is unavailable:
  - `<repo-root>/.codex/reports/issue-pr-reconciler/**`

Do not write to other Satcom control-plane files (`tasks.md`, `projects/*/PROJECT.md`, `operator/daily_notes/**`) from this skill.
