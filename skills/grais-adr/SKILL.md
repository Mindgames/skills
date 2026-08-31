---
name: grais-adr
description: "Create, review, update, supersede, migrate, or validate Grais ADRs and their internal HTML or decision map. Use when deciding whether an architecture change needs an ADR or checking decision evidence across Grais repos and deployed infrastructure."
---

# Grais ADR

## Core Rule

Treat ADRs as Grais decision memory. Use them for durable architecture choices,
source-of-truth ownership, cross-repo contracts, deployment architecture,
authorization/storage boundaries, and expensive-to-reverse technical decisions.
Do not use ADRs for ordinary bug fixes, implementation step lists, temporary
notes, or unverified ideas.

## Authority Surfaces

Start by naming the authority surface before editing prose:

- Grais docs root: `/Users/mathiasasberg/Projects/grais/grais-docs`
- ADR index: `adr/index.md`
- ADR template: `adr/template.md`
- Human decision map: `html/operations/architecture-decisions.html`
- Generated internal ADR pages: `html/adr/*.html`
- Builder and site registry: `html/build.py`
- Internal live pages: `https://docs.grais.ai/adr/index.html`,
  `https://docs.grais.ai/adr/how-to-work-with-adrs.html`, and
  `https://docs.grais.ai/operations/architecture-decisions.html`
- Owner repos:
  - API: `/Users/mathiasasberg/Projects/grais/grais-api`
  - Chrome: `/Users/mathiasasberg/Projects/grais/grais-chrome`
  - Website: `/Users/mathiasasberg/Projects/grais/grais-website`
  - iOS: `/Users/mathiasasberg/Projects/grais/grais-ios`
  - macOS: `/Users/mathiasasberg/Projects/grais/grais-macos`

Read `references/grais-adr-process.md` when creating, changing, reviewing, or
superseding an ADR, or when updating the HTML ADR map/library.

## Workflow

1. Identify whether the work changes a durable architecture boundary. If it
   only changes implementation details, use the issue, implementation plan, or
   normal docs page instead.
2. Search `adr/index.md` and `html/operations/architecture-decisions.html` for
   a controlling ADR before drafting a new one.
3. Verify implementation claims in the owning repo. For deployed-state claims,
   verify runtime evidence rather than source defaults alone.
4. Use `adr/template.md` for new records. Pick the next stable number and use a
   filename like `0013-short-decision-slug.md`.
5. Collect the `Acceptance` block before marking anything `accepted`. Actively
   elicit the EXPECT criteria (observable conditions that prove the decision is
   live) and the DON'T criteria (what must never happen, plus how a violation is
   detected). If the user has not stated the DON'Ts, ask for them explicitly
   rather than inventing them. At least one EXPECT and one DON'T are required,
   and each must name a check method. These are the downstream contract that
   goal-loop agents read as pass/fail.
6. For `proposed` ADRs whose acceptance depends on implementation work, add an
   `Execution Routing` block that maps each owner repo/system to the issue or PR
   that will produce the missing source, test, deploy, runtime, or operational
   evidence. The ADR owns the decision contract; issues and PRs own the work.
7. Keep new or uncertain decisions as `proposed` until source, deployment, or
   operational evidence proves the active architecture.
8. To replace a decision, create a new ADR, mark the old one `superseded`, and
   cross-link both records. Do not rewrite history into a different decision.
9. Update `adr/index.md`, the `ADR_RECORDS` data in `html/build.py`, generated
   `html/adr/*.html`, and the decision map when the human-facing decision
   surface changes.
10. Run validation before handoff.

## Status Rules

- `proposed`: likely or desired direction; evidence is incomplete.
- `accepted`: current source, deployed configuration, or operational evidence
  proves this is active architecture.
- `superseded`: a newer ADR replaces the decision.
- `deprecated`: no longer preferred but still present during migration.
- `rejected`: considered and intentionally not chosen.

Re-verify any `accepted` ADR whose `Last verified` date is older than 30 days or
whose cited evidence path has moved. If the decision no longer holds, supersede
it or move it back to `proposed` with the exact missing proof named.

Mathias is the decision owner for accepted Grais ADRs unless a later ADR changes
ownership.

## Validation

For Grais docs ADR changes, run:

```bash
cd /Users/mathiasasberg/Projects/grais/grais-docs
python3 html/build.py
python3 -m py_compile html/build.py
python3 -m json.tool html/manifest.json >/dev/null
node --check html/_worker.js
node --check workers/search.js
git diff --check
```

Also run targeted stale-link checks after migrations or supersessions, for
example:

```bash
rg -n 'old-adr-slug|old-adr-number' -g '*.md' -g '*.html'
```

For behavior-changing ADRs, also run the relevant checks in the owning code
repo or record the exact missing evidence that keeps the ADR `proposed`.
