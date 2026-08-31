### Python

- Use the formatter, import sorter, linter, and type checker configured by the repository. Do not weaken their settings or add suppressions when a direct typed design fixes the issue.
- Type public APIs and changed internal boundaries. Do not add annotations that claim a narrower value than runtime validation guarantees.
- Use `dataclass`, `TypedDict`, Pydantic, attrs, or the existing project model layer according to the owning boundary. Do not create a parallel model system.
- Prefer keyword-only arguments for booleans and ambiguous optional values. Prefer `Enum`, `Literal`, or typed variants for closed states.
- Use `typing.assert_never` or the configured type checker's equivalent when exhaustive variant handling is required.
- Avoid mutable default arguments and hidden module-level mutable state.
- Keep imports free of avoidable network, filesystem, environment mutation, and service-initialization side effects.
- Catch the narrowest expected exception. Preserve the primary failure and exception cause. Do not use broad `except Exception` as normal control flow.
- Use context managers for acquired resources and the repository's structured-concurrency owner for related async work.
- Propagate cancellation. Do not translate cancellation into success or an unrelated retry.
- Keep framework entrypoints focused on composition, dependency wiring, and boundary translation. Put validation, transitions, persistence, and policy in responsibility-focused modules.
- Keep test-only helpers out of exported production APIs.
