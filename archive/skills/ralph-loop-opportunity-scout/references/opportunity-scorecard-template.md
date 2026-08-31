# Opportunity Scorecard Template

Use this template for each candidate loop.

## Candidate Card

- `id`:
- `title`:
- `loop_type`:
- `target_surfaces`:
- `current_pain`:
- `reward_signal`:
- `baseline_metric`:
- `mutable_surface`:
- `frozen_harness`:
- `external_verifier`:
- `iteration_cap`:
- `time_or_token_cap`:
- `keep_rule`:
- `revert_rule`:
- `guardrails`:
- `rollback_path`:
- `owner_mode`:

## Ralph-Fit Gate (Pass/Fail)

- `surface_isolated`:
- `harness_stable`:
- `signal_reliable`:
- `stop_external`:
- `budget_enforced`:
- `rollback_defined`:

If any value is `fail`, set readiness to `needs-instrumentation` or `blocked`.

## Weighted Score

Score 0-5 unless stated otherwise:
- `impact` (weight 3):
- `signal_quality` (weight 2):
- `harness_readiness` (weight 2):
- `mutation_isolation` (weight 2):
- `safety_controllability` (weight 2):
- `delivery_speed` (weight 1):
- `evidence_strength` (weight 1):
- `dependency_debt` (weight -1):

Formula:
- `weighted_score = impact*3 + signal_quality*2 + harness_readiness*2 + mutation_isolation*2 + safety_controllability*2 + delivery_speed + evidence_strength - dependency_debt`

## Readiness Status

- `ready`: all Ralph-fit gates pass and pilot can start now.
- `needs-instrumentation`: concept is valid but baseline signal/harness data missing.
- `blocked`: safety/compliance/dependency blockers prevent safe pilot.

## Pilot Contract (Top Candidates)

- `pilot_window`:
- `sample_size_or_duration`:
- `success_threshold`:
- `failure_threshold`:
- `expected_7_day_impact`:
- `expected_30_day_impact`:
- `main_risk`:
- `risk_mitigation`:

## Required Approval Contract

- `project`:
- `target links`:
- `planned mutations`:
- `owner mode`:
- `why now`:
- `fallback`:

## Next Step (Do This Now)

- `action`:
- `why_now`:
- `target_link`:
- `checklist`:
- `done_when`:
- `owner_mode`:
- `eta`:
- `fallback`:
