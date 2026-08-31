### C# and .NET

- Use the pinned SDK and repository solution or project commands. Preserve nullable-reference-type settings.
- Use records, sealed hierarchies, enums, and switch expressions to model closed states. Make missing cases fail analysis or tests.
- Avoid boolean positional parameters. Use named option records, enums, or separate methods.
- Keep async work async end to end. Accept and propagate `CancellationToken` for cancellable operations; do not block request paths with `.Result` or `.Wait()`.
- Use `using` or `await using` for owned resources and make disposal idempotent when lifecycle operations can race.
- Catch exceptions only where policy changes, context is added, or a stable public error is produced. Preserve the original cause.
- Keep dependency-injection registrations focused on composition, not hidden business policy.
- Use deterministic clocks, schedulers, and transports for async or retry tests, and assert final state plus cleanup.
