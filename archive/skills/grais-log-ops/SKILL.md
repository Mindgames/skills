---
name: grais-log-ops
description: Use when Grais work needs bounded API, compose, Loki, extension, or content-script log evidence without dumping large unstructured output. Route browser control and Chrome stored-error recovery to grais-extension-relay.
allowed-tools: Bash(docker:*), Bash(rg:*), Bash(grep:*), Bash(tail:*), Bash(jq:*), Bash(curl:*), Bash(node:*), Bash(npm:*), Bash(corepack:*)
---

# Grais Log Ops

Use this skill for compact Grais log evidence and for routing live Chrome
extension work to the right evidence surface. Keep the active workflow small;
read the full control map only when a recipe is needed:

```bash
sed -n '1,130p' /Users/mathiasasberg/Projects/grais/grais-ops/docs/grais-extension-control-map.md
```

## Fixed Context

- Work from `/Users/mathiasasberg/Projects/grais/grais-ops`.
- Use Mathias's current open Chrome development profile. Never launch a second
  Chrome profile to prove Grais behavior.
- Default Grais extension id: `leakfbpnemhdjcebieeolehooeceepek`.
- Route attached-tab control, native side-panel proof, reset/reload, and Chrome
  stored-error handling to `$grais-extension-relay`.

## Routing Rules

- `grais-live-ops.mjs`: `preflight`, `snapshot`, `reset-runtime`,
  `verify-grais`, and `chrome-errors` workflow guide.
- `grais-logs.sh`: merged API, compose, and forwarded extension logs through
  Loki.
- `corepack pnpm logs:content:tail`: content-script lookup, parser, capture,
  polling, reload, and reset markers.
- `$grais-extension-relay`: attached host-tab and native side-panel evidence,
  Chrome navigation, reset/reload, and stored-error workflow.
- Direct API: history/replay/delete verification when auth and ids are
  available.

## Canonical Flow

1. Start with the exact tab/conversation/user ids available from the request.
2. If attached-tab control, side-panel UI, reset/reload, or Chrome stored errors
   are involved, load `$grais-extension-relay`; do not reproduce that workflow
   in this skill.
3. Prefer Loki/observe for logs:

   ```bash
   ./scripts/grais-logs.sh last --since 5m
   ./scripts/grais-logs.sh conversation <conversation_id> --since 10m
   ./scripts/grais-logs.sh pattern '<token-or-id>' --since 10m
   ```

4. If Loki is unavailable, use bounded compose scans:

   ```bash
   ./scripts/tail-compose-logs.sh --service api --tail 200 --since 10m
   ./scripts/scan-compose-warn-error.sh --all-services --level all --since 10m
   ```

5. For content-script lookup/capture/polling/reload bugs, collect content logs
   early:

   ```bash
   cd /Users/mathiasasberg/Projects/grais/grais-chrome
   corepack pnpm logs:content:tail
   cd /Users/mathiasasberg/Projects/grais/grais-ops
   ./scripts/grais-logs.sh pattern 'TG CAPTURE|TG ROOT|Telegram Root|Poller|Message observer|startMessageCapture|conversationIdReady|conversationLookup' --since 10m --limit 500
   ```

   Empty bridge buffers are not proof the isolated-world content-script console
   is clean; use DevTools/Computer Use when the bug is visible and logs are
   empty.
6. For replay/order/delete bugs, pair logs with direct API history:
   `/agent/conversation/history?conversation_id=...&user_id=...&as_feed=true`.

## Hard Stops

- Keep queries bounded by time, ids, service, and row limits.
- Do not treat an empty forwarded log buffer as proof that the isolated content
  script console is clean.
- Do not mutate browser state, clear Chrome errors, reset runtime, or reload the
  extension from this log-only workflow; route those actions to
  `$grais-extension-relay`.

## Minimum Evidence Packet

- Bounded logs by conversation id, prompt token, request id, trace id, message
  id, or turn id.
- Content-script markers for lookup, ready/start, observer, poller, upload, and
  reset when capture/parsing/reload/polling is involved.
- `/agent/conversation/history?as_feed=true` for replay/order issues.
- When `$grais-extension-relay` is also used, include its tab/UI/stored-error
  evidence separately.
