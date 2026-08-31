# Structural Audit Mode

Read this reference completely when the request concerns factoring, cohesion, coupling, separation of concerns, dead code, duplication, race conditions, or architectural debt.

## Questions to answer

- Does each seed module have one coherent reason to change?
- Are domain, UI, IO, persistence, and orchestration responsibilities separated at stable boundaries?
- Do callers depend on internals or require shotgun surgery for small changes?
- Are long or branched functions hiding multiple responsibilities or stale compatibility paths?
- Are side effects, time, network, filesystem, framework, or global state hidden from tests?
- Are functions, validation, error handling, state transitions, or side-effect sequences duplicated?
- Can concurrent requests, overlapping jobs, async ordering, stale caches, or non-atomic writes break invariants?

## Direct helper

The main triage inventory includes this helper. Run it directly only when structural inventory or JSON output is useful:

```bash
python3 "$HOME/.codex/skills/code-triage-scout/scripts/connected_code_inventory.py" --root . --paths path/to/file.ts
python3 "$HOME/.codex/skills/code-triage-scout/scripts/connected_code_inventory.py" --root . --format json
```

The helper has first-class symbol analysis for Python and JS/TS-family files; treat its other-language output as routing evidence and inspect symbols manually.

## Parallel slices

Assign distinct bounded slices when scope warrants it:

- Boundary/cohesion: mixed responsibilities, feature envy, god modules, and misplaced helpers.
- Coupling/testability: inbound dependencies, circular-looking imports, global state, and hidden side effects.
- Complexity/dead code: branching, TODO/HACK clusters, stale wrappers, and unowned flags.
- Duplication/races: both duplicate locations or the exact possible interleaving.

## Structural labels

Use `Poor factoring`, `Low cohesion`, `High coupling`, `Weak separation of concerns`, `God object/module`, `Shotgun surgery`, `Dead or stale code`, `Duplicate function`, `Race condition`, or `Architectural debt`.

Every finding needs connected-code evidence and the smallest behavior-preserving next move. A size metric alone is not a finding. For race risks, state the interleaving. For duplication, cite both locations.

## Output additions

Add these sections to the main triage output:

- `Refactor Sequence`: lowest-risk move first, with dependency order.
- `Do Not Touch Yet`: generated, vendor-owned, off-path, or insufficiently proven areas.
- `Verification If Fixed`: exact behavioral and repository-native checks.
