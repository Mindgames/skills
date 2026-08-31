### TypeScript and JavaScript

- Preserve the repository's JavaScript-versus-TypeScript boundary. Do not convert languages as incidental cleanup.
- In TypeScript, keep strict checking enabled where the repository enables it. Do not weaken compiler or lint settings to land a change.
- Use `unknown` at untrusted boundaries and narrow it. Do not introduce `any` except at a proven interoperability or migration boundary; contain and document that boundary.
- Use discriminated unions for closed variants. Require an exhaustive `switch`, `satisfies Record<Variant, ...>`, or an `assertNever` equivalent so a new variant fails type checking.
- Prefer named option objects or literal unions over boolean positional arguments.
- Parse external JSON, storage, messages, environment values, and wire data with the repository's existing runtime validation layer. Static types do not validate runtime input.
- Await or return promises. Use an explicit `void` only when ownership, error handling, and lifetime are intentionally transferred.
- Give cancellable work an owner through `AbortSignal`, cleanup functions, generation tokens, or the repository's equivalent. Stale work must not mutate surviving state.
- Do not use arbitrary sleeps to coordinate async behavior. Wait on the actual event, state transition, or deterministic test signal.
- Do not duplicate props, server state, or derived state without one authoritative owner and an explicit invalidation rule.
- Preserve ESM/CJS, browser/Node/worker, and package-export boundaries. Do not add import-time side effects to public or convenience entrypoints.
- Keep providers, application entrypoints, and package roots focused on composition. Put domain transitions and transport behavior in owned modules.
- Do not swallow errors with empty `catch` blocks. Convert expected failures to the owning result type and propagate unexpected failures at the correct boundary.
