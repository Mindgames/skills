# Agent Browser Relay Chrome Extension (Browser Relay)

## Purpose
This repository provides a local browser-relay so an agent can attach to a **chosen Chrome tab**, execute script in that tab, and return structured page data to an agent workflow.

- The extension manages tab attachment from the toolbar popup.
- The relay server tunnels requests from the skill into Chrome DevTools Protocol (CDP).
- The `agent-browser-relay` skill reads and consumes the result payload from the relay and prints JSON directly to stdout.

## Capabilities
- Attach or detach the chosen tab from the toolbar popup.
- Keep multiple tabs attached concurrently in one extension instance.
- Keep multiple browser/profile extension clients connected concurrently on one relay port.
- Recover/reconnect when tab context changes.
- Spawn a new background tab via CDP (`Target.createTarget`) and auto-attach it through the extension bridge.
- Execute JavaScript in-page via CDP (`Runtime.evaluate`).
- Capture screenshots from the attached tab (`--screenshot`, optional `--screenshot-full-page`).
- Relay session/lease isolation for multi-agent workflows (`--tab-id`, `--tab-ref`).
- Default extraction payload: `url`, `title`, `text`, `links`, `metaDescription`.
- Full DOM extraction with custom expression (e.g. `document.documentElement.outerHTML`).
- WhatsApp chat extraction using the `--preset whatsapp-messages` mode.
- Regex filtering:
  - Default extractor: `--text-regex`, `--exclude-text-regex`, `--link-text-regex`, `--link-href-regex`.
  - WhatsApp extractor: `--message-regex`, `--exclude-message-regex`, `--sender-regex`, `--exclude-sender-regex`.

## Package manager
- Prefer `pnpm` for dependency installs and package-script execution in this repo.
- Use `pnpm install` instead of `npm install`.
- Use `pnpm <script>` instead of `npm run <script>` when running repo scripts.
- If older examples still show `npm`, treat them as aliases and execute the `pnpm` form unless the user explicitly asks for `npm`.

## Setup
### Relay endpoint
Default host/port is `127.0.0.1:18793` (set in code). Override per command with `--host` / `--port` if needed.

1. Install and open extension
   - After checking out the repository, run `npm run codex:install` to map this copy into:
     `~/.agents/skills/private/agent-browser-relay` (compat path)
   - Recommended global install from GitHub:
     ```bash
     npx -y skills add https://github.com/mindgames/agent-browser-relay --skill agent-browser-relay --global --yes
     ```
   - Optional Codex-only global install:
     ```bash
     npx -y skills add https://github.com/mindgames/agent-browser-relay --skill agent-browser-relay --global --agent codex --yes
     ```
   - If you installed via `npx skills add`, your skill path is typically:
     `~/.agents/skills/agent-browser-relay`
   - The guaranteed Chrome load path after `skills add` is:
     `~/.agents/skills/agent-browser-relay/extension`
   - Chrome → `chrome://extensions`
   - Enable Developer mode
   - Load unpacked and select the path that matches how this copy was installed:
     - `~/.agents/skills/agent-browser-relay/extension` (global `skills add` install)
     - `~/.agents/skills/private/agent-browser-relay/extension` (`npm run codex:install` compat path)
   - `npm run extension:path` prints the exact current primary load path again, plus stable absolute paths for `read-active-tab.js` and `preflight.sh`
   - After relay startup, open the popup once and use `npm run extension:status` to confirm Chrome actually loaded the extension
   - Pin Agent Browser Relay icon to the toolbar
   - Run `npm install` once if this checkout has never installed dependencies.
   - `~/agent-browser-relay/extension` is only an optional visible convenience copy. If you want it, run:
     `npm run extension:install`
2. Start relay server in global mode (preferred, always-on):

   ```bash
   npm run relay:global:install -- --ports "18793" --timeout 12000
   npm run relay:global:status
   ```

   This installs a user-level background service (`launchd` on macOS, `systemd --user` on Linux).

3. Legacy one-off start (fallback):

   ```bash
   npm run relay:start
   ```

   If your relay is on another host/port:

   ```bash
   npm run relay:start -- --host "127.0.0.1" --port "18793"
   ```

4. `relay:start` keeps relay running until it is explicitly stopped or the underlying process is restarted.
   If you want a bounded session, pass `--auto-stop-ms` explicitly:

   ```bash
  node scripts/relay-manager.js start --auto-stop-ms 10800000
  ```

If the `.agents` working tree ever loses subfolders after fetch/reset operations (for example `extension/`), run:

```bash
cd ~/.agents/skills/agent-browser-relay 2>/dev/null || cd ~/.agents/skills/private/agent-browser-relay
git sparse-checkout disable
git config --unset-all core.sparseCheckout || true
git config --unset-all core.sparseCheckoutCone || true
git checkout -- .
```

This refreshes sparse state and restores all missing tracked directories in the skill copy.

5. Keep relay running continuously while using the extension and only stop when finished:

   ```bash
   npm run relay:global:status
   npm run relay:global:stop
   ```

   or in legacy one-off mode:

   ```bash
   npm run relay:status -- --status-timeout-ms 3000
   npm run relay:stop
   ```

6. Human attach gate (required for agent workflows):
   - After relay is started, the agent must first pause and ask the human to open the extension popup once so Chrome wakes the extension.
   - The agent must confirm extension load with:

   ```bash
   npm run extension:status -- --wait-for-connected --connected-timeout-ms 120000
   ```

   - Only after that succeeds may the agent ask the human to attach the target tab:
     - Open/focus the target tab in Chrome.
     - Open the toolbar popup and click **Attach this tab** so the badge shows `ON`.
   - The agent must wait for human confirmation before continuing.
   - Resolve the target `tabId` or `tabRef` from relay status (`/status` or `npm run relay:status -- --all --status-timeout-ms 3000`).
   - Before any read, the agent must run:

   ```bash
   npm run relay:doctor -- --host "127.0.0.1" --port "18793" --tab-id "<TAB_ID>" --json
   ```

   Use `--tab-ref "<TAB_REF>"` instead when multiple browsers expose the same numeric tab id.

   If the workflow will open new tabs via `Target.createTarget`, also run:

   ```bash
   npm run relay:doctor -- --host "127.0.0.1" --port "18793" --require-target-create --json
   ```

   Continue only when this check succeeds.

### Multi-browser behavior
- One relay port supports multiple connected browser/profile extension clients.
- Relay status exposes connected `browsers[]` and browser-scoped attached tab refs.
- Attached tabs include `tabRef` formatted as `browserId:tabId`.
- Use `--tab-id` when the numeric tab id is unambiguous; use `--tab-ref` when multiple browsers may expose the same numeric tab id.
- If multiple browsers allow `Target.createTarget`, use `--browser-id` to choose the browser.

### Advanced per-tab relay port behavior
- If you start relay on multiple ports, one extension install can manage different ports by tab.
- If a tab has no saved relay-port mapping, it uses the global default relay port (`18793`).
- On successful attach, the extension stores that tab’s relay port mapping.
- Returning to that tab reuses the mapped port automatically.
- Closing a tab clears its tab->port mapping.

## Agent execution contract (mandatory)
- Use these exact scripts and command names. Do not search for alternatives and do not say they "may be named differently":
  - `npm run extension:path`
  - `npm run extension:status`
  - `npm run relay:global:install`
  - `npm run relay:global:status`
  - `npm run relay:global:start`
  - `npm run relay:global:stop`
  - `npm run relay:start`
  - `npm run relay:status`
  - `npm run relay:doctor`
  - `npm run relay:stop`
  - `node scripts/read-active-tab.js`
- Gateway-only rule: agent must communicate with Chrome only via this relay gateway (`/status` + `node scripts/read-active-tab.js`).
- Agent must not use direct browser automation/control tools (for example Playwright, Puppeteer, Selenium, `agent-browser`, or ad-hoc Chrome control scripts) for this workflow.
- Agent must never take control of a random Chrome browser/profile/window; it may operate only on the explicitly attached and leased target tab.
- On a fresh machine, agent must tell the human to load the primary extension path from `npm run extension:path` before attach/read steps. After `skills add`, that is normally `~/.agents/skills/agent-browser-relay/extension`.
- If the current working directory is not the installed skill root, agent must use the stable absolute `read-active-tab.js` path printed by `npm run extension:path` instead of assuming `node scripts/read-active-tab.js` is valid from the current cwd.
- After relay startup (`relay:global:start` / `relay:global:install` or `relay:start`), agent must stop and ask the human to open the popup once, then run `npm run extension:status -- --wait-for-connected --connected-timeout-ms 120000`.
- Only after `extension:status` succeeds may the agent either ask the human to attach the target tab, or rely on enabled target-create permission for first-tab creation workflows.
- Agent must run `npm run relay:doctor -- --host "127.0.0.1" --port "18793" --tab-id "<TAB_ID>" --json` or `npm run relay:doctor -- --host "127.0.0.1" --port "18793" --tab-ref "<TAB_REF>" --json` before any data read and continue only on success.
- For workflows that create tabs with `Target.createTarget`, agent must additionally require target-create readiness via `--require-target-create`.
- When target-create readiness succeeds, the extension may create and auto-attach the first agent-controlled tab for that session even when no tab lease exists yet.
- For all agent runs (single-agent and concurrent), agent must use tab leasing by setting `--tab-id <tabId>` or `--tab-ref <browserId:tabId>` on all read/check commands.
- Agent must resolve `tabId` or `tabRef` from relay status (`/status` or `npm run relay:status -- --all`) and explicitly target that tab.
- If the requested `tabId`/`tabRef` is not present in status `attachedTabs`, agent must stop and ask the human to re-attach that tab before continuing.
- Agent must not stop/restart relay during a task unless the human explicitly asks for restart or a hard failure requires it.
- Agent must not restart relay only because local code changed. Code updates are picked up only on explicit human-approved restart.
- If the page shows a human-verification gate (for example "Are you human?" or CAPTCHA), stop immediately, tell the human which tab and gate need attention, and wait for explicit confirmation before continuing.
- If canonical scripts are missing, fail fast with a concrete error and stop; do not pivot to a different pipeline.

Before running reads, also verify relay health:

```bash
curl --max-time 3 -sS "http://127.0.0.1:18793/status"
```

Expect `extensionConnected: true` and low queue depth before running fetches.
Never run bare `curl` without a timeout for relay checks.

## Workflow
1. Open and focus the target tab(s) in Chrome.
2. Open the Agent Browser Relay popup once so Chrome wakes the extension.
3. Confirm extension load with `npm run extension:status -- --wait-for-connected --connected-timeout-ms 120000`.
4. For existing-tab workflows, open the Agent Browser Relay popup and click "Attach this tab" for each tab an agent should use.
5. Resolve each target `tabId` from status output (`npm run relay:status -- --all --status-timeout-ms 3000`).
6. Optional: if **Allow agent to create new background tabs** is enabled, spawn a new tab via relay CDP forwarding (`Target.createTarget`) even before any tab lease exists, then re-run status and resolve the new `tabId`.
7. Validate readiness before each read:

   ```bash
   npm run relay:doctor -- --host "127.0.0.1" --port "18793" --tab-id "<TAB_ID>" --json
   ```

   ```bash
   npm run relay:doctor -- --host "127.0.0.1" --port "18793" --tab-id "<TAB_ID>" --require-target-create --json
   ```

   If relay is reachable this command returns a structured blocker with the next action instead of a generic attach timeout.

   Agent safety note: autonomous runs must use commands that include `--tab-id "<TAB_ID>"` or `--tab-ref "<TAB_REF>"`. Unscoped variants below are manual/debug-only.

6. Read default extraction from a specific leased tab:

   ```bash
   node scripts/read-active-tab.js --host "127.0.0.1" --port "18793" --tab-id "<TAB_ID>" --pretty false
   ```

7. Read full DOM:

   ```bash
   node scripts/read-active-tab.js \
     --expression "document.documentElement.outerHTML" --pretty false
   ```

   ```bash
   node scripts/read-active-tab.js \
     --host "127.0.0.1" \
     --port "18793" \
     --tab-id "<TAB_ID>" \
     --expression "document.documentElement.outerHTML" --pretty false
   ```

8. Capture a screenshot:

   ```bash
   node scripts/read-active-tab.js \
     --screenshot \
     --screenshot-full-page \
     --screenshot-path "./tmp/page.png" \
     --pretty false
   ```

   ```bash
   node scripts/read-active-tab.js \
     --host "127.0.0.1" \
     --port "18793" \
     --tab-id "<TAB_ID>" \
     --screenshot \
     --screenshot-full-page \
     --screenshot-path "./tmp/page.png" \
     --pretty false
   ```

9. Read WhatsApp messages (dry-run target):

   ```bash
   node scripts/read-active-tab.js \
     --preset whatsapp-messages \
     --selector "#main [data-testid=\"conversation-panel-messages\"], #main" \
     --max-messages 200 \
     --pretty false
   ```

   ```bash
   node scripts/read-active-tab.js \
     --host "127.0.0.1" \
     --port "18793" \
     --tab-id "<TAB_ID>" \
     --preset whatsapp-messages \
     --selector "#main [data-testid=\"conversation-panel-messages\"], #main" \
     --max-messages 200 \
     --pretty false
   ```

- `--wait-for-attach` waits for the bridge and tab attachment before running reads.
- `--attach-timeout-ms <ms>` controls the max wait time (default: `120000`).
- `--attach-poll-ms <ms>` controls retry frequency (default: `500`).
- `--tab-id <id>` enables relay session lease routing when the numeric tab id is unambiguous.
- `--tab-ref <browserId:tabId>` enables relay session lease routing for a specific browser/profile tab.

When check/read succeeds, payload includes:
`source.relayHost`, `source.relayPort`, `source.relayStatusUrl`, and `source.relayWebSocketUrl` so humans can confirm the active relay endpoint.

## Troubleshooting
- Red `!` badge: relay is unreachable or extension cannot attach.
- `Timed out waiting for Runtime.evaluate`: usually means the tab is not attached.
- If attachment drops after tab changes, open the toolbar popup on the target tab and click **Attach this tab** again, then run `--check` again.
- If you see unstable behavior, audit processes:

```bash
npm run relay:status -- --status-timeout-ms 3000
```
- To inspect mapped port activity across all listeners:

```bash
npm run relay:status -- --all --status-timeout-ms 3000
```
- Single running relay instance is enforced by an OS lock; stale lock files are cleaned automatically.

## Reliability notes
- Controller commands are queued while extension reconnects and replayed after the relay sees the extension again.
- When the extension is ON (`ON` badge), it runs a reconnect loop: it keeps trying to re-establish relay socket and restore tab attachment automatically.
- The relay now tracks extension heartbeats (`Grais.extensionHeartbeat`) and closes stale extension connections.
- Request windows remain bounded by timeouts, so callers receive deterministic errors for retries instead of waiting indefinitely.
- Relay updates policy: do not restart the running relay just because repository files changed. Continue with the running process; restart only when explicitly requested by the human or when a hard failure cannot be recovered by re-attach + check.

## Skill source of truth
- The repository root here is the source of truth for both this project and the installable skill.
- Do not edit installed copies under global skill directories directly. Update this folder, commit & push, then refresh globals by reinstalling from GitHub.
