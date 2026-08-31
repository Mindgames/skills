# Retired Skill Entrypoints

These skills were removed from active discovery on 2026-08-09. Their source is
preserved under `archive/skills/`; exact pre-retirement deployment copies are
also preserved locally under:

- `/Users/mathiasasberg/.codex/skills-archive/2026-08-09/`
- `/Users/mathiasasberg/.agents/skills-archive/2026-08-09/`

The names `github-pull-request`, `github-pull-request-review-resolve`, and
`wrap` were subsequently restored as explicit-only compatibility entrypoints.
Their archived folders remain the pre-consolidation implementations; current
active versions route to `github-delivery` and `github-review` without copying
the old workflow bodies.

Restore a skill only after confirming that its capability is not already owned
by an active composite entrypoint. Copy its archived folder back into the
canonical `skills/` source tree, validate it, then deploy it to one global root.

## Consolidated Families

- GitHub delivery: `branch`, `github-sync`, `github-commit-push`, `party`, and
  the full implementations of `github-pull-request` and `wrap` moved into
  `github-delivery` modes.
- GitHub review: `gh-address-comments`, `gh-fix-ci`, `gh-pr-audit`,
  `github-pull-request-qa`, and the full implementation of
  `github-pull-request-review-resolve` moved into `github-review` modes.
- GitHub portfolio: `project-github-issues`, `github-issue-pr-reconciler`,
  `github-label-agent-issues`, `github-milestone-cycle-ops`, and
  `github-process-agent-issues` moved into `github-portfolio` modes.
- Code review: `code-triage-scout`, `codex-review`, and `refactor-audit` moved
  into `deep-review`; `issue-deep-audit` moved into `issue-execution-gate`.
- Grais: `grais-extension-relay`, `grais-log-ops`, and `grais-github-issues`
  moved into `grais-ops` modes.
- Browser and reports: `agent-browser-relay` became an `agent-browser` mode;
  `html-artifacts` became an `html-research-reports` mode.
- LookPrep: `lookprep-launch-proof-ops` was superseded by the owner-local
  composite skill in the LookPrep repository.

## Shelved Rare Skills

`agent-email-alert`, `agent-eval-lifecycle-auditor`, `atlas`, `browser-harness`,
`chrome-ext`, `codex-log-monitor`, `find-skills`, `geo-technical`,
`macos-trust-layer-launch-triage`, `migrate-radix-to-base`,
`python-performance-optimization`, `quizjuice-publisher-reliability`,
`ralph-loop-opportunity-scout`, `self-prompting-multi-agent-goal`,
`text-to-lottie`, and `web-artifacts-builder` remain available here for
explicit restoration.
