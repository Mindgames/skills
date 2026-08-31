# Website Edge and Cloud Origin Cutover

Load this reference only while planning, implementing, validating, cutting
over, rolling back, or diagnosing the website edge/cloud-origin migration.
Retire the reference when the migration and rollback window are complete.

## Authority surfaces

Use the current website repo instructions and active migration plan, live issue
or PR, current official platform documentation, cloud service/revision/config,
edge/DNS state, integration callback configuration, and direct plus production
smoke evidence. Do not rely on an old migration filename or issue number.

Establish owners for repository/deploy wiring, cloud origin, edge/DNS,
billing/auth callbacks, and final cutover before mutation.

## Gates

1. Container: production server mode, image command, environment, and health.
2. Cloud origin: region, secrets/config names, IAM, logs, direct URL, traffic,
   and rollback revision.
3. Integrations: auth redirects/cookies, billing webhooks and callbacks,
   analytics origins, and API/CORS.
4. Edge: DNS/proxy, certificates and TLS, origin protection, cache/redirect
   rules, WAF, and rate limits.
5. Cutover: validation matrix, monitoring, go/no-go criteria, named owner, and
   tested rollback path.

Prefer staged proof: deploy without a DNS switch, verify the direct origin,
configuration and logs, test callback boundaries, then execute or hand off the
approved edge switch.

Local build success is not migration proof. DNS, edge security, cloud traffic,
webhooks, auth URLs, and legacy-host settings each require explicit approval
and distinct rollback. Recheck current provider documentation for any
platform-dependent claim.
