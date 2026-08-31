# Python Checks

Read this reference when Python is in scope.

## Audit thresholds

- Review modules above 400 lines; treat modules above 700 lines as high-priority split candidates.
- Review functions above 40 lines; treat functions above 70 lines as strong extraction candidates unless framework constraints justify the shape.
- Thresholds identify candidates only. Confirm mixed responsibility, branching, coupling, duplication, or testability cost before ranking them.

## Behavior and design checks

- Preserve public signatures, data-model semantics, exception behavior, import-time effects, CLI entrypoints, and framework registration.
- Trace imports, callers, decorators, fixtures, plugin discovery, routes, jobs, and tests before moving or removing code.
- Separate orchestration from transformations; extract pure helpers before moving stateful work.
- Pass dependencies explicitly, replace boolean-flag-heavy APIs with clear typed inputs, and prefer composition over deep inheritance.
- Keep modules domain-named and avoid broad `utils` buckets.

## Validation

- Use repository-configured tools and environments rather than assuming global executables.
- Typical order: targeted `pytest`, `ruff` lint/format checks, configured type checking such as `mypy`, then broader tests for medium/high-risk changes.
- Invoke Python as `python3` unless repository tooling explicitly provides another interpreter command.
