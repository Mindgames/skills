# Verification, commands, tests, and documentation

Use this reference to turn vague completion language into an exact repository contract. Derive every command from the target repository. The examples describe shapes, not commands to copy.

## 0. Existing instruction claim audit

Before drafting, audit every factual or operational statement in the applicable AGENTS.md hierarchy. Keep the ledger in temporary working notes unless the user requests a persisted artifact.

| Statement | Owning source | Evidence | Status | Action |
| --- | --- | --- | --- | --- |
| `<exact claim or rule>` | `<code, config, wrapper, CI, or authoritative docs>` | `<current proof>` | `verified`, `stale`, `unsupported`, or `access gap` | `keep`, `correct`, `remove`, or `report` |

Use executable sources as authority for code, command, and tooling claims. Use current implementation and callers for architecture or ownership claims. Use repository wrappers and CI for development and verification commands. Use live evidence only when the statement claims current runtime behavior.

Do not preserve a statement because it sounds reasonable, appears in another instruction file, or was previously true. Check every command's working directory, wrapper, arguments, prerequisites, and material side effects. Correct or remove stale and unsupported statements. If the owning source is inaccessible, state the gap and do not present the claim as verified.

### Preserve restrictive contracts

Before a full rewrite, extract every existing line that states `never`, `do not`, `must`, `only`, an exclusive owner, a security or identity boundary, a compatibility promise, or an external-mutation gate. Give each rule an explicit final disposition: retained, corrected, removed as stale, removed as unsupported, or blocked by an access gap. Similar nearby wording is not proof that the narrower restriction survived.

Run `scripts/audit_agents_delta.py <path-to-AGENTS.md>` after drafting. It reports exact removed restrictive lines, new skill dependencies, and strong claims that require manual reconciliation. It is a review queue, not semantic proof.

### Verify ownership end to end

For each high-risk boundary, trace the current path through entrypoint, validation and policy, durable state, scheduler or dispatcher, transport or provider adapter, external side effect, and reconciliation, retry, replay, or deletion. Verify current imports, callers, registrations, task runners, and deployment workflows. Small bridge or scheduler modules are owners when they control authority or side effects; do not omit them because a central file calls them.

### Verify strong claims by mechanism

Words such as `immutable`, `atomic`, `idempotent`, `deterministic`, `read-only`, `exhaustive`, `exactly once`, `safe`, and `complete` describe enforced properties. Verify the implementation that prevents violation. A naming convention or caller instruction does not make overwriteable output immutable. When enforcement is absent, state the caller obligation or limitation instead.

## 1. Command authority

Use this source order:

1. Repository-owned wrapper scripts and task runners.
2. CI workflow invocations and reusable local verification scripts.
3. Package-manager scripts or language build files.
4. Contributor and architecture documentation.
5. Raw formatter, linter, compiler, or test-runner commands only when no wrapper owns required setup.

A lockfile or wrapper selects the tool. Do not replace `pnpm` with npm, `uv` with raw pip, `gradlew` with system Gradle, `mvnw` with system Maven, `just test` with raw Cargo, or an equivalent repository choice.

Do not copy commands from OpenAI repositories into another project. Do not add a command because a tool appears in dependencies; prove the supported invocation and working directory.

Mandatory instructions must be portable to the target repository or its documented execution environment. Do not require a personal absolute path or the global `$agentsmd` authoring skill in the generated repository contract. If a required domain skill lives in a sibling or platform package, name its verified owner and state the unavailable-path behavior.

## 2. Command ledger

Prefer a compact table in AGENTS.md:

```md
| Purpose | Working directory | Command | Run when |
| --- | --- | --- | --- |
| Focused test | repository root | `<verified command>` | During changes to the owning subsystem |
| Format | repository root | `<verified command>` | After code edits stabilize |
| Lint and types | repository root | `<verified command>` | Before final broad tests |
| Full test gate | repository root | `<verified command>` | Once after review is clean |
| Documentation | docs owner | `<verified command>` | For the applicable documentation tier |
```

Include only rows the repository supports. Add environment prerequisites only when they materially affect correctness. State whether a command mutates snapshots, generated sources, lockfiles, or other tracked artifacts.

Do not embed secrets or personal machine paths. Point to the repository's setup source instead.

## 3. Verification sequence

Use this default sequence when the repository has corresponding tools:

1. Run the narrowest relevant static check or focused test during implementation.
2. Review the complete diff against the correct baseline.
3. Resolve findings and repeat focused checks.
4. Run the formatter or format check.
5. Run lint and type checking.
6. Run the relevant full tests, builds, examples, integration suites, documentation checks, dependency checks, or generated-artifact checks required by the change class.
7. Inspect the final diff and repository status.

The broad stack is a post-review final gate, not an edit loop. Do not rerun an expensive full suite after a change that cannot affect it. Do rerun a gate when a subsequent change can invalidate its result.

Avoid watch mode for finite verification. Do not bypass dependency or lockfile errors with force flags. Diagnose the mismatch.

When broad commands are expensive, destructive, externally billable, require unavailable infrastructure, or need additional authority, state the exact remaining gate instead of pretending it passed.

## 4. Change-class matrix

The resulting AGENTS.md should tell agents which gates apply to which changes.

### Runtime or library behavior

- Add or update regression coverage for the observable behavior.
- Keep the designated read-only log watcher active through runtime-changing and runtime-diagnostic work when the repository has a relevant live source. Record its last fresh observation and stop it at handoff.
- Run focused tests during implementation.
- Run language formatting, lint, and type checks.
- Run the owning package or repository test/build gate after review stabilizes.
- Update public documentation, examples, schemas, or compatibility fixtures when the behavior changes their contract.
- Require runtime or UI acceptance only when static and automated tests cannot prove the changed behavior.

### Tests or test infrastructure

- Run the changed test directly.
- Run the owning test group or shard.
- Run lint/type/build checks when test sources compile with production code.
- Verify that test-only helpers do not expand the production public API.

### Dependency or lockfile changes

- Use the repository package manager and pinned wrapper.
- Keep manifest and lockfile changes together.
- Run dependency validation, license/security checks, build, and affected tests defined by the repository.
- Do not regenerate unrelated lockfiles or upgrade transitive dependencies outside scope.

### Public API, wire protocol, persisted state, or migrations

- Identify the actual compatibility baseline: latest release, supported durable state, or documented external consumer.
- Inspect construction, forwarding, serialization, persistence, resume, deletion, and consumption paths.
- Test old supported input and the new behavior at the stable external boundary.
- Define intentionally unsupported cases and their failure behavior.
- Do not add compatibility for unreleased branch-local formats unless explicitly required.
- For migrations, verify representative prior state and deployment ordering.

### Configuration, build, CI, or release workflow

- Validate syntax and the repository-specific workflow schema.
- Run the smallest local equivalent of the changed CI or build path.
- Check generated configuration, lockfiles, matrices, and referenced scripts.
- Do not treat a local parser check as proof of the hosted platform behavior when the platform boundary is material.

### AGENTS.md or repository metadata only

- Read the complete instruction hierarchy and resolve precedence conflicts.
- Verify all named paths and commands from repository sources.
- Reconcile removed restrictive rules and verify every strong evidence claim against its enforcing source.
- Run the global 2.0 structure validator as an authoring gate, but do not make the target repository depend on the personal global `$agentsmd` installation.
- Run `git diff --check`.
- Run a Markdown formatter/check only when the repository defines one.
- Do not run the full product test suite solely because instructions changed, unless repository metadata affects generated runtime or the user asks.

## 5. Test authoring standard

### Select the boundary

Test at the highest stable boundary that owns the observable result. Examples include a public service, API endpoint, protocol adapter, persisted lifecycle, command, component, or agent loop. Use lower-level unit tests when the logic is pure or a higher boundary would make failures opaque and slow.

Do not accept a helper-only assertion as proof when another layer owns the caller-visible outcome.

### Required evidence

For a behavior change, cover:

- the supported triggering scenario;
- the expected observable result;
- the regression or failure mode the change prevents;
- the intentionally unsupported category when it is non-obvious or safety-relevant;
- final durable or shared state when mutation occurs.

Do not require an exhaustive permutation matrix merely because a type system or mocking framework can construct more combinations.

### Async and concurrency

- Control completion order with resolvers, barriers, fake clocks, channels, scripted transports, or repository test hooks.
- Assert that stale work cannot mutate, delete, acknowledge, or dispose state owned by surviving work.
- Verify cancellation, timeout, retry exhaustion, cleanup, and replay only when they are supported paths.
- Do not coordinate tests with arbitrary sleeps or inflate timeouts to hide races.

### Test doubles

- Reuse the repository's deterministic model, transport, clock, storage, process, or browser harness.
- Keep a specialized fake only when the existing harness cannot preserve the tested boundary, such as malformed wire data, controlled suspension, exact abort delivery, or provider conversion.
- Mock the external boundary, not the implementation's private call sequence.

### Assertions

- Prefer whole-object or stable snapshot comparison when it expresses the contract clearly.
- Assert error identity and relevant context, not only message fragments.
- Do not test values that are static by definition, behavior that was deleted, or internal call shapes with no external consequence.
- User-visible UI or text changes should use the repository's snapshot or rendering evidence when available.

## 6. Documentation risk tiers

Classify the complete documentation diff by the highest applicable tier.

### Editorial

Changes only spelling, grammar, punctuation, terminology, or formatting without changing technical meaning, links, anchors, snippets, navigation, generators, or configuration.

Evidence:

- inspect the diff;
- run `git diff --check`;
- run the repository's focused Markdown formatter/check when defined;
- verify a link or anchor only when the edit can affect it.

Do not run the full documentation build by default.

### Behavioral content

Changes technical claims, API names, defaults, lifecycle behavior, constraints, examples, links, anchors, or runnable snippets.

Evidence:

- verify each changed claim against the owning implementation and authoritative external source where applicable;
- execute or compile changed runnable snippets when practical;
- run the focused documentation or snippet build defined by the repository;
- use explicit actors, objects, ordering, ownership, and lifecycle terms so the prose remains translation-safe.

### Structural

Adds, removes, renames, or moves pages; changes navigation, routes, layouts, documentation configuration, generators, plugins, or translation tooling.

Evidence:

- run the behavioral-content checks;
- run the documentation site build;
- run generator or navigation validation;
- inspect generated changes without hand-editing generated output.

### Documentation source ownership

- Edit authored source, not generated translations, API references, vendored pages, or built site output.
- Keep runnable snippets in the repository's compilable example system when one exists.
- Do not add artificial runtime side effects only to make an example compile.
- If documentation would describe behavior not present in the latest published release, follow the repository's release-timing policy. Do not silently publish future behavior as current.

## 7. Review standard

A blocking code finding needs:

1. A concrete supported trigger or interleaving.
2. A caller-visible, compatibility, security, persistence, resource, or lifecycle consequence.
3. The missing invariant at the actual boundary.
4. The smallest safe correction.

Do not block on aesthetic alternatives, speculative extensibility, unrelated cleanup, or synthetic values that bypass the owning public or wire boundary.

Review the complete diff from the correct merge base or compatibility baseline. Passing tests do not make duplicated sources of truth, unnecessary fallback machinery, or the wrong contract acceptable.

## 8. Completion language

Require final reports to separate:

- **Implemented:** source or documentation changed.
- **Statically verified:** formatter, lint, typecheck, schema, or build checks passed.
- **Tested:** named automated tests passed.
- **Runtime verified:** the owning live runtime demonstrated the behavior.
- **User confirmed:** the user accepted the visible or operational result.

Never use source inspection, a green health check, or a passing unit test as a substitute for runtime acceptance when the changed contract is interaction-specific. Never claim runtime acceptance when the required environment was unavailable.

The final handoff should contain results, material evidence, risks, and remaining gates. It should not be a chronological tool log.
