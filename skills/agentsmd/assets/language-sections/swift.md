### Swift

- Use the repository's Swift formatting, lint, SwiftPM, and Xcode wrappers.
- Use enums with associated values for closed lifecycle states and exhaustive `switch` statements.
- Prefer value types and immutable state. Use reference identity only when ownership or framework lifecycle requires it.
- Do not force-unwrap or force-cast in production paths unless a local invariant proves safety and states the reason.
- Use structured concurrency. Give tasks an owner, propagate cancellation, and use actors or another proven isolation boundary for shared mutable state.
- Keep SwiftUI views declarative. Move effects and domain transitions into owned models or services; do not duplicate derived state across views.
- Preserve `Sendable`, actor-isolation, and `@MainActor` boundaries. Do not silence concurrency warnings without proving the invariant.
- Use controlled clocks and dependencies for async tests. Do not coordinate with arbitrary delays.
