# Skill Selection

Choose from the user's primary requested operation. A technology, GitHub object,
runtime, or tool mention does not trigger an extra skill by itself.

## GitHub Boundaries

| Primary operation | Skill | Boundary |
| --- | --- | --- |
| Sync, branch, verify, commit, push, or create a PR | `github-delivery` | Load only the requested delivery mode and stop at its authorization boundary. |
| Audit a PR, process review feedback, publish QA, or stabilize CI | `github-review` | Review-only requests do not authorize fixes, thread resolution, or merge. |
| Author and publish one implementation-ready issue | `github-issue` | Does not own portfolio planning or implementation. |
| Reconcile issues/PRs, classify work, manage milestones, or process a queue | `github-portfolio` | Defaults read-only; every label, comment, closure, or execution step needs authority. |

## Explicit Compatibility Names

Use these established names when explicitly invoked. They do not participate
in implicit skill selection and contain no duplicated workflow logic.

| Previous name | Current owner and boundary |
| --- | --- |
| `github-pull-request` | `github-delivery` pull-request mode; stop after PR creation or reuse. |
| `github-pull-request-review-resolve` | `github-review` review-resolve mode; stabilize feedback and CI without merging. |
| `wrap` | `github-delivery` end-to-end mode; merge only after fresh objective gates, then sync the base branch. |

## Review Boundaries

- Use `deep-review` for code, architecture, triage, refactor, and local branch
  readiness.
- Use `issue-execution-gate` to decide whether proposed work should proceed and
  to shape a surviving implementation plan.
- Use `adversarial-review` only when an independent API or local-model verdict
  is materially useful.
- Use `performance-audit` only when performance evidence is the primary outcome.

## Grais Boundaries

- Use `grais-ops` as the operational router. Relay, log, and GitHub-issue
  procedures are conditional references, not separate entrypoints.
- Use `grais-docs` for private documentation search and currentness triage.
- Use `grais-adr` for architecture-decision records.

## Ownership

- Author active reusable skills under `skills/` and deploy copies from here.
- Keep retired sources under `archive/skills/`.
- Keep project-local skills in their owning project repository.
- Never patch managed plugin caches; enable or disable the owning plugin.
