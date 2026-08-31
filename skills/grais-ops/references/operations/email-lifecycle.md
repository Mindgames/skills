# Email Lifecycle Operations

Load this reference for lifecycle trigger maps, implementation, proof sends,
provider cutovers, copy approval, or missing/duplicate email incidents.

## Ownership map

Establish four owners before acting:

- trigger owner: website, worker, database event, scheduler, or billing event;
- state owner: the email send ledger and its claim/retry/final status;
- send owner: runtime plus delivery provider; and
- approval owner: the intended test inbox when visual or copy proof matters.

Inspect relevant repo state, trigger records, sanitized ledger rows, provider
events, deployed revision/configuration, recent logs, and inbox proof. Treat
issues and memory as routing context, not delivery proof.

## Gates

1. Trigger: the expected source event exists with an exact time.
2. Eligibility: cohort, opt-out, access, and start controls are correct.
3. Ledger: claim/retry/final semantics prevent duplicates and stale pending
   sends.
4. Provider: the provider accepted and delivered, or returned a concrete
   failure.
5. Runtime: deployed revision/configuration is current and no obsolete send
   path remains active.
6. Approval: the intended inbox was inspected when required.

API success alone is not delivery proof. Do not send to real customers, change
providers/runtime configuration, or create customer records without explicit
approval; never expose addresses, payloads, or tokens.
