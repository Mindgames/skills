# JavaScript and TypeScript Checks

Read this reference when any JavaScript or TypeScript is in scope.

## Audit thresholds

- Review files above 500 lines; treat files above 800 lines as high-priority split candidates.
- Review functions above 50 lines; treat functions above 80 lines as strong extraction candidates unless framework constraints justify the shape.
- Thresholds identify candidates only. Confirm mixed responsibility, branching, coupling, duplication, or testability cost before ranking them.

## Behavior and design checks

- Preserve request/response shapes, exported symbols, event names, storage keys, external APIs, and async ordering.
- Trace barrel exports, dynamic imports, framework registration, routes, jobs, listeners, and tests before moving or removing code.
- Extract pure helpers and stable strategy/dispatch maps before splitting orchestration.
- Group related parameters into typed objects when it reduces accidental coupling.
- Keep modules domain-named, avoid cyclic imports, and keep side effects at runtime boundaries.

## Validation

- Infer the package manager from the lockfile/workspace; prefer configured scripts over invented commands.
- Typical order: targeted tests, lint, typecheck, then broader test/build for medium/high-risk changes.
- Prefer `pnpm`, then `yarn`, then `npm` only when repository evidence supports that order.
