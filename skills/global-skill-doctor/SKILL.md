---
name: global-skill-doctor
description: Audit installed global, project, and plugin skills for duplicate names, stale references, metadata drift, bloat, generated files, broken aliases, and helper syntax errors.
---

# Global Skill Doctor

Use this as the primary read-only skill portfolio audit. It scans:

- `/Users/mathiasasberg/.agents/skills`
- `/Users/mathiasasberg/.codex/skills` for Codex-managed system and transitional packages
- project-local `.codex/skills` and `.agents/skills` from the current Git root
- installed bundled, curated, and primary-runtime plugin skill caches

## Workflow

1. Run the bundled doctor script:

```bash
bash "$HOME/.agents/skills/global-skill-doctor/scripts/doctor.sh"
```

Useful options:

```bash
bash "$HOME/.agents/skills/global-skill-doctor/scripts/doctor.sh" --project-root /absolute/project
bash "$HOME/.agents/skills/global-skill-doctor/scripts/doctor.sh" --no-plugins
```

2. Review findings before changing installed skills.
3. Prefer small targeted edits over broad reinstall or deletion.
4. For generated cache directories, deletion is safe when the finding points at `__pycache__`, `.mypy_cache`, or skill-local `tmp`.

## What It Checks

- installed `SKILL.md` inventory across global, project, and plugin roots
- duplicate skill names
- folder/name mismatches
- malformed or incomplete frontmatter
- missing UI-facing `agents/openai.yaml` for user-owned Codex skills
- oversized entrypoints and descriptions
- raw `python ...` command examples in skill docs
- generated cache directories and `.DS_Store` files
- broken skill symlinks
- stale relative and absolute local Markdown links across active package docs
- orphan skill-like directories left behind without a `SKILL.md`
- suspicious foreign absolute paths
- helper script syntax for Bash, JavaScript, and Python files

## Boundaries

- This skill is report-only.
- Do not remove or rewrite skills automatically from the report.
- Treat versioned plugin findings as upstream issues; never patch plugin caches.
- Treat dev-repo references as a judgment call, not an automatic error.
