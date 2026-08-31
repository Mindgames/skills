#!/usr/bin/env python3
"""Run focused regression tests for the AGENTSMD 2.2 contract."""

from __future__ import annotations

import json
import subprocess
import sys
import tempfile
from pathlib import Path

from agents_contract import PLACEHOLDER_PATTERN, render_template
from audit_agents_delta import analyze_texts
from inventory_repo import discover_instruction_files, scan
from validate_agents_structure import validate


SKILL_ROOT = Path(__file__).resolve().parents[1]


def filled_root(route: str = "- No additional repository-specific routing was verified.") -> str:
    """Return a minimal valid root contract for tests."""

    rendered = render_template(("typescript-javascript", "python"), mode="root")
    replacements = {
        "REPOSITORY_MAP_AND_SOURCES_OF_TRUTH": "- `src/` owns maintained source.",
        "REQUIRED_WORKFLOW_ROUTING": route,
        "REPOSITORY_LOG_CONTRACT": "No designated log skill was verified.",
        "REPOSITORY_SPECIFIC_CODING_RULES": "- Preserve the configured toolchain.",
        "ARCHITECTURE_AND_OWNERSHIP": "- `src/main.ts` is the composition entrypoint.",
        "REPOSITORY_COMMANDS": "- Run `tool test` for behavior changes.",
        "CHANGE_CLASS_GATES": "- Runtime changes require focused tests.",
        "REPOSITORY_DOCUMENTATION_CONTRACT": "- `docs/` contains authored documentation.",
        "REPOSITORY_COMPATIBILITY_SECURITY_AND_STATE": "- No released compatibility boundary was verified.",
        "REPOSITORY_PLAN_CONTRACT": "- Store sustained plans under `docs/plans/`.",
        "REPOSITORY_AUTHORITY_RULES": "- Commits and pushes need separate authority.",
    }
    return PLACEHOLDER_PATTERN.sub(lambda match: replacements[match.group(1)], rendered)


def test_contract_and_portability(root: Path) -> None:
    """Require the fixed size rules and reject a personal-only skill dependency."""

    root.mkdir(parents=True)
    target = root / "AGENTS.md"
    target.write_text(filled_root(), encoding="utf-8")
    errors = validate(target, ["typescript-javascript", "python"], "root", "none")
    assert not errors, errors
    assert "below roughly 500 lines" in target.read_text(encoding="utf-8")
    assert "already near 800 lines" in target.read_text(encoding="utf-8")

    target.write_text(filled_root("- Use `$agentsmd` for every instruction change."), encoding="utf-8")
    errors = validate(target, ["typescript-javascript", "python"], "root", "none")
    assert any("repository-owned agentsmd" in error for error in errors), errors

    local_skill = root / ".codex" / "skills" / "agentsmd" / "SKILL.md"
    local_skill.parent.mkdir(parents=True)
    local_skill.write_text("---\nname: agentsmd\ndescription: Local validator.\n---\n", encoding="utf-8")
    errors = validate(target, ["typescript-javascript", "python"], "root", "none")
    assert not errors, errors


def test_inventory(root: Path) -> None:
    """Report exact language evidence, repository skills, and large modules."""

    root.mkdir(parents=True)
    (root / "src").mkdir()
    (root / "scripts").mkdir()
    (root / "db" / "migrations").mkdir(parents=True)
    (root / "docs").mkdir()
    (root / "src" / "large.ts").write_text("export const value = 1;\n" * 501, encoding="utf-8")
    (root / "scripts" / "deploy.py").write_text("print('deploy')\n", encoding="utf-8")
    (root / "db" / "migrations" / "001.sql").write_text("create table example(id integer);\n", encoding="utf-8")
    (root / "docs" / "example.py").write_text("print('example')\n", encoding="utf-8")
    (root / "docs" / "captured.ts").write_text("export const captured = true;\n" * 900, encoding="utf-8")
    (root / "Dockerfile").write_text("FROM scratch\n", encoding="utf-8")
    skill = root / ".codex" / "skills" / "logs" / "SKILL.md"
    skill.parent.mkdir(parents=True)
    skill.write_text("---\nname: logs\ndescription: Read logs.\n---\n", encoding="utf-8")

    (root / "AGENTS.md").write_text("# Root instructions\n", encoding="utf-8")
    (root / "src" / "AGENTS.md").write_text("# Source instructions\n", encoding="utf-8")
    (root / "scripts" / "AGENTS.override.md").write_text("# Script override\n", encoding="utf-8")
    ignored_instruction = root / "node_modules" / "package" / "AGENTS.md"
    ignored_instruction.parent.mkdir(parents=True)
    ignored_instruction.write_text("# Ignored dependency instructions\n", encoding="utf-8")

    discovery = discover_instruction_files(root, 1_000)
    assert not discovery["truncated"]
    assert discovery["instruction_files"] == [
        "AGENTS.md",
        "scripts/AGENTS.override.md",
        "src/AGENTS.md",
    ]

    for mode_args in (("--instructions-only",), ()):
        completed = subprocess.run(
            [
                sys.executable,
                "-B",
                str(SKILL_ROOT / "scripts" / "inventory_repo.py"),
                str(root),
                *mode_args,
                "--max-files",
                "1",
                "--format",
                "json",
            ],
            check=False,
            capture_output=True,
            text=True,
        )
        assert completed.returncode == 2, completed
        assert json.loads(completed.stdout)["truncated"] is True

    inventory = scan(root, 1_000)
    assert inventory["canonical_language_evidence"]["typescript-javascript"]["count"] == 1
    assert inventory["canonical_language_evidence"]["python"]["sample_paths"] == ["scripts/deploy.py"]
    assert inventory["canonical_language_evidence"]["sql-database"]["count"] == 1
    assert inventory["canonical_language_evidence"]["infrastructure-as-code"]["count"] == 1
    assert inventory["repository_skill_files"] == [".codex/skills/logs/SKILL.md"]
    assert inventory["large_implementation_candidates"] == [
        {"lines": 501, "path": "src/large.ts", "review_band": "ownership-review"}
    ]


def test_semantic_delta() -> None:
    """Surface a dropped security prohibition and an unproved strong claim."""

    result = analyze_texts(
        "- Never include user identity in worker payloads.\n",
        "- Use stable IDs.\n- Proof output is immutable.\n- Use `$private-skill`.\n",
    )
    assert result["removed_constraint_candidates"] == ["- Never include user identity in worker payloads."]
    assert result["new_skill_dependencies"] == ["$private-skill"]
    assert result["strong_claim_candidates"] == ["- Proof output is immutable."]


def test_sibling_workspace_contract() -> None:
    """Keep the operations-rooted sibling workflow explicit and portable."""

    skill = (SKILL_ROOT / "SKILL.md").read_text(encoding="utf-8")
    reference = (
        SKILL_ROOT / "references" / "sibling-repository-workspaces.md"
    ).read_text(encoding="utf-8")

    assert "references/sibling-repository-workspaces.md" in skill
    assert "separate repository authority and validation unit" in skill
    assert "read every applicable root `AGENTS.md` and `AGENTS.override.md` before" in reference
    assert "Assign each instruction to one owner" in reference
    assert "Repository mission, path map, entrypoints, architecture" in reference
    assert "Branches, commits, pushes, and pull requests belong to their owning Git repositories" in reference
    assert "managed worktree" in reference
    assert "git rev-parse --git-dir" in reference
    assert "git rev-parse --git-common-dir" in reference
    assert "Starting there does not by itself authorize an edit" in reference
    assert "If the user names only sibling mutation targets or requests an audit" in reference
    assert "Do not route this workflow through a Controller" in reference
    assert "`gpt-5.6-sol` with `high` reasoning" in reference
    assert "Spawn two independent read-only subagents" in reference
    assert "Whole-workspace ownership reviewer" in reference
    assert "Evidence and safety reviewer" in reference
    assert "temporary read-only review bundle outside every repository" in reference
    assert "validated local-diff snapshot" in reference
    assert "including unchanged applicable nested files" in reference
    assert "Do not use task summaries or diffs as substitutes for the full files" in reference
    assert "Route every accepted fix back to the visible task" in reference
    assert "For delivered work, update the existing pull request" in reference
    assert "For a local-only run, refresh the validated local-diff snapshot" in reference
    assert "updated head commits or local-diff snapshot identities" in reference
    assert "Finish only when both review lanes have no unresolved material finding" in reference
    assert "before running any repository command" in skill
    assert "--instructions-only" in skill
    assert "If discovery is truncated, do not run the full inventory" in skill
    assert "exits nonzero when either instruction discovery or the full inventory truncates" in skill


def main() -> int:
    with tempfile.TemporaryDirectory(prefix="agentsmd-2-test-") as directory:
        root = Path(directory)
        test_contract_and_portability(root / "contract")
        test_inventory(root / "inventory")
    test_semantic_delta()
    test_sibling_workspace_contract()
    print("OK: AGENTSMD 2.2 focused regression tests passed")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
