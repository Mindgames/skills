---
name: agent-eval-lifecycle-auditor
description: Audit an AI agent's traces, data, labels, evals, release gates, monitoring, and improvement loop from concrete evidence. Use for agent evaluation or observability reviews; not for generic product strategy without inspectable artifacts.
---

# Agent Eval Lifecycle Auditor

## Outcome

Decide whether the team can observe, explain, prioritize, fix, and verify agent failures without evaluation theater.

## Evidence First

Inspect representative traces, schemas, dataset snapshots, annotation rubrics, eval configs/results, CI gates, dashboards, incidents, and experiment records. Separate observed facts, inferences, and unknowns. Do not create scripts or write artifacts unless the user asks.

## Audit Workflow

1. Define the decision and units.
   - State which release, workflow, or claim is being evaluated.
   - Define task, session, trace, span, tool call, output, label, business outcome, experiment, and release units actually in use.

2. Map the lifecycle.
   - Trace request -> routing/planning -> model/retrieval/tools/memory -> output -> outcome/feedback -> storage -> dataset -> evaluation -> remediation -> release -> monitoring.
   - For each stage capture owner, component, inputs/outputs, join IDs, timestamps, versions, evidence, failure modes, and downstream consumers.

3. Audit instrumentation and lineage.
   - Verify trace/session joins, prompt/model/tool/retriever versions, intermediate spans, errors/retries/side effects, costs/latency, feedback joins, retention, redaction, and access controls.
   - Flag final-output-only logging, unstructured events, sampled traffic with unknown selection, overwritten labels, and unnecessary sensitive or private-reasoning capture.

4. Audit dataset and label quality.
   - Check provenance, reproducible snapshots, deduplication, split leakage, freshness, missingness, reviewer agreement, synthetic-data tags, negative examples, and production representativeness.
   - Slice by task, cohort, language, model/version, workflow branch, tool path, and known failure mode.
   - Decide whether data is representative, trustworthy, comparable, actionable, and safe to retain.

5. Audit evaluation design.
   - Inventory thin, component, workflow/trace, offline regression, human, online, safety, and business-outcome evals.
   - For each record objective, unit, source, evaluator, metric, slices, threshold, cadence, owner, cost, calibration, and blind spots.
   - Prefer executable checks for deterministic behavior, calibrated model judges for open-ended outputs, and humans for ambiguity or high stakes.

6. Specify the thin eval and release gate.
   - Use a small versioned suite covering high-value paths, known failures, abstention, edge cases, tool/retrieval/handoff behavior, and formatting.
   - Define tags, expected outcomes/rubrics, held-out policy, pass thresholds, critical-case vetoes, and the incident-to-regression-case rule.
   - Gate meaningful prompt, model, retrieval, routing, and tool changes; include rollback criteria and an owner.

7. Prioritize action.
   - Order by blast radius, frequency, severity, business/risk impact, ease of verification, cost, and reversibility.
   - Default sequence: instrumentation -> data/labels -> eval design -> workflow/prompt/retrieval -> experiment -> training.
   - Do not recommend SFT, DPO, RFT, distillation, or online exploration without a stable signal and credible holdout plan.

## Quantitative Rules

Every score or rate needs sample size, denominator, date range, relevant slices, and an uncertainty statement. Treat averages and model-judge results as untrusted until slice analysis and human calibration support them.

## Required Output

1. Green/Yellow/Red executive verdict with the decisive evidence.
2. Lifecycle map showing evidenced and missing stages.
3. Data and lineage audit, including low-trust and unnecessary collection.
4. Maturity scores (0-5) for instrumentation, data, labels, component/workflow evals, monitoring, experiments, action loop, and governance.
5. Thin-eval specification and release/rollback gate.
6. Ranked risks and prioritized immediate, near-term, and later actions, each with owner and proof condition.
7. Only the open questions that block a sound decision.

## Deferred Reference

Read [references/legacy-guide.md](references/legacy-guide.md) when a detailed field inventory, evaluator-selection matrix, optimization-method catalog, or RAG/tool/multi-agent/conversation checklist is needed. Use it selectively after the evidence surface is mapped.
