#!/usr/bin/env python3
"""Search the Grais docs vault and return ranked pages with excerpts."""

from __future__ import annotations

import argparse
import json
import re
from pathlib import Path


DEFAULT_ROOT = Path("/Users/mathiasasberg/Projects/grais/grais-docs")
INCLUDED_SUFFIXES = {".md", ".json", ".yaml", ".yml", ".toml"}
EXCLUDED_DIRS = {".git", ".obsidian", "node_modules", "dist", "site", "htmlcov", ".venv"}
STOP_WORDS = {
    "a",
    "an",
    "and",
    "are",
    "as",
    "at",
    "be",
    "by",
    "for",
    "from",
    "how",
    "in",
    "is",
    "it",
    "of",
    "on",
    "or",
    "the",
    "to",
    "what",
    "when",
    "where",
    "with",
}


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("query", nargs="+", help="Search query terms.")
    parser.add_argument("--root", default=str(DEFAULT_ROOT), help="Docs root to search.")
    parser.add_argument("--limit", type=int, default=10, help="Maximum pages to return.")
    parser.add_argument("--context-lines", type=int, default=2, help="Context lines around each hit.")
    parser.add_argument("--max-excerpts", type=int, default=4, help="Maximum excerpts per page.")
    parser.add_argument("--json", action="store_true", help="Emit JSON instead of text.")
    return parser.parse_args()


def iter_docs(root: Path):
    for path in root.rglob("*"):
        if any(part in EXCLUDED_DIRS for part in path.relative_to(root).parts):
            continue
        if path.is_file() and path.suffix.lower() in INCLUDED_SUFFIXES:
            yield path


def query_terms(query: str) -> list[str]:
    rough_terms = re.findall(r"[A-Za-z0-9_./:-]+", query.lower())
    terms: list[str] = []
    for term in rough_terms:
        clean = term.strip("./:-")
        if len(clean) < 2 or clean in STOP_WORDS:
            continue
        if clean not in terms:
            terms.append(clean)
    return terms


def heading_for(lines: list[str], index: int) -> str | None:
    for candidate in range(index, -1, -1):
        stripped = lines[candidate].strip()
        if stripped.startswith("#"):
            return stripped.lstrip("#").strip() or None
    return None


def summarize_headings(lines: list[str], limit: int = 6) -> list[str]:
    headings: list[str] = []
    for line in lines:
        stripped = line.strip()
        if stripped.startswith("#"):
            title = stripped.lstrip("#").strip()
            if title:
                headings.append(title)
        if len(headings) >= limit:
            break
    return headings


def line_matches(line: str, phrase: str, terms: list[str]) -> bool:
    lower = line.lower()
    if phrase and phrase in lower:
        return True
    return any(term in lower for term in terms)


def build_excerpt(
    lines: list[str],
    match_index: int,
    context_lines: int,
) -> dict[str, object]:
    start = max(0, match_index - context_lines)
    end = min(len(lines), match_index + context_lines + 1)
    return {
        "line": match_index + 1,
        "heading": heading_for(lines, match_index),
        "text": "\n".join(
            f"{line_no + 1}: {lines[line_no].rstrip()}" for line_no in range(start, end)
        ),
    }


def score_file(
    path: Path,
    root: Path,
    query: str,
    terms: list[str],
    context_lines: int,
    max_excerpts: int,
) -> dict[str, object] | None:
    try:
        text = path.read_text(encoding="utf-8", errors="ignore")
    except OSError:
        return None

    rel = path.relative_to(root).as_posix()
    haystack = text.lower()
    rel_lower = rel.lower()
    lines = text.splitlines()
    phrase = query.lower().strip()
    score = 0

    if phrase and phrase in haystack:
        score += haystack.count(phrase) * 12
    if phrase and phrase in rel_lower:
        score += 30

    for term in terms:
        count = haystack.count(term)
        if count:
            score += min(count, 12)
        if term in rel_lower:
            score += 10

    heading_text = "\n".join(line for line in lines if line.lstrip().startswith("#")).lower()
    for term in terms:
        if term in heading_text:
            score += 6

    if score <= 0:
        return None

    excerpts = []
    seen_windows: set[int] = set()
    for index, line in enumerate(lines):
        if not line_matches(line, phrase, terms):
            continue
        window_key = index // 5
        if window_key in seen_windows:
            continue
        seen_windows.add(window_key)
        excerpts.append(build_excerpt(lines, index, context_lines))
        if len(excerpts) >= max_excerpts:
            break

    return {
        "path": str(path),
        "relative_path": rel,
        "score": score,
        "headings": summarize_headings(lines),
        "excerpts": excerpts,
    }


def render_text(root: Path, query: str, terms: list[str], results: list[dict[str, object]]) -> str:
    lines = [
        f"Query: {query}",
        f"Root: {root}",
        f"Terms: {', '.join(terms) if terms else '(phrase only)'}",
        "",
    ]
    if not results:
        lines.append("No matching docs found.")
        return "\n".join(lines)

    lines.append("Results:")
    for index, result in enumerate(results, start=1):
        lines.append(f"{index}. {result['relative_path']} (score {result['score']})")
        headings = result.get("headings") or []
        if headings:
            lines.append(f"   Headings: {' > '.join(str(item) for item in headings)}")
        for excerpt in result.get("excerpts", []):
            heading = excerpt.get("heading")
            heading_part = f" under {heading}" if heading else ""
            lines.append(f"   Match at line {excerpt['line']}{heading_part}:")
            for excerpt_line in str(excerpt["text"]).splitlines():
                lines.append(f"      {excerpt_line}")
        lines.append("")
    return "\n".join(lines).rstrip()


def main() -> int:
    args = parse_args()
    context_lines = max(args.context_lines, 0)
    max_excerpts = max(args.max_excerpts, 1)

    root = Path(args.root).expanduser().resolve()
    query = " ".join(args.query).strip()
    terms = query_terms(query)

    if not root.exists():
        raise SystemExit(f"Docs root does not exist: {root}")

    scored = []
    for path in iter_docs(root):
        result = score_file(path, root, query, terms, context_lines, max_excerpts)
        if result:
            scored.append(result)

    results = sorted(scored, key=lambda item: (-int(item["score"]), str(item["relative_path"])))[: args.limit]

    if args.json:
        print(json.dumps({"query": query, "root": str(root), "terms": terms, "results": results}, indent=2))
    else:
        print(render_text(root, query, terms, results))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
