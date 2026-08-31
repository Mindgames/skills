### C and C++

- Use the repository's selected language standard, compiler matrix, build wrapper, formatter, and static-analysis commands. Do not raise the language standard incidentally.
- In C++, use RAII for resource ownership and prefer values, references, and standard smart pointers over owning raw pointers. State ownership explicitly at C API boundaries.
- Use enums or tagged variants for closed states. Do not encode a lifecycle as unrelated integer and boolean fields.
- Check sizes, bounds, integer conversions, allocation failure, and nullability at the boundary that owns them.
- Preserve the repository's error model. Do not mix exceptions, error codes, sentinel values, and process termination without an explicit boundary adapter.
- Avoid preprocessor branching when a typed constant, function, template, or build target expresses the decision safely. Keep unavoidable macros narrowly scoped.
- Every undefined-behavior-sensitive operation, cast, manual-memory action, or concurrency primitive requires a local invariant that review and tests can verify.
- Keep headers self-contained and public declarations minimal. Do not expose implementation-only types or test helpers.
- Run configured sanitizers, static analysis, and platform or compiler matrices when the changed boundary requires them.
