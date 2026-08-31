---
name: implementation-plan
description: "Create, update, and maintain staged implementation plans for features, bug fixes, refactors, audits, and research-driven changes. Use when a user asks for an implementation plan, rollout plan, staged execution doc, or wants work documented before coding. Default plan location: docs/implementation-plan/."
---

# Implementation Plan

## Overview

Create concise, execution-ready implementation plans that another agent or engineer can follow without rediscovering the approach. Default to storing active plan docs in `docs/implementation-plan/`.

Favor updating an existing plan for the same scope over creating duplicates.

## Workflow

1. Read the local repo guidance first.
   Check the most relevant instructions and context before drafting the plan:
   - `AGENTS.md`
   - `README.md`
   - architecture, docs, changelog, or issue references tied to the work
   Capture constraints that affect scope, validation, interfaces, or rollout order.

2. Check for an existing plan before creating a new one.
   Search `docs/implementation-plan/` for related work.
   If a plan already covers the same issue or feature, extend that plan instead of creating a second document.

3. Use `docs/implementation-plan/` as the default home.
   Keep active and in-progress implementation plans there.
   If the repo has an explicitly different canonical location, follow the repo's local rule only after confirming it is intentional.

4. Make the plan concrete before writing it down.
   Identify:
   - the problem and why it matters
   - what is in scope and out of scope
   - the files, modules, systems, or contracts likely to change
   - the validation needed to prove the stage is done
   Do not write vague stage names that hide the real work.

5. Organize the work into stages.
   Each stage should have a clear goal, a clear expected output, and a bounded set of tasks.
   Prefer stages that can be validated independently.

6. Keep the plan updated during execution.
   Move task markers forward sequentially: `[ ]` -> `[-]` -> `[x]`.
   Mark the current stage as working when implementation begins.
   Update the plan when scope changes, a task splits, or a stage is completed.

## Plan Template

Use this structure unless the repo already enforces a stronger local convention:

- Header
  Include:
  - Title
  - Owner
  - Date
  - Status
- Motivation
  Explain the problem, opportunity, and success criteria.
- Scope
  List what is in and out.
- Main libraries
  Name the main libraries, frameworks, APIs, or internal systems involved.
- Expected outcome
  Describe the observable result and acceptance checks.
- Stages
  Break the work into ordered phases with concrete tasks.
- Validation
  State how each stage or the final result will be verified.
- Follow-ups
  Note docs, changelog, tests, rollout, cleanup, or tech debt items.

## Stage Format

For each stage, include:

- Stage number and short summary
- Goal
- Expected output
- Task list with concrete touchpoints

Use task markers like:

- `[ ]` not started
- `[-]` in progress
- `[x]` complete

When possible, make tasks point to concrete surfaces such as:

- file paths
- functions
- modules
- endpoints
- tests
- docs that must be updated

Example task style:

- `[ ]` Add retry guard for stream reconnect logic (file: `src/chat/use-stream.ts`, function: `reconnect`)

## Naming

- Prefer a date-prefixed filename when the repo has no stronger convention: `YYYY-MM-DD-short-topic.md`
- Keep names specific to the issue, feature, or refactor
- Avoid vague filenames such as `plan.md` or `notes.md`

## Research Notes

If the work is still exploratory and implementation is not yet settled, write a concise research note in `docs/implementation-plan/` first.

Include:
- sources checked
- constraints
- viable options
- recommendation
- next step required to turn the note into an implementation plan

Once the scope is concrete, turn that note into the staged plan format above.

## Confirmation Rules

- Ask for confirmation before major refactors or cross-cutting changes when the repo does not already authorize them.
- When using the plan to drive implementation, request confirmation between stages if that matches the repo's workflow.
- If the user only asked for the plan, write the full staged plan without blocking on every stage.

## Failure Shields

- Do not start with a plan template before reading the repo guidance.
- Do not create duplicate plan docs for the same scope unless the user explicitly wants a separate track.
- Do not write generic tasks like `fix backend` or `update frontend`.
- Do not omit validation; every meaningful plan needs a proof path.
- Do not scatter plan files across random folders when `docs/implementation-plan/` is available.
- Do not bake project-specific paths or commands into this skill; derive them from the current repo.

## Output Expectations

When the user asks for a plan, produce:

1. The proposed document path under `docs/implementation-plan/`
2. The staged implementation plan content
3. Any open questions or confirmation points that materially affect scope

When the user asks to update an existing plan, preserve completed work and only adjust the sections affected by the new information.
