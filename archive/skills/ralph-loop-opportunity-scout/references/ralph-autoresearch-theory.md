# Ralph + Autoresearch Theory

Use this reference to keep opportunity scouting grounded in method, not hype.

## Core Import to Product Stacks

From Ralph/autoresearch research, the durable value is:
- fixed harness
- bounded mutation surface
- fixed evaluation budget
- explicit keep/revert rule
- run provenance
- safe rollout gates

This is the opposite of "let the agent change everything."

## Ralph Loop Invariants

A candidate loop is Ralph-compatible only when all are true:
- External verifier decides pass/fail.
- Worker cannot self-certify completion.
- State persists in files/artifacts, not only chat history.
- Iteration count/time/token cap is enforced.
- Keep/revert criteria are explicit before loop starts.

## Autoresearch Transfer Pattern

Minimal transferable pattern:
1. Freeze evaluator/harness for pilot window.
2. Restrict mutable surface to one policy/program area.
3. Run bounded iterations against constant budget.
4. Keep only variants that beat baseline under same evaluator.
5. Log provenance and revert quickly on guardrail breach.

## Good Fit Signals

Prioritize surfaces where:
- outcomes are repeatedly produced
- objective feedback appears quickly
- failures are cheap/reversible
- logs/traces already exist
- one small mutation can be isolated and tested

## Bad Fit Signals

Do not start Ralph/autoresearch loops when:
- reward signal is vague or subjective-only
- evaluator changes every run
- mutable scope is broad or cross-coupled
- rollback is unclear
- safety/compliance boundaries are unresolved

## Keep/Revert Examples

- Keep if `accept_without_major_edit` improves >= 15% with no safety regression.
- Revert if latency p95 degrades > 10% or error rate increases above threshold.
- Revert if guardrail metric breaches hard stop at any time.

## Anti-Patterns

- Reward hacking: loop optimizes the metric artifact, not real quality.
- Autonomy theater: broad autonomous editing without constrained harness.
- Metric drift: stale evaluator treated as stable.
- Success laundering: no provenance, no reproducible evidence of improvement.
