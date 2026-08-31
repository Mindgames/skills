### PHP

- Use Composer scripts and the repository's configured PHP version, formatter, static analyzer, and test runner.
- Preserve the repository's `strict_types` policy. Use typed properties, parameter and return types, enums, and value objects for closed states and boundary data.
- Prefer named arguments or option objects over boolean positional parameters when the supported version and public contract permit them.
- Validate request, decoded JSON, storage, and framework payloads at the owning boundary. Array-shape comments are not runtime validation.
- Avoid service locators, superglobal access in domain code, and hidden mutable singleton state. Adapt framework globals at the entry boundary.
- Catch exceptions only where policy changes or a stable public error is produced. Do not continue after partial persistence without a transaction or compensation invariant.
- Keep framework entrypoints and dependency wiring separate from domain policy.
- Use the configured database transaction and fixture strategy in tests.
