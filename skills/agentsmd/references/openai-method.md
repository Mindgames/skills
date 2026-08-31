# OpenAI-derived instruction method

This reference distills recurring patterns from public OpenAI repository instructions. It is a synthesis, not an OpenAI policy for other projects and not a reason to copy repository-specific commands.

Source snapshot verified: 2026-08-27.

## Official source set

- [openai/codex `AGENTS.md`](https://github.com/openai/codex/blob/main/AGENTS.md)
- [openai/openai-agents-js `AGENTS.md`](https://github.com/openai/openai-agents-js/blob/main/AGENTS.md)
- [openai/openai-agents-python `AGENTS.md`](https://github.com/openai/openai-agents-python/blob/main/AGENTS.md)
- [OpenAI Cookbook: using `PLANS.md` for multi-hour work](https://github.com/openai/openai-cookbook/blob/main/articles/codex_exec_plans.md)
- [Codex base instructions: `AGENTS.md` scope and precedence](https://github.com/openai/codex/blob/main/codex-rs/protocol/src/prompts/base_instructions/default.md)

If the user requests current parity, read the live versions of the relevant files. Use only public OpenAI-owned sources for claims about OpenAI's current practice. Report material drift; do not silently rewrite this installed skill.

## 1. Instructions are scoped repository contracts

An AGENTS.md file applies to its directory tree. More deeply nested files refine or override the parent for their subtree. Direct user and platform instructions remain higher authority.

Practical adaptation:

- Put shared workflow, authority, safety, and completion rules at the repository root.
- Put package, language, framework, and local command differences at the nearest owning subtree.
- Do not repeat the root in every nested file.
- State the exact scope when a rule is not repository-wide.

## 2. Scope discipline precedes implementation technique

Agents JS and Agents Python both require the narrowest explicitly supported behavior. They prefer adapting a required case into an existing pipeline instead of creating a parallel contract, resolver, source of truth, or invocation path.

Every new abstraction, state field, cached classification, compatibility branch, fallback, or dispatch mode must map to at least one of:

- a stated requirement;
- behavior shipped in the compatibility baseline;
- an explicitly supported public contract;
- a durable external state or protocol boundary;
- a verified runtime, security, ownership, or platform risk.

If that mapping cannot be stated, remove the machinery.

Do not infer support merely because a host language can construct a value. A public type, reflection protocol, generic interface, or manually corrupted object does not prove that every possible shape is an intended product contract.

## 3. Complexity reset is a required checkpoint

OpenAI's Agents repository instructions treat a second related finding that adds another condition, protocol hop, compatibility case, or test permutation as a design-reset signal.

The adapted rule is:

1. Stop extending the current abstraction.
2. Re-read the original requirement and compatibility baseline.
3. Group all findings by root cause.
4. Review the complete diff, not only the latest patch.
5. Identify duplicated state, ownership, metadata, or paths.
6. Replace branch-local machinery with a narrower contract or owner.
7. Delete unreleased code and tests that only preserve the abandoned design.
8. Re-run focused proof before the broad final gate.

This is stronger than a generic "keep it simple" instruction because it gives the agent an observable trigger and a required response.

## 4. Language rules should improve call sites and exhaustiveness

The Codex repository uses concrete Rust rules rather than a general ban on conditionals:

- collapse conditions when the language linter proves they can be combined;
- avoid boolean and ambiguous optional positional parameters;
- prefer enums, newtypes, or named methods that make the call site self-describing;
- make matching exhaustive for closed variants and avoid wildcard arms;
- keep public surfaces small and modules private by default;
- avoid trivial one-use helpers and unnecessary plumbing through several layers;
- keep orchestration modules focused and move owned behavior into responsibility modules.

Adapt the intent to the target language. Do not paste Rust syntax into TypeScript, Python, Go, or another language.

## 5. Fail before side effects and prove async ownership

Agents JS and Agents Python prefer actionable construction or validation failures before requests, persistence, resource acquisition, or other side effects. Partial emulation and late fallback are discouraged when an existing supported alternative exists.

For state shared across an await, callback, retry, reconnect, cancellation, cleanup, or rollback boundary, require a concrete ownership invariant. Useful mechanisms include:

- generation or identity tokens;
- serialization or transactions;
- cancellation ownership;
- revalidation at the mutation boundary;
- idempotency keys;
- compare-and-set or optimistic concurrency;
- one durable owner for lifecycle state.

Do not accept a sequential happy-path test as proof of a concurrent lifecycle.

## 6. Entrypoints orchestrate; owned modules implement

Agents JS keeps its main runner entrypoint small and places new runtime logic in responsibility-focused runner modules. Agents Python follows the same pattern for its central run module. Codex also resists growing central crates and high-touch modules.

Adapted rule:

- Entrypoints route, compose, and translate boundaries.
- Domain modules own validation, transitions, persistence, and policy.
- Do not put new behavior in a central file merely because every path can reach it.
- Keep public APIs as small as the supported contract allows.

OpenAI-style size defaults, when the repository has no stronger convention:

- target implementation modules below roughly 500 lines, excluding tests and generated material;
- avoid adding new behavior to a file already near 800 lines; extract an owning module unless a documented framework constraint prevents it;
- target complex non-mechanical diffs below roughly 500 changed lines and other non-mechanical diffs below roughly 800;
- split larger work into the smallest coherent stages based on dependencies and affected callers, not arbitrary file counts.

Treat these as review triggers, not automatic defects. Generated code, schemas, fixtures, migrations, registries, and framework-owned files can justify explicit exceptions.

For deterministic AGENTS.md generation, these size defaults must appear in the generated contract itself. Keeping them only in an authoring reference does not guide later implementation work.

## 7. Review requires concrete consequence

OpenAI's Agents review rules require a supported triggering scenario and a caller-visible, compatibility, security, persistence, or lifecycle consequence. They reject findings based only on aesthetic preference, conceptual symmetry, or values created by bypassing the owning public boundary.

An AGENTS.md review policy should therefore require:

- the triggering input or interleaving;
- the supported path that reaches it;
- the incorrect observable outcome;
- the missing invariant at the actual ownership or mutation boundary;
- the smallest safe correction.

Passing tests do not justify unnecessary machinery. Conversely, a stylistic preference does not justify a broad refactor without a concrete correctness or maintainability consequence.

## 8. Tests target stable behavior

Recurring OpenAI patterns include:

- prefer integration or highest-stable-boundary tests for agent and user-visible behavior;
- add focused unit tests for pure logic where they give clearer failure localization;
- keep test helpers out of the production public surface;
- compare complete objects when that proves the contract more clearly than field-by-field assertions;
- do not test static constants, removed behavior, or synthetic unsupported permutations;
- for concurrency, control completion ordering and assert the survivor plus final shared state;
- reuse deterministic repository test doubles before creating another mock system.

## 9. Broad verification is a final gate

Agents JS and Agents Python separate focused iteration from independent review and the broad repository verification stack. The broad gate runs after the implementation and review findings are stable. Documentation-only changes can use narrower evidence tiers.

Adapted order:

1. Focused checks while implementing.
2. Complete-diff review at the real baseline.
3. Resolve findings and repeat focused proof.
4. Run formatter, lint, typecheck, tests, builds, and other broad checks required by the actual change class.
5. Prepare the final evidence or PR handoff.

Do not impose this exact list when the repository does not have the corresponding tools. Record exact repository commands instead.

## 10. Plans are for sustained, cross-cutting work

OpenAI uses an ExecPlan as a living, self-contained design and execution record for significant refactors and multi-hour work. It is not a mandatory ceremony for every bug fix.

A project instruction should define the trigger, location, and required living sections. A useful trigger is work that is multi-step, cross-cutting, uncertain, spans several files or owners, changes architecture or durable contracts, or is likely to exceed about one hour. Small local fixes use the issue, diff, and verification evidence instead.
