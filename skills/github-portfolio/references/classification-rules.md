# Classification Rules

Use these classes when reconciling open issues against merged PRs.

## close_ready

Close only when all conditions hold:
- Issue is currently open.
- Evidence PR is merged.
- PR body contains an explicit close keyword and same-repo issue reference.

Accepted close keywords:
- `fixes`
- `fixed`
- `fix`
- `closes`
- `closed`
- `close`
- `resolves`
- `resolved`
- `resolve`

Accepted reference shapes:
- `#123`
- `owner/repo#123`
- `https://github.com/owner/repo/issues/123`

## link_only

Keep open when:
- Issue is referenced by merged PR, but close keyword evidence is missing.

## needs_human_review

Keep open and flag when:
- Evidence is conflicting.
- Cross-repo linkage is unclear.
- Confidence is below high.

## Mutation rule

- Default is discover/report only.
- Apply mode requires explicit approval (`--yes`) and closes only `close_ready`.
