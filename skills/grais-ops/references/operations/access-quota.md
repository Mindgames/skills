# Access, Entitlement, and Quota

Load this reference only for current access policy, entitlement, quota, tester,
waitlist, or client-blocking questions.

## Authority surfaces

Use the smallest relevant set:

- deployed API revision, non-secret runtime configuration, and sanitized
  verify-user or quota response;
- API entitlement, metering, and authentication code plus tests;
- website account/admin and billing gates;
- Chrome consumption and cached client state;
- identity/admin data for the target cohort; and
- live issue or PR state when policy is changing.

Separate observed client, deployed production, and merged next truth. A
disagreement is the result, not something to smooth over.

## Check sequence

1. Confirm the sanitized identity or cohort and environment.
2. Verify entitlement, billing, waitlist, and tester policy.
3. Verify limit, window, remaining count, reserve/read semantics, and block
   reason.
4. Verify clients consume canonical fields rather than legacy permissions.
5. Compare deployed revision/configuration with the policy under discussion.
6. Check that admin UI and current documentation do not contradict runtime.

Do not mutate users, quotas, billing, tester approvals, or waitlist state
without explicit approval. Do not call a fix complete from local tests alone.
Report the three truth layers, failed gate, owner, and smallest next action.
