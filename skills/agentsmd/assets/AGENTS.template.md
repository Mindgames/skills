# Repository Agent Guide

## Scope and Precedence

This file applies to the directory tree rooted where this file is located. More deeply nested `AGENTS.md` files define local differences for their subtree. Direct user, developer, and platform instructions take precedence over this file.

Preserve valid safety, authorization, ownership, release, and environment constraints from the existing instruction hierarchy. Resolve conflicts in favor of the narrower applicable scope without weakening higher-authority rules.

## Repository Map and Sources of Truth

{{REPOSITORY_MAP_AND_SOURCES_OF_TRUTH}}

## Required Workflow Routing

{{REQUIRED_WORKFLOW_ROUTING}}

## Logs and Continuous Evidence

### Watcher Baseline

For every task that changes or diagnoses runtime behavior, keep exactly one read-only log-watcher sub-agent active for the lifetime of the owning task when sub-agents and a relevant live log source are available.

- Start the watcher before the first runtime change or reproduction and stop it at final handoff.
- Route it through the repository's designated log skill, runbook, or command. Do not invent a generic log path when an owning workflow exists.
- Keep it alive through the platform's session-local recurring wait or wake mechanism. A one-pass read is not a watcher. Do not create a scheduled automation or self-spawning successor.
- Scope it to the affected services, environment, time window, and correlation identifiers. Prove source reachability, collection health, and freshness.
- Report only new or materially changed errors, warnings, restarts, dropped connections, regressions, or evidence contradictions to the main agent as soon as they appear. Stay quiet when evidence is unchanged.
- The watcher is evidence-only. It must not edit files, restart services, operate user interfaces, write external data, create successors, or outlive the owning task.
- The main agent owns diagnosis, decisions, implementation, and closeout. A clean watcher report is supporting evidence, not proof of behavior.
- If sub-agents or the required log source are unavailable, the main agent must perform bounded log checks at the same gates and report the coverage gap.
- Do not start the watcher for documentation, instruction, or metadata-only work unless the task changes the logging pipeline or the user explicitly requests monitoring.

### Repository Log Contract

{{REPOSITORY_LOG_CONTRACT}}

## Scope Discipline and Complexity Reset

- Implement the narrowest behavior that satisfies the accepted requirement.
- Prefer adapting the required case into an existing pipeline over creating a parallel path, contract, cache, resolver, or source of truth.
- Every new abstraction, state field, fallback, compatibility branch, or dispatch mode must map to a stated requirement, supported contract, durable boundary, or verified runtime risk. Remove it when that mapping cannot be stated.
- Fail during validation, before external requests, persistence, resource acquisition, or other side effects, when the request cannot be supported safely.
- Keep one authoritative owner for each lifecycle and durable state.

A second related finding that requires another condition, state field, protocol hop, compatibility case, fallback, or test permutation is a mandatory complexity-reset signal. Stop patching, re-read the requirement, group findings by root cause, review the complete diff against the real compatibility baseline, and replace branch-local machinery with a narrower design. Unreleased code is not a sunk cost.

## Coding Standards

### Shared Design Rules

- Use guard clauses for validation and prerequisites. Keep the successful path linear.
- Represent a closed set of alternatives with the language's typed variant mechanism and handle it exhaustively.
- Represent a lifecycle with one explicit state model. Do not distribute one lifecycle across unrelated booleans, caches, callbacks, and stores.
- Use a handler map or table when independent behavior is selected by a stable key. Use a state machine or reducer when behavior depends on prior state and events.
- Keep pure decisions separate from network, storage, UI, filesystem, process, and telemetry effects.
- Normalize untrusted input at the owning boundary. Internal code must consume canonical values instead of repeatedly validating the same shape.
- Avoid boolean positional parameters and ambiguous optional positional parameters. Prefer named options, enums, variants, or named methods.
- Make async ownership explicit across retries, cancellation, reconnects, cleanup, and stale completion. Revalidate identity at the mutation boundary.
- Use the repository's existing error model. Expected failures must remain distinguishable from programmer faults.
- Keep orchestration entrypoints focused on wiring and composition. Place policy and lifecycle behavior in responsibility-focused modules.
- Keep the public surface private by default and expose only the supported contract.
- Before building common functionality, check existing repository capabilities and maintained dependencies. Prefer them when they satisfy the requirement and reduce total complexity, maintenance, or risk; write custom code only for a concrete gap.
- Treat size as an ownership review trigger, not a quota. Target maintained implementation modules below roughly 500 lines, excluding tests and generated material. Avoid adding behavior to a file already near 800 lines; extract the owning responsibility unless a documented framework constraint prevents it. Schemas, fixtures, migrations, registries, and framework-owned files can justify explicit exceptions.
- Target complex non-mechanical diffs below roughly 500 changed lines and other non-mechanical diffs below roughly 800. Split larger work into the smallest coherent dependency-based stages, not arbitrary file counts.
- Do not extract a trivial one-use wrapper. Extract a one-use function only when it names a meaningful invariant, isolates a side-effect boundary, or creates an independently testable unit.
- Do not add a fallback, compatibility path, cache, or alternate source of truth without a supported producer and a concrete failure consequence.
- Delete superseded paths after a clean replacement unless a released or durable boundary requires a migration.

{{CANONICAL_LANGUAGE_SECTIONS}}

### Repository-Specific Coding Rules

{{REPOSITORY_SPECIFIC_CODING_RULES}}

## Architecture and Ownership

{{ARCHITECTURE_AND_OWNERSHIP}}

## Tests and Verification

### Test Principles

- Test observable behavior at the highest stable boundary that owns the result. Use focused unit tests for pure transition, parsing, and policy logic.
- Cover the supported trigger, expected observable result, regression consequence, and final durable or shared state when mutation occurs.
- For async or concurrent behavior, control completion order and assert the surviving owner plus final shared state. Do not coordinate with arbitrary sleeps or inflated timeouts.
- Reuse the repository's deterministic clocks, transports, storage, process, browser, and model harnesses before creating another mock layer.
- Run focused checks during implementation. Run the broad repository gate once the implementation and review are stable, and rerun only gates invalidated by later changes.
- Do not claim runtime or user acceptance from source inspection, a health check, static analysis, or unit tests.

### Repository Commands

{{REPOSITORY_COMMANDS}}

### Change-Class Gates

{{CHANGE_CLASS_GATES}}

## Documentation

### Documentation Principles

- Edit authored sources, not generated translations, API references, vendored pages, or built site output.
- Verify behavioral claims against the owning implementation and authoritative external sources where applicable.
- Compile or execute runnable snippets through the repository's example system when one exists.
- Classify documentation work as editorial, behavioral-content, or structural. Run only the repository checks required by the highest applicable tier.
- Follow the repository's release-timing policy. Do not describe unreleased behavior as current when the project separates current and next-version documentation.

### Repository Documentation Contract

{{REPOSITORY_DOCUMENTATION_CONTRACT}}

## Compatibility, Security, and Durable State

### Baseline Rules

- Treat released APIs, wire formats, persisted state, migrations, and documented external consumers as compatibility boundaries only when repository evidence proves that support.
- Do not add shims for unreleased branch-local formats unless the requirement explicitly includes them.
- Validate untrusted data before it can authorize side effects, replay, resource ownership, persistence, or security decisions.
- Never place secrets, personal credentials, production data, or machine-specific values in `AGENTS.md`, source, examples, logs, or committed configuration.

### Repository Boundaries

{{REPOSITORY_COMPATIBILITY_SECURITY_AND_STATE}}

## Plans and Sustained Work

### Planning Baseline

Use a living plan for multi-step, cross-cutting, architectural, uncertain, or multi-hour work. Keep it self-contained and update progress, discoveries, decisions, verification, and outcomes as work proceeds. Small local fixes do not require a plan unless the repository or user explicitly requires one.

### Repository Plan Contract

{{REPOSITORY_PLAN_CONTRACT}}

## Git and External Mutation Authority

### Authority Baseline

A request to inspect, implement, or verify does not authorize unrelated branch changes, commits, pushes, pull requests, merges, releases, deployments, migrations, publications, or external-system mutations. Preserve dirty, shared, and unrelated work. Resolve the exact target and ask before an action that needs authority not already granted.

### Repository Authority Rules

{{REPOSITORY_AUTHORITY_RULES}}

## Completion Standard

Report only results, material evidence, risks, and remaining gates. Distinguish implemented, statically verified, tested, runtime verified, and user confirmed. Do not claim a stronger verification level than the evidence proves.
