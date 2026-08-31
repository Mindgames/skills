#!/usr/bin/env python3
"""Build a read-only triage inventory for pointed paths or current branch changes."""

from __future__ import annotations

import argparse
import json
import re
import subprocess
from dataclasses import dataclass
from pathlib import Path


CODE_EXTENSIONS = {
    ".c",
    ".cc",
    ".cpp",
    ".cs",
    ".go",
    ".java",
    ".js",
    ".jsx",
    ".kt",
    ".mjs",
    ".py",
    ".rb",
    ".rs",
    ".swift",
    ".ts",
    ".tsx",
}
EXCLUDED_DIRS = {
    ".cache",
    ".git",
    ".hg",
    ".mypy_cache",
    ".next",
    ".pytest_cache",
    ".ruff_cache",
    ".svn",
    ".turbo",
    ".venv",
    "__pycache__",
    "build",
    "coverage",
    "dist",
    "node_modules",
    "target",
    "vendor",
    "venv",
}
MARKER_RE = re.compile(r"\b(TODO|FIXME|HACK|XXX|TEMP|LEGACY|WORKAROUND|DEPRECATED)\b", re.I)
CONNECTED_INVENTORY_TIMEOUT_SECONDS = 300


@dataclass
class CommandResult:
    command: list[str]
    stdout: str


def run(command: list[str], cwd: Path) -> CommandResult:
    result = subprocess.run(
        command,
        cwd=cwd,
        check=False,
        text=True,
        stdout=subprocess.PIPE,
        stderr=subprocess.DEVNULL,
    )
    return CommandResult(command, result.stdout.strip() if result.returncode == 0 else "")


def default_base_ref(root: Path) -> str:
    origin_head = run(["git", "symbolic-ref", "--quiet", "--short", "refs/remotes/origin/HEAD"], root).stdout
    dynamic_refs = [origin_head] if origin_head else []
    commands = [
        *(["git", "merge-base", ref, "HEAD"] for ref in dynamic_refs),
        ["git", "merge-base", "--fork-point", "origin/main", "HEAD"],
        ["git", "merge-base", "origin/main", "HEAD"],
        ["git", "merge-base", "main", "HEAD"],
        ["git", "merge-base", "origin/develop", "HEAD"],
        ["git", "merge-base", "develop", "HEAD"],
        ["git", "merge-base", "origin/trunk", "HEAD"],
        ["git", "merge-base", "trunk", "HEAD"],
        ["git", "merge-base", "master", "HEAD"],
        ["git", "merge-base", "HEAD", "@{upstream}"],
    ]
    for command in commands:
        value = run(command, root).stdout
        if value:
            return value.splitlines()[0]
    return ""


def relative_parts(root: Path, path: Path) -> tuple[str, ...]:
    try:
        return path.resolve().relative_to(root.resolve()).parts
    except ValueError:
        return path.parts


def is_excluded(root: Path, path: Path) -> bool:
    for part in relative_parts(root, path):
        if part in EXCLUDED_DIRS:
            return True
        if part.startswith(".") and part not in {".", ".."}:
            return True
    return False


def is_code_file(root: Path, path: Path) -> bool:
    return path.is_file() and path.suffix.lower() in CODE_EXTENSIONS and not is_excluded(root, path)


def rel(root: Path, path: Path) -> str:
    try:
        return path.resolve().relative_to(root).as_posix()
    except ValueError:
        return path.as_posix()


def changed_files(root: Path, base_ref: str) -> set[Path]:
    names: set[str] = set()
    if base_ref:
        names.update(run(["git", "diff", "--name-only", "--diff-filter=ACMRTUXB", f"{base_ref}...HEAD"], root).stdout.splitlines())
    names.update(run(["git", "diff", "--name-only", "--diff-filter=ACMRTUXB"], root).stdout.splitlines())
    names.update(run(["git", "diff", "--cached", "--name-only", "--diff-filter=ACMRTUXB"], root).stdout.splitlines())
    return {root / name for name in names if name}


def expand_paths(root: Path, raw_paths: list[str]) -> set[Path]:
    files: set[Path] = set()
    for raw_path in raw_paths:
        path = (root / raw_path).resolve()
        if path.is_dir():
            files.update(candidate for candidate in path.rglob("*") if is_code_file(root, candidate))
        elif is_code_file(root, path):
            files.add(path)
    return files


def all_code_files(root: Path) -> list[Path]:
    starts = [root / name for name in ("src", "app", "lib", "packages", "tests") if (root / name).exists()]
    if not starts:
        starts = [root]
    files: set[Path] = set()
    for start in starts:
        files.update(path for path in start.rglob("*") if is_code_file(root, path))
    return sorted(files)


def package_scripts(root: Path) -> list[str]:
    package_json = root / "package.json"
    if not package_json.exists():
        return []
    try:
        data = json.loads(package_json.read_text(encoding="utf-8", errors="replace"))
    except json.JSONDecodeError:
        return []
    scripts = data.get("scripts", {})
    if not isinstance(scripts, dict):
        return []
    useful = []
    for name in sorted(scripts):
        if re.search(r"(test|lint|type|check|build|verify)", name, re.I):
            useful.append(f"npm run {name} # {scripts[name]}")
    return useful


def python_commands(root: Path) -> list[str]:
    commands: list[str] = []
    if (root / "pyproject.toml").exists() or (root / "pytest.ini").exists() or (root / "tests").exists():
        commands.append("python3 -m pytest <targeted tests>")
    if (root / "pyproject.toml").exists():
        commands.append("python3 -m ruff check <touched files>")
        commands.append("python3 -m mypy <touched files> # if configured")
    return commands


def make_commands(root: Path) -> list[str]:
    makefile = root / "Makefile"
    if not makefile.exists():
        return []
    text = makefile.read_text(encoding="utf-8", errors="replace")
    targets = []
    for line in text.splitlines():
        match = re.match(r"^([A-Za-z0-9_.-]+):", line)
        if match and re.search(r"(test|lint|check|build|verify)", match.group(1), re.I):
            targets.append(f"make {match.group(1)}")
    return targets[:20]


def validation_commands(root: Path) -> list[str]:
    commands = package_scripts(root) + python_commands(root) + make_commands(root)
    seen: set[str] = set()
    result: list[str] = []
    for command in commands:
        if command not in seen:
            seen.add(command)
            result.append(command)
    return result


def seed_name_variants(seed: Path) -> set[str]:
    stem = seed.stem.lower()
    variants = {stem}
    for prefix in ("test_", "satcom_", "operator_", "use-", "use_"):
        if stem.startswith(prefix):
            variants.add(stem[len(prefix):])
    parts = [part for part in re.split(r"[_\-.]+", stem) if part]
    if len(parts) >= 2:
        variants.add("_".join(parts[-2:]))
        variants.add("-".join(parts[-2:]))
    return {item for item in variants if len(item) >= 3}


def nearest_tests(root: Path, seeds: set[Path], all_files: list[Path], limit: int) -> list[str]:
    tests = [path for path in all_files if "test" in path.name.lower() or "spec" in path.name.lower() or "tests" in path.parts]
    matches: list[str] = []
    for seed in sorted(seeds):
        variants = seed_name_variants(seed)
        for test in tests:
            test_path = test.as_posix().lower()
            if any(variant in test_path for variant in variants):
                matches.append(f"{rel(root, seed)} -> {rel(root, test)}")
            elif seed.parent.name and seed.parent.name in test.as_posix():
                matches.append(f"{rel(root, seed)} -> {rel(root, test)}")
            if len(matches) >= limit:
                return matches
    return matches


def marker_hits(root: Path, seeds: set[Path], all_files: list[Path], limit: int) -> list[str]:
    seed_dirs = {path.parent for path in seeds}
    candidates = [path for path in all_files if path in seeds or any(parent in path.parents for parent in seed_dirs)]
    hits: list[str] = []
    for path in candidates:
        for line_number, line in enumerate(path.read_text(encoding="utf-8", errors="replace").splitlines(), start=1):
            if MARKER_RE.search(line):
                hits.append(f"{rel(root, path)}:{line_number}: {line.strip()[:180]}")
                if len(hits) >= limit:
                    return hits
    return hits


def run_connected_inventory(
    root: Path,
    paths: list[str],
    max_connected: int,
    max_duplicates: int,
    max_race: int,
) -> str:
    script = Path(__file__).with_name("connected_code_inventory.py")
    if not script.exists():
        return "Connected inventory unavailable: local helper not found."
    command = [
        "python3",
        str(script),
        "--root",
        str(root),
        "--max-connected",
        str(max_connected),
        "--max-duplicates",
        str(max_duplicates),
        "--max-race",
        str(max_race),
    ]
    if paths:
        command.extend(["--paths", *paths])
    try:
        result = subprocess.run(
            command,
            check=False,
            text=True,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            timeout=CONNECTED_INVENTORY_TIMEOUT_SECONDS,
        )
    except subprocess.TimeoutExpired:
        return (
            "Connected inventory stopped after "
            f"{CONNECTED_INVENTORY_TIMEOUT_SECONDS} seconds; inspect the pointed files manually."
        )
    return result.stdout.strip()


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", default=".", help="Repository root. Defaults to cwd.")
    parser.add_argument("--paths", nargs="*", default=[], help="Pointed files or folders. Defaults to current branch changes.")
    parser.add_argument("--base-ref", default="", help="Diff base for branch-change seeds. Auto-detected when omitted.")
    parser.add_argument("--max-connected", type=int, default=60, help="Maximum connected files per group in connected inventory.")
    parser.add_argument("--max-duplicates", type=int, default=20, help="Maximum duplicate candidates in connected inventory.")
    parser.add_argument("--max-race", type=int, default=30, help="Maximum race-condition signals in connected inventory.")
    parser.add_argument("--max-status-lines", type=int, default=120, help="Maximum git status lines to print before truncating.")
    parser.add_argument("--max-tests", type=int, default=30, help="Maximum nearest tests to print.")
    parser.add_argument("--max-markers", type=int, default=30, help="Maximum TODO/debt markers to print.")
    args = parser.parse_args()

    root = Path(args.root).resolve()
    base_ref = args.base_ref or default_base_ref(root)
    seeds = expand_paths(root, args.paths) if args.paths else {path for path in changed_files(root, base_ref) if is_code_file(root, path)}
    all_files = all_code_files(root) if seeds else []

    print("# Code Triage Inventory")
    print("")
    print(f"Root: `{root.as_posix()}`")
    print(f"Branch: `{run(['git', 'branch', '--show-current'], root).stdout or 'unknown'}`")
    print(f"Base ref: `{base_ref or 'none resolved'}`")
    print("")

    print("## Worktree")
    status_lines = run(["git", "status", "--short", "--branch"], root).stdout.splitlines()
    truncated_status = len(status_lines) > args.max_status_lines
    if truncated_status:
        status_lines = status_lines[:args.max_status_lines]
    print("```text")
    print("\n".join(status_lines) or "(not a git repo or no status)")
    print("```")
    if truncated_status:
        print(f"Status truncated at {args.max_status_lines} lines; rerun `git status --short --branch` for the full dirty surface.")
    print("")

    print("## Seeds")
    if not seeds:
        print("- none resolved")
        print("")
        print("Blocked: pass `--paths <file-or-folder>` or run from a branch with code changes.")
        return 3
    for path in sorted(seeds):
        print(f"- `{rel(root, path)}`")
    print("")

    print("## Validation Commands To Consider")
    commands = validation_commands(root)
    if commands:
        for command in commands:
            print(f"- `{command}`")
    else:
        print("- none detected; inspect repo docs/package files manually")
    print("")

    print("## Nearest Tests")
    tests = nearest_tests(root, seeds, all_files, args.max_tests)
    if tests:
        for item in tests:
            print(f"- {item}")
    else:
        print("- none detected by filename/path heuristic")
    print("")

    print("## Nearby Debt Markers")
    markers = marker_hits(root, seeds, all_files, args.max_markers)
    if markers:
        for item in markers:
            print(f"- `{item}`")
    else:
        print("- none detected near seed directories")
    print("")

    print("## Connected Code Inventory")
    connected_paths = [rel(root, path) for path in sorted(seeds)] if args.paths else []
    print(run_connected_inventory(root, connected_paths, args.max_connected, args.max_duplicates, args.max_race))
    print("")

    print("## Manual Triage Checklist")
    print("- Inspect every seed function/class/top-level side effect.")
    print("- Inspect direct imports, inbound callers/importers, tests, config, and runtime entrypoints.")
    print("- Inspect duplicate candidates and race-condition signals before assigning severity.")
    print("- Identify owner boundary before proposing a fix.")
    print("- Attach a smallest local verification command or repro step to each finding.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
