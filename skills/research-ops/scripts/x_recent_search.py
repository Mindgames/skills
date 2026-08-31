#!/usr/bin/env python3
"""Small X search wrapper for research-ops."""

from __future__ import annotations

import argparse
import base64
import json
import os
import sys
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path


BASE_URL = "https://api.x.com/2/tweets"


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


def get_env_key(*names: str) -> str | None:
    for name in names:
        value = os.environ.get(name) or load_dotenv_key(name)
        if value:
            return value
    return None


def generate_bearer_token(consumer_key: str, consumer_secret: str) -> str:
    credentials = f"{consumer_key}:{consumer_secret}".encode("utf-8")
    basic = base64.b64encode(credentials).decode("ascii")
    request = urllib.request.Request(
        "https://api.x.com/oauth2/token",
        data=b"grant_type=client_credentials",
        headers={
            "Authorization": f"Basic {basic}",
            "Content-Type": "application/x-www-form-urlencoded;charset=UTF-8",
        },
        method="POST",
    )
    with urllib.request.urlopen(request) as response:
        payload = json.loads(response.read().decode("utf-8"))
    token_type = payload.get("token_type")
    access_token = payload.get("access_token")
    if token_type != "bearer" or not access_token:
        raise RuntimeError("X oauth2/token did not return a bearer token.")
    return access_token


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Query X search endpoints.")
    parser.add_argument("query", help="X search query")
    parser.add_argument(
        "--archive",
        choices=("recent", "full"),
        default="recent",
        help="Use recent or full-archive search",
    )
    parser.add_argument(
        "--counts-only",
        action="store_true",
        help="Use the counts endpoint instead of the posts endpoint",
    )
    parser.add_argument(
        "--granularity",
        choices=("minute", "hour", "day"),
        default="day",
        help="Granularity for counts endpoints",
    )
    parser.add_argument(
        "--max-results",
        type=int,
        default=10,
        help="Number of posts to return",
    )
    parser.add_argument("--start-time", help="ISO 8601 start time")
    parser.add_argument("--end-time", help="ISO 8601 end time")
    parser.add_argument(
        "--tweet-fields",
        default="created_at,author_id,lang,public_metrics",
        help="Comma-separated post fields",
    )
    parser.add_argument(
        "--user-fields",
        default="name,username,verified,public_metrics",
        help="Comma-separated user fields",
    )
    parser.add_argument(
        "--expansions",
        default="author_id",
        help="Comma-separated expansions",
    )
    parser.add_argument("--next-token", help="Pagination token")
    parser.add_argument(
        "--pretty",
        action="store_true",
        help="Pretty-print JSON output",
    )
    return parser.parse_args()


def build_url(args: argparse.Namespace) -> str:
    if args.counts_only:
        suffix = "recent" if args.archive == "recent" else "all"
        path = f"{BASE_URL}/counts/{suffix}"
    else:
        suffix = "recent" if args.archive == "recent" else "all"
        path = f"{BASE_URL}/search/{suffix}"

    params = {"query": args.query}
    if args.counts_only:
        params["granularity"] = args.granularity
    else:
        params["max_results"] = str(args.max_results)
        params["tweet.fields"] = args.tweet_fields
        params["user.fields"] = args.user_fields
        params["expansions"] = args.expansions
    if args.start_time:
        params["start_time"] = args.start_time
    if args.end_time:
        params["end_time"] = args.end_time
    if args.next_token:
        params["next_token"] = args.next_token
    return f"{path}?{urllib.parse.urlencode(params)}"


def perform_request(url: str, bearer: str) -> dict:
    request = urllib.request.Request(
        url,
        headers={"Authorization": f"Bearer {bearer}"},
        method="GET",
    )
    with urllib.request.urlopen(request) as response:
        return json.loads(response.read().decode("utf-8"))


def main() -> int:
    args = parse_args()
    bearer = get_env_key("X_BEARER_TOKEN")
    consumer_key = get_env_key("X_CONSUMER_KEY")
    consumer_secret = get_env_key("X_CONSUMER_KEY_SECRET", "X_CONSUMER_SECRET")
    url = build_url(args)

    try:
        if bearer:
            try:
                data = perform_request(url, bearer)
            except urllib.error.HTTPError as exc:
                if exc.code != 401 or not consumer_key or not consumer_secret:
                    raise
                bearer = generate_bearer_token(consumer_key, consumer_secret)
                data = perform_request(url, bearer)
        else:
            if not consumer_key or not consumer_secret:
                print(
                    "Set X_BEARER_TOKEN or X_CONSUMER_KEY plus X_CONSUMER_KEY_SECRET.",
                    file=sys.stderr,
                )
                return 1
            bearer = generate_bearer_token(consumer_key, consumer_secret)
            data = perform_request(url, bearer)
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
