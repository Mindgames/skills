#!/usr/bin/env bash
set -euo pipefail

CODEX_HOME_RESOLVED="${CODEX_HOME:-$HOME/.codex}"
if [[ ! -d "$CODEX_HOME_RESOLVED/sessions" ]]; then
  CODEX_HOME_RESOLVED="$HOME/.codex"
fi
SESS_DIR="$CODEX_HOME_RESOLVED/sessions"
HOURS="${HOURS:-24}"
EXCLUDE_RECENT_MINUTES="${EXCLUDE_RECENT_MINUTES:-30}"
MIN_SESSIONS="${MIN_SESSIONS:-2}"
INCLUDE_SELF_SCAN="${INCLUDE_SELF_SCAN:-0}"
SCRIPT_DIR="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
ANALYZER_SCRIPT="$SCRIPT_DIR/analyze_session_skill_friction.py"

if ! command -v jq >/dev/null 2>&1; then
  echo "error: jq is required" >&2
  exit 1
fi
PYTHON_BIN="$(command -v python3 || true)"
if [[ -z "$PYTHON_BIN" ]]; then
  echo "error: python3 is required" >&2
  exit 1
fi
if [[ ! -f "$ANALYZER_SCRIPT" ]]; then
  echo "error: analyzer script not found: $ANALYZER_SCRIPT" >&2
  exit 1
fi
if [[ ! -d "$SESS_DIR" ]]; then
  echo "error: sessions dir not found: $SESS_DIR" >&2
  exit 1
fi

tmp_json="$(mktemp)"
trap 'rm -f "$tmp_json"' EXIT

args=(
  "$ANALYZER_SCRIPT"
  --hours "$HOURS"
  --sessions-dir "$SESS_DIR"
  --exclude-recent-minutes "$EXCLUDE_RECENT_MINUTES"
  --min-sessions "$MIN_SESSIONS"
  --json
)
if [[ "$INCLUDE_SELF_SCAN" == "1" ]]; then
  args+=(--include-self-scan)
fi
"$PYTHON_BIN" "${args[@]}" > "$tmp_json"

count_pattern() {
  local key="$1"
  jq -r --arg key "$key" '.recurring_patterns[$key] | if type=="array" then length else 0 end' "$tmp_json"
}

echo "scan_scope=last_${HOURS}h"
echo "sessions_dir=$SESS_DIR"
echo "exclude_recent_minutes=$EXCLUDE_RECENT_MINUTES"
echo "files_scanned=$(jq -r '.files_scanned' "$tmp_json")"
echo "excluded_self_scan_files=$(jq -r '.excluded_self_scan_files' "$tmp_json")"
echo "events_scanned=$(jq -r '.events_scanned' "$tmp_json")"
echo "min_sessions=$MIN_SESSIONS"

# Legacy keys retained for automation compatibility.
echo "pattern_code_home_unset=$(count_pattern missing_codex_home_path)"
echo "pattern_python_not_found=$(count_pattern python_not_found)"
echo "pattern_zsh_glob_bracket_path=$(count_pattern zsh_glob_bracket_path)"
echo "pattern_zsh_glob_querystring=$(count_pattern zsh_glob_querystring)"

# Additional recurring runtime failures from the strict analyzer.
echo "pattern_arg_list_too_long=$(count_pattern arg_list_too_long)"
echo "pattern_tempfile_missing=$(count_pattern tempfile_missing)"
echo "pattern_xargs_pipe_terminated=$(count_pattern xargs_pipe_terminated)"
echo "pattern_automation_path_alias_mismatch=$(count_pattern automation_path_alias_mismatch)"
echo "pattern_unquoted_heredoc_substitution=$(count_pattern unquoted_heredoc_substitution)"
echo "pattern_scan_instruction_contamination=$(count_pattern scan_instruction_contamination)"
echo "pattern_self_scan_noise=$(count_pattern self_scan_noise)"

echo "samples_start"
jq -r '
  .recurring_patterns
  | to_entries
  | map(select(.value | type=="array" and length>0))
  | .[]
  | .key as $k
  | .value[]
  | "\($k)\t\(.)"
' "$tmp_json" | sed -n '1,25p'
echo "samples_end"
