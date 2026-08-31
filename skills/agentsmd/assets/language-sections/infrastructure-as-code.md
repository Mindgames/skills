### Infrastructure as Code

- Use the repository-pinned tool and provider versions. Preserve lockfiles.
- Run formatting and validation first. Run a plan through the repository's safe wrapper before apply.
- Never place secrets in source, plans, state excerpts, examples, or `AGENTS.md`.
- Keep modules focused on one ownership boundary. Avoid hidden provider or environment selection.
- Treat destructive replacement, state migration, production apply, and policy changes as explicit authorization gates.
- Validate generated manifests or plans, not only source syntax.
