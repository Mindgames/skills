#!/usr/bin/env python3
"""Build a connected-code inventory from pointed paths or branch changes."""

from __future__ import annotations

import argparse
import ast
import difflib
import hashlib
import json
import re
import subprocess
from dataclasses import asdict, dataclass
from functools import lru_cache
from pathlib import Path
from typing import Iterable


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

FIRST_CLASS_SYMBOL_EXTENSIONS = {
    ".cjs",
    ".js",
    ".jsx",
    ".mjs",
    ".py",
    ".ts",
    ".tsx",
}

RESOLVE_EXTENSIONS = (
    ".py",
    ".ts",
    ".tsx",
    ".js",
    ".jsx",
    ".mjs",
    ".cjs",
    ".go",
    ".rs",
    ".java",
    ".swift",
)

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

COMMON_SOURCE_ROOTS = ("", "src", "app", "lib", "packages")
GENERIC_SYMBOLS = {
    "build",
    "create",
    "delete",
    "get",
    "handler",
    "init",
    "load",
    "main",
    "parse",
    "read",
    "render",
    "run",
    "save",
    "set",
    "setup",
    "test",
    "update",
    "write",
}
JS_KEYWORDS = {
    "catch",
    "for",
    "if",
    "switch",
    "while",
    "with",
}

RACE_SIGNAL_PATTERNS = (
    (
        "async/concurrency",
        re.compile(
            r"\b(async|await|Promise\.all|setTimeout|setInterval|create_task|"
            r"gather|Thread|threading|Lock|RLock|mutex|Queue|worker|background_task|"
            r"cron|schedule|job|spawn|parallel)\b",
            re.I,
        ),
        "timing or overlapping execution can change behavior",
    ),
    (
        "shared mutable state",
        re.compile(
            r"\b(global|nonlocal|cache|memo|singleton|listeners|"
            r"memoryState|currentState|shared|useRef|new Map|new Set)\b",
            re.I,
        ),
        "state may be read or mutated by multiple call paths",
    ),
    (
        "non-atomic mutation",
        re.compile(r"(\+=|-=|\+\+|\.set\(|\.push\(|\.splice\(|\.delete\(|del\s+)"),
        "read-modify-write or collection mutation may need ordering guarantees",
    ),
    (
        "storage/write boundary",
        re.compile(
            r"\b(write_text|writeFile|open\(.+['\"]w|sqlite|transaction|commit|"
            r"save|put|setItem|localStorage|sessionStorage|redis|database|db\.)\b",
            re.I,
        ),
        "persistent writes need atomicity, idempotency, or conflict handling",
    ),
    (
        "check-then-act",
        re.compile(r"\b(if|when)\b.*\b(exists|has|contains|ready|locked|pending)\b", re.I),
        "condition can go stale before the later action",
    ),
)

IMPORT_FROM_RE = re.compile(
    r"(?:import|export)\s+(?:type\s+)?(?P<body>[\s\S]*?)\s+from\s+['\"](?P<spec>[^'\"]+)['\"]"
)
SIDE_EFFECT_IMPORT_RE = re.compile(r"import\s+['\"](?P<spec>[^'\"]+)['\"]")
REQUIRE_RE = re.compile(r"require\(\s*['\"](?P<spec>[^'\"]+)['\"]\s*\)")
FUNCTION_PATTERNS = (
    re.compile(r"\b(?:export\s+default\s+|export\s+)?function\s+(?P<name>[A-Za-z_$][\w$]*)\s*\("),
    re.compile(
        r"\b(?:export\s+)?(?:const|let|var)\s+(?P<name>[A-Za-z_$][\w$]*)\s*=\s*"
        r"(?:async\s*)?(?:\([^)]*\)|[A-Za-z_$][\w$]*)(?:\s*:\s*[^=;\n]+)?\s*=>"
    ),
    re.compile(
        r"\b(?:export\s+)?(?:const|let|var)\s+(?P<name>[A-Za-z_$][\w$]*)\s*=\s*"
        r"(?:React\.)?(?:forwardRef|memo|lazy)\b"
    ),
    re.compile(
        r"^\s*(?:(?:public|private|protected|static|async|override|readonly|get|set)\s+)*"
        r"(?P<name>[A-Za-z_$][\w$]*)\s*(?:<[^>]+>)?\([^)]*\)\s*(?::\s*[^({;]+)?\s*\{"
    ),
    re.compile(r"^\s*(?:export\s+)?class\s+(?P<name>[A-Za-z_$][\w$]*)\b"),
)


@dataclass
class Symbol:
    name: str
    kind: str
    line: int
    end_line: int


@dataclass
class ImportRef:
    line: int
    specifier: str
    names: list[str]
    resolved_paths: list[str]
    external: bool


@dataclass
class FileInventory:
    path: str
    reasons: list[str]
    symbol_warning: str
    symbols: list[Symbol]
    imports: list[ImportRef]


@dataclass
class Reference:
    symbol: str
    path: str
    line: int
    text: str


@dataclass
class DuplicateCandidate:
    kind: str
    similarity: float
    lhs_path: str
    lhs_line: int
    lhs_name: str
    rhs_path: str
    rhs_line: int
    rhs_name: str
    evidence: str


@dataclass
class RaceSignal:
    path: str
    line: int
    symbol: str
    label: str
    text: str
    reason: str


@dataclass
class FunctionBody:
    path: str
    name: str
    kind: str
    line: int
    end_line: int
    normalized: str
    fingerprint: str
    effect_signature: str


@dataclass
class Inventory:
    root: str
    base_ref: str
    seeds: list[FileInventory]
    connected_imports: list[FileInventory]
    inbound_importers: list[FileInventory]
    references: list[Reference]
    duplicates: list[DuplicateCandidate]
    race_signals: list[RaceSignal]
    cutoffs: list[str]


def run(command: list[str], cwd: Path) -> str:
    result = subprocess.run(
        command,
        cwd=cwd,
        check=False,
        text=True,
        stdout=subprocess.PIPE,
        stderr=subprocess.DEVNULL,
    )
    return result.stdout.strip() if result.returncode == 0 else ""


def default_base_ref(root: Path) -> str:
    origin_head = run(["git", "symbolic-ref", "--quiet", "--short", "refs/remotes/origin/HEAD"], root)
    dynamic_refs = [origin_head] if origin_head else []
    for command in (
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
    ):
        value = run(command, root)
        if value:
            return value.splitlines()[0]
    return ""


def changed_files(root: Path, base_ref: str) -> set[Path]:
    names: set[str] = set()
    if base_ref:
        names.update(run(["git", "diff", "--name-only", "--diff-filter=ACMRTUXB", f"{base_ref}...HEAD"], root).splitlines())
    names.update(run(["git", "diff", "--name-only", "--diff-filter=ACMRTUXB"], root).splitlines())
    names.update(run(["git", "diff", "--cached", "--name-only", "--diff-filter=ACMRTUXB"], root).splitlines())
    return {root / name for name in names if name}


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


def is_code_file(path: Path, root: Path) -> bool:
    return path.is_file() and path.suffix.lower() in CODE_EXTENSIONS and not is_excluded(root, path)


def relative(root: Path, path: Path) -> str:
    try:
        return path.resolve().relative_to(root).as_posix()
    except ValueError:
        return path.as_posix()


def expand_paths(root: Path, raw_paths: list[str]) -> set[Path]:
    files: set[Path] = set()
    for raw_path in raw_paths:
        path = (root / raw_path).resolve()
        if path.is_dir():
            files.update(candidate for candidate in path.rglob("*") if is_code_file(candidate, root))
        elif is_code_file(path, root):
            files.add(path)
    return files


def all_code_files(root: Path) -> list[Path]:
    starts = [root / item for item in COMMON_SOURCE_ROOTS if (root / item).exists()]
    if not starts:
        starts = [root]
    files: set[Path] = set()
    for start in starts:
        files.update(path for path in start.rglob("*") if is_code_file(path, root))
    return sorted(files)


def read_text(path: Path) -> str:
    return path.read_text(encoding="utf-8", errors="replace")


def python_symbols(text: str) -> list[Symbol]:
    try:
        tree = ast.parse(text)
    except SyntaxError:
        return []
    symbols: list[Symbol] = []
    for node in ast.walk(tree):
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            kind = "class" if isinstance(node, ast.ClassDef) else "function"
            start = getattr(node, "lineno", 1)
            end = getattr(node, "end_lineno", start)
            symbols.append(Symbol(node.name, kind, start, end))
    return sorted(symbols, key=lambda item: (item.line, item.name))


def brace_span(lines: list[str], start_index: int) -> int:
    depth = 0
    seen_open = False
    for cursor in range(start_index, min(len(lines), start_index + 2000)):
        current = lines[cursor]
        depth += current.count("{")
        depth -= current.count("}")
        seen_open = seen_open or "{" in current
        if seen_open and depth <= 0:
            return cursor + 1
    return start_index + 1


def brace_symbols(text: str) -> list[Symbol]:
    symbols: list[Symbol] = []
    lines = text.splitlines()
    for index, line in enumerate(lines):
        for pattern in FUNCTION_PATTERNS:
            match = pattern.search(line)
            if not match:
                continue
            name = match.group("name")
            if name in JS_KEYWORDS:
                continue
            kind = "class" if line.lstrip().startswith("class ") else "function"
            symbols.append(Symbol(name, kind, index + 1, brace_span(lines, index)))
            break
    return symbols


def symbol_inventory(path: Path, text: str) -> tuple[list[Symbol], str]:
    if path.suffix == ".py":
        return python_symbols(text), ""
    symbols = brace_symbols(text)
    if path.suffix in FIRST_CLASS_SYMBOL_EXTENSIONS:
        return symbols, ""
    return (
        symbols,
        f"manual symbol extraction required for {path.suffix}: helper only has heuristic coverage for this language",
    )


def try_file(base: Path) -> list[Path]:
    candidates: list[Path] = []
    if base.is_file():
        candidates.append(base)
    if base.suffix:
        return candidates
    for suffix in RESOLVE_EXTENSIONS:
        candidate = base.with_suffix(suffix)
        if candidate.is_file():
            candidates.append(candidate)
    for suffix in RESOLVE_EXTENSIONS:
        candidate = base / f"__init__{suffix}" if suffix == ".py" else base / f"index{suffix}"
        if candidate.is_file():
            candidates.append(candidate)
    return candidates


def resolve_relative_import(path: Path, specifier: str) -> list[Path]:
    if not specifier.startswith("."):
        return []
    return try_file((path.parent / specifier).resolve())


def resolve_alias_import(root: Path, specifier: str) -> list[Path]:
    resolved: list[Path] = []
    if specifier.startswith("@/"):
        resolved.extend(try_file(root / "src" / specifier[2:]))
        resolved.extend(try_file(root / specifier[2:]))
    if specifier.startswith("~/"):
        resolved.extend(try_file(root / "src" / specifier[2:]))
        resolved.extend(try_file(root / specifier[2:]))
    resolved.extend(resolve_tsconfig_alias(root, specifier))
    return resolved


def strip_json_comments(text: str) -> str:
    text = re.sub(r"//.*", "", text)
    return re.sub(r"/\*.*?\*/", "", text, flags=re.S)


@lru_cache(maxsize=32)
def tsconfig_paths(root_text: str) -> tuple[tuple[str, tuple[str, ...], str], ...]:
    root = Path(root_text)
    entries: list[tuple[str, tuple[str, ...], str]] = []
    for name in ("tsconfig.json", "jsconfig.json"):
        path = root / name
        if not path.exists():
            continue
        try:
            data = json.loads(strip_json_comments(path.read_text(encoding="utf-8", errors="replace")))
        except json.JSONDecodeError:
            continue
        compiler_options = data.get("compilerOptions", {})
        if not isinstance(compiler_options, dict):
            continue
        base_url = str(compiler_options.get("baseUrl") or ".")
        paths = compiler_options.get("paths") or {}
        if not isinstance(paths, dict):
            continue
        for pattern, targets in paths.items():
            if isinstance(pattern, str) and isinstance(targets, list):
                entries.append((pattern, tuple(str(target) for target in targets), base_url))
    return tuple(entries)


def match_tsconfig_pattern(pattern: str, specifier: str) -> str | None:
    if "*" not in pattern:
        return "" if pattern == specifier else None
    prefix, suffix = pattern.split("*", 1)
    if not specifier.startswith(prefix) or not specifier.endswith(suffix):
        return None
    return specifier[len(prefix): len(specifier) - len(suffix) if suffix else len(specifier)]


def resolve_tsconfig_alias(root: Path, specifier: str) -> list[Path]:
    resolved: list[Path] = []
    for pattern, targets, base_url in tsconfig_paths(root.as_posix()):
        wildcard = match_tsconfig_pattern(pattern, specifier)
        if wildcard is None:
            continue
        for target in targets:
            target_path = target.replace("*", wildcard)
            resolved.extend(try_file(root / base_url / target_path))
    return resolved


def module_candidates(root: Path, module: str) -> list[Path]:
    parts = module.split(".") if module else []
    paths: list[Path] = []
    for source_root in COMMON_SOURCE_ROOTS:
        base = root / source_root if source_root else root
        paths.extend(try_file(base.joinpath(*parts)))
    if parts:
        package_root = root / parts[0]
        module_leaf = parts[-1]
        if package_root.is_dir():
            paths.extend(package_root.rglob(f"{module_leaf}.py"))
    return paths


def resolve_python_import(root: Path, path: Path, module: str, level: int) -> list[Path]:
    if level:
        base = path.parent
        for _ in range(max(level - 1, 0)):
            base = base.parent
        parts = module.split(".") if module else []
        return try_file(base.joinpath(*parts))
    return module_candidates(root, module)


def resolve_python_from_import(
    root: Path,
    path: Path,
    module: str,
    level: int,
    names: list[str],
) -> list[Path]:
    resolved = [] if not module and "*" not in names else resolve_python_import(root, path, module, level)
    if "*" in names:
        return resolved

    if level:
        base = path.parent
        for _ in range(max(level - 1, 0)):
            base = base.parent
        parts = module.split(".") if module else []
        module_base = base.joinpath(*parts)
        for name in names:
            resolved.extend(try_file(module_base / name))
        return resolved

    for name in names:
        child_module = f"{module}.{name}" if module else name
        resolved.extend(module_candidates(root, child_module))
    return resolved


def unique_paths(root: Path, paths: Iterable[Path]) -> list[Path]:
    seen: set[Path] = set()
    result: list[Path] = []
    for path in paths:
        resolved = path.resolve()
        if resolved not in seen and is_code_file(resolved, root):
            seen.add(resolved)
            result.append(resolved)
    return result


def python_imports(root: Path, path: Path, text: str) -> list[ImportRef]:
    try:
        tree = ast.parse(text)
    except SyntaxError:
        return []
    imports: list[ImportRef] = []
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for alias in node.names:
                resolved = resolve_python_import(root, path, alias.name, 0)
                imports.append(
                    ImportRef(node.lineno, alias.name, [alias.asname or alias.name], [relative(root, item) for item in unique_paths(root, resolved)], not bool(resolved))
                )
        elif isinstance(node, ast.ImportFrom):
            module = node.module or ""
            raw_names = [alias.name for alias in node.names]
            names = [alias.asname or alias.name for alias in node.names]
            resolved = resolve_python_from_import(root, path, module, node.level, raw_names)
            imports.append(
                ImportRef(node.lineno, "." * node.level + module, names, [relative(root, item) for item in unique_paths(root, resolved)], not bool(resolved))
            )
    return sorted(imports, key=lambda item: (item.line, item.specifier))


def js_import_names(body: str) -> list[str]:
    names: list[str] = []
    body = body.strip()
    if not body:
        return names
    namespace = re.match(r"\*\s+as\s+(?P<name>[A-Za-z_$][\w$]*)", body)
    if namespace:
        return [namespace.group("name")]
    named = re.search(r"\{(?P<named>[^}]+)\}", body, re.S)
    if named:
        for item in named.group("named").split(","):
            name = item.strip().split(" as ")[-1].strip()
            if name:
                names.append(name)
    else:
        first = body.split(",", 1)[0].strip()
        if first and first not in {"type"}:
            names.append(first)
    return names


def js_imports(root: Path, path: Path, text: str) -> list[ImportRef]:
    imports: list[ImportRef] = []
    for regex in (IMPORT_FROM_RE, SIDE_EFFECT_IMPORT_RE, REQUIRE_RE):
        for match in regex.finditer(text):
            specifier = match.group("spec")
            resolved = resolve_relative_import(path, specifier) + resolve_alias_import(root, specifier)
            line = text[: match.start()].count("\n") + 1
            body = match.groupdict().get("body", "")
            imports.append(
                ImportRef(line, specifier, js_import_names(body), [relative(root, item) for item in unique_paths(root, resolved)], not bool(resolved))
            )
    return sorted(imports, key=lambda item: (item.line, item.specifier))


def import_inventory(root: Path, path: Path, text: str) -> list[ImportRef]:
    return python_imports(root, path, text) if path.suffix == ".py" else js_imports(root, path, text)


def file_inventory(root: Path, path: Path, reasons: list[str]) -> FileInventory:
    text = read_text(path)
    symbols, symbol_warning = symbol_inventory(path, text)
    return FileInventory(
        path=relative(root, path),
        reasons=reasons,
        symbol_warning=symbol_warning,
        symbols=symbols,
        imports=import_inventory(root, path, text),
    )


def import_targets(inventory: FileInventory, root: Path) -> set[Path]:
    targets: set[Path] = set()
    for item in inventory.imports:
        for raw_path in item.resolved_paths:
            targets.add((root / raw_path).resolve())
    return targets


def inbound_importers(root: Path, files: list[Path], target_files: set[Path]) -> list[Path]:
    inbound: list[Path] = []
    for path in files:
        if path in target_files:
            continue
        inventory = file_inventory(root, path, ["inbound scan"])
        if import_targets(inventory, root) & target_files:
            inbound.append(path)
    return inbound


def symbol_references(root: Path, files: list[Path], symbols: list[str], limit_per_symbol: int) -> list[Reference]:
    refs: list[Reference] = []
    bounded_symbols = [
        symbol
        for symbol in symbols
        if len(symbol) >= 3 and symbol not in GENERIC_SYMBOLS
    ][:80]
    patterns = [(symbol, re.compile(rf"\b{re.escape(symbol)}\b")) for symbol in bounded_symbols]
    for path in files:
        text = read_text(path)
        lines = text.splitlines()
        for index, line in enumerate(lines, start=1):
            for symbol, pattern in patterns:
                if pattern.search(line):
                    current_count = sum(1 for ref in refs if ref.symbol == symbol)
                    if current_count < limit_per_symbol:
                        refs.append(Reference(symbol, relative(root, path), index, line.strip()[:180]))
    return refs


def normalize_function_body(text: str) -> str:
    text = re.sub(r"//.*", "", text)
    text = re.sub(r"/\*.*?\*/", "", text, flags=re.S)
    text = re.sub(r"#.*", "", text)
    text = strip_quoted_strings(text, "'\"")
    text = re.sub(r"\b\d+(?:\.\d+)?\b", "NUM", text)
    return re.sub(r"\s+", "", text)


def strip_quoted_strings(text: str, quotes: str) -> str:
    """Replace quoted strings in linear time, including malformed input."""
    output: list[str] = []
    quote = ""
    escaped = False
    for character in text:
        if quote:
            if escaped:
                escaped = False
            elif character == "\\":
                escaped = True
            elif character == quote:
                output.append("STR")
                quote = ""
            continue
        if character in quotes:
            quote = character
        else:
            output.append(character)
    if quote:
        output.append("STR")
    return "".join(output)


def side_effect_signature(text: str) -> str:
    lines: list[str] = []
    for raw_line in text.splitlines():
        line = raw_line.strip()
        if not line or line.startswith(("#", "//", "*")):
            continue
        if any(pattern.search(line) for _, pattern, _ in RACE_SIGNAL_PATTERNS):
            lines.append(re.sub(r"\s+", " ", line)[:160])
    return "\n".join(lines)


def function_bodies(root: Path, path: Path) -> list[FunctionBody]:
    text = read_text(path)
    symbols, _ = symbol_inventory(path, text)
    lines = text.splitlines()
    bodies: list[FunctionBody] = []
    for symbol in symbols:
        body_text = "\n".join(lines[symbol.line - 1:symbol.end_line])
        normalized = normalize_function_body(body_text)
        if len(normalized) < 50:
            continue
        bodies.append(
            FunctionBody(
                path=relative(root, path),
                name=symbol.name,
                kind=symbol.kind,
                line=symbol.line,
                end_line=symbol.end_line,
                normalized=normalized,
                fingerprint=hashlib.sha256(normalized.encode("utf-8")).hexdigest()[:16],
                effect_signature=side_effect_signature(body_text),
            )
        )
    return bodies


def collect_function_bodies(
    root: Path,
    files: list[Path],
    cutoffs: list[str],
    record_cutoffs: bool,
) -> list[FunctionBody]:
    bodies: list[FunctionBody] = []
    for path in files:
        suffix = path.suffix.lower()
        if suffix not in FIRST_CLASS_SYMBOL_EXTENSIONS:
            if record_cutoffs:
                cutoffs.append(f"duplicate/race helper has manual-only symbol coverage for `{relative(root, path)}`")
            continue
        bodies.extend(function_bodies(root, path))
    return bodies


def same_function(lhs: FunctionBody, rhs: FunctionBody) -> bool:
    return lhs.path == rhs.path and lhs.line == rhs.line and lhs.name == rhs.name


def add_duplicate(
    results: list[DuplicateCandidate],
    seen: set[tuple[str, str, int, str, int]],
    kind: str,
    similarity: float,
    lhs: FunctionBody,
    rhs: FunctionBody,
    evidence: str,
) -> None:
    if same_function(lhs, rhs):
        return
    ordered = sorted([(lhs.path, lhs.line), (rhs.path, rhs.line)])
    key = (kind, ordered[0][0], ordered[0][1], ordered[1][0], ordered[1][1])
    if key in seen:
        return
    seen.add(key)
    results.append(
        DuplicateCandidate(
            kind=kind,
            similarity=round(similarity, 3),
            lhs_path=lhs.path,
            lhs_line=lhs.line,
            lhs_name=lhs.name,
            rhs_path=rhs.path,
            rhs_line=rhs.line,
            rhs_name=rhs.name,
            evidence=evidence,
        )
    )


def duplicate_candidates(
    audit_bodies: list[FunctionBody],
    repo_bodies: list[FunctionBody],
    max_results: int,
    cutoffs: list[str],
) -> list[DuplicateCandidate]:
    results: list[DuplicateCandidate] = []
    seen: set[tuple[str, str, int, str, int]] = set()

    by_fingerprint: dict[str, list[FunctionBody]] = {}
    by_name: dict[str, list[FunctionBody]] = {}
    by_effect: dict[str, list[FunctionBody]] = {}
    for body in repo_bodies:
        by_fingerprint.setdefault(body.fingerprint, []).append(body)
        by_name.setdefault(body.name, []).append(body)
        if len(body.effect_signature) >= 80:
            effect_hash = hashlib.sha256(body.effect_signature.encode("utf-8")).hexdigest()[:16]
            by_effect.setdefault(effect_hash, []).append(body)

    for body in audit_bodies:
        for match in by_fingerprint.get(body.fingerprint, []):
            add_duplicate(results, seen, "exact-body", 1.0, body, match, "normalized function bodies match")
        if body.name not in GENERIC_SYMBOLS and len(body.name) >= 4:
            for match in by_name.get(body.name, [])[:8]:
                if body.fingerprint == match.fingerprint:
                    continue
                add_duplicate(results, seen, "same-name", 0.0, body, match, "same function name in another location")
        if len(body.effect_signature) >= 80:
            effect_hash = hashlib.sha256(body.effect_signature.encode("utf-8")).hexdigest()[:16]
            for match in by_effect.get(effect_hash, []):
                add_duplicate(results, seen, "same-side-effect-sequence", 1.0, body, match, "mutation/write/concurrency lines match")
        if len(results) >= max_results:
            return results[:max_results]

    if len(audit_bodies) * len(repo_bodies) > 250_000:
        cutoffs.append(
            f"near-duplicate comparison skipped: {len(audit_bodies)} audit functions x {len(repo_bodies)} repo functions"
        )
        return results[:max_results]

    for body in audit_bodies:
        for match in repo_bodies:
            if same_function(body, match) or body.fingerprint == match.fingerprint:
                continue
            if abs(len(body.normalized) - len(match.normalized)) > max(len(body.normalized), len(match.normalized)) * 0.35:
                continue
            ratio = difflib.SequenceMatcher(None, body.normalized, match.normalized).ratio()
            if ratio >= 0.9:
                add_duplicate(results, seen, "near-body", ratio, body, match, "normalized function bodies are very similar")
            if len(results) >= max_results:
                return results[:max_results]
    return results[:max_results]


def symbol_for_line(symbols: list[Symbol], line: int) -> str:
    containing = [symbol for symbol in symbols if symbol.line <= line <= symbol.end_line]
    if not containing:
        return "<top-level>"
    return max(containing, key=lambda item: item.line).name


def race_context(text: str) -> bool:
    context_labels = {"async/concurrency", "shared mutable state", "storage/write boundary"}
    return any(pattern.search(text) for label, pattern, _ in RACE_SIGNAL_PATTERNS if label in context_labels)


def should_report_race_signal(label: str, line: str, has_context: bool) -> bool:
    if label in {"async/concurrency", "shared mutable state", "storage/write boundary"}:
        return True
    if label == "check-then-act":
        return has_context
    if label == "non-atomic mutation":
        return bool(
            re.search(
                r"\b(cache|state|listeners|memoryState|currentState|toastTimeouts|"
                r"localStorage|sessionStorage|redis|db|queue)\b",
                line,
                re.I,
            )
        )
    return has_context


def strip_inline_strings(line: str) -> str:
    return strip_quoted_strings(line, "'\"`")


def non_code_payload_line(line: str) -> bool:
    stripped = line.lstrip()
    upper = stripped.upper()
    return (
        stripped.startswith(("'", '"', "`", "f'", 'f"', "<", "- "))
        or upper.startswith(("CREATE TABLE", "CREATE INDEX", "SELECT ", "INSERT ", "UPDATE ", "DELETE "))
    )


def race_signals(root: Path, files: list[Path], max_results: int) -> list[RaceSignal]:
    results: list[RaceSignal] = []
    for path in files:
        text = read_text(path)
        symbols, _ = symbol_inventory(path, text)
        has_context = race_context(text)
        for line_number, line in enumerate(text.splitlines(), start=1):
            stripped = line.strip()
            if not stripped or stripped.startswith(("#", "//", "*")):
                continue
            if non_code_payload_line(stripped):
                continue
            matchable = strip_inline_strings(stripped)
            for label, pattern, reason in RACE_SIGNAL_PATTERNS:
                if pattern.search(matchable) and should_report_race_signal(label, matchable, has_context):
                    results.append(
                        RaceSignal(
                            path=relative(root, path),
                            line=line_number,
                            symbol=symbol_for_line(symbols, line_number),
                            label=label,
                            text=stripped[:180],
                            reason=reason,
                        )
                    )
                    break
            if len(results) >= max_results:
                return results
    return results


def build_inventory(
    root: Path,
    raw_paths: list[str],
    base_ref: str,
    max_connected: int,
    max_duplicates: int,
    max_race: int,
) -> Inventory:
    base = base_ref or default_base_ref(root)
    seed_paths = expand_paths(root, raw_paths) if raw_paths else {path for path in changed_files(root, base) if is_code_file(path, root)}
    seed_paths = {path.resolve() for path in seed_paths}
    if not seed_paths:
        return Inventory(
            root=root.as_posix(),
            base_ref=base,
            seeds=[],
            connected_imports=[],
            inbound_importers=[],
            references=[],
            duplicates=[],
            race_signals=[],
            cutoffs=[],
        )

    all_files = all_code_files(root)

    seed_inventories = [
        file_inventory(root, path, ["pointed path" if raw_paths else "changed on current branch"])
        for path in sorted(seed_paths)
    ]

    connected_paths = set()
    for inventory in seed_inventories:
        connected_paths.update(import_targets(inventory, root))
    connected_paths -= seed_paths

    cutoffs: list[str] = []
    if len(connected_paths) > max_connected:
        cutoffs.append(f"direct local imports truncated from {len(connected_paths)} to {max_connected}")
        connected_paths = set(sorted(connected_paths)[:max_connected])

    inbound_paths = inbound_importers(root, all_files, seed_paths)
    if len(inbound_paths) > max_connected:
        cutoffs.append(f"inbound importers truncated from {len(inbound_paths)} to {max_connected}")
        inbound_paths = sorted(inbound_paths)[:max_connected]

    connected_inventories = [
        file_inventory(root, path, ["direct local import from seed"])
        for path in sorted(connected_paths)
    ]
    inbound_inventories = [
        file_inventory(root, path, ["imports seed file"])
        for path in sorted(inbound_paths)
    ]

    seed_symbols = [symbol.name for inventory in seed_inventories for symbol in inventory.symbols]
    imported_names = [
        name
        for inventory in seed_inventories
        for import_ref in inventory.imports
        if import_ref.resolved_paths
        for name in import_ref.names
    ]
    non_seed_files = [path for path in all_files if path.resolve() not in seed_paths]
    refs = symbol_references(root, non_seed_files, seed_symbols + imported_names, limit_per_symbol=5)
    audit_paths = seed_paths | connected_paths | set(inbound_paths)
    audit_bodies = collect_function_bodies(root, sorted(audit_paths), cutoffs, record_cutoffs=True)
    repo_bodies = collect_function_bodies(root, all_files, cutoffs, record_cutoffs=False)
    duplicates = duplicate_candidates(audit_bodies, repo_bodies, max_duplicates, cutoffs)
    race = race_signals(root, sorted(audit_paths), max_race)

    return Inventory(
        root=root.as_posix(),
        base_ref=base,
        seeds=seed_inventories,
        connected_imports=connected_inventories,
        inbound_importers=inbound_inventories,
        references=refs,
        duplicates=duplicates,
        race_signals=race,
        cutoffs=cutoffs,
    )


def format_symbols(symbols: list[Symbol]) -> str:
    if not symbols:
        return "- none detected"
    return "\n".join(f"- `{item.kind} {item.name}` lines {item.line}-{item.end_line}" for item in symbols)


def format_imports(imports: list[ImportRef]) -> str:
    if not imports:
        return "- none detected"
    rows = []
    for item in imports:
        names = ", ".join(item.names) if item.names else "* / side effect"
        targets = ", ".join(f"`{path}`" for path in item.resolved_paths) if item.resolved_paths else "external/unresolved"
        rows.append(f"- line {item.line}: `{item.specifier}` names [{names}] -> {targets}")
    return "\n".join(rows)


def format_file_section(title: str, files: list[FileInventory]) -> list[str]:
    lines = [f"## {title}"]
    if not files:
        return lines + ["- none"]
    for item in files:
        lines.extend([f"### `{item.path}`", f"Reasons: {', '.join(item.reasons)}", "", "Symbols to inspect:"])
        if item.symbol_warning:
            lines.append(f"- WARNING: {item.symbol_warning}")
        lines.extend([format_symbols(item.symbols), "", "Imports to inspect:", format_imports(item.imports), ""])
    return lines


def format_duplicates(duplicates: list[DuplicateCandidate]) -> list[str]:
    lines = ["## Duplicate Candidates"]
    if not duplicates:
        return lines + ["- none detected"]
    for item in duplicates:
        lines.append(
            f"- `{item.kind}` similarity={item.similarity}: "
            f"`{item.lhs_path}:{item.lhs_line}` `{item.lhs_name}` <-> "
            f"`{item.rhs_path}:{item.rhs_line}` `{item.rhs_name}`; {item.evidence}"
        )
    return lines


def format_race_signals(signals: list[RaceSignal]) -> list[str]:
    lines = ["## Race-Condition Signals"]
    if not signals:
        return lines + ["- none detected"]
    for item in signals:
        lines.append(
            f"- `{item.label}` at `{item.path}:{item.line}` in `{item.symbol}`: "
            f"{item.text} ({item.reason})"
        )
    return lines


def markdown_report(inventory: Inventory) -> str:
    lines = [
        "# Connected Code Inventory",
        "",
        f"Root: `{inventory.root}`",
        f"Base ref: `{inventory.base_ref or 'none resolved'}`",
        "",
    ]
    if inventory.cutoffs:
        lines.append("Cutoffs:")
        lines.extend(f"- {item}" for item in inventory.cutoffs)
        lines.append("")

    lines.extend(format_file_section("Seed Files", inventory.seeds))
    lines.extend(format_file_section("Direct Local Imports", inventory.connected_imports))
    lines.extend(format_file_section("Inbound Importers", inventory.inbound_importers))
    lines.extend(format_duplicates(inventory.duplicates))
    lines.extend(format_race_signals(inventory.race_signals))

    lines.append("## Symbol References")
    if inventory.references:
        for ref in inventory.references:
            lines.append(f"- `{ref.symbol}` at `{ref.path}:{ref.line}`: {ref.text}")
    else:
        lines.append("- none detected")

    lines.extend(
        [
            "",
            "## Manual Audit Checklist",
            "- Inspect every symbol listed under Seed Files.",
            "- Inspect every local imported target and the specific imported names used by seeds.",
            "- Inspect inbound importers and symbol references before calling something high coupling.",
            "- Inspect duplicate candidates before claiming duplicated function debt.",
            "- For every race signal, write the possible interleaving or dismiss it as benign with evidence.",
            "- Use `rg -n \"\\\\bSymbolName\\\\b\" <source-root>` for unresolved dynamic references.",
        ]
    )
    return "\n".join(lines)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", default=".", help="Repository root. Defaults to cwd.")
    parser.add_argument("--paths", nargs="*", default=[], help="Pointed files or folders. Defaults to current branch changes.")
    parser.add_argument("--base-ref", default="", help="Diff base for changed-file seeds. Auto-detected when omitted.")
    parser.add_argument("--max-connected", type=int, default=60, help="Maximum connected files per group before truncating.")
    parser.add_argument("--max-duplicates", type=int, default=40, help="Maximum duplicate candidates to print.")
    parser.add_argument("--max-race", type=int, default=60, help="Maximum race-condition signals to print.")
    parser.add_argument("--format", choices=("markdown", "json"), default="markdown")
    args = parser.parse_args()

    root = Path(args.root).resolve()
    inventory = build_inventory(
        root,
        args.paths,
        args.base_ref,
        args.max_connected,
        args.max_duplicates,
        args.max_race,
    )
    if not inventory.seeds:
        if args.format == "json":
            print(json.dumps({"error": "no seed files resolved", "root": inventory.root, "base_ref": inventory.base_ref}, indent=2))
        else:
            print("# Connected Code Inventory Blocked")
            print("")
            print("No seed files resolved.")
            print(f"Root: `{inventory.root}`")
            print(f"Base ref: `{inventory.base_ref or 'none resolved'}`")
            print("")
            print("Pass `--paths <file-or-folder>` or run from a branch with code changes.")
        return 3
    if args.format == "json":
        print(json.dumps(asdict(inventory), indent=2))
    else:
        print(markdown_report(inventory))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
