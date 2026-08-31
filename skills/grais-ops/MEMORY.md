# Grais Ops Memory

Append short, verified shortcuts that help future agents operate Grais faster.
Keep this file operational, not narrative.

## Current Shortcuts

- 2026-05-08: Use `curl -fsS http://127.0.0.1:18793/status` to find the active and attached Agent Browser Relay tabs. Prefer `attachedTabs[].tabId` for harness commands.
- 2026-05-08: Prefer `./scripts/grais-live-ops.mjs` in prompts and operating notes. It is the canonical Grais live-ops harness command.
- 2026-05-08: Current Chrome builds use native `chrome.sidePanel`; Agent Browser Relay can inspect the host tab but cannot read/type the Grais side-panel DOM. Use Computer Use for visible Grais side-panel operation.
- 2026-05-08: Observed stored-error URL for one Grais dev extension id: `chrome://extensions/?errors=leakfbpnemhdjcebieeolehooeceepek`. Verify the loaded extension id in `chrome://extensions` before using an errors URL. Clearing requires the visible Chrome UI, then extension reload, then target-tab navigation to `about:blank` and back.
- 2026-07-13: Treat empty Loki or extension-bridge buffers as clean only after proving the producer, collector, query window, and expected signal are current; otherwise report the surface as unknown.
- 2026-07-13: The canonical relay checkout is `/Users/mathiasasberg/Projects/grais/grais-browser-relay`; treat `../chrome-debugger` as an optional legacy shim, never the default source.
- 2026-05-08: Do not run `preflight`, `snapshot`, `metadata`, or `screenshot` relay commands in parallel against the same `--tab-id`; the relay lease can report `TAB_LEASED_BY_OTHER_SESSION` even when the product tab is healthy.
- 2026-05-08: If the visible Grais side panel says `Login to get started` and login lands on `grais.ai/account/access` with `Not activated`, stream reproduction is blocked by account activation rather than API/SSE behavior. Do not click Stripe checkout without explicit approval.
- 2026-05-09: Computer Use can read the native side panel in the existing Chrome profile as `HTML content Grais Side Panel` with URL `chrome-extension://.../src/pages/sidepanel/index.html?graisTabId=<tab_id>`. Toolbar labels observed: `Open Grais side panel`, `Close Side Panel`; side-panel controls observed: `Message input`, `Use`, `Copy`, `Make it shorter`, `Thinking`, and disabled `Stop generation`.
- 2026-05-09: Before typing with Computer Use, verify the focused UI element is the Grais side panel or its `Message input`, not Telegram's `entry area`. The host Telegram composer and Grais side-panel input are both visible in the same accessibility tree.
- 2026-05-09: For native side-panel input proof, click `Message input`, use Computer Use `type_text`, verify the tree shows the expected `Value:` and `Send message`, then clear with keyboard deletion until placeholder `Ask anything` and `Generate reply with Grais` return. Do not rely on empty `set_value`; it can be rejected or leave ambiguous UI state.

## Entry Format

Use:

```text
- YYYY-MM-DD: Shortcut or targeting note. Include the command, element label, URL pattern, or verification condition.
```
