# Cloud Run Incident Triage

Load this reference for a live Grais service error, deployed regression,
recent-error sweep, issue handoff, or post-fix production proof.

## Authority surfaces

Start from the narrowest live evidence available:

- service, region, active revision, traffic split, and deploy time;
- exact timestamp, insert ID, trace/request ID, route, status, exception, and a
  small surrounding log window;
- runtime variable and secret wiring names, service account, and dependency
  connectivity without secret values;
- owning handler/job and deployed commit relationship; and
- user-visible or provider proof when the failure crosses a system boundary.

Broaden the log window only when the exact slice is insufficient. Filter
scanner/probe noise before summarizing.

## Classification

Classify the confirmed failure as application exception, runtime configuration,
external dependency, revision mismatch, scanner noise, or browser/user state.
Map it to the smallest code, cloud configuration, provider, or user owner.

Do not change environment variables, traffic, IAM, secrets, or provider state
during read-only triage. An issue handoff must include exact service/revision,
timestamps, routes, failure text, expected graceful behavior, and missing
proof. Local tests and a successful deploy command are not production proof.
