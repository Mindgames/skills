# GCP Cost Operations

Load this reference for cost audits, Cloud Run scaling, Cloud SQL rightsizing,
registry/storage cleanup, billing blockers, or post-change savings proof.

## Authority surfaces

Discover current resource handles live; do not reuse a dated inventory. Map:

- billing account/project spend, period, credits, and payment-blocker state;
- active services, databases, registries, buckets, compute, network, regions,
  and owners;
- request activity, scaling mode, minimum/manual instances, readiness, and
  recent logs;
- database edition, tier, CPU/memory, disk, cache, backups, and health;
- application deployment and rollback contracts; and
- current provider pricing or billing-export evidence.

Keep payment state separate from spend drivers. Exact savings require live
pricing/report evidence and remain estimates until billing data confirms them.

## Change sequence

1. Rank current cost drivers by evidence and ownership.
2. Prefer reversible scaling/rightsizing before deletion or migration.
3. Execute one explicitly approved resource batch at a time.
4. Verify actual service scaling fields and readiness, not only command exit.
5. For database changes, wait for the operation, prove runnable state, and run
   the application health check appropriate to the risk.

Never stop, delete, scale, migrate, or change billing/IAM/lifecycle policy
without explicit approval and rollback. Recent traffic and owner expectations
must be checked before any scale-to-zero proposal.
