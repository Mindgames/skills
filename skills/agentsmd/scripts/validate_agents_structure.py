#!/usr/bin/env python3
"""Validate fixed AGENTS.md text, section order, and language blocks."""

from __future__ import annotations

import argparse
import re
from pathlib import Path

from agents_contract import (
    CONTRACT_VERSION,
    LANGUAGE_ORDER,
    PLACEHOLDER_PATTERN,
    load_language_block,
    load_template,
    normalize_newlines,
    ordered_languages,
    render_template,
)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("path", nargs="?", type=Path, help="AGENTS.md file to validate.")
    parser.add_argument(
        "--mode",
        choices=("root", "nested"),
        default="root",
        help="Validate the repository-root contract or a scoped nested override contract.",
    )
    parser.add_argument(
        "--language",
        action="append",
        default=[],
        choices=LANGUAGE_ORDER,
        help="Canonical language section required in this scope. Repeat for mixed-language scopes.",
    )
    parser.add_argument(
        "--log-skill",
        help="Exact root log-skill invocation, such as $grais-ops, or 'none' when no skill was verified.",
    )
    parser.add_argument("--list-languages", action="store_true", help="List supported canonical language keys.")
    return parser.parse_args()


def compile_contract(rendered_template: str) -> re.Pattern[str]:
    """Compile the template into a full-document pattern with derived slots."""

    pattern_parts: list[str] = []
    cursor = 0
    names: set[str] = set()
    for match in PLACEHOLDER_PATTERN.finditer(rendered_template):
        name = match.group(1)
        if name in names:
            raise ValueError(f"Template placeholder is repeated: {name}")
        names.add(name)
        pattern_parts.append(re.escape(rendered_template[cursor : match.start()]))
        pattern_parts.append(f"(?P<{name}>.+?)")
        cursor = match.end()
    pattern_parts.append(re.escape(rendered_template[cursor:]))
    return re.compile("".join(pattern_parts), flags=re.DOTALL)


def top_level_sections(value: str) -> list[str]:
    """Return ordered H2 section names."""

    return re.findall(r"^## ([^\n]+)$", value, flags=re.MULTILINE)


def repository_owned_agentsmd(path: Path) -> bool:
    """Return whether the target repository commits its own agentsmd skill."""

    for parent in (path.parent, *path.parent.parents):
        candidates = (
            parent / ".agents" / "skills" / "agentsmd" / "SKILL.md",
            parent / ".codex" / "skills" / "agentsmd" / "SKILL.md",
        )
        if any(candidate.is_file() for candidate in candidates):
            return True
        if (parent / ".git").exists():
            break
    return False


def validate(path: Path, requested_languages: list[str], mode: str, log_skill: str | None) -> list[str]:
    """Return validation errors for one AGENTS.md file."""

    errors: list[str] = []
    target = normalize_newlines(path.read_text(encoding="utf-8"))
    selected = ordered_languages(requested_languages)
    rendered = render_template(selected, mode=mode)

    template_source = load_template(mode)
    expected_sections = top_level_sections(template_source)
    actual_sections = top_level_sections(target)
    if actual_sections != expected_sections:
        errors.append(
            "H2 section order differs from the canonical contract. "
            f"Expected {expected_sections}; found {actual_sections}."
        )

    contract = compile_contract(rendered)
    match = contract.fullmatch(target)
    if match is None:
        errors.append("Fixed template text, spacing, language blocks, or placement has drifted.")
    else:
        for name, value in match.groupdict().items():
            if not value.strip():
                errors.append(f"Repository-derived slot is empty: {name}")
            if PLACEHOLDER_PATTERN.search(value):
                errors.append(f"Repository-derived slot still contains a placeholder: {name}")

    if mode == "root":
        if log_skill is None:
            errors.append("Root validation requires --log-skill with an exact invocation or 'none'.")
        elif log_skill != "none" and re.fullmatch(r"\$[a-z0-9][a-z0-9:-]*", log_skill) is None:
            errors.append("--log-skill must be 'none' or a skill invocation such as $grais-ops.")
        elif match is not None:
            log_contract = match.groupdict()["REPOSITORY_LOG_CONTRACT"]
            if log_skill == "none":
                required = "No designated log skill was verified."
                if required not in log_contract:
                    errors.append(f"Repository log contract must state exactly: {required}")
            elif f"`{log_skill}`" not in log_contract:
                errors.append(f"Repository log contract does not name `{log_skill}`.")
    elif log_skill is not None:
        errors.append("--log-skill applies only to the root contract; nested files inherit or override in prose.")

    for name in LANGUAGE_ORDER:
        block = load_language_block(name)
        count = target.count(block)
        if name in selected and count != 1:
            errors.append(f"Canonical language block {name!r} must appear exactly once; found {count}.")
        if name not in selected and count:
            errors.append(f"Unselected canonical language block {name!r} is present.")

    if PLACEHOLDER_PATTERN.search(target):
        errors.append("Unresolved template placeholders remain.")
    if "$agentsmd" in target and not repository_owned_agentsmd(path):
        errors.append(
            "Generated instructions require $agentsmd, but no repository-owned agentsmd skill exists. "
            "Use the global skill only as an external authoring gate or commit a portable repository-owned validator."
        )
    if re.search(r"/(?:Users|home)/[^/\s]+/\.codex/skills/", target):
        errors.append("Generated instructions contain a personal absolute Codex skill path.")
    return errors


def main() -> int:
    args = parse_args()
    if args.list_languages:
        print("\n".join(LANGUAGE_ORDER))
        return 0

    if args.path is None:
        raise SystemExit("An AGENTS.md path is required unless --list-languages is used")
    path = args.path.expanduser().resolve()
    if not path.is_file():
        raise SystemExit(f"AGENTS.md path is not a file: {path}")

    errors = validate(path, args.language, args.mode, args.log_skill)
    if errors:
        for error in errors:
            print(f"ERROR: {error}")
        return 1

    selected = ordered_languages(args.language)
    language_summary = ", ".join(selected) if selected else "none"
    log_summary = args.log_skill if args.mode == "root" else "inherited or local"
    print(
        f"OK: AGENTSMD {CONTRACT_VERSION} canonical {args.mode} contract; "
        f"language sections: {language_summary}; log skill: {log_summary}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
