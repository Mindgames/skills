---
name: macos-trust-layer-launch-triage
description: Use when diagnosing macOS app launch failures, Gatekeeper or syspolicyd errors, app signature or policy assessment failures, apps that spawn and immediately die, "Too many open files" security-service symptoms, resource fork or FinderInfo xattr errors, or Chrome/Codex/Claude/Docker Desktop startup failures after local tooling or relay work.
---

# macOS Trust Layer Launch Triage

Use this for workstation-level launch failures where the tempting patch is to reinstall, delete profiles, clear xattrs, or restart services before the root cause is proven.

Default to read-only diagnosis first. If the user explicitly asks for a fix, show the planned mutation before touching apps, profiles, system daemons, or launch state.

## Classify The Run

Start by naming one run type:

- `app-launch-failure`: an app opens then exits, bounces forever, or never shows UI.
- `policy-assessment-failure`: `spctl`, `codesign`, Gatekeeper, quarantine, xattr, or notarization output is the visible blocker.
- `security-daemon-pressure`: `syspolicyd` emits `UNIX error exception: 24`, high CPU/RSS, or file-descriptor exhaustion.
- `half-alive-service`: Docker Desktop, Chrome, relay, or another app has processes but the API/socket/UI is missing.
- `post-action-damage-control`: launch failure appeared after a relay install, browser restart, helper update, or system cleanup.

## Required Data Sources

Collect only what fits the run:

1. User action log: exact commands or UI actions already performed, plus what changed immediately before the failure.
2. App path and launch symptom: bundle path, process spawn/death evidence, visible error text, and whether multiple unrelated apps fail.
3. Signature and policy truth:
   - `codesign --verify --deep --strict --verbose=2 "<app>"`
   - `spctl --assess --type execute --verbose=4 "<app>"`
   - `xattr -l "<app>"` only for inspection.
4. macOS unified logs:
   - `log show --last 10m --predicate 'process == "syspolicyd" OR process == "launchservicesd" OR eventMessage CONTAINS[c] "SecStaticCode" OR eventMessage CONTAINS[c] "appDeath"' --style compact`
   - narrow by app bundle id or process name when available.
5. Process pressure and service state:
   - `ps`, `pgrep`, `lsof`, `sample`, socket checks, and app-specific health probes.
   - Use `sudo` only when necessary and only after explicit permission.
6. App-specific logs and state:
   - Codex: `~/.codex` logs/history when relevant.
   - Chrome: launch logs, profile-safe checks, relay/extension status when relevant.
   - Docker Desktop: `docker version`, `~/.docker/run/docker.sock`, backend/tray processes.

Use Chronicle or memory only for discovery. Confirm current state in the live system before acting.

## Workflow

1. Freeze mutation if the failure is active:
   - Do not restart, reinstall, delete, clear, reset, or launch alternate profiles yet.
   - If a prior action may have caused damage, write a short action log first.
2. Establish blast radius:
   - one app or multiple unrelated notarized apps
   - only a browser/profile or all launches
   - app-specific socket/API missing vs OS trust-layer failure
3. Run no-sudo evidence checks first:
   - process state
   - app launch attempt output
   - `codesign`
   - `spctl`
   - recent unified logs
4. Interpret the failure class:
   - `valid-app-trust-layer-blocked`: app bundle verifies, but `spctl`/logs fail while `syspolicyd` is unhealthy.
   - `bundle-xattr-detritus`: `codesign` reports resource fork, Finder information, or `com.apple.FinderInfo`.
   - `daemon-fd-pressure`: `syspolicyd` has `UNIX error exception: 24`, high FD count, or repeated `Failed to generate SecStaticCode`.
   - `half-alive-service`: app/backend process exists but socket or API is missing.
   - `app-specific-corruption`: evidence stays isolated to one bundle/profile with no trust-layer pressure.
5. Choose the smallest next action:
   - read-only report when the user asked for diagnosis
   - ask for approval before killing apps, restarting `syspolicyd`, clearing xattrs, relaunching Chrome, resetting profiles, or changing helper links
   - for Docker missing socket, restart Docker Desktop only when the user asked for operational recovery or approved it
6. After any approved mutation, re-run the same proof gates:
   - launch result
   - `spctl`/`codesign` when trust-layer related
   - relevant socket/API health
   - recent logs in a narrow post-fix window

## Known Local Patterns

- `syspolicyd` can make unrelated notarized apps fail even when the app bundles are valid.
- `UNIX error exception: 24` in `syspolicyd` maps to file-descriptor pressure; inspect `syspolicyd` before blaming the app profile.
- Chrome can die immediately after spawn when `codesign` reports resource fork/FinderInfo detritus and `spctl` says the bundle is unsuitable.
- Docker Desktop can be half-alive: backend/tray processes running while `~/.docker/run/docker.sock` is absent.
- An installer or skill update can leave dependencies missing without causing the OS launch failure; verify both separately.

## Hard Stops

- Do not delete or reinstall apps without explicit approval.
- Do not remove xattrs, clear quarantine, modify helper symlinks, mark files immutable, kill `syspolicyd`, kill Chrome, restart Docker Desktop, or reset profiles during read-only diagnosis.
- Do not launch a new Chrome profile to prove the user's Work profile is healthy.
- Do not keep trying launch variations after `codesign`, `spctl`, and `syspolicyd` already show a trust-layer failure.
- Do not print tokens, cookies, private browser data, or raw customer payloads from logs.

## Output Contract

Always return:

- run type
- source map used
- commands run
- exact error strings or log snippets
- confirmed failure class
- mutations performed, or `none`
- validation after mutation, if any
- final status: `ready`, `blocked`, or `handoff`
- exact next action with owner and fallback
