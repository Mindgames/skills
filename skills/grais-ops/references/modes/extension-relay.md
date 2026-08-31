---
name: grais-extension-relay
description: Use when live Grais Chrome extension work needs attached-tab Agent Browser Relay evidence, native side-panel Computer Use, runtime reset, reload recovery, or Chrome stored-error handling. Route bounded logs to grais-log-ops.
---

# Grais Extension Relay

Use this skill after the Grais router says live Chrome extension control is
needed. Keep this file as the execution router; load the full recipe only when
needed:

```bash
sed -n '1,130p' /Users/mathiasasberg/Projects/grais/grais-ops/docs/grais-extension-control-map.md
```

## Fixed Context

- Ops root: `/Users/mathiasasberg/Projects/grais/grais-ops`
- Chrome root: `/Users/mathiasasberg/Projects/grais/grais-chrome`
- Relay root: `/Users/mathiasasberg/Projects/grais/grais-browser-relay`
- Relay endpoint: `127.0.0.1:18793`
- Extension log bridge: `127.0.0.1:18794`, bearer
  `grais-background-log-token`
- Grais extension id: `leakfbpnemhdjcebieeolehooeceepek`
- Extension page: `chrome://extensions/?id=leakfbpnemhdjcebieeolehooeceepek`
- Stored-error page:
  `chrome://extensions/?errors=leakfbpnemhdjcebieeolehooeceepek`

## Boundaries

- Agent Browser Relay proves the host tab: URL/title/DOM/screenshot/content
  companion and legacy injected sidebar roots.
- Native `chrome.sidePanel` DOM and Chrome internal pages are private to Chrome.
  Use Computer Use for visible side-panel UI and `chrome://extensions` pages.
- Use `@Chrome` for existing-profile navigation. Do not launch a second profile.
- `reset-runtime` clears Grais runtime/debug buffers only. It does not clear
  Chrome stored extension errors.
- Empty extension-log bridge buffers do not prove isolated-world content-script
  console history is clean.

## First Pass

1. Focus the real target chat tab in the current Chrome development profile.
2. Verify relay attachment:

   ```bash
   cd /Users/mathiasasberg/Projects/grais/grais-browser-relay
   npm run relay:status -- --all --status-timeout-ms 3000
   node scripts/read-active-tab.js --host 127.0.0.1 --port 18793 \
     --tab-id <TAB_ID> --check --wait-for-attach --attach-timeout-ms 120000
   ```

3. If `extensionConnected=false`, wake the Agent Browser Relay toolbar popup in
   the existing profile, then retry. Starting another relay process is usually
   the wrong fix.
4. Run preflight:

   ```bash
   cd /Users/mathiasasberg/Projects/grais/grais-ops
   ./scripts/grais-live-ops.mjs preflight --tab-id=<TAB_ID> --json
   ```

5. Choose mode:
   - `native-sidepanel`: Computer Use for visible Grais UI; relay for host-tab
     evidence and snapshots.
   - `legacy-injected`: relay snippets may operate `#grais-sidebar-root` and
     `#grais-fab-root`.

## Required Chrome Error Gate

For Chrome-extension code updates, reload/recovery, content-script failures, or
side-panel failures, run this gate before calling Chrome healthy:

1. Run:

   ```bash
   cd /Users/mathiasasberg/Projects/grais/grais-ops
   ./scripts/grais-live-ops.mjs chrome-errors --extension-id=leakfbpnemhdjcebieeolehooeceepek --json
   ```

2. Use `@Chrome` to open
   `chrome://extensions/?id=leakfbpnemhdjcebieeolehooeceepek` in the existing
   Chrome profile.
3. Use Computer Use to inspect visible errors. If errors exist, open
   `chrome://extensions/?errors=leakfbpnemhdjcebieeolehooeceepek`, capture exact
   file/line/message text, clear stored errors only when the current user
   request explicitly asks for it or after confirmation, click the Grais
   extension reload button, hard-refresh the same target tab, and rerun
   `preflight` plus `snapshot`.
4. Prove the stored-error page is empty after reload/repro before claiming the
   recovery is clean.

## High-Signal Control Commands

```bash
cd /Users/mathiasasberg/Projects/grais/grais-ops
./scripts/grais-live-ops.mjs snapshot --tab-id=<TAB_ID> --pattern='<token-or-id>' --since=10m --limit=300 --json
./scripts/grais-live-ops.mjs reset-runtime --tab-id=<TAB_ID> --json
```

For bounded API/compose/Loki queries and content-script console evidence, load
`$grais-log-ops`; that skill owns the log commands and fallbacks.

For native side-panel, delete, reload, stored-error, or legacy injected-sidebar
recipes, read only the needed section from:

```bash
/Users/mathiasasberg/Projects/grais/grais-ops/docs/grais-extension-control-map.md
```

## Hard Stops

- Do not launch a second Chrome profile.
- Do not type into Telegram, WhatsApp, LinkedIn, Instagram, Tinder, or any host
  composer.
- Do not use `chrome-extension://.../debug/index.html` as side-panel proof.
- Do not run full extension builds during live verification unless
  reload/state disruption is intentional.
- Do not sort, dedupe, reorder, hide, or replay messages as UI workarounds.
- Do not clear Chrome stored extension errors unless the current user request
  explicitly asks for it or the user confirms the clear/reload action.

## Evidence Packet

- `preflight --tab-id=<TAB_ID> --json` for the exact target tab.
- Visible Computer Use proof for native side-panel behavior.
- `snapshot --tab-id=<TAB_ID> --pattern='<token-or-id>' --json` after repro.
- Bounded logs by conversation id, prompt token, request id, trace id, message
  id, or turn id.
- Content-script markers when lookup/capture/polling/reload is involved, or an
  explicit DevTools/Computer Use fallback when bridge buffers are empty.
- `/agent/conversation/history?as_feed=true` for replay/order issues.
- Visible Chrome stored-error page state before and after clear/reload when
  Chrome reports extension errors.
