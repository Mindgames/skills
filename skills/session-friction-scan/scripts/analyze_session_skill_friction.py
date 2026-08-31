#!/usr/bin/env python3
"""Scan recent Codex session logs for recurring skill-friction patterns."""

from __future__ import annotations

import argparse
import glob
import json
import os
import re
import time
from collections import defaultdict
from datetime import datetime, timezone
from typing import Iterator


PATTERN_RULES: dict[str, tuple[re.Pattern[str], set[str]]] = {
    "missing_codex_home_path": (
        re.compile(
            r"(?:^|\n)(?:ls|cat|sed): /automations/.*No such file or directory|(?:^|\n)mkdir: /automations: Read-only file system|(?:^|\n)zsh:\d+: no such file or directory: /automations/|(?:^|\n)MISSING: /automations/[^\\s]+/memory\.md\b",
            re.I,
        ),
        {"tool"},
    ),
    "python_not_found": (
        re.compile(
            r"(?:^|\n)(?:zsh:\d+:\s*)?command not found:\s*python\b|(?:^|\n)(?:bash|sh):\s*python:\s*command not found",
            re.I,
        ),
        {"tool"},
    ),
    "automation_path_alias_mismatch": (
        re.compile(
            r"(?:/\.codex/automation\b|/codex/automation\b).*(?:No such file or directory|no matches found)",
            re.I,
        ),
        {"tool"},
    ),
    "unquoted_heredoc_substitution": (
        re.compile(
            r"no matches found:\s*docs\(agents\):|command not found:\s*(?:events\.ndjson|feedback\.md|optimizations\.md)",
            re.I,
        ),
        {"tool"},
    ),
    "zsh_glob_bracket_path": (
        re.compile(r"zsh:\d+:\s*no matches found:\s*[^\n]*\[[^]\n]+\][^\n]*", re.I),
        {"tool"},
    ),
    "zsh_glob_querystring": (
        re.compile(r"zsh:\d+:\s*no matches found:\s*[^\n]*\?[^ \n][^\n]*", re.I),
        {"tool"},
    ),
    "arg_list_too_long": (
        re.compile(r"File name too long|Argument list too long", re.I),
        {"tool"},
    ),
    "tempfile_missing": (
        re.compile(r"no such file or directory:\s*\"/var/.+/tmp\.", re.I),
        {"tool"},
    ),
    "xargs_pipe_terminated": (
        re.compile(r"xargs:\s+jq:\s+terminated with signal\s+13", re.I),
        {"tool"},
    ),
    "scan_instruction_contamination": (
        re.compile(
            r"first (grep|pass).*(noisy|instruction payload)|matched instruction payloads|instruction (payload|boilerplate) (noise|contamination)",
            re.I,
        ),
        {"tool"},
    ),
    "self_scan_noise": (
        re.compile(r"first pass .* noisy|instruction boilerplate", re.I),
        {"tool"},
    ),
}

NOISY_TOOL_OUTPUT_MARKERS = ("=== rollout-", "=== automation-audit")

FAILURE_LINE_HINTS = (
    "No such file or directory",
    "no matches found",
    "command not found",
    "Read-only file system",
    "Permission denied",
    "bad interpreter",
    "Argument list too long",
    "File name too long",
    "terminated with signal 13",
)

NOISE_LINE_PREFIXES = ("- ", "* ", "USER ", "FINAL ")

BOILERPLATE = (
    "AGENTS.md instructions for",
    "Response MUST end with a remark-directive block.",
    "<app-context>",
    "## Final answer instructions",
    "Automation ID:",
    "Automation memory:",
    "### Available skills",
    "### How to use skills",
)

SELF_SCAN_MARKERS = (
    "Automation: Scan for recurring issues to create skill for",
    "Automation ID: scan-for-recurring-issues-to-create-skill-for",
)

FILENAME_TS_RE = re.compile(
    r"rollout-(\d{4}-\d{2}-\d{2})T(\d{2})-(\d{2})-(\d{2})-[^.]+\.jsonl$"
)

TOP_LEVEL_EXIT_CODE_RE = re.compile(
    r"^(?:Process exited with code|Exit code:)\s*(\d+)$"
)
JSON_EXIT_CODE_RE = re.compile(r'"exit_code"\s*:\s*(\d+)')


def is_self_scan_session(path: str) -> bool:
    try:
        with open(path, "r", encoding="utf-8", errors="ignore") as handle:
            payload = handle.read(250_000)
    except OSError:
        return False
    return any(marker in payload for marker in SELF_SCAN_MARKERS)


def parse_rollout_filename_ts(path: str) -> float | None:
    match = FILENAME_TS_RE.search(os.path.basename(path))
    if not match:
        return None
    date_part, hh, mm, ss = match.groups()
    try:
        dt = datetime.strptime(
            f"{date_part}T{hh}:{mm}:{ss}", "%Y-%m-%dT%H:%M:%S"
        ).replace(tzinfo=timezone.utc)
    except ValueError:
        return None
    return dt.timestamp()


def list_session_files(
    root: str, cutoff_ts: float, max_ts: float | None, exclude_self_scan: bool
) -> tuple[list[str], int]:
    files = []
    excluded_self_scan = 0
    for path in glob.glob(os.path.join(root, "**", "*.jsonl"), recursive=True):
        if not os.path.isfile(path):
            continue
        session_ts = parse_rollout_filename_ts(path)
        if session_ts is None:
            session_ts = os.path.getmtime(path)
        if session_ts < cutoff_ts:
            continue
        if max_ts is not None and session_ts >= max_ts:
            continue
        if exclude_self_scan and is_self_scan_session(path):
            excluded_self_scan += 1
            continue
        files.append(path)
    return sorted(files), excluded_self_scan


def iter_output_text(value: object) -> Iterator[str]:
    """Yield text from legacy string outputs and structured custom-tool outputs."""
    if isinstance(value, str):
        if value:
            yield value
        return
    if isinstance(value, list):
        for item in value:
            yield from iter_output_text(item)
        return
    if not isinstance(value, dict):
        return
    text = value.get("text")
    if isinstance(text, str) and text:
        yield text
    elif "output" in value:
        yield from iter_output_text(value["output"])


def iter_runtime_text(path: str) -> Iterator[tuple[str, str]]:
    try:
        with open(path, "r", encoding="utf-8", errors="ignore") as handle:
            for line in handle:
                try:
                    obj = json.loads(line)
                except json.JSONDecodeError:
                    continue
                if obj.get("type") != "response_item":
                    continue
                payload = obj.get("payload", {})
                if not isinstance(payload, dict):
                    continue
                payload_type = payload.get("type")
                if payload_type == "message":
                    role = payload.get("role", "")
                    for item in payload.get("content", []):
                        text = item.get("text", "") if isinstance(item, dict) else ""
                        if text:
                            yield role, text
                elif payload_type in {"function_call_output", "custom_tool_call_output"}:
                    text = "\n".join(iter_output_text(payload.get("output")))
                    if text:
                        yield "tool", text
    except FileNotFoundError:
        return


def is_boilerplate(text: str) -> bool:
    if len(text) > 12_000 and "AGENTS.md instructions for" in text:
        return True
    return any(marker in text for marker in BOILERPLATE)


def extract_top_level_exit_code(text: str) -> int | None:
    for line in text.splitlines()[:8]:
        match = TOP_LEVEL_EXIT_CODE_RE.match(line.strip())
        if match:
            return int(match.group(1))
    match = JSON_EXIT_CODE_RE.search(text[:2_000])
    return int(match.group(1)) if match else None


def iter_tool_failure_lines(text: str) -> Iterator[str]:
    for raw_line in text.splitlines():
        line = raw_line.strip()
        if not line or line.startswith(NOISE_LINE_PREFIXES):
            continue
        if line.startswith('{"timestamp":"') or 'type\":\"response_item\"' in line:
            continue
        if line.startswith('{"ts":"') or re.match(r'^\d+\s+\{"ts":"', line):
            continue
        if re.match(r"^[^:\s]+:\d+:\{", line):
            continue
        if any(hint in line for hint in FAILURE_LINE_HINTS):
            yield line


def normalize_sample(sample: str, limit: int = 220) -> str:
    compact = " ".join(sample.strip().split())
    if len(compact) <= limit:
        return compact
    return compact[: limit - 3] + "..."


def scan(
    files: list[str], min_sessions: int
) -> tuple[dict[str, set[str]], int, dict[str, list[str]]]:
    hits: dict[str, set[str]] = defaultdict(set)
    examples: dict[str, list[str]] = defaultdict(list)
    scanned_events = 0
    for file_path in files:
        for role, text in iter_runtime_text(file_path):
            scanned_events += 1
            if is_boilerplate(text):
                continue
            top_level_exit_code = extract_top_level_exit_code(text) if role == "tool" else None
            if role == "tool":
                if any(marker in text for marker in NOISY_TOOL_OUTPUT_MARKERS):
                    continue
                candidate_lines = list(iter_tool_failure_lines(text))
                if not candidate_lines:
                    continue
                search_space = "\n".join(candidate_lines)
            else:
                search_space = text

            for name, (pattern, allowed_roles) in PATTERN_RULES.items():
                if role not in allowed_roles:
                    continue
                match = pattern.search(search_space)
                if not match:
                    continue
                if name in {
                    "missing_codex_home_path",
                    "automation_path_alias_mismatch",
                    "unquoted_heredoc_substitution",
                } and (top_level_exit_code is None or top_level_exit_code == 0):
                    continue
                if name == "python_not_found" and top_level_exit_code not in {None, 127}:
                    continue
                hits[name].add(file_path)
                if len(examples[name]) >= 3:
                    continue
                if role == "tool":
                    line_match = next(
                        (line for line in candidate_lines if pattern.search(line)),
                        match.group(0),
                    )
                    sample = normalize_sample(line_match)
                else:
                    sample = normalize_sample(match.group(0))
                if sample and sample not in examples[name]:
                    examples[name].append(sample)
    recurring = {key: value for key, value in hits.items() if len(value) >= min_sessions}
    recurring_examples = {key: examples[key] for key in recurring}
    return recurring, scanned_events, recurring_examples


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--hours", type=int, default=24)
    parser.add_argument(
        "--sessions-dir",
        default=os.path.expanduser("~/.codex/sessions"),
        help="Root directory for Codex session logs.",
    )
    parser.add_argument(
        "--exclude-recent-minutes",
        type=int,
        default=30,
        help="Skip sessions started in the last N minutes to reduce in-progress self-scan noise.",
    )
    parser.add_argument("--min-sessions", type=int, default=2)
    parser.add_argument(
        "--include-self-scan",
        action="store_true",
        help="Include this recurring-scan automation's own sessions (disabled by default).",
    )
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args()

    cutoff = time.time() - (args.hours * 3600)
    max_ts = None
    if args.exclude_recent_minutes > 0:
        max_ts = time.time() - (args.exclude_recent_minutes * 60)
    files, excluded_self_scan = list_session_files(
        args.sessions_dir,
        cutoff,
        max_ts,
        exclude_self_scan=not args.include_self_scan,
    )
    hits, scanned_events, recurring_examples = scan(files, args.min_sessions)

    if args.json:
        payload = {
            "window_hours": args.hours,
            "exclude_recent_minutes": args.exclude_recent_minutes,
            "files_scanned": len(files),
            "excluded_self_scan_files": excluded_self_scan,
            "events_scanned": scanned_events,
            "recurring_patterns": {
                key: sorted(os.path.basename(path) for path in paths)
                for key, paths in sorted(hits.items())
            },
            "pattern_examples": dict(sorted(recurring_examples.items())),
        }
        print(json.dumps(payload, indent=2))
        return 0

    print(f"files_scanned={len(files)}")
    print(f"excluded_self_scan_files={excluded_self_scan}")
    print(f"events_scanned={scanned_events}")
    print(f"exclude_recent_minutes={args.exclude_recent_minutes}")
    if not hits:
        print("recurring_patterns=none")
        return 0
    print("recurring_patterns:")
    for key in sorted(hits):
        basenames = ", ".join(sorted(os.path.basename(path) for path in hits[key]))
        print(f"- {key}: {len(hits[key])} sessions ({basenames})")
        if recurring_examples.get(key):
            print(f"  examples: {' | '.join(recurring_examples[key])}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
