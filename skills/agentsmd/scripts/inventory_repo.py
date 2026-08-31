#!/usr/bin/env python3
"""Print a bounded, read-only inventory for AGENTS.md modernization."""

from __future__ import annotations

import argparse
import json
import os
import re
import subprocess
from collections import Counter
from pathlib import Path
from typing import Any


IGNORED_DIRECTORIES = {
    ".automation-worktrees",
    ".generated",
    ".git",
    ".hg",
    ".svn",
    ".cache",
    ".mypy_cache",
    ".next",
    ".pnpm-store",
    ".pytest_cache",
    ".ruff_cache",
    ".tox",
    ".turbo",
    ".venv",
    ".vitepress",
    ".yarn",
    "__pycache__",
    "artifacts",
    "build",
    "coverage",
    "dev-debug",
    "dist",
    "node_modules",
    "out",
    "site",
    "storybook-static",
    "target",
    "tmp",
    "vendor",
    "venv",
    "worktrees",
}

LANGUAGE_SUFFIXES = {
    ".bash": "Shell",
    ".c": "C",
    ".cc": "C++",
    ".cjs": "JavaScript",
    ".cpp": "C++",
    ".cs": "C#",
    ".css": "CSS",
    ".cts": "TypeScript",
    ".dart": "Dart",
    ".ex": "Elixir",
    ".exs": "Elixir",
    ".go": "Go",
    ".h": "C/C++ headers",
    ".hpp": "C++ headers",
    ".html": "HTML",
    ".java": "Java",
    ".js": "JavaScript",
    ".jsx": "JavaScript/JSX",
    ".kt": "Kotlin",
    ".kts": "Kotlin scripts",
    ".m": "Objective-C",
    ".mjs": "JavaScript",
    ".mm": "Objective-C++",
    ".mts": "TypeScript",
    ".php": "PHP",
    ".ps1": "PowerShell",
    ".py": "Python",
    ".rb": "Ruby",
    ".rs": "Rust",
    ".scss": "SCSS",
    ".scala": "Scala",
    ".sh": "Shell",
    ".sql": "SQL",
    ".swift": "Swift",
    ".tf": "Terraform",
    ".ts": "TypeScript",
    ".tsx": "TypeScript/TSX",
    ".vue": "Vue",
    ".zsh": "Shell",
}

CANONICAL_LANGUAGE_EVIDENCE = (
    ("typescript-javascript", {"JavaScript", "JavaScript/JSX", "TypeScript", "TypeScript/TSX", "Vue"}),
    ("python", {"Python"}),
    ("rust", {"Rust"}),
    ("go", {"Go"}),
    ("java-kotlin", {"Java", "Kotlin", "Kotlin scripts"}),
    ("swift", {"Swift"}),
    ("csharp-dotnet", {"C#"}),
    ("c-cpp", {"C", "C++", "C/C++ headers", "C++ headers"}),
    ("ruby", {"Ruby"}),
    ("php", {"PHP"}),
    ("dart-flutter", {"Dart"}),
    ("html-css", {"CSS", "HTML", "SCSS", "Vue"}),
    ("shell", {"Shell"}),
    ("sql-database", {"SQL"}),
    ("infrastructure-as-code", {"Infrastructure as Code", "Terraform"}),
)

MAX_LANGUAGE_EVIDENCE_PATHS = 30
TRUNCATED_EXIT_CODE = 2
IMPLEMENTATION_SIZE_SUFFIXES = {
    ".c",
    ".cc",
    ".cjs",
    ".cpp",
    ".cs",
    ".cts",
    ".dart",
    ".go",
    ".h",
    ".hpp",
    ".java",
    ".js",
    ".jsx",
    ".kt",
    ".kts",
    ".m",
    ".mjs",
    ".mm",
    ".mts",
    ".php",
    ".py",
    ".rb",
    ".rs",
    ".scala",
    ".swift",
    ".ts",
    ".tsx",
    ".vue",
}
SIZE_EXCLUDED_PARTS = {
    ".agents",
    ".codex",
    ".design-sync",
    "__tests__",
    "datasets",
    "docs",
    "ds-bundle",
    "examples",
    "fixtures",
    "migrations",
    "snapshots",
    "test",
    "tests",
    "_vendor",
}
SIZE_EXCLUDED_NAME_MARKERS = (".generated.", ".gen.", ".spec.", ".test.")
LANGUAGE_SELECTION_EXCLUDED_PARTS = {
    ".agents",
    ".codex",
    ".design-sync",
    "__tests__",
    "datasets",
    "docs",
    "ds-bundle",
    "examples",
    "fixtures",
    "public",
    "snapshots",
    "test",
    "tests",
    "_vendor",
}
INFRASTRUCTURE_NAMES = {
    "Containerfile",
    "Dockerfile",
    "compose.yaml",
    "compose.yml",
    "docker-compose.yaml",
    "docker-compose.yml",
}

IMPORTANT_NAMES = {
    ".editorconfig",
    ".gitlab-ci.yml",
    ".pre-commit-config.yaml",
    ".prettierrc",
    ".prettierrc.json",
    ".prettierrc.yml",
    ".shellcheckrc",
    "AGENTS.md",
    "AGENTS.override.md",
    "BUILD.bazel",
    "CONTRIBUTING.md",
    "Cargo.lock",
    "Cargo.toml",
    "Directory.Build.props",
    "Dockerfile",
    "Gemfile",
    "Gemfile.lock",
    "Justfile",
    "Makefile",
    "PLANS.md",
    "Package.swift",
    "README.md",
    "Taskfile.yaml",
    "Taskfile.yml",
    "biome.json",
    "build.gradle",
    "build.gradle.kts",
    "bun.lock",
    "bun.lockb",
    "compose.yaml",
    "docker-compose.yml",
    "eslint.config.js",
    "eslint.config.mjs",
    "go.mod",
    "go.sum",
    "gradlew",
    "mkdocs.yml",
    "mvnw",
    "noxfile.py",
    "package-lock.json",
    "package.json",
    "pnpm-lock.yaml",
    "pnpm-workspace.yaml",
    "pom.xml",
    "pyproject.toml",
    "requirements.txt",
    "ruff.toml",
    "rust-toolchain.toml",
    "settings.gradle",
    "settings.gradle.kts",
    "tox.ini",
    "tsconfig.json",
    "uv.lock",
    "vitest.config.ts",
    "yarn.lock",
}

CONFIG_SUFFIXES = {
    ".csproj",
    ".sln",
    ".toml",
}

TASK_TARGET_PATTERN = re.compile(r"^([A-Za-z0-9][A-Za-z0-9_.-]*):(?:\s|$)")
JUST_TARGET_PATTERN = re.compile(r"^([A-Za-z0-9][A-Za-z0-9_-]*)(?:\s[^:=]+)?\s*:")


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("path", nargs="?", default=".", help="Repository path. Defaults to the current directory.")
    parser.add_argument("--format", choices=("json", "markdown"), default="markdown")
    parser.add_argument("--max-files", type=int, default=75_000, help="Maximum files to inspect before truncation.")
    parser.add_argument(
        "--instructions-only",
        action="store_true",
        help="List instruction files without reading repository source or configuration content.",
    )
    return parser.parse_args()


def resolve_root(candidate: Path) -> tuple[Path, bool]:
    path = candidate.expanduser().resolve()
    if path.is_file():
        path = path.parent
    try:
        result = subprocess.run(
            ["git", "-C", str(path), "rev-parse", "--show-toplevel"],
            check=True,
            capture_output=True,
            text=True,
            timeout=5,
        )
        return Path(result.stdout.strip()).resolve(), True
    except (FileNotFoundError, subprocess.SubprocessError):
        return path, False


def relative(root: Path, path: Path) -> str:
    try:
        value = path.relative_to(root).as_posix()
    except ValueError:
        value = str(path)
    return value or "."


def read_small_text(path: Path, limit: int = 2_000_000) -> str | None:
    try:
        if path.stat().st_size > limit:
            return None
        return path.read_text(encoding="utf-8")
    except (OSError, UnicodeError):
        return None


def is_ignored_directory(name: str) -> bool:
    return name in IGNORED_DIRECTORIES or name.startswith(".venv")


def is_infrastructure_file(relative_path: str, filename: str) -> bool:
    """Return whether one source file owns maintained infrastructure configuration."""

    lowered = relative_path.lower()
    return (
        filename in INFRASTRUCTURE_NAMES
        or filename.lower().startswith("dockerfile.")
        or (filename.lower().startswith("cloudbuild") and filename.lower().endswith((".yaml", ".yml")))
        or "/k8s/" in f"/{lowered}/"
        or "/kubernetes/" in f"/{lowered}/"
    )


def is_size_review_candidate(relative_path: str, suffix: str) -> bool:
    """Return whether a source file should be considered for module-size review."""

    path = Path(relative_path)
    lowered_name = path.name.lower()
    if suffix not in IMPLEMENTATION_SIZE_SUFFIXES:
        return False
    if any(part.lower() in SIZE_EXCLUDED_PARTS for part in path.parts[:-1]):
        return False
    return not any(marker in lowered_name for marker in SIZE_EXCLUDED_NAME_MARKERS)


def is_language_selection_candidate(relative_path: str) -> bool:
    """Exclude files that cannot establish maintained language ownership by themselves."""

    path = Path(relative_path)
    if any(part.lower() in LANGUAGE_SELECTION_EXCLUDED_PARTS for part in path.parts[:-1]):
        return False
    lowered_name = path.name.lower()
    if lowered_name == "next-env.d.ts":
        return False
    return not any(marker in lowered_name for marker in SIZE_EXCLUDED_NAME_MARKERS)


def package_scripts(path: Path) -> list[str]:
    text = read_small_text(path)
    if text is None:
        return []
    try:
        value = json.loads(text)
    except json.JSONDecodeError:
        return []
    scripts = value.get("scripts") if isinstance(value, dict) else None
    if not isinstance(scripts, dict):
        return []
    return sorted(str(name) for name in scripts)


def task_targets(path: Path) -> list[str]:
    text = read_small_text(path)
    if text is None:
        return []
    pattern = JUST_TARGET_PATTERN if path.name == "Justfile" else TASK_TARGET_PATTERN
    targets: list[str] = []
    for line in text.splitlines():
        if line.startswith((" ", "\t", ".")):
            continue
        match = pattern.match(line)
        if match and "%" not in match.group(1):
            targets.append(match.group(1))
    return sorted(set(targets))


def pyproject_commands(path: Path) -> dict[str, list[str]]:
    text = read_small_text(path)
    if text is None:
        return {}
    try:
        import tomllib

        value = tomllib.loads(text)
    except ImportError:
        configured_tools: set[str] = set()
        project_scripts: set[str] = set()
        section = ""
        for raw_line in text.splitlines():
            line = raw_line.strip()
            if line.startswith("[") and line.endswith("]"):
                section = line.strip("[] ")
                if section.startswith("tool."):
                    configured_tools.add(section.split(".", 2)[1])
                continue
            if section == "project.scripts" and "=" in line and not line.startswith("#"):
                project_scripts.add(line.split("=", 1)[0].strip().strip('"\''))
        result: dict[str, list[str]] = {}
        if project_scripts:
            result["project_scripts"] = sorted(project_scripts)
        if configured_tools:
            result["configured_tools"] = sorted(configured_tools)
        return result
    except ValueError:
        return {}
    project = value.get("project") if isinstance(value, dict) else None
    scripts = project.get("scripts") if isinstance(project, dict) else None
    tools = value.get("tool") if isinstance(value, dict) else None
    result: dict[str, list[str]] = {}
    if isinstance(scripts, dict):
        result["project_scripts"] = sorted(str(name) for name in scripts)
    if isinstance(tools, dict):
        result["configured_tools"] = sorted(str(name) for name in tools)
    return result


def discover_instruction_files(root: Path, max_files: int) -> dict[str, Any]:
    """List applicable instruction-file candidates without reading governed source content."""

    instructions: list[str] = []
    file_count = 0
    truncated = False
    for current, directories, files in os.walk(root, topdown=True, followlinks=False):
        directories[:] = sorted(name for name in directories if not is_ignored_directory(name))
        current_path = Path(current)
        for filename in sorted(files):
            file_count += 1
            if file_count > max_files:
                truncated = True
                directories[:] = []
                break
            if filename in {"AGENTS.md", "AGENTS.override.md"}:
                instructions.append(relative(root, current_path / filename))
        if truncated:
            break
    return {
        "root": str(root),
        "files_enumerated": min(file_count, max_files),
        "truncated": truncated,
        "instruction_files": sorted(
            set(instructions),
            key=lambda value: (len(Path(value).parts), value),
        ),
    }


def scan(root: Path, max_files: int) -> dict[str, Any]:
    languages: Counter[str] = Counter()
    candidate_languages: Counter[str] = Counter()
    language_paths: dict[str, list[str]] = {}
    instructions: list[str] = []
    important: list[str] = []
    ci_files: list[str] = []
    skill_files: list[str] = []
    large_implementation_candidates: list[dict[str, Any]] = []
    package_json_files: list[Path] = []
    task_files: list[Path] = []
    pyproject_files: list[Path] = []
    file_count = 0
    truncated = False

    for current, directories, files in os.walk(root, topdown=True, followlinks=False):
        directories[:] = sorted(name for name in directories if not is_ignored_directory(name))
        current_path = Path(current)
        for filename in sorted(files):
            file_count += 1
            if file_count > max_files:
                truncated = True
                directories[:] = []
                break
            path = current_path / filename
            rel = relative(root, path)
            suffix = path.suffix.lower()
            language = LANGUAGE_SUFFIXES.get(suffix)
            if language:
                languages[language] += 1
                if is_language_selection_candidate(rel):
                    candidate_languages[language] += 1
                    paths = language_paths.setdefault(language, [])
                    if len(paths) < MAX_LANGUAGE_EVIDENCE_PATHS:
                        paths.append(rel)
            if is_infrastructure_file(rel, filename):
                languages["Infrastructure as Code"] += 1
                if is_language_selection_candidate(rel):
                    candidate_languages["Infrastructure as Code"] += 1
                    paths = language_paths.setdefault("Infrastructure as Code", [])
                    if len(paths) < MAX_LANGUAGE_EVIDENCE_PATHS:
                        paths.append(rel)
            if filename in {"AGENTS.md", "AGENTS.override.md"}:
                instructions.append(rel)
            if filename == "SKILL.md" and "skills" in path.relative_to(root).parts:
                skill_files.append(rel)
            if filename in IMPORTANT_NAMES or suffix in CONFIG_SUFFIXES:
                important.append(rel)
            if rel.startswith(".github/workflows/") and suffix in {".yml", ".yaml"}:
                ci_files.append(rel)
            if filename == "package.json" and len(path.relative_to(root).parts) <= 5:
                package_json_files.append(path)
            if filename in {"Makefile", "Justfile"} and len(path.relative_to(root).parts) <= 5:
                task_files.append(path)
            if filename == "pyproject.toml" and len(path.relative_to(root).parts) <= 5:
                pyproject_files.append(path)
            if is_size_review_candidate(rel, suffix):
                text = read_small_text(path, limit=5_000_000)
                if text is not None:
                    line_count = len(text.splitlines())
                    if line_count >= 500:
                        large_implementation_candidates.append(
                            {
                                "lines": line_count,
                                "path": rel,
                                "review_band": "avoid-new-behavior" if line_count >= 800 else "ownership-review",
                            }
                        )
        if truncated:
            break

    npm_scripts: dict[str, list[str]] = {}
    for path in package_json_files[:30]:
        names = package_scripts(path)
        if names:
            npm_scripts[relative(root, path)] = names

    targets: dict[str, list[str]] = {}
    for path in task_files[:30]:
        names = task_targets(path)
        if names:
            targets[relative(root, path)] = names

    python_configuration: dict[str, dict[str, list[str]]] = {}
    for path in pyproject_files[:20]:
        configuration = pyproject_commands(path)
        if configuration:
            python_configuration[relative(root, path)] = configuration

    lockfile_names = {
        "bun.lock",
        "bun.lockb",
        "Cargo.lock",
        "Gemfile.lock",
        "go.sum",
        "package-lock.json",
        "pnpm-lock.yaml",
        "uv.lock",
        "yarn.lock",
    }
    package_managers = sorted({Path(path).name for path in important if Path(path).name in lockfile_names})
    language_candidates = {
        key: sum(candidate_languages[name] for name in evidence)
        for key, evidence in CANONICAL_LANGUAGE_EVIDENCE
        if any(candidate_languages[name] for name in evidence)
    }
    canonical_language_evidence = {}
    for key, evidence in CANONICAL_LANGUAGE_EVIDENCE:
        count = sum(candidate_languages[name] for name in evidence)
        if not count:
            continue
        paths = sorted({path for name in evidence for path in language_paths.get(name, [])})
        canonical_language_evidence[key] = {
            "count": count,
            "sample_paths": paths[:MAX_LANGUAGE_EVIDENCE_PATHS],
        }

    return {
        "root": str(root),
        "files_inspected": min(file_count, max_files),
        "truncated": truncated,
        "instruction_files": sorted(set(instructions)),
        "languages": dict(languages.most_common()),
        "canonical_language_candidates": language_candidates,
        "canonical_language_evidence": canonical_language_evidence,
        "package_manager_evidence": package_managers,
        "important_sources": sorted(set(important)),
        "ci_workflows": sorted(set(ci_files)),
        "repository_skill_files": sorted(set(skill_files)),
        "large_implementation_candidates": sorted(
            large_implementation_candidates,
            key=lambda item: (-item["lines"], item["path"]),
        ),
        "package_scripts": npm_scripts,
        "task_targets": targets,
        "python_configuration": python_configuration,
    }


def markdown_list(values: list[str]) -> str:
    return "\n".join(f"- `{value}`" for value in values) if values else "- None found"


def render_instruction_markdown(discovery: dict[str, Any], is_git: bool) -> str:
    """Render the instruction-only discovery result."""

    lines = [
        "# Repository instruction-file discovery",
        "",
        f"- Root: `{discovery['root']}`",
        f"- Git repository: `{'yes' if is_git else 'no'}`",
        f"- Files enumerated: `{discovery['files_enumerated']}`",
        f"- Scan truncated: `{'yes' if discovery['truncated'] else 'no'}`",
        "",
        "## Instruction hierarchy candidates",
        "",
        markdown_list(discovery["instruction_files"]),
    ]
    return "\n".join(lines) + "\n"


def render_markdown(inventory: dict[str, Any], is_git: bool) -> str:
    lines = [
        "# Repository instruction inventory",
        "",
        f"- Root: `{inventory['root']}`",
        f"- Git repository: `{'yes' if is_git else 'no'}`",
        f"- Files inspected: `{inventory['files_inspected']}`",
        f"- Scan truncated: `{'yes' if inventory['truncated'] else 'no'}`",
        "",
        "## Instruction hierarchy",
        "",
        markdown_list(inventory["instruction_files"]),
        "",
        "## Detected languages",
        "",
    ]
    if inventory["languages"]:
        lines.extend(f"- {name}: `{count}` files" for name, count in inventory["languages"].items())
    else:
        lines.append("- None found")
    lines.extend(["", "## Canonical language-section candidates", ""])
    if inventory["canonical_language_candidates"]:
        for name, evidence in inventory["canonical_language_evidence"].items():
            lines.append(f"- `{name}`: `{evidence['count']}` candidate files")
            lines.extend(f"  - `{path}`" for path in evidence["sample_paths"][:12])
            if len(evidence["sample_paths"]) > 12:
                lines.append("  - Additional candidate paths omitted from Markdown output.")
        lines.append(
            "- Candidate counts do not select a block. Confirm a supported caller, wrapper, workflow, or durable owner; one high-impact file can qualify."
        )
    else:
        lines.append("- None found")
    lines.extend(
        [
            "",
            "## Package-manager evidence",
            "",
            markdown_list(inventory["package_manager_evidence"]),
            "",
            "## CI workflows",
            "",
            markdown_list(inventory["ci_workflows"]),
            "",
            "## Important command and configuration sources",
            "",
            markdown_list(inventory["important_sources"]),
            "",
            "## Repository skill files",
            "",
            markdown_list(inventory["repository_skill_files"]),
            "",
            "## Module-size review candidates",
            "",
        ]
    )
    if inventory["large_implementation_candidates"]:
        for item in inventory["large_implementation_candidates"]:
            trigger = "avoid adding behavior; extract an owner or document the exception"
            if item["review_band"] == "ownership-review":
                trigger = "review ownership before growth"
            lines.append(f"- `{item['path']}`: `{item['lines']}` lines — {trigger}.")
    else:
        lines.append("- None found")
    for heading, key in (
        ("Package scripts", "package_scripts"),
        ("Task-runner targets", "task_targets"),
        ("Python configuration", "python_configuration"),
    ):
        lines.extend(["", f"## {heading}", ""])
        values = inventory[key]
        if not values:
            lines.append("- None found")
            continue
        for source, entries in values.items():
            lines.append(f"- `{source}`")
            if isinstance(entries, dict):
                for group, names in entries.items():
                    lines.append(f"  - {group}: {', '.join(f'`{name}`' for name in names)}")
            else:
                lines.append(f"  - {', '.join(f'`{name}`' for name in entries)}")
    return "\n".join(lines) + "\n"


def main() -> int:
    args = parse_args()
    if args.max_files < 1:
        raise SystemExit("--max-files must be positive")
    root, is_git = resolve_root(Path(args.path))
    if not root.exists() or not root.is_dir():
        raise SystemExit(f"Repository path is not a directory: {root}")
    if args.instructions_only:
        discovery = discover_instruction_files(root, args.max_files)
        if args.format == "json":
            print(json.dumps({"git_repository": is_git, **discovery}, indent=2, sort_keys=True))
        else:
            print(render_instruction_markdown(discovery, is_git), end="")
        return TRUNCATED_EXIT_CODE if discovery["truncated"] else 0
    inventory = scan(root, args.max_files)
    if args.format == "json":
        print(json.dumps({"git_repository": is_git, **inventory}, indent=2, sort_keys=True))
    else:
        print(render_markdown(inventory, is_git), end="")
    return TRUNCATED_EXIT_CODE if inventory["truncated"] else 0


if __name__ == "__main__":
    raise SystemExit(main())
