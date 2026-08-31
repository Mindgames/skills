---
name: quizjuice-publisher-reliability
description: Use when investigating QuizJuice social publishing reliability, daily posting-count gaps, upload/action-channel failures, comment-answer dashboard audits, or browser-tab cleanup risks around QuizJuice publisher automations.
---

# QuizJuice Publisher Reliability

## Overview

Triage QuizJuice publishing failures by separating asset generation, scheduler intent, upload/action-channel availability, public-count verification, and browser-session hygiene. Keep source systems authoritative: local reports and scripts explain what the automation thinks, but platform surfaces decide whether publish/comment actions actually worked.

## Source Map

- Primary repo: `/Users/mathiasasberg/Projects/quiz-juice` when available.
- Investigation artifact handle: `reports/learning-cycles/2026-06-18T1649-daily-posting-investigation.md`.
- Evidence packet handle: `reports/learning-cycles/20260618T161657Z-evidence.json`.
- Comment dashboard handle: `reports/social-assets/comment-answer-dashboard.html`.
- Supporting action-channel artifacts: `action-channel-summary.md`, `computer-use-results.md`, and screenshots linked from the dashboard.
- Core scripts to inspect before changing behavior: `social-posting-goal.mjs`, `social-next-action.mjs`, and `collect-learning-cycle.mjs`.
- Browser/platform surfaces: TikTok Studio comments, Instagram profile or comment surfaces, YouTube Studio, and any upload surfaces named by the current run artifacts.

If the repo or artifacts are not locally available, say that source confirmation is blocked and use memory only to name the next source-system checks. Do not present Chronicle or memory-only observations as current truth.

## Triage Flow

1. Verify scope and current surface.
   - Confirm the target repo path, current branch, dirty state, and whether the user asked for read-only audit, code fix, or live platform action.
   - Identify the current automation run, evidence packet, dashboard, selected slot, and expected platform counts.

2. Split generation from publishing.
   - Treat passing render/QA tests and generated assets as evidence only for content generation.
   - Verify whether upload/comment action channels were actually available before calling a posting run successful.
   - Preserve exact counters, for example per-platform public counts and total public posts, instead of summarizing as "posting is broken."

3. Inspect the scheduler contract.
   - Check whether `social-posting-goal.mjs` derives the daily slots from a single source of truth.
   - Check whether `social-next-action.mjs` avoids claiming render/QA completion as publish-clear status.
   - Check whether `collect-learning-cycle.mjs` consumes the same slot and publisher-state model.

4. Audit action-channel artifacts.
   - Use `comment-answer-dashboard.html` as a navigation aid, not as proof that a platform action succeeded.
   - Read the linked `action-channel-summary.md`, `computer-use-results.md`, and screenshots before deciding whether an item is dashboard-only, action-channel-unavailable, or platform-actionable.
   - For comments, check each platform surface explicitly when possible: TikTok, Instagram, and YouTube can fail or become inert in different ways.

5. Verify browser-session hygiene.
   - If publisher or comment workflows used Chrome, verify whether the automation closes temporary tabs and leaves a reusable browser state.
   - Treat leaked tabs or stale Chrome state as reliability risk, not cosmetic cleanup, when long-running publisher automations are failing.

6. Choose the smallest action.
   - If the blocker is missing browser access or action-channel availability, report the exact blocked channel and source artifact.
   - If the blocker is scheduler/state logic, patch the owning script close to the root cause and run the smallest relevant repo-native check.
   - If the blocker is an operator decision or account/platform state, produce a handoff with exact URLs/artifacts and stop before changing live surfaces.

## Stop Conditions

- Stop before publishing, replying, deleting, or changing platform content unless the user explicitly approves that live action.
- Stop before mutating GitHub, project boards, or unrelated Satcom artifacts unless the task explicitly includes that surface.
- Stop if the source repo is unavailable and only Chronicle or memory evidence remains; output the concrete source checks needed.
- Stop if the issue is another automation already running or owning the current publisher cycle; do not create a duplicate run.

## Output Contract

- Current repo/artifact availability.
- Generation status versus publishing status.
- Per-platform action-channel status and public-count evidence.
- Browser cleanup state or the exact reason it could not be verified.
- Fix, handoff, or blocked decision with exact paths and next source-system check.
