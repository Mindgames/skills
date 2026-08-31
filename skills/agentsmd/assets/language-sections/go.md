### Go

- Use `gofmt` and the repository's import, vet, lint, and build wrappers.
- Return errors for expected failure. Reserve panic for violated internal invariants or startup conditions that cannot continue.
- Wrap errors with `%w` when callers need `errors.Is` or `errors.As`. Add context without destroying error identity.
- Put `context.Context` first for request-scoped work. Do not store it in long-lived structs or replace caller cancellation with a background context.
- Give every goroutine a named owner, termination condition, and error path. Do not start unbounded goroutines or leak tickers and channels.
- Define small interfaces at the consuming boundary. Accept interfaces and return concrete types unless the supported contract requires otherwise.
- Avoid boolean parameters when separate named methods or typed options communicate intent.
- Keep packages cohesive and free of import cycles. Do not create a general `utils` package for unrelated helpers.
- Control concurrent test ordering with channels, barriers, or owned test hooks. Do not use sleeps.
