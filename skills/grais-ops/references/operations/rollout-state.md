# Rollout State Inventory

Load this reference for current capability status, client contracts,
enable/disable plans, post-change proof, or rollout drift.

## Four truth layers

Always keep these separate:

- source default: behavior without a runtime override;
- merged next: what the current merged code would do after deployment;
- deployed runtime: active revision, traffic, configuration, and live endpoint
  behavior in each environment; and
- observed client: the sanitized fields and behavior Chrome, website, or the
  user actually receives.

## Check sequence

1. Name the capability, environment, and sanitized cohort.
2. Find current configuration variables, valid values, kill switches,
   fail-closed behavior, response fields, and defining tests in the API repo.
3. Inspect each target service's region, revision, traffic split, deploy
   identity, and non-secret rollout override.
4. Query safe live maintenance or authenticated verify-user responses when
   appropriate.
5. Inspect consumer mapping only when user-visible state matters.
6. Refresh issue, PR, and deployment linkage before calling work complete.

A visible UI does not prove an API rollout is enabled; the client is a
consumer, not the rollout authority. A merged PR is not deployed proof. Do not
change runtime configuration, traffic, IAM, secrets, DNS, providers, or repos
without explicit approval. Report all four layers and treat disagreement as a
drift handoff with one owner and next action.
