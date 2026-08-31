#!/usr/bin/env python3
"""Shared helpers for the deterministic AGENTS.md output contract."""

from __future__ import annotations

import re
from pathlib import Path
from typing import Iterable


SKILL_ROOT = Path(__file__).resolve().parent.parent
CONTRACT_VERSION = "2.0"
TEMPLATE_PATHS = {
    "root": SKILL_ROOT / "assets" / "AGENTS.template.md",
    "nested": SKILL_ROOT / "assets" / "AGENTS.nested.template.md",
}
LANGUAGE_DIRECTORY = SKILL_ROOT / "assets" / "language-sections"
LANGUAGE_PLACEHOLDER = "{{CANONICAL_LANGUAGE_SECTIONS}}"
PLACEHOLDER_PATTERN = re.compile(r"\{\{([A-Z0-9_]+)\}\}")

LANGUAGE_ORDER = (
    "typescript-javascript",
    "python",
    "rust",
    "go",
    "java-kotlin",
    "swift",
    "csharp-dotnet",
    "c-cpp",
    "ruby",
    "php",
    "dart-flutter",
    "html-css",
    "shell",
    "sql-database",
    "infrastructure-as-code",
)


def validate_language_catalog() -> None:
    """Require the asset directory to match the declared canonical catalog."""

    expected = set(LANGUAGE_ORDER)
    actual = {path.stem for path in LANGUAGE_DIRECTORY.glob("*.md")}
    if actual == expected:
        return
    missing = ", ".join(sorted(expected.difference(actual))) or "none"
    extra = ", ".join(sorted(actual.difference(expected))) or "none"
    raise ValueError(f"Canonical language asset mismatch; missing: {missing}; extra: {extra}")


def normalize_newlines(value: str) -> str:
    """Normalize line endings without changing other content."""

    return value.replace("\r\n", "\n").replace("\r", "\n")


def ordered_languages(values: Iterable[str]) -> tuple[str, ...]:
    """Return unique selected languages in the canonical output order."""

    validate_language_catalog()
    selected = set(values)
    unknown = selected.difference(LANGUAGE_ORDER)
    if unknown:
        names = ", ".join(sorted(unknown))
        raise ValueError(f"Unknown canonical language section: {names}")
    return tuple(name for name in LANGUAGE_ORDER if name in selected)


def load_language_block(name: str) -> str:
    """Load one canonical language block without changing its internal text."""

    if name not in LANGUAGE_ORDER:
        raise ValueError(f"Unknown canonical language section: {name}")
    path = LANGUAGE_DIRECTORY / f"{name}.md"
    return normalize_newlines(path.read_text(encoding="utf-8")).strip()


def language_payload(values: Iterable[str]) -> str:
    """Build the exact selected-language payload in canonical order."""

    return "\n\n".join(load_language_block(name) for name in ordered_languages(values))


def load_template(mode: str) -> str:
    """Load the selected root or nested output template."""

    try:
        path = TEMPLATE_PATHS[mode]
    except KeyError as error:
        raise ValueError(f"Unknown AGENTS.md contract mode: {mode}") from error
    return normalize_newlines(path.read_text(encoding="utf-8"))


def render_template(values: Iterable[str], mode: str = "root") -> str:
    """Render the fixed template with exact selected-language blocks."""

    template = load_template(mode)
    if template.count(LANGUAGE_PLACEHOLDER) != 1:
        raise ValueError("Template must contain exactly one canonical-language placeholder")
    return template.replace(LANGUAGE_PLACEHOLDER, language_payload(values))
