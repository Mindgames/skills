#!/usr/bin/env python3
"""Surface semantic-preservation risks in an AGENTS.md rewrite."""

from __future__ import annotations

import argparse
import json
import re
import subprocess
from pathlib import Path
from typing import Any


RESTRICTIVE_PATTERN = re.compile(
    r"\b(?:do not|must not|never|must|only|forbid(?:den)?|require(?:d|s)?)\b",
    flags=re.IGNORECASE,
)
STRONG_CLAIM_PATTERN = re.compile(
    r"\b(?:immutable|atomic|idempotent|deterministic|read-only|exhaustive|exactly[ -]once|safe|complete|always|never|only)\b",
    flags=re.IGNORECASE,
)
SKILL_PATTERN = re.compile(r"\$[a-z0-9][a-z0-9:-]*")


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("path", type=Path, help="Changed AGENTS.md file to audit.")
    parser.add_argument("--baseline-ref", default="HEAD", help="Git ref used for the prior file. Defaults to HEAD.")
    parser.add_argument("--format", choices=("markdown", "json"), default="markdown")
    return parser.parse_args()


def normalized_lines(value: str) -> list[tuple[str, str]]:
    """Return significant lines as normalized and display values."""

    result: list[tuple[str, str]] = []
    in_fence = False
    for raw_line in value.replace("\r\n", "\n").replace("\r", "\n").splitlines():
        stripped = raw_line.strip()
        if stripped.startswith("```"):
            in_fence = not in_fence
            continue
        if in_fence or not stripped or stripped.startswith("#"):
            continue
        if re.fullmatch(r"\|?(?:\s*:?-+:?\s*\|)+", stripped):
            continue
        normalized = re.sub(r"\s+", " ", stripped)
        result.append((normalized.casefold(), normalized))
    return result


def analyze_texts(baseline: str | None, target: str) -> dict[str, Any]:
    """Return semantic review candidates without claiming semantic equivalence."""

    target_lines = normalized_lines(target)
    target_keys = {key for key, _ in target_lines}
    baseline_lines = normalized_lines(baseline or "")
    removed_constraints = [
        display
        for key, display in baseline_lines
        if RESTRICTIVE_PATTERN.search(display) and key not in target_keys
    ]
    strong_claims = [display for _, display in target_lines if STRONG_CLAIM_PATTERN.search(display)]
    baseline_skills = set(SKILL_PATTERN.findall(baseline or ""))
    target_skills = set(SKILL_PATTERN.findall(target))
    return {
        "baseline_available": baseline is not None,
        "removed_constraint_candidates": removed_constraints,
        "strong_claim_candidates": strong_claims,
        "new_skill_dependencies": sorted(target_skills.difference(baseline_skills)),
    }


def git_baseline(path: Path, baseline_ref: str) -> tuple[str | None, str | None]:
    """Read the prior tracked file from Git without changing repository state."""

    try:
        root_result = subprocess.run(
            ["git", "-C", str(path.parent), "rev-parse", "--show-toplevel"],
            check=True,
            capture_output=True,
            text=True,
            timeout=5,
        )
        root = Path(root_result.stdout.strip()).resolve()
        relative = path.resolve().relative_to(root).as_posix()
        show_result = subprocess.run(
            ["git", "-C", str(root), "show", f"{baseline_ref}:{relative}"],
            check=True,
            capture_output=True,
            text=True,
            timeout=10,
        )
        return show_result.stdout, None
    except (FileNotFoundError, subprocess.SubprocessError, ValueError) as error:
        return None, str(error)


def render_markdown(result: dict[str, Any], baseline_error: str | None) -> str:
    """Render a concise manual-review queue."""

    lines = [
        "# AGENTS.md semantic delta review",
        "",
        f"- Baseline available: `{'yes' if result['baseline_available'] else 'no'}`",
    ]
    if baseline_error:
        lines.append("- Baseline gap: the prior tracked file was unavailable; review the full target manually.")
    for heading, key in (
        ("Removed restrictive rules to reconcile", "removed_constraint_candidates"),
        ("New skill dependencies to prove portable", "new_skill_dependencies"),
        ("Strong claims to verify by mechanism", "strong_claim_candidates"),
    ):
        lines.extend(["", f"## {heading}", ""])
        values = result[key]
        if values:
            for value in values:
                cleaned = re.sub(r"^[-*]\s+", "", value)
                lines.append(f"- {cleaned}")
        else:
            lines.append("- None found")
    lines.extend(
        [
            "",
            "This output is a review queue. Classify every item against its owning source; exact-text presence does not prove semantic preservation.",
        ]
    )
    return "\n".join(lines) + "\n"


def main() -> int:
    args = parse_args()
    path = args.path.expanduser().resolve()
    if not path.is_file():
        raise SystemExit(f"AGENTS.md path is not a file: {path}")
    baseline, baseline_error = git_baseline(path, args.baseline_ref)
    target = path.read_text(encoding="utf-8")
    result = analyze_texts(baseline, target)
    if args.format == "json":
        print(json.dumps({**result, "baseline_error": baseline_error}, indent=2, sort_keys=True))
    else:
        print(render_markdown(result, baseline_error), end="")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
