### SQL and Database Changes

- Put invariants in database constraints when the database owns them. Do not rely only on application checks.
- Use parameterized queries. Never construct queries by concatenating untrusted values.
- Define transaction boundaries around the complete invariant. Do not split an atomic state transition across unrelated commits.
- Follow the repository's migration policy for forward compatibility, rollback, and deployment ordering. Do not claim reversibility when data loss makes it false.
- Make retries idempotent or protect them with a durable key or compare-and-set condition.
- Add indexes from an observed access path and verify query plans when performance is material.
- Test migrations against representative prior schema state when the repository supports durable upgrades.
