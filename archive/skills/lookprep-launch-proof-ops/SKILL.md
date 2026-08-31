---
name: lookprep-launch-proof-ops
description: "Use for LookPrep launch readiness, smoke QA, rendered UI proof, production page passes, visual galleries, tester intake, Docker proof, generation batching, upload-to-results, auth, sharing, payments, storage, provider wiring, or PR closeout. Establish live authority before GO or NO-GO."
---

# LookPrep Launch Proof Ops

## Overview

Use this skill to keep LookPrep launch work grounded in the real proof surface. Local tests, merged PRs, and configured providers are not launch proof until the relevant browser flow, runtime health, payments, storage, and observability surfaces agree.

## Authority Map

Load sources in this order, scoped to the current ask:

- Repository: `/Users/mathiasasberg/Projects/lookprep`, current branch, `git status --short`, `AGENTS.md`, README or project docs, and any touched issue or PR.
- GitHub: open launch/P0 issues, linked PRs, review state, checks, branch protection, and deployment comments.
- Visual proof: approved target PNG/gallery/HTML artifact, current evidence README, generated desktop/mobile screenshots, and the exact route/page/component being judged.
- Runtime: production origin, local Docker origin, `/api/health`, `/api/ready`, app routes, browser flow, and logs.
- Providers: Cloud Run service/revision, Secret Manager refs, GCS bucket, Gemini key state, Stripe Checkout and webhook, Better Auth or Resend config, PostHog, and Sentry.
- Memory and Chronicle: use only as routing context until confirmed in the source systems above.

## Workflow

1. Classify the request.
   - Read-only launch inventory: report current truth and exact next proof.
   - Approved implementation: show the approval contract before code, issue, PR, provider, or deployment mutations.
   - GO/NO-GO request: separate local proof, deployed runtime proof, and live browser proof.

2. Refresh issue truth before execution.
   - Recheck current issue titles, labels, comments, and acceptance criteria.
   - If current source truth still says magic-link is the MVP auth path, keep Apple/Google OAuth out of the launch gate.
   - Do not let stale OAuth or provider criteria remain as implied blockers after the user has clarified scope.

3. Turn launch feedback into concrete issue/proof packets.
   - Preserve observed symptoms and expected counts, for example `12` generated versus about `30` expected or a `38`-combination catalog, instead of filing vague launch buckets.
   - Anchor local QA routing on the actual local origin, usually `localhost:3001`, plus `/api/health` or `/api/ready` proof before claiming the app is usable.
   - For full-set generation, verify paid entitlement, checkout metadata, persisted source image, aggregate `expected/ready/failed/pending` counts, and checkout-scoped locking before treating batching as fixed.
   - For upload-to-results work, separate image upload, treatment selection, Stripe callback or webhook, signed-session ownership, private storage access, results rendering, download/share, and public share proof.

4. Run visual-production proof when the ask is UI, landing, or page coverage.
   - Treat the approved screenshot, gallery, or evidence README as the visible authority. Do not smooth over conflicts with older wording when the user picked a concrete PNG or gallery direction.
   - For broad UI review, create or use a browsable desktop/mobile artifact surface before another code pass when that is the fastest way to compare pages.
   - Preserve a living implementation ledger for multi-page or multi-component passes, including remaining mismatches, target artifact names, affected routes, and verifier/scout results.
   - Compare both desktop and mobile rendered output. Capture current screenshots or browser proof before calling visual work done.
   - Keep ownership close to the component. Use Tailwind/component-owned overrides for landing-specific presentation when the user has set that boundary; reserve `styles.css` for shared tokens or true cross-surface rules.
   - When the live preview looks stale, verify compose target, dev command, bind mount, served HTML/classes, and browser/HMR state before rebuilding or patching another file.
   - If Playwright is unavailable, use the available browser/CDP proof path and record that fallback explicitly instead of skipping visual proof.

5. Keep local and live proof separate.
   - Docker/local proof should include the intended local origin, database target, migrations, health endpoints, and route smoke.
   - Do not confuse host Postgres with the Compose database when verifying auth/schema work.
   - Live proof should use the deployed origin, current Cloud Run revision, provider config, real browser flow, logs, and analytics.

6. Verify provider readiness without leaking or rewriting secrets.
   - Read secret names and wiring, not secret values.
   - Preserve shared secrets; prefer service-scoped copies when source work requires cleanup.
   - Hide or gate UI actions whose backing provider config is not actually ready.
   - Do not add OpenAI or other providers when the current blocker is Gemini-only.

7. Use the launch smoke path for GO evidence.
   - Magic-link account creation/login.
   - Upload and consent.
   - Treatment selection.
   - Teaser or results generation.
   - Stripe Checkout.
   - Signed webhook or live webhook unlock.
   - Results display.
   - Download and share.
   - Public share page.
   - Deletion request or privacy surface.
   - PostHog, Sentry, Cloud Run, and app logs for the same run.

8. Close PRs only when the proof boundary is clear.
   - Use `$party`, `$wrap`, or GitHub skills for approved code delivery.
   - If a live fix happened outside source, create or update source-controlled follow-up work instead of pretending the merged PR contains it.
   - Do not call a launch blocker closed from PR state alone when the issue asks for live smoke, provider, or observability proof.

## Stop Conditions

- Product repo is dirty and the dirty files are not clearly owned by this run.
- GitHub issue or PR state cannot be refreshed.
- Approved target artifact, gallery, current runtime, or screenshot proof is unavailable for a visual-production verdict.
- Live browser, Cloud Run, Stripe, GCS, Gemini, PostHog, Sentry, or logs are needed but unavailable.
- A provider mutation or secret change is required but no approval contract is visible.
- OAuth scope is ambiguous relative to the MVP launch path.
- Local proof is green but live proof is still missing.
- Rendered output still visibly diverges from the chosen artifact and the mismatch has not been ledgered with a concrete next step.

## Output Contract

Return:

- `Sources`: exact repo, GitHub, runtime, provider, browser, analytics, and log surfaces used.
- `Current Truth`: what is confirmed now, with local vs live proof split.
- `Visual Proof`: target artifact/gallery, current screenshots or browser proof, desktop/mobile coverage, and remaining mismatch if any.
- `Launch Verdict`: GO, NO-GO, or partial, with why.
- `Blockers`: exact missing proof or approval gates.
- `Next Action`: one concrete action, owner mode, target link/path, done-when, and fallback.
