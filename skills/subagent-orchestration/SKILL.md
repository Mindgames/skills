---
name: subagent-orchestration
description: Delegate independent research, audits, exploration, triage, and reviews to focused subagents; choose suitable models and reasoning effort per lane.
---

# Subagent Orchestration

Use subagents when work divides into independent, bounded lanes and parallel work will improve speed, coverage, or keep noisy investigation out of the main context. Do not delegate merely to split a simple task.

## Parent agent

Keep the parent responsible for the user intent, task boundaries, cross-cutting judgment, integration, final validation, and response. Give each subagent a specific question, expected evidence or output, ownership boundary, and stop condition. Collect and reconcile results; do not treat a summary as proof when the task needs source, test, runtime, or rendered verification.

## Route by task shape

- Use the strongest suitable model for ambiguous, multi-step, tool-heavy, or consequential work.
- Use Terra for fast, read-heavy exploration, large-file scans, supporting analysis, and focused review.
- Use Luna for clear, repeatable, narrow, or high-volume work.
- Choose reasoning effort for the lane: low for straightforward work, medium as the usual default, high for complex logic, edge cases, security, or skeptical review. Use higher effort only when the task warrants it.

## Safe parallelism

Run independent read-only lanes in parallel: research, codebase mapping, audit dimensions, test/log triage, and document analysis. Keep writes serial or give each writer exclusive, disjoint files and a clear integration owner. Do not duplicate investigation across agents.

For each delegated task, explicitly state whether the agent is read-only or may edit, and preserve the parent’s approval and sandbox boundaries.
