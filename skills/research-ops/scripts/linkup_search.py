#!/usr/bin/env python3
"""Small Linkup wrapper for research-ops."""

from __future__ import annotations

import argparse
import json
import os
import sys
import urllib.error
import urllib.request
from pathlib import Path
from typing import Any


API_URL = "https://api.linkup.so/v1/search"


def load_dotenv_key(name: str) -> str | None:
    current = Path.cwd()
    for base in (current, *current.parents):
        env_path = base / ".env"
        if not env_path.exists():
            continue
        try:
            for raw_line in env_path.read_text(encoding="utf-8").splitlines():
                line = raw_line.strip()
                if not line or line.startswith("#") or "=" not in line:
                    continue
                key, value = line.split("=", 1)
                if key.strip() == name:
                    return value.strip().strip("'").strip('"')
        except OSError:
            continue
    return None


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Run a Linkup search request.")
    parser.add_argument("query", help="Natural-language research query")
    parser.add_argument(
        "--depth",
        choices=("fast", "standard", "deep"),
        default="standard",
        help="Search depth",
    )
    parser.add_argument(
        "--output-type",
        choices=("sourcedAnswer", "searchResults", "structured"),
        default="sourcedAnswer",
        help="Response format",
    )
    parser.add_argument("--from-date", help="Lower date bound in YYYY-MM-DD")
    parser.add_argument("--to-date", help="Upper date bound in YYYY-MM-DD")
    parser.add_argument(
        "--include-domain",
        action="append",
        default=[],
        help="Restrict results to a domain; repeatable",
    )
    parser.add_argument(
        "--exclude-domain",
        action="append",
        default=[],
        help="Exclude a domain; repeatable",
    )
    parser.add_argument("--max-results", type=int, help="Maximum results")
    parser.add_argument(
        "--schema-file",
        help="Path to JSON schema when --output-type structured is used",
    )
    parser.add_argument(
        "--pretty",
        action="store_true",
        help="Pretty-print JSON output",
    )
    return parser.parse_args()


def load_schema(path: str | None) -> Any:
    if not path:
        return None
    with open(path, "r", encoding="utf-8") as handle:
        return json.load(handle)


def build_payload(args: argparse.Namespace) -> dict[str, Any]:
    payload: dict[str, Any] = {
        "q": args.query,
        "depth": args.depth,
        "outputType": args.output_type,
    }
    if args.from_date:
        payload["fromDate"] = args.from_date
    if args.to_date:
        payload["toDate"] = args.to_date
    if args.include_domain:
        payload["includeDomains"] = args.include_domain
    if args.exclude_domain:
        payload["excludeDomains"] = args.exclude_domain
    if args.max_results is not None:
        payload["maxResults"] = args.max_results
    schema = load_schema(args.schema_file)
    if schema is not None:
        payload["structuredOutputSchema"] = schema
    return payload


def main() -> int:
    args = parse_args()
    api_key = os.environ.get("LINKUP_API_KEY") or load_dotenv_key("LINKUP_API_KEY")
    if not api_key:
        print("LINKUP_API_KEY is not set.", file=sys.stderr)
        return 1

    payload = build_payload(args)
    request = urllib.request.Request(
        API_URL,
        data=json.dumps(payload).encode("utf-8"),
        headers={
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json",
        },
        method="POST",
    )

    try:
        with urllib.request.urlopen(request) as response:
            data = json.loads(response.read().decode("utf-8"))
    except urllib.error.HTTPError as exc:
        body = exc.read().decode("utf-8", errors="replace")
        print(body or str(exc), file=sys.stderr)
        return 1
    except urllib.error.URLError as exc:
        print(str(exc), file=sys.stderr)
        return 1

    json.dump(data, sys.stdout, indent=2 if args.pretty else None)
    sys.stdout.write("\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
