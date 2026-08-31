### Java and Kotlin

- Use the repository's Gradle or Maven wrapper. Do not substitute a system installation for a pinned wrapper.
- Prefer immutable values and constructor-complete objects. Reject partially initialized lifecycle objects.
- Use sealed classes or interfaces, records or data classes, enums, and exhaustive `switch` or `when` expressions for closed states.
- Avoid boolean positional parameters. Use named factories, builders, option objects, or enums.
- Keep nullable values explicit. In Kotlin, do not use `!!` where validation or typed state can prove presence. In Java, follow the repository's nullness annotation system.
- Catch exceptions only at a boundary that can add policy, context, or a stable public error. Do not continue with partially mutated state.
- Use structured resource ownership through `try`-with-resources or `use`, and give executors and coroutine scopes explicit owners.
- Keep dependency-injection registration focused on composition. Do not introduce a service locator or global mutable registry.
