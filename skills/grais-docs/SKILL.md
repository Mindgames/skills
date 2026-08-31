---
name: grais-docs
description: "Search and synthesize the private Grais docs repository and triage its sync state. Use to answer from Grais docs, locate agent, runtime, API, Chrome, storage, or contract documentation, investigate hourly PR documentation sync, or delegate a bounded docs lookup."
---

# Grais Docs

## Purpose

Use the Grais docs vault as the first search surface for private Grais system documentation.

Primary docs root:

```bash
/Users/mathiasasberg/Projects/grais/grais-docs
```

Start pages:

- `/Users/mathiasasberg/Projects/grais/grais-docs/AGENTS.md`
- `/Users/mathiasasberg/Projects/grais/grais-docs/Search.md`
- `/Users/mathiasasberg/Projects/grais/grais-docs/Welcome.md`

The vault is the documentation source of truth for cross-repo navigation and prose contracts. The owning code repos remain the source of truth for implementation behavior.

## Information Access

Before answering, state which sources are needed to prove the result:
`grais-docs` vault pages, generated HTML artifacts, owning code repos, GitHub
issues/PRs, logs, or live browser/API evidence. Start with the vault, then
verify implementation claims in the owning repo when correctness depends on
runtime behavior.

Do not answer from memory when local docs or source files can confirm the
contract. If the docs are missing, stale, or conflict with code, report the gap
instead of smoothing it over.

## Docs Sync Triage

Use this section when the request is about the Grais hourly PR documentation
sync, blocked sync runs, dirty `grais-docs` checkout state, or why sync state
did or did not advance.

Start from the automation contract and current state:

```bash
CODEX_HOME_RESOLVED="${CODEX_HOME:-$HOME/.codex}"
[ -d "$CODEX_HOME_RESOLVED/automations" ] || CODEX_HOME_RESOLVED="$HOME/.codex"
AUTOMATION_DIR="$CODEX_HOME_RESOLVED/automations/grais-daily-pr-documentation-sync"
sed -n '1,220p' "$AUTOMATION_DIR/automation.toml"
sed -n '1,220p' "$AUTOMATION_DIR/memory.md"
jq . "$AUTOMATION_DIR/scan-state.json"
jq 'length' "$AUTOMATION_DIR/processed-prs.json"
```

Then inspect the writable docs checkout before any scan, state advance, branch
switch, or edit:

```bash
cd /Users/mathiasasberg/Projects/grais/grais-docs
git status --short --branch
git branch --show-current
```

Hard rules:

- For the hourly sync automation, `grais-docs` is the only writable repo.
- Source repos are GitHub data sources only unless the automation contract is
  explicitly changed; do not inspect sibling local checkouts for source PRs.
- Dirty `main` or ambiguous local changes are a pre-scan hard stop. Report the
  exact dirty paths and leave `scan-state.json` and `processed-prs.json`
  untouched.
- No-change sync closeout should update `scan-state.json`, avoid synthetic
  zero-PR entries in `processed-prs.json`, leave the checkout on clean
  `main...origin/main`, and create no empty PR.
- Docs-changing runs must validate the vault and HTML fallback before delivery:
  `python3 html/build.py`, expected `html/public` files, forbidden generated
  directory scan, cross-repo stale-link grep, and `git diff --check`.

## Workflow

1. Read `AGENTS.md` and `Search.md` when the request is broad or touches page shape, source ownership, or search routing.
2. Search the vault before searching `grais-api`, `grais-chrome`, or old repo-local docs paths.
3. Prefer exact terms from the request, then route through the high-signal terms in `Search.md`.
4. Read the top matching pages before answering. Do not answer from a filename hit alone.
5. Return the requested information directly when the docs support it. Include the relevant page paths and line references so the main agent can continue from source.
6. If docs cite implementation behavior that matters for a code change, tell the main agent which code repo/source paths need verification.

## Delegated Search

When sub-agent use is explicitly requested or otherwise authorized by the current workflow, delegate non-trivial lookup to the custom agent:

```text
agent_type: grais_docs_scout
```

Use a prompt shaped like:

```text
Search /Users/mathiasasberg/Projects/grais/grais-docs first for: <question>.
Read the relevant files before answering. Return a direct answer when the docs support it, the ranked relevant pages with absolute paths and line refs, search terms tried, and any gaps or code paths that still need verification.
Do not mutate files.
```

The scout is configured globally in:

```bash
/Users/mathiasasberg/.codex/agents/grais_docs_scout.toml
```

## Direct Search

If a sub-agent is not available or the request is small, use the bundled helper:

```bash
python3 "$HOME/.agents/skills/grais-docs/scripts/search_grais_docs.py" "tool-conv-search input parameters"
python3 "$HOME/.agents/skills/grais-docs/scripts/search_grais_docs.py" "/v1/stream/ui assistant_message_id event_id" --limit 8
python3 "$HOME/.agents/skills/grais-docs/scripts/search_grais_docs.py" "managed_agents runs" --json
```

Then read the relevant files with line numbers, for example:

```bash
nl -ba /Users/mathiasasberg/Projects/grais/grais-docs/agent-tools/tool-conv-search.md | sed -n '1,180p'
```

## Search Rules

- Use `rg` first for manual searches.
- Search Markdown plus structured contract files: `*.md`, `*.json`, `*.yaml`, `*.yml`, and `*.toml`.
- Ignore generated or local-only noise: `.git`, `.obsidian`, `node_modules`, `dist`, `site`, `htmlcov`, `.venv`.
- Do not treat old `grais-api/docs` paths as authoritative unless the vault page explicitly marks them as a mirror or historical source.
- When pages conflict, report the conflict and cite both pages instead of merging them silently.
- When confidence is low, return the best candidate pages and say what search terms were tried.

## Gap Issues

If required Grais behavior, ownership, validation, source map, or operational
recipe is not found in `grais-docs`, create a `grais-docs` GitHub issue when
issue creation is in scope. Otherwise include a ready-to-file issue draft in
the handoff.

Use the same rule for function requests or improvements to this skill. The
issue or draft must include the missing question, searched paths/queries, pages
read, source paths that should verify the answer, expected docs or skill
behavior, and acceptance checks.

## Response Shape

For most main-agent handoffs, return:

- Direct answer: the source-backed information requested.
- Relevant pages: ranked file paths with line references.
- Gaps: missing docs, conflicts, code paths the main agent should verify, and
  any `grais-docs` issue opened or ready-to-file issue draft.

Keep the output concise. The main agent needs source-backed routing, not a full vault dump.
