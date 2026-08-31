#!/usr/bin/env python3
"""Reconcile open GitHub issues against merged PR evidence."""

from __future__ import annotations

import argparse
import datetime as dt
import json
import os
import re
import subprocess
import sys
from pathlib import Path
from typing import Dict, Iterable, List, Set, Tuple

CLOSING_KEYWORDS = r"(?:close[sd]?|fix(?:e[sd])?|resolve[sd]?)"


def run_cmd(cmd: List[str]) -> str:
    proc = subprocess.run(cmd, capture_output=True, text=True)
    if proc.returncode != 0:
        raise RuntimeError(
            f"Command failed ({proc.returncode}): {' '.join(cmd)}\n{proc.stderr.strip()}"
        )
    return proc.stdout


def gh_json(args: List[str]) -> object:
    out = run_cmd(["gh", *args])
    return json.loads(out)


def parse_repo_from_remote(remote: str) -> str | None:
    remote = remote.strip()
    if remote.startswith("git@github.com:"):
        tail = remote.split(":", 1)[1]
    elif remote.startswith("https://github.com/"):
        tail = remote.split("https://github.com/", 1)[1]
    else:
        return None
    if tail.endswith(".git"):
        tail = tail[:-4]
    parts = tail.split("/")
    if len(parts) != 2:
        return None
    owner, repo = parts
    if not owner or not repo:
        return None
    return f"{owner}/{repo}"


def discover_repos(root: Path) -> List[str]:
    repos: Set[str] = set()
    for dirpath, dirnames, _filenames in os.walk(root):
        if ".git" not in dirnames:
            continue
        repo_path = Path(dirpath)
        dirnames[:] = [d for d in dirnames if d != ".git"]
        try:
            remote = run_cmd(["git", "-C", str(repo_path), "remote", "get-url", "origin"]).strip()
        except RuntimeError:
            continue
        parsed = parse_repo_from_remote(remote)
        if parsed:
            repos.add(parsed)
    return sorted(repos)


def fetch_open_issues(repo: str, limit: int) -> List[dict]:
    data = gh_json(
        [
            "issue",
            "list",
            "--repo",
            repo,
            "--state",
            "open",
            "--limit",
            str(limit),
            "--json",
            "number,title,url,updatedAt",
        ]
    )
    return data if isinstance(data, list) else []


def fetch_merged_prs(repo: str, limit: int, cutoff: dt.datetime) -> List[dict]:
    data = gh_json(
        [
            "pr",
            "list",
            "--repo",
            repo,
            "--state",
            "merged",
            "--limit",
            str(limit),
            "--json",
            "number,title,url,mergedAt,body",
        ]
    )
    prs = data if isinstance(data, list) else []
    filtered = []
    for pr in prs:
        merged_at = pr.get("mergedAt")
        if not merged_at:
            continue
        try:
            merged_dt = dt.datetime.fromisoformat(merged_at.replace("Z", "+00:00"))
        except ValueError:
            continue
        if merged_dt >= cutoff:
            filtered.append(pr)
    return filtered


def _extract_numbers(pattern: str, text: str) -> Set[int]:
    found: Set[int] = set()
    for match in re.finditer(pattern, text, flags=re.IGNORECASE):
        try:
            found.add(int(match.group(1)))
        except (TypeError, ValueError):
            continue
    return found


def extract_refs(body: str, repo: str) -> Tuple[Set[int], Set[int]]:
    owner, repo_name = repo.split("/", 1)
    body = body or ""

    # Any reference to same-repo issues.
    mention_patterns = [
        rf"https://github\.com/{re.escape(owner)}/{re.escape(repo_name)}/issues/(\d+)",
        rf"{re.escape(owner)}/{re.escape(repo_name)}#(\d+)",
        r"#(\d+)",
    ]
    mentioned: Set[int] = set()
    for pat in mention_patterns:
        mentioned |= _extract_numbers(pat, body)

    # High-confidence closing references.
    closing_patterns = [
        rf"\b{CLOSING_KEYWORDS}\b[^\n\r]*?#(\d+)",
        rf"\b{CLOSING_KEYWORDS}\b[^\n\r]*?{re.escape(owner)}/{re.escape(repo_name)}#(\d+)",
        rf"\b{CLOSING_KEYWORDS}\b[^\n\r]*?https://github\.com/{re.escape(owner)}/{re.escape(repo_name)}/issues/(\d+)",
    ]
    closing: Set[int] = set()
    for pat in closing_patterns:
        closing |= _extract_numbers(pat, body)

    return closing, mentioned


def reconcile_repo(repo: str, days: int, issue_limit: int, pr_limit: int) -> dict:
    cutoff = dt.datetime.now(dt.timezone.utc) - dt.timedelta(days=days)
    open_issues = fetch_open_issues(repo, issue_limit)
    merged_prs = fetch_merged_prs(repo, pr_limit, cutoff)

    issue_lookup = {int(i["number"]): i for i in open_issues}
    close_map: Dict[int, List[dict]] = {}
    mention_map: Dict[int, List[dict]] = {}

    for pr in merged_prs:
        closing_refs, mentioned_refs = extract_refs(pr.get("body", ""), repo)
        for num in mentioned_refs:
            if num in issue_lookup:
                mention_map.setdefault(num, []).append(pr)
        for num in closing_refs:
            if num in issue_lookup:
                close_map.setdefault(num, []).append(pr)

    close_ready = []
    link_only = []
    needs_human_review = []

    for issue_num in sorted(issue_lookup):
        issue = issue_lookup[issue_num]
        pr_close = close_map.get(issue_num, [])
        pr_link = mention_map.get(issue_num, [])
        if pr_close:
            close_ready.append(
                {
                    "issue": {
                        "number": issue_num,
                        "title": issue.get("title"),
                        "url": issue.get("url"),
                    },
                    "confidence": "high",
                    "reason": "Merged PR contains explicit closing keyword for this issue.",
                    "evidence_prs": sorted({p.get("url") for p in pr_close if p.get("url")}),
                }
            )
        elif pr_link:
            link_only.append(
                {
                    "issue": {
                        "number": issue_num,
                        "title": issue.get("title"),
                        "url": issue.get("url"),
                    },
                    "confidence": "medium",
                    "reason": "Merged PR mentions this issue without explicit close keyword.",
                    "evidence_prs": sorted({p.get("url") for p in pr_link if p.get("url")}),
                }
            )

    return {
        "repo": repo,
        "cutoff_utc": cutoff.isoformat().replace("+00:00", "Z"),
        "open_issues_scanned": len(open_issues),
        "merged_prs_scanned": len(merged_prs),
        "close_ready": close_ready,
        "link_only": link_only,
        "needs_human_review": needs_human_review,
    }


def apply_closures(report: dict, yes: bool) -> dict:
    if not yes:
        raise RuntimeError("apply mode requires --yes")

    applied = []
    failures = []
    for repo_data in report.get("repos", []):
        repo = repo_data.get("repo")
        for item in repo_data.get("close_ready", []):
            issue = item.get("issue", {})
            number = issue.get("number")
            evidence = item.get("evidence_prs", [])
            if not repo or not number:
                continue
            comment = (
                "Closed by github-issue-pr-reconciler after merged PR reconciliation.\n\n"
                "Evidence PRs:\n"
                + "\n".join(f"- {url}" for url in evidence)
            )
            cmd = [
                "gh",
                "issue",
                "close",
                str(number),
                "--repo",
                repo,
                "--comment",
                comment,
            ]
            proc = subprocess.run(cmd, capture_output=True, text=True)
            if proc.returncode == 0:
                applied.append({"repo": repo, "issue_number": number, "issue_url": issue.get("url")})
            else:
                failures.append(
                    {
                        "repo": repo,
                        "issue_number": number,
                        "issue_url": issue.get("url"),
                        "error": (proc.stderr or proc.stdout).strip(),
                    }
                )
    return {"applied": applied, "failures": failures}


def ensure_output_dir(path: Path) -> None:
    path.mkdir(parents=True, exist_ok=True)


def write_reports(report: dict, output_dir: Path) -> Tuple[Path, Path]:
    ensure_output_dir(output_dir)
    ts = dt.datetime.now(dt.timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    json_path = output_dir / f"{ts}-issue-pr-reconcile.json"
    md_path = output_dir / f"{ts}-issue-pr-reconcile.md"

    json_path.write_text(json.dumps(report, indent=2) + "\n")

    lines = [
        f"# GitHub Issue/PR Reconciliation - {ts}",
        "",
        f"- Mode: `{report.get('mode')}`",
        f"- Repos scanned: `{len(report.get('repos', []))}`",
        f"- Days window: `{report.get('days')}`",
        "",
        "## Repo Summary",
        "",
    ]

    for repo_data in report.get("repos", []):
        lines.extend(
            [
                f"### {repo_data.get('repo')}",
                f"- open issues scanned: `{repo_data.get('open_issues_scanned')}`",
                f"- merged PRs scanned: `{repo_data.get('merged_prs_scanned')}`",
                f"- close_ready: `{len(repo_data.get('close_ready', []))}`",
                f"- link_only: `{len(repo_data.get('link_only', []))}`",
                f"- needs_human_review: `{len(repo_data.get('needs_human_review', []))}`",
                "",
            ]
        )

        if repo_data.get("close_ready"):
            lines.append("#### Close Ready")
            for item in repo_data["close_ready"]:
                issue = item.get("issue", {})
                lines.append(f"- {issue.get('url')} :: {issue.get('title')}")
                for pr_url in item.get("evidence_prs", []):
                    lines.append(f"  - evidence: {pr_url}")
            lines.append("")

        if repo_data.get("link_only"):
            lines.append("#### Link Only")
            for item in repo_data["link_only"]:
                issue = item.get("issue", {})
                lines.append(f"- {issue.get('url')} :: {issue.get('title')}")
                for pr_url in item.get("evidence_prs", []):
                    lines.append(f"  - evidence: {pr_url}")
            lines.append("")

    if report.get("mutations"):
        mutations = report["mutations"]
        lines.extend(
            [
                "## Mutation Result",
                "",
                f"- applied closes: `{len(mutations.get('applied', []))}`",
                f"- failures: `{len(mutations.get('failures', []))}`",
                "",
            ]
        )

    md_path.write_text("\n".join(lines).rstrip() + "\n")
    return json_path, md_path


def parse_args(argv: Iterable[str]) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Reconcile open GitHub issues against merged PR evidence.")
    sub = parser.add_subparsers(dest="mode", required=True)

    def add_common(p: argparse.ArgumentParser) -> None:
        p.add_argument("--repos", nargs="*", default=[], help="Explicit owner/repo list")
        p.add_argument("--root", help="Discover GitHub repos under this local path")
        p.add_argument("--days", type=int, default=30, help="Merged PR lookback window in days")
        p.add_argument("--issue-limit", type=int, default=500, help="Max open issues to scan per repo")
        p.add_argument("--pr-limit", type=int, default=500, help="Max merged PRs to scan per repo")
        p.add_argument("--output-dir", default=".", help="Directory for markdown/json reports")

    add_common(sub.add_parser("discover", help="Run reconciliation without mutating issues"))
    ap = sub.add_parser("apply", help="Run reconciliation and close close_ready issues")
    add_common(ap)
    ap.add_argument("--yes", action="store_true", help="Required safety flag for apply mode")

    return parser.parse_args(list(argv))


def main(argv: Iterable[str]) -> int:
    args = parse_args(argv)

    repos = set(args.repos)
    if args.root:
        repos.update(discover_repos(Path(args.root).expanduser().resolve()))

    if not repos:
        raise RuntimeError("No repos resolved. Provide --repos or --root.")

    reconciled = []
    for repo in sorted(repos):
        reconciled.append(reconcile_repo(repo, args.days, args.issue_limit, args.pr_limit))

    report = {
        "generated_at_utc": dt.datetime.now(dt.timezone.utc).isoformat().replace("+00:00", "Z"),
        "mode": args.mode,
        "days": args.days,
        "repos": reconciled,
    }

    if args.mode == "apply":
        report["mutations"] = apply_closures(report, args.yes)

    json_path, md_path = write_reports(report, Path(args.output_dir).expanduser().resolve())

    print(f"JSON report: {json_path}")
    print(f"Markdown report: {md_path}")
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main(sys.argv[1:]))
    except Exception as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        raise SystemExit(1)
