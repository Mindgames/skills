---
name: self-prompting-multi-agent-goal
description: Run an explicit goal as a coordinated multi-agent loop, with optional attempt ledgers and independent verification when the work warrants them.
---

# Self-Prompting Multi-Agent Goal

## Purpose

Turn an explicit goal-style request into coordinated execution. Inspect the verified current state, keep the blocking path moving locally, delegate independent work, and synthesize one evidence-backed result.

Canonical user intent:

```text
Create a working goal, split useful independent work across agents, and keep evolving the plan as evidence arrives. Track attempts or use an independent verifier when that extra rigor materially improves the outcome.
```

## Rigor Modes

Choose the lightest mode that protects the outcome:

- **Lean (default):** central goal, scoped agents, primary-source reconciliation, and local verification. No shared ledger or separate verifier is required.
- **Tracked:** add a shared work ledger when the task spans several turns, agents, repositories, or irreversible decisions.
- **Verified:** add an independent verifier for high-consequence mutations, broad multi-agent implementations, or when the user explicitly asks for one.

Do not impose an ADR, worktree, ledger, or verifier on a small task. Use an existing ADR when it actually governs the work; otherwise record a concise one-off decision only when needed.

## Workflow

1. **Establish information access.**
   Identify the authority surfaces required for the goal: repository files, project instructions, issue or PR state, live runtime, logs, user artifacts, or current external sources. Inspect current state before assigning work. If a material source is unavailable, state the gap.

2. **Write the central goal.**
   Use the native goal tool only when the user explicitly requests goal-driven work and it is available. Otherwise keep a short working contract:
   - objective
   - verified current state
   - done-when evidence
   - constraints and non-scope
   - authority sources

3. **Choose the rigor mode.**
   Default to Lean. Upgrade to Tracked or Verified only when coordination risk, duration, consequence, or user intent justifies it.

4. **Keep the critical path local.**
   Do the next blocking step yourself. Delegate sidecar work that can progress independently without making you wait.

5. **Split by independent ownership.**
   Good workstreams have separate context or write surfaces: different repositories, modules, evidence sources, failing test groups, implementation slices, or review passes. Do not duplicate work or make several agents contend for the same file or live resource.

6. **Give each agent a concrete goal.**
   Include:
   - `/goal: <one-sentence objective>`
   - exact scope and non-scope
   - sources to read
   - mutation rules and write ownership
   - expected output
   - instruction not to revert unrelated work

   In Tracked or Verified mode, also include observable `EXPECT` criteria and must-not-fire `DON'T` criteria with check methods.

7. **Dispatch only useful parallel work.**
   Use as many agents as materially improve speed or quality. If multi-agent tools are unavailable, continue with an explicit single-agent workstream plan.

8. **Evolve from evidence.**
   Revise the frontier when new evidence changes the best next step. Deduplicate retries against what already failed, not only against what completed.

9. **Synthesize and verify.**
   Reconcile agent claims with primary sources, resolve conflicts, integrate disjoint changes, and run the smallest relevant checks. Agent summaries are leads, not truth.

10. **Close against the goal.**
    Report what changed, what was verified, and what remains blocked. Mark a native goal complete only after its done-when evidence is satisfied.

## Optional Work Ledger

Use a shared ledger only in Tracked or Verified mode. Prefer the user's requested path. Otherwise create a project-local Markdown file only when project writes are authorized and the record will help future continuation.

Keep it compact:

```text
Goal
Current state and authority sources
Active workstreams and owners
Attempt ledger and failure signatures
Decisions
Evidence and verifier verdicts
Blockers
Remaining work
```

The ledger records coordination; it does not replace live sources or repository truth.

## Optional Independent Verification

In Verified mode, prefer a verifier that did not implement the change. The verifier checks `EXPECT` and `DON'T` against primary evidence and returns pass, fail, or inconclusive. Inconclusive is not complete.

If an independent slot is unavailable, the main agent may perform a clearly labeled local verification rather than block on ceremony. A fresh agent is most valuable for risky or broad work, not mandatory for every goal.

## Write Isolation

- Assign disjoint file or resource ownership before parallel mutations.
- Use a separate worktree or branch when agents genuinely need branch isolation or would otherwise contend.
- Shared working trees are acceptable for disjoint writes when the environment supports them and ownership is explicit.
- Never let an agent overwrite unrelated dirty state.
- Approval-gated mutations stay gated even inside a goal loop.

## Stop Conditions

Stop with one explicit state:

- **achieved:** done-when evidence passes, plus verifier criteria when Verified mode is active.
- **blocked:** a named external dependency prevents progress.
- **stuck:** the same failure signature recurs without new evidence; switch strategy or escalate.
- **budget:** an explicit iteration or token ceiling is reached; report the exact frontier.

## Failure Shields

- Do not spawn agents for orchestration theater.
- Do not parallelize one tightly coupled task.
- Do not let the initial plan outrank fresher evidence.
- Do not claim completion with material unresolved work or unverified assertions.
- Interpret “as many as needed” as the optimal number of independent useful workstreams, not the maximum possible number.
