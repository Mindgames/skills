#!/usr/bin/env python3
"""Render the canonical AGENTS.md template for selected languages."""

from __future__ import annotations

import argparse
from pathlib import Path

from agents_contract import LANGUAGE_ORDER, ordered_languages, render_template


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--language",
        action="append",
        default=[],
        choices=LANGUAGE_ORDER,
        help="Canonical language section to include. Repeat for mixed-language scopes.",
    )
    parser.add_argument(
        "--output",
        type=Path,
        help="Optional new scaffold path. Existing files are never overwritten.",
    )
    parser.add_argument(
        "--mode",
        choices=("root", "nested"),
        default="root",
        help="Render the repository-root contract or a scoped nested override contract.",
    )
    parser.add_argument("--list-languages", action="store_true", help="List supported canonical language keys.")
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    if args.list_languages:
        print("\n".join(LANGUAGE_ORDER))
        return 0

    selected = ordered_languages(args.language)
    rendered = render_template(selected, mode=args.mode)
    if args.output is None:
        print(rendered, end="")
        return 0

    output = args.output.expanduser().resolve()
    if output.exists():
        raise SystemExit(f"Refusing to overwrite existing file: {output}")
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(rendered, encoding="utf-8")
    print(output)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
