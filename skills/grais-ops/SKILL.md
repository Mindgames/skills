---
name: grais-ops
description: Route non-trivial Grais work through owning repositories and live evidence. Use for Grais runtime, API, Chrome extension, logs, side-panel, storage/history, Compose, production, or delivery operations. Load only the matching mode; use grais-docs for documentation and grais-adr for decisions.
---

# Grais Ops

Use this as the first Grais skill. Keep context small: identify the job type,
read only the deeper reference needed for that job, then execute with local
source evidence.

For every sub-agent spawned by this workflow, set `model: gpt-5.6-terra` and
`reasoning_effort: high` explicitly. Do not use any GPT-5.4-family model or
allow model inheritance to choose the runtime. Use `fork_turns: "none"` or the
smallest positive bounded fork count that supplies the required task context.

## Start

Repo shorthand in this skill:

- `grais/grais-ops`
- `grais/grais-api`
- `grais/grais-chrome`
- `grais/grais-website`
- `grais/grais-docs`
- `grais/grais-ios`
- `grais/grais-macos`
- `grais/grais-browser-relay`

These resolve locally under `${GRAIS_ROOT:-$HOME/Projects}` when shell commands
need a real path.

Work from `grais/grais-ops`:

```bash
cd "${GRAIS_ROOT:-$HOME/Projects}/grais/grais-ops"
```

Start with current repo state. Inspect the status and local `AGENTS.md` of every
sibling repo that will be read or changed; do not assume the current directory
owns the behavior:

```bash
git status --short --branch
```

For every non-trivial task, read [Information access](references/information-access.md)
and build its compact access map before diagnosing, planning, or editing. Reach
100% of the *decision-relevant* authority surfaces: every source that could
materially change the conclusion must be reachable or named as a blocker.
Never replace an inaccessible primary authority with a convenient lower-tier
source.

The canonical live-ops harness remains:

```bash
./scripts/grais-live-ops.mjs preflight --tab-id=<attached_tab_id> --json
./scripts/grais-live-ops.mjs snapshot --tab-id=<attached_tab_id> --pattern='<token-or-id>' --since=10m --limit=300 --json
./scripts/grais-live-ops.mjs reset-runtime --tab-id=<attached_tab_id> --json
./scripts/grais-live-ops.mjs chrome-errors --extension-id=<grais_extension_id> --json
```

## Post-Change Status Check

Activating `$grais-ops` authorizes the one-hour goal-backed watcher only for
the runtime/log evidence gates described below. Ordinary work that is not
running through this skill must not inherit this authorization.

After any Grais turn where runtime code was updated, runtime tests/checks were run, compose or
observe services were started/restarted, Chrome extension state was reset or
reloaded, or browser/live verification was performed, call the
`grais-log-status-orchestrator` sub-agent before the final response.

Use the local skill:

```bash
cat "${GRAIS_ROOT:-$HOME/Projects}/grais/grais-ops/.codex/skills/grais-log-status-orchestrator/SKILL.md"
```

Ask the sub-agent for a bounded, read-only current status check over only the
runtime surfaces touched by the turn. Include API/compose, Loki/observe,
extension bridge, Chrome stored-error records, and conversation/tab ids only
when those surfaces can validate or invalidate the changed behavior. For
skill/docs-only changes, run static path, link, metadata, and access-contract
validation instead of unrelated runtime log scans. The parent must report
current issues, unknown or inaccessible authorities, skipped surfaces, and
blockers. Do not let the sub-agent mutate repo files, services, Chrome state,
conversations, or secrets unless the current request explicitly authorizes it.

If sub-agents are unavailable in the current runtime, run the same bounded
checks locally. For runtime changes use relevant health commands and bounded
surface-specific logs such as `./scripts/grais-logs.sh last --since 5m` or
`./scripts/grais-logs.sh chrome-errors --since 1h --limit 100`. For
skill/docs-only changes validate paths, links, metadata, and authority routing.

For a log request outside an active `$grais-ops` workflow,
use one bounded log-evidence query only. Do not dispatch the one-hour
monitoring child or create a native monitoring goal.

## Router

Three former entrypoints are now focused modes of this router:

- For attached Chrome extension or side-panel evidence, read
  [extension-relay.md](references/modes/extension-relay.md).
- For bounded logs, Compose, Loki, or content-script evidence, read
  [log-evidence.md](references/modes/log-evidence.md).
- For Grais GitHub issue authoring or updates, read
  [github-issues.md](references/modes/github-issues.md).

Load only the mode that owns a required operation in the requested outcome.

| Job | Do first | Read only if needed |
| --- | --- | --- |
| Any repo implementation or bug diagnosis | Identify the owning repo and read its local `AGENTS.md`; map runtime proof before editing | Central `$grais-docs` for cross-repo contracts; owning source and targeted tests remain authoritative |
| Live Chrome extension or side-panel debugging | Run `preflight`; keep current Chrome profile; collect `snapshot` after repro | `grais/grais-ops/docs/grais-extension-control-map.md`, then the extension-relay mode for exact UI/control recipes |
| Content-script lookup, capture, polling, reload, or parser bugs | Run `preflight`, then collect content-script console/log evidence before code-only diagnosis | `grais/grais-ops/docs/grais-extension-control-map.md` content-script failure recipe; the log-evidence mode for log commands |
| Logs only | Use bounded `grais-logs.sh` commands | The log-evidence mode |
| Replay, duplicate, ordering, missing history | Compare visible side panel with `/agent/conversation/history?as_feed=true` | `grais/grais-ops/docs/grais-agent-production-harness.md`; use a bounded read-only sub-agent for a large evidence bundle |
| Storage/GCS/Redis/memory-file investigation | Dump the backend storage debug bundle before trusting browser UI | Inspect the emitted bundle with `jq`/`rg`; use a bounded read-only sub-agent when parallel analysis adds value |
| API, agent, prompt, tool, stream, or memory behavior | Verify the API source path plus authenticated runtime evidence for the same user/conversation | `$grais-docs` for contract navigation; storage bundle and bounded logs when persistence or replay matters |
| Website, account, auth, billing, analytics, email, or production behavior | Verify the visible/deployed/provider surface and the owning repo; do not stop at local code | Load the matching conditional operations reference below |
| iOS or macOS behavior | Verify the native app repo and visible native runtime; do not infer from API/Chrome parity | `$grais-docs` native-client map, then the owning repo instructions |
| Cross-repo architecture or documentation | Search `$grais-docs` first, then verify implementation claims in every owning repo | Report stale/conflicting docs explicitly; do not silently merge them |
| Long-running compose monitoring | Use bounded health and log scans first | Use the platform's native wait/monitor workflow only when the user asked for continued monitoring |
| End-to-end implementation to commit/push/PR | Confirm the user asked for delivery mode and follow the target repo instructions | Use the installed Git/GitHub commit-push and pull-request workflows |
| GitHub review/CI/merge work | Refresh live GitHub state first | GitHub-specific skills only after commit/PR scope is explicit |

## Conditional Operations References

These are non-entrypoint recipes. Load only the one that matches the current
job, discover live handles again, and keep this router's approval and evidence
rules in force.

| Job | Read |
| --- | --- |
| Access, entitlement, quota, tester, or waitlist state | [Access and quota](references/operations/access-quota.md) |
| Affiliate, referral, attribution, or reward verification | [Affiliate and referral](references/operations/affiliate-referral.md) |
| Cloud Run production incident or post-fix proof | [Cloud Run incident](references/operations/cloud-run-incident.md) |
| Lifecycle email trigger, ledger, provider, or delivery work | [Email lifecycle](references/operations/email-lifecycle.md) |
| GCP cost audit, scaling, database rightsizing, or cleanup | [GCP cost](references/operations/gcp-cost.md) |
| Multi-repository Grais PR ranking, repair, or merge sweep | [PR merge sweep](references/operations/pr-merge-sweep.md) |
| Local Redis proxy tunnel startup or failure | [Redis proxy tunnel](references/operations/redis-proxy-tunnel.md) |
| Capability rollout status, client contract, or runtime drift | [Rollout state](references/operations/rollout-state.md) |
| Active website edge/cloud-origin migration or incident | [Website edge cutover](references/operations/website-edge-cutover.md) |
| Current market sizing or positioning judgment | [Market evaluation](references/operations/market-evaluation.md) |

## Delegated Workflows

This file owns routing and shared safety only. Do not duplicate the detailed
browser or log recipes here:

- Load the extension-relay mode for attached-tab readiness, native side-panel
  proof, runtime reset, reload recovery, and Chrome stored-error handling.
- Load the log-evidence mode for bounded API/compose/Loki queries and isolated
  content-script evidence.
- For replay or ordering, pair visible UI evidence with authenticated API
  history using `docs/grais-agent-production-harness.md`.
- For storage diagnosis, work from
  `${GRAIS_ROOT:-$HOME/Projects}/grais/grais-api`, run
  `GRAIS_DEBUG_STORAGE_INCLUDE_CONTENT=true ./.venv/bin/python scripts/dump_storage_debug_bundle.py --conversation-id <conversation_id> --user-id <user_id>`,
  inspect the emitted bundle with `jq`/`rg`, and give a native read-only
  sub-agent the exact bundle path and ids only when parallel analysis is useful.
- For continued monitoring, use bounded health/log commands through the
  platform's native wait or monitoring workflow. Monitoring does not authorize
  service mutation.
- For delivery, use `$github-delivery` only after the user explicitly requests
  the relevant commit, push, or pull-request boundary.

## Shared Evidence Rules

- Relay evidence covers the explicitly attached host tab; Computer Use covers
  native `chrome.sidePanel` and Chrome internal pages.
- API history, storage bundles, and bounded logs prove backend contracts.
- Empty bridge/Loki buffers do not prove an isolated content-script console is
  clean. Use the fallback required by `$grais-log-ops`.
- A successful API create, visible host DOM, generated side-panel response, or
  prior clean run is not enough by itself to verify capture/reconnect behavior.
- Keep developer bearer tokens outside repositories, never print them, and do
  not substitute Google ADC for user-scoped API authentication.

## Proactive Source Recovery

- Capture stable handles early: repo, branch, environment, tab id, extension
  id, conversation id, user id, request/trace/turn id, deployment revision, and
  provider object id when relevant. Discover missing handles; never guess them.
- Prove both source reachability and collection freshness. An empty downstream
  buffer is `unknown`, not `clean`, when its producer or collector is unproven.
- When sources disagree, expand one boundary upstream and downstream, preserve
  the contradiction in the evidence packet, and repair the earliest broken
  authority contract.
- Attempt safe read-only recovery within scope: use bounded log fallbacks,
  re-discover live GitHub/browser handles, verify auth without printing tokens,
  and query owning source. If primary access still fails, stop the affected
  conclusion and report the exact unblock action.
- Do not implement from memory, stale docs, screenshots, or one subsystem's
  logs when a current owning or live authority is required and unavailable.

## Hard Stops

- Do not launch a second Chrome profile to prove Grais behavior.
- Do not use `chrome-extension://.../debug/index.html` as side-panel proof.
- Do not paste debug URLs into host app composers.
- Do not run full extension builds during live verification unless
  reload/state disruption is intentional.
- Do not sort, dedupe, reorder, hide, or replay messages as a UI workaround.
- Do not clear Chrome stored extension errors or delete conversations without
  explicit approval.
- Do not commit, push, create PRs, resolve review threads, or merge unless the
  user explicitly asked for that scope.
- Use sub-agents only when the current user request explicitly authorizes
  sub-agents/parallel agents, current platform instructions explicitly allow
  them for the task, or the required Post-Change Status Check applies.

## Evidence Packet

A final answer should identify the exact repo, ids, and live surfaces checked;
include the task-relevant evidence required by `$grais-extension-relay` and/or
`$grais-log-ops`; report access state, freshness, contradictions, skipped
surfaces, and blockers; and include the post-change
`grais-log-status-orchestrator` result when its trigger applies.

## Local Learning

Read local shortcuts only when operating the browser or relay:

```bash
sed -n '1,220p' ~/.agents/skills/grais-ops/MEMORY.md
```

Append short, verified shortcuts there when you learn stable Computer Use
labels, relay patterns, log queries, or reset/reload sequences. Do not store
secrets, personal message content, or long raw logs.
