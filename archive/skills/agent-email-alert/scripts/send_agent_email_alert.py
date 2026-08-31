#!/usr/bin/env python3
"""Send major agent issue alerts by email via AgentMail."""

from __future__ import annotations

import argparse
import html
import json
import os
import re
import stat
import sys
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path
from typing import Any


SKILL_ENV_FILE = Path(__file__).resolve().parents[1] / "agent-email-alert.env"

DEFAULT_ENV_FILES = (
    SKILL_ENV_FILE,
    Path.home() / ".codex" / "agent-email-alert.env",
    Path.home() / ".config" / "agent-email-alert" / "env",
)
SEVERITIES = ("major", "critical", "blocked")
EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


class ConfigError(RuntimeError):
    pass


def parse_env_file(path: Path) -> dict[str, str]:
    values: dict[str, str] = {}
    if not path.exists():
        return values
    if path.is_dir():
        raise ConfigError(f"env file is a directory: {path}")

    mode = path.stat().st_mode
    if mode & (stat.S_IRWXG | stat.S_IRWXO):
        print(
            f"warning: {path} is readable or writable by group/others; prefer chmod 600",
            file=sys.stderr,
        )

    for line_no, raw_line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        line = raw_line.strip()
        if not line or line.startswith("#"):
            continue
        if "=" not in line:
            raise ConfigError(f"invalid env line {line_no} in {path}")
        key, value = line.split("=", 1)
        key = key.strip()
        value = value.strip().strip("'").strip('"')
        if not key:
            raise ConfigError(f"empty env key on line {line_no} in {path}")
        values[key] = value
    return values


def load_config(extra_env: str | None) -> dict[str, str]:
    config: dict[str, str] = {}
    paths = list(DEFAULT_ENV_FILES)
    if extra_env:
        paths.insert(0, Path(extra_env).expanduser())

    for path in paths:
        config.update(parse_env_file(path))

    for key, value in os.environ.items():
        if key.startswith(("AGENT_", "AGENTMAIL_")):
            config[key] = value
    return config


def split_addresses(value: str) -> list[str]:
    addresses = [item.strip() for item in value.split(",") if item.strip()]
    if not addresses:
        raise ConfigError("recipient list is empty")
    invalid = [addr for addr in addresses if not EMAIL_RE.match(addr)]
    if invalid:
        raise ConfigError(f"invalid recipient address: {', '.join(invalid)}")
    return addresses


def read_body(args: argparse.Namespace) -> str:
    chunks: list[str] = []
    if args.body:
        chunks.append(args.body)
    if args.body_file:
        chunks.append(Path(args.body_file).read_text(encoding="utf-8"))
    if not chunks and not sys.stdin.isatty():
        stdin_body = sys.stdin.read()
        if stdin_body.strip():
            chunks.append(stdin_body)
    if not chunks:
        raise ConfigError("provide --body, --body-file, or pipe body text on stdin")
    return "\n\n".join(part.strip() for part in chunks if part.strip())


def build_body(args: argparse.Namespace, body: str) -> str:
    sections = [
        f"Severity: {args.severity}",
    ]
    if args.project:
        sections.append(f"Project: {args.project}")
    if args.run_id:
        sections.append(f"Run: {args.run_id}")
    if args.thread:
        sections.append(f"Thread: {args.thread}")
    if args.evidence:
        sections.append(f"Evidence: {args.evidence}")
    if args.next_action:
        sections.append(f"Next action: {args.next_action}")
    sections.append("")
    sections.append(body)
    return "\n".join(sections).strip() + "\n"


def render_html(text: str) -> str:
    escaped = html.escape(text)
    return (
        "<!doctype html><html><body>"
        "<pre style=\"font:14px/1.45 -apple-system,BlinkMacSystemFont,Segoe UI,sans-serif;"
        "white-space:pre-wrap\">"
        f"{escaped}</pre></body></html>"
    )


def post_json(url: str, headers: dict[str, str], payload: dict[str, Any]) -> dict[str, Any]:
    request = urllib.request.Request(
        url,
        data=json.dumps(payload).encode("utf-8"),
        headers={
            "Accept": "application/json",
            "Content-Type": "application/json",
            "User-Agent": "Codex-Agent-Email-Alert/1.0",
            **headers,
        },
        method="POST",
    )
    try:
        with urllib.request.urlopen(request, timeout=30) as response:
            raw = response.read().decode("utf-8")
            return json.loads(raw) if raw else {}
    except urllib.error.HTTPError as exc:
        body = exc.read().decode("utf-8", errors="replace")
        raise RuntimeError(f"HTTP {exc.code} from {url}: {body}") from exc
    except urllib.error.URLError as exc:
        raise RuntimeError(f"request failed for {url}: {exc}") from exc


def send_agentmail(
    config: dict[str, str],
    to: list[str],
    subject: str,
    text: str,
    severity: str,
    idempotency_key: str | None,
) -> dict[str, Any]:
    api_key = config.get("AGENTMAIL_API_KEY")
    inbox_id = config.get("AGENTMAIL_INBOX_ID")
    if not api_key or not inbox_id:
        raise ConfigError("AgentMail requires AGENTMAIL_API_KEY and AGENTMAIL_INBOX_ID")

    base_url = config.get("AGENTMAIL_BASE_URL", "https://api.agentmail.to/v0").rstrip("/")
    inbox = urllib.parse.quote(inbox_id, safe="")
    payload = {
        "to": to,
        "subject": subject,
        "text": text,
        "html": render_html(text),
        "labels": ["agent-alert", f"severity-{severity}"],
    }
    headers = {"Authorization": f"Bearer {api_key}"}
    if idempotency_key:
        headers["Idempotency-Key"] = idempotency_key
    data = post_json(
        f"{base_url}/inboxes/{inbox}/messages/send",
        headers,
        payload,
    )
    return {"provider": "agentmail", **data}


def configured_providers(config: dict[str, str]) -> list[str]:
    forced = config.get("AGENT_ALERT_PROVIDER")
    if forced and forced != "agentmail":
        raise ConfigError("AGENT_ALERT_PROVIDER must be agentmail")
    if not config.get("AGENTMAIL_API_KEY") or not config.get("AGENTMAIL_INBOX_ID"):
        raise ConfigError(
            "configure AgentMail with AGENTMAIL_API_KEY and AGENTMAIL_INBOX_ID"
        )
    return ["agentmail"]


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Send a major agent issue email alert.")
    parser.add_argument("--severity", required=True, choices=SEVERITIES)
    parser.add_argument("--subject", required=True)
    parser.add_argument("--to", help="Comma-separated recipients. Defaults to AGENT_ALERT_TO.")
    parser.add_argument("--project")
    parser.add_argument("--run-id")
    parser.add_argument("--thread")
    parser.add_argument("--evidence")
    parser.add_argument("--next-action")
    parser.add_argument("--body")
    parser.add_argument("--body-file")
    parser.add_argument("--idempotency-key", help="Optional retry-safe key, max 256 chars.")
    parser.add_argument("--env-file", help="Extra env file to load before default config files.")
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--json", action="store_true", dest="json_output")
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    try:
        config = load_config(args.env_file or os.environ.get("AGENT_EMAIL_ALERT_ENV_FILE"))
        to = split_addresses(args.to or config.get("AGENT_ALERT_TO", ""))
        body = build_body(args, read_body(args))
        providers = configured_providers(config)
        if args.idempotency_key and len(args.idempotency_key) > 256:
            raise ConfigError("--idempotency-key must be 256 characters or fewer")

        if args.dry_run:
            result = {
                "dry_run": True,
                "providers": providers,
                "to": to,
                "subject": args.subject,
                "severity": args.severity,
                "body_bytes": len(body.encode("utf-8")),
            }
        else:
            result = send_agentmail(
                config,
                to,
                args.subject,
                body,
                args.severity,
                args.idempotency_key,
            )

        if args.json_output:
            print(json.dumps(result, indent=2, sort_keys=True))
        else:
            print(f"email alert ready: {result}")
        return 0
    except (ConfigError, OSError, RuntimeError) as exc:
        if args.json_output:
            print(json.dumps({"error": str(exc)}, indent=2, sort_keys=True), file=sys.stderr)
        else:
            print(f"ERROR: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
