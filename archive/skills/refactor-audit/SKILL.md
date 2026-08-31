---
name: refactor-audit
description: Audit and refactor JavaScript, TypeScript, or Python code to reduce oversized files, long functions, and structural complexity while preserving behavior. Use for modularization, cleanup, technical debt, file splitting, helper extraction, or safer future changes.
---

# Refactor Audit

Use this skill for audit-only or implementation work in JavaScript, TypeScript, and Python. Behavior parity is the invariant.

## Workflow

1. Map the authority surface before judging code:
   - Read repo instructions and relevant project docs.
   - Inspect `git status --short --branch`, the pointed paths or branch diff, entrypoints, callers, tests, and package/tooling config.
   - Preserve unrelated dirty work and public contracts.
2. Detect the languages in scope and read the matching reference completely:
   - JS/TS: [references/javascript-typescript.md](references/javascript-typescript.md)
   - Python: [references/python.md](references/python.md)
   - Mixed codebase: read both.
3. Build an evidence-backed candidate inventory:
   - Use the language thresholds as review filters, not automatic findings.
   - Inspect each candidate body plus its callers, imports, tests, side effects, and external contracts.
   - Verify call sites and exports before calling code dead.
4. For broad audits, delegate two bounded, independent slices when sub-agents are available:
   - Candidate scout: hotspots and safe extraction seams.
   - Skeptic: challenge weak candidates and identify parity risk.
   - Score retained candidates from 1-5 on `impact`, `risk`, `effort`, and `confidence`.
5. Match the action to the request:
   - Audit/review request: return the ranked shortlist and stop.
   - Explicit implementation request: take the smallest high-value seam that fits the requested scope; ask only when alternatives materially change scope or contracts.
6. Refactor at the owner boundary:
   - Extract pure helpers first and isolate side effects at edges.
   - Split by domain responsibility, never into generic utility dumps.
   - Keep stable interfaces; use a compatibility wrapper only when a rename is unavoidable.
   - Avoid feature work, framework migrations, and unrelated formatting churn.
7. Validate proportionally with project-native commands:
   - Targeted tests and static checks first.
   - Run broader tests/build only for core paths or medium/high risk.

## Safety Gates

- Preserve observable behavior, public signatures, request/response shapes, event names, storage keys, and external APIs.
- Preserve Python exception behavior and JS/TS async ordering unless explicitly changing them.
- Do not remove code without inspected evidence that callers and runtime registration paths are absent.
- Stop and surface the blocker when behavior parity cannot be established confidently.

## Output Contract

Return:

- `Scope`: language, seeds, connected surfaces, and rules loaded.
- `Audit findings`: evidenced hotspots, not metric-only flags.
- `Scored shortlist`: impact, risk, effort, and confidence.
- `Applied changes`: file-by-file parity rationale, when implementation was requested.
- `Validation`: exact commands and results.
- `Residual risk`: deferred hotspots, cutoffs, or missing proof.
