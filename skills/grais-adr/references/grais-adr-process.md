# Grais ADR Process

## Required Inputs

Before creating or changing a Grais ADR, identify:

- Decision owner, usually Mathias.
- Affected systems: `grais-api`, `grais-chrome`, `grais-website`,
  `grais-docs`, native clients, storage, or deployed infrastructure.
- Controlling existing ADR, if one exists.
- Evidence surface: source code, source docs, tests, deployed config, live
  runtime, operational logs, or human product decision.
- Acceptance criteria: the EXPECT conditions that prove the decision is live and
  the DON'T conditions that must never fire. Collect both before `accepted`; ask
  the owner for the DON'Ts when they are not stated rather than inventing them.
- Execution routing, when acceptance depends on future work: owner repo/system,
  issue or PR, and the exact output or evidence that owner must produce.
- Status target: `proposed`, `accepted`, `superseded`, `deprecated`, or
  `rejected`.

## ADR Required

Create or update an ADR when work changes:

- Source-of-truth ownership, such as API versus client authority.
- Cross-repo contracts, such as stream ordering, rollout flags, storage, or
  authorization.
- Deployment architecture, runtime infrastructure, Cloudflare/Cloud Run routing,
  or private docs/search surfaces.
- Durable safety rules, data handling, or human authorization boundaries.
- A decision future work must preserve, supersede, or explicitly reject.

Do not create an ADR for small bug fixes, ordinary refactors, tactical
implementation steps, temporary notes, or speculative ideas without evidence.

## Accepted Evidence Standard

Use `accepted` only when current evidence proves active architecture:

- Source evidence: exact repo paths and relevant code/docs.
- Test evidence: commands and passing result.
- Runtime evidence: Cloud Run, Cloudflare, endpoint payload, live page, or
  operational surface checked in this pass.
- Product/owner evidence: explicit Mathias decision when the ADR records an
  ownership or business/product boundary.

If evidence is missing or stale, keep the ADR `proposed` and name the exact
proof needed to accept it.

The `Acceptance` block is the downstream contract: goal-loop agents read its
EXPECT and DON'T criteria as pass/fail. Write them checkable (each with a check
or detection method), not aspirational.

For a `proposed` ADR with missing implementation or runtime proof, add an
`Execution Routing` block. It should map each owner repo/system to the issue or
PR that will generate the missing evidence. Do not put the full implementation
plan in the ADR; keep detailed tasks in issues, implementation plans, and PRs.
Do not mark the ADR `accepted` merely because those issues exist.

## Edit Checklist

For a new ADR:

- Add `adr/NNNN-short-slug.md` from `adr/template.md`.
- Update `adr/index.md`.
- Add the record to `ADR_RECORDS` in `html/build.py`.
- Update `html/operations/architecture-decisions.html` if the decision map,
  evidence quality, system grouping, or next watch item changes.
- If the record remains `proposed` because work is missing, include an
  `Execution Routing` block with owner issues and required proof.
- Run `python3 html/build.py` so generated `html/adr/*.html`, manifest, and
  sitemap are current.

For a supersession:

- Create the replacement ADR.
- Set the old ADR status to `superseded`.
- Fill `Superseded by` on the old ADR and `Supersedes` on the new ADR.
- Update the index, builder data, decision map, and generated pages.
- Check for stale links to renamed, removed, or replaced records.

## PR Review Checklist

Every architecture PR should answer:

- Which ADR controls this area?
- Does the PR preserve the ADR safety rules?
- Does the PR require a new ADR or a supersession?
- Does the PR change source/deploy/runtime evidence cited by an accepted ADR?
- Did the internal HTML ADR library and decision map stay current?

If the answer is unclear, stop and inspect the owning repo or deployed surface
before changing the ADR status.
