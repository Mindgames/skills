---
name: session-friction-scan
description: Scan recent Codex sessions for repeated runtime and skill friction, then propose or apply the smallest justified personal-skill fix.
---

# Session Friction Scan

Use this when a user asks to review recent Codex sessions for recurring issues and decide whether a personal skill should change. This is the sole entrypoint for session-skill friction analysis; its parser is an internal helper, not a separate skill.

## Quick Rules

- Personal skills only: `~/.agents/skills/...` (do not edit repo-local `.codex/skills/...` or `.agents/skills/...`).
- Resolve Codex home safely: `CODEX_HOME_RESOLVED="${CODEX_HOME:-$HOME/.codex}"; test -d "$CODEX_HOME_RESOLVED/automations" || CODEX_HOME_RESOLVED="$HOME/.codex"`.
- Never build workflow paths from raw `$CODEX_HOME`; always use `CODEX_HOME_RESOLVED`.
- For automation prompts (`Automation ID:` / `Automation memory:`), run `automation-memory-safe-paths` preflight first.
- Use the bundled strict parser to avoid instruction, prompt, and self-scan contamination.
- Treat recurring `command not found: python` as a universal command-hygiene issue: use `python3`, and fix the skill or helper that emitted the raw command.
- Automation runs are proposal-only. Apply a skill edit only when a human explicitly asks for the update.

## Workflow

1. Preflight
- Set `CODEX_HOME_RESOLVED="${CODEX_HOME:-$HOME/.codex}"`.
- Read automation memory first if requested.

2. Scan last 24h sessions
- Run:
```bash
"$HOME/.agents/skills/session-friction-scan/scripts/scan-session-friction.sh"
```
- The script auto-falls back to `~/.codex` when `$CODEX_HOME` is unset or invalid.
- By default it skips files modified in the last 30 minutes to avoid self-scan contamination.
- It delegates pattern detection to the bundled `scripts/analyze_session_skill_friction.py`, including both legacy function outputs and newer `custom_tool_call_output` events.
- Override only when needed:
```bash
EXCLUDE_RECENT_MINUTES=0 "$HOME/.agents/skills/session-friction-scan/scripts/scan-session-friction.sh"
```
- Optional knobs:
```bash
HOURS=24 MIN_SESSIONS=2 INCLUDE_SELF_SCAN=0 "$HOME/.agents/skills/session-friction-scan/scripts/scan-session-friction.sh"
```
- The script reports counts and samples for recurring friction.
- For low-noise recurring decisions, use this output as canonical (it is now parser-backed).
- `pattern_zsh_glob_bracket_path` is emitted as a top-level count; treat repeated values as signal to route to `shell-glob-safe-paths` updates.
- `pattern_zsh_glob_querystring` is emitted as a top-level count; repeated values usually mean unquoted `?` in `gh api`/URL arguments and should route to `shell-glob-safe-paths`.

3. Decide if change is justified
- Update or create a skill only if a pattern repeats across at least 2 distinct sessions and wastes time or causes wrong outcomes.
- Skip edits for one-off command typos.
- If `python_not_found` repeats, replace raw `python` with `python3` in the exact emitting skill/helper and verify it with the global skill doctor. Do not recreate a standalone portability skill.
- If `zsh_glob_bracket_path` repeats, update or reuse `$shell-glob-safe-paths`.
- If `zsh_glob_querystring` repeats, update or reuse `$shell-glob-safe-paths` (quote full endpoint args).

4. Apply minimal change
- When explicitly authorized, prefer a focused personal skill update over a new routing skill.
- Include deterministic command patterns that remove the observed failure mode.

5. Record memory
- Update automation memory with:
  - time window scanned
  - recurring patterns found
  - exact skills changed (or “no changes”)
  - run timestamp

## Output expectations

- Provide brief evidence counts.
- State exactly what personal skill files changed or were proposed.
- If no changes: explicitly say no justified recurring-skill issue was found.
