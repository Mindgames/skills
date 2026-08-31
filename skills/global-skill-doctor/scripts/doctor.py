#!/usr/bin/env python3
"""Read-only health audit for installed Codex skills."""

from __future__ import annotations

import argparse
import ast
import json
import os
import re
import shutil
import subprocess
from collections import defaultdict
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Iterable
from urllib.parse import unquote


CACHE_DIR_NAMES = {"__pycache__", ".mypy_cache", ".pytest_cache", "tmp"}
SKIP_PARTS = {"node_modules", ".git"}
RAW_PYTHON_RE = re.compile(
    r"(?m)(?:^|[\s`])python\s+(?:-m\s+|[\"']?[^\s\"']+\.py\b)"
)
MARKDOWN_LINK_RE = re.compile(r"\[[^\]]*\]\(([^)]+)\)")
FOREIGN_USER_RE = re.compile(r"/Users/([^/\s)`]+)")


@dataclass(frozen=True)
class RootSpec:
    label: str
    path: Path
    managed: bool


@dataclass(frozen=True)
class SkillRecord:
    name: str
    description: str
    path: str
    root: str
    managed: bool
    lines: int
    bytes: int


def info(message: str) -> None:
    print(f"INFO\t{message}")


def warn(message: str) -> None:
    print(f"WARN\t{message}")


def resolve_project_root(explicit: str | None) -> Path | None:
    if explicit:
        path = Path(explicit).expanduser().resolve()
        return path if path.is_dir() else None

    result = subprocess.run(
        ["git", "rev-parse", "--show-toplevel"],
        cwd=Path.cwd(),
        text=True,
        capture_output=True,
        check=False,
    )
    if result.returncode != 0:
        return None
    path = Path(result.stdout.strip()).resolve()
    return path if path.is_dir() else None


def build_roots(args: argparse.Namespace) -> list[RootSpec]:
    home = Path.home()
    codex_home = Path(os.environ.get("CODEX_HOME", home / ".codex")).expanduser()
    roots = [
        RootSpec("global-codex", codex_home / "skills", False),
        RootSpec("global-agents", home / ".agents" / "skills", False),
    ]

    project_root = resolve_project_root(args.project_root)
    if project_root:
        roots.extend(
            [
                RootSpec("project-codex", project_root / ".codex" / "skills", False),
                RootSpec("project-agents", project_root / ".agents" / "skills", False),
            ]
        )

    for raw_root in os.environ.get("SKILL_DOCTOR_PROJECT_ROOTS", "").split(os.pathsep):
        if not raw_root:
            continue
        root = Path(raw_root).expanduser().resolve()
        roots.append(RootSpec("explicit-project", root, False))

    if not args.no_plugins:
        plugin_cache = codex_home / "plugins" / "cache"
        roots.extend(
            [
                RootSpec("plugin-bundled", plugin_cache / "openai-bundled", True),
                RootSpec("plugin-curated", plugin_cache / "openai-curated-remote", True),
                RootSpec("plugin-runtime", plugin_cache / "openai-primary-runtime", True),
            ]
        )

    deduped: list[RootSpec] = []
    seen: set[Path] = set()
    for spec in roots:
        if not spec.path.is_dir():
            continue
        resolved = spec.path.resolve()
        if resolved in seen:
            continue
        seen.add(resolved)
        deduped.append(RootSpec(spec.label, resolved, spec.managed))
    return deduped


def iter_skill_files(root: Path) -> Iterable[Path]:
    for path in root.rglob("SKILL.md"):
        relative_parts = path.relative_to(root).parts
        if any(part in SKIP_PARTS or part in CACHE_DIR_NAMES for part in relative_parts):
            continue
        if path.is_file():
            yield path


def parse_frontmatter(path: Path) -> tuple[str, str, list[str]]:
    text = path.read_text(encoding="utf-8", errors="replace")
    lines = text.splitlines()
    errors: list[str] = []
    if not lines or lines[0].strip() != "---":
        return "", "", ["missing opening frontmatter delimiter"]

    try:
        end = next(index for index in range(1, len(lines)) if lines[index].strip() == "---")
    except StopIteration:
        return "", "", ["missing closing frontmatter delimiter"]

    fields: dict[str, str] = {}
    index = 1
    while index < end:
        match = re.match(r"^(name|description):\s*(.*)$", lines[index])
        if not match:
            index += 1
            continue
        key, raw_value = match.groups()
        value = raw_value.strip()
        if value in {"|", "|-", ">", ">-"}:
            block: list[str] = []
            index += 1
            while index < end and (not lines[index].strip() or lines[index].startswith((" ", "\t"))):
                block.append(lines[index].strip())
                index += 1
            fields[key] = " ".join(part for part in block if part)
            continue
        if value.startswith(('"', "'")) and value.endswith(value[0]):
            value = value[1:-1]
        elif ": " in value:
            errors.append(f"unquoted colon in {key}")
        fields[key] = value
        index += 1

    if not fields.get("name"):
        errors.append("missing name")
    if not fields.get("description"):
        errors.append("missing description")
    return fields.get("name", ""), fields.get("description", ""), errors


def inventory(roots: list[RootSpec]) -> list[SkillRecord]:
    records: list[SkillRecord] = []
    seen_physical: set[Path] = set()
    for spec in roots:
        count = 0
        for path in sorted(iter_skill_files(spec.path)):
            physical = path.resolve()
            if physical in seen_physical:
                continue
            seen_physical.add(physical)
            name, description, errors = parse_frontmatter(path)
            for error in errors:
                warn(f"frontmatter: {error}: {path}")
            text = path.read_text(encoding="utf-8", errors="replace")
            records.append(
                SkillRecord(
                    name=name or "<missing>",
                    description=description,
                    path=str(path),
                    root=spec.label,
                    managed=spec.managed,
                    lines=len(text.splitlines()),
                    bytes=len(text.encode("utf-8")),
                )
            )
            count += 1
        info(f"root={spec.label} skills={count} path={spec.path}")
    return records


def check_inventory(records: list[SkillRecord]) -> None:
    by_name: dict[str, list[SkillRecord]] = defaultdict(list)
    for record in records:
        by_name[record.name].append(record)
        folder = Path(record.path).parent.name
        if record.name != "<missing>" and folder != record.name:
            warn(f"folder/name mismatch: folder={folder} name={record.name} file={record.path}")
        if record.description and len(record.description) > 350:
            warn(
                f"long description: chars={len(record.description)} name={record.name} file={record.path}"
            )
        if record.lines >= 300 or record.bytes >= 20_000:
            warn(
                f"large entrypoint: lines={record.lines} bytes={record.bytes} name={record.name} file={record.path}"
            )

        path = Path(record.path)
        is_user_global = any(
            marker in record.path
            for marker in ("/.agents/skills/", "/.codex/skills/")
        )
        if not record.managed and is_user_global:
            yaml_path = path.parent / "agents" / "openai.yaml"
            yml_path = path.parent / "agents" / "openai.yml"
            if not yaml_path.exists() and not yml_path.exists():
                warn(f"missing agents/openai.yaml: {path.parent}")

    for name, items in sorted(by_name.items()):
        if name == "<missing>" or len(items) < 2:
            continue
        paths = " | ".join(item.path for item in items)
        warn(f"duplicate skill name: {name}: {paths}")


def normalize_link_target(raw: str, source: Path) -> Path | None:
    target = raw.strip()
    if target.startswith("<") and ">" in target:
        target = target[1 : target.index(">")]
    else:
        target = target.split(maxsplit=1)[0]
    target = unquote(target.split("#", 1)[0])
    if not target or re.match(r"^[A-Za-z][A-Za-z0-9+.-]*:", target):
        return None
    target = re.sub(r":\d+(?::\d+)?$", "", target)
    if any(token in target for token in ("<", ">", "*", "{", "}")):
        return None
    if target.startswith("/") and not target.startswith("/Users/"):
        return None
    path = Path(target).expanduser()
    return path if path.is_absolute() else source.parent / path


def iter_package_docs(records: list[SkillRecord]) -> Iterable[tuple[Path, bool]]:
    seen: set[Path] = set()
    for record in records:
        package = Path(record.path).parent
        for path in package.rglob("*.md"):
            relative_parts = path.relative_to(package).parts
            if any(part in SKIP_PARTS or part in CACHE_DIR_NAMES for part in relative_parts):
                continue
            if not path.is_file():
                continue
            physical = path.resolve()
            if physical in seen:
                continue
            seen.add(physical)
            yield path, record.managed


def check_skill_text(records: list[SkillRecord]) -> None:
    username = Path.home().name
    for record in records:
        path = Path(record.path)
        text = path.read_text(encoding="utf-8", errors="replace")
        if RAW_PYTHON_RE.search(text):
            prefix = "managed plugin" if record.managed else "user skill"
            warn(f"raw python command ({prefix}): {path}")

    for path, _managed in iter_package_docs(records):
        text = path.read_text(encoding="utf-8", errors="replace")
        for match in MARKDOWN_LINK_RE.finditer(text):
            target = normalize_link_target(match.group(1), path)
            if target is not None and not target.exists():
                warn(f"stale markdown link: {path} -> {target}")

        for match in FOREIGN_USER_RE.finditer(text):
            referenced_user = match.group(1)
            if referenced_user not in {username, "<user>", "USER"}:
                warn(f"foreign absolute path: user={referenced_user} file={path}")


def check_orphan_skill_dirs(roots: list[RootSpec]) -> None:
    markers = {"agents", "assets", "references", "scripts"}
    for spec in roots:
        if spec.managed:
            continue
        for current, dirs, files in os.walk(spec.path, followlinks=False):
            current_path = Path(current)
            if "SKILL.md" in files or not markers.intersection(dirs):
                continue
            ancestor = current_path.parent
            nested_in_skill = False
            while ancestor != spec.path.parent:
                if (ancestor / "SKILL.md").is_file():
                    nested_in_skill = True
                    break
                if ancestor == spec.path:
                    break
                ancestor = ancestor.parent
            if not nested_in_skill:
                warn(f"orphan skill-like directory: {current_path}")


def check_generated_artifacts(roots: list[RootSpec]) -> None:
    for spec in roots:
        if spec.managed:
            continue
        for current, dirs, files in os.walk(spec.path, followlinks=False):
            current_path = Path(current)
            for filename in files:
                if filename == ".DS_Store":
                    warn(f"generated file: {current_path / filename}")
            kept: list[str] = []
            for dirname in dirs:
                candidate = current_path / dirname
                if dirname in CACHE_DIR_NAMES:
                    warn(f"generated cache dir: {candidate}")
                    continue
                if dirname not in SKIP_PARTS:
                    kept.append(dirname)
            dirs[:] = kept


def check_symlinks(roots: list[RootSpec]) -> None:
    for spec in roots:
        if spec.managed:
            continue
        for child in spec.path.iterdir():
            if child.is_symlink() and not child.exists():
                warn(f"broken skill symlink: {child} -> {os.readlink(child)}")


def check_helper_syntax(records: list[SkillRecord]) -> None:
    checked_dirs: set[Path] = set()
    for record in records:
        if record.managed:
            continue
        scripts_dir = Path(record.path).parent / "scripts"
        if not scripts_dir.is_dir() or scripts_dir in checked_dirs:
            continue
        checked_dirs.add(scripts_dir)
        for path in sorted(scripts_dir.rglob("*")):
            relative_parts = path.relative_to(scripts_dir).parts
            if not path.is_file() or any(part in CACHE_DIR_NAMES for part in relative_parts):
                continue
            try:
                if path.suffix == ".py":
                    ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
                elif path.suffix == ".sh":
                    result = subprocess.run(["bash", "-n", str(path)], capture_output=True, text=True)
                    if result.returncode:
                        warn(f"bash syntax failed: {path}: {result.stderr.strip()}")
                elif path.suffix == ".js" and shutil.which("node"):
                    result = subprocess.run(["node", "--check", str(path)], capture_output=True, text=True)
                    if result.returncode:
                        warn(f"javascript syntax failed: {path}: {result.stderr.strip()}")
            except (OSError, SyntaxError, UnicodeDecodeError) as error:
                warn(f"helper syntax failed: {path}: {error}")


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--project-root", help="Project root whose local skill folders should be scanned.")
    parser.add_argument("--no-plugins", action="store_true", help="Skip versioned plugin caches.")
    parser.add_argument("--json", action="store_true", help="Emit the inventory as JSON after diagnostics.")
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    roots = build_roots(args)
    info("global_skill_doctor_start")
    records = inventory(roots)
    info(f"skills_found={len(records)}")
    check_inventory(records)
    check_skill_text(records)
    check_orphan_skill_dirs(roots)
    check_generated_artifacts(roots)
    check_symlinks(roots)
    check_helper_syntax(records)
    if args.json:
        print(json.dumps([asdict(record) for record in records], indent=2))
    info("global_skill_doctor_done")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
