# Agent Skills

Canonical source for Mathias-authored reusable agent skills.

## Source Ownership

The 29 packages under `skills/` are active canonical sources, including every
currently deployed Mathias-authored global skill. Copies installed under
`~/.agents/skills` are shared deployment outputs and must not be edited as the
source of a published change. Codex discovers this shared root directly;
`~/.codex/skills` is reserved for Codex-managed system packages and temporary
migration compatibility only.

Project-specific operational skills remain in their owning project repository
and are not part of this global catalog.

Retired entrypoints live under `archive/skills/`. They remain recoverable from
this repository and Git history but are intentionally outside active skill
discovery. `codex-agents-backup` is recovery storage, not an authoring surface.
System, third-party, and plugin-cache skills remain owned by their upstream
packages and are not copied here merely to complete the catalog.

See [Skill Selection](docs/skill-selection.md) for workflow boundaries.

## GitHub Workflows

The former GitHub workflow family is consolidated into four primary public
entrypoints. Each primary entrypoint routes detailed modes through references
and scripts instead of competing triggers.

- [`github-delivery`](skills/github-delivery/SKILL.md): sync, branch, verify,
  commit, push, and pull-request creation.
- [`github-review`](skills/github-review/SKILL.md): PR audit, review feedback,
  QA comments, and CI stabilization.
- [`github-issue`](skills/github-issue/SKILL.md): author and publish one
  implementation-ready issue.
- [`github-portfolio`](skills/github-portfolio/SKILL.md): issue/PR
  reconciliation, agent classification, milestones, and issue queues.

Three explicit-only compatibility entrypoints preserve established invocation
names without duplicating implementation logic:

- [`github-pull-request`](skills/github-pull-request/SKILL.md) routes to
  `github-delivery` pull-request mode.
- [`github-pull-request-review-resolve`](skills/github-pull-request-review-resolve/SKILL.md)
  routes to `github-review` review-resolve mode.
- [`wrap`](skills/wrap/SKILL.md) routes to `github-delivery` end-to-end mode.

Install one workflow globally with:

```bash
npx skills add Mindgames/skills@github-delivery -g
```

## Consolidated Skills

- [`deep-review`](skills/deep-review/SKILL.md) owns code triage, maintainability,
  refactor, and branch-closeout review modes.
- [`issue-execution-gate`](skills/issue-execution-gate/SKILL.md) owns rough issue
  audits and go/no-go planning.
- [`agent-browser`](skills/agent-browser/SKILL.md) owns CLI browsing and attached
  Chrome relay selection; the relay server remains runtime-only infrastructure.
- [`html-research-reports`](skills/html-research-reports/SKILL.md) owns both
  single HTML artifacts and multi-source reports.
- [`grais-ops`](skills/grais-ops/SKILL.md),
  [`grais-docs`](skills/grais-docs/SKILL.md), and
  [`grais-adr`](skills/grais-adr/SKILL.md) are the three Grais entrypoints.

## Compatibility

Skills can be discovered by several agent harnesses. Harness-specific features,
such as Codex sub-agents or collaboration messaging, must be presented as
conditional capabilities. Always follow the active repository's `AGENTS.md`,
authority, and mutation boundaries.
