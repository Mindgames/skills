### Dart and Flutter

- Use the pinned Flutter or Dart SDK and repository wrappers. Preserve null-safety and analyzer settings.
- Use sealed classes, enums, and pattern matching for closed variants. Keep lifecycle state in one immutable model or reducer.
- Avoid boolean positional parameters. Use named parameters and typed options.
- Await futures or give them an explicit owner and error path. Cancel subscriptions, timers, controllers, and owned operations during disposal.
- Keep widget builds pure. Put effects, persistence, and domain transitions in an owned controller, notifier, bloc, reducer, or service already used by the project.
- Do not duplicate server or derived state across widgets without one invalidation owner.
- Use unit tests for reducers and policy, widget tests for framework-visible behavior, and integration tests only for boundaries that require a real application runtime.
