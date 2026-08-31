---
name: automation-memory-safe-paths
description: Resolve safe Codex automation and memory paths before recurring-task shell commands. Use when a prompt includes an Automation ID or Automation memory path.
---

# Automation memory paths

Use this skill when an automation prompt includes `Automation ID:` or
`Automation memory:`. Its only job is to establish one trustworthy path before
the run touches automation state.

## Preflight

Before the first automation-path probe or write, run this block with the ID from
the prompt:

```bash
CODEX_HOME_RESOLVED="${CODEX_HOME:-$HOME/.codex}"
if [ ! -d "$CODEX_HOME_RESOLVED" ]; then
  CODEX_HOME_RESOLVED="$HOME/.codex"
fi
AUTOMATION_ID="<automation_id_from_prompt>"
[ -n "$AUTOMATION_ID" ] || { echo "missing Automation ID" >&2; exit 2; }
case "$AUTOMATION_ID" in */*|*..*) echo "invalid Automation ID" >&2; exit 2;; esac
AUTOMATION_DIR="$CODEX_HOME_RESOLVED/automations/$AUTOMATION_ID"
MEMORY_PATH="$AUTOMATION_DIR/memory.md"
mkdir -p "$AUTOMATION_DIR"
export CODEX_HOME="$CODEX_HOME_RESOLVED"
printf 'AUTOMATION_DIR=%s\nMEMORY_PATH=%s\n' "$AUTOMATION_DIR" "$MEMORY_PATH"
```

Reuse `AUTOMATION_DIR` and `MEMORY_PATH` for the full run. Treat a prompt path
such as `/automations/<id>/memory.md` as descriptive input, not an executable
absolute path.

## Memory handling

- Read only from `"$MEMORY_PATH"`; a missing file means no prior memory.
- Keep any update concise and scoped to the current automation.
- Use the available patch or write tool for updates. If shell is the only
  interface, quote the payload and write atomically.
- Preserve history only when the automation contract calls for append behavior.

## Guards

- Never probe or create absolute `/automations/...` paths.
- Never use singular `automation/` or reconstruct paths from raw
  `$CODEX_HOME/automations/...` later in the run.
- Use `python3` for Python helpers. If it is unavailable, stop with that exact
  blocker; do not assume a `python` alias.
- Missing optional automation metadata is not a blocker once the ID and resolved
  paths are known.
