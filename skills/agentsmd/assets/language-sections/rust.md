### Rust

- Run the repository's rustfmt and Clippy wrappers. Do not substitute raw Cargo commands when `just`, Bazel, or another wrapper owns required features and environment.
- Use enums and newtypes to make invalid states unrepresentable. Avoid boolean or ambiguous `Option` positional parameters; prefer named methods or typed variants.
- Make `match` exhaustive for closed enums. Do not use wildcard arms that hide new variants.
- Return `Result` for expected failure. Do not use `unwrap`, `expect`, or `panic!` in production paths unless a local invariant makes failure impossible and the reason is explicit.
- Keep ownership and lifetimes explicit instead of adding shared mutation by default. Use synchronization primitives only with a stated concurrency invariant.
- Keep traits and public crate surfaces as small as the supported contract. Prefer private modules and explicit re-exports.
- Follow the repository's async-trait convention. Require explicit `Send` and lifetime behavior when work can cross executors or threads.
- Every `unsafe` block requires a nearby safety contract that states the invariant the compiler cannot prove.
- Do not grow central crates or high-touch orchestration modules merely because they are easy dependency targets.
