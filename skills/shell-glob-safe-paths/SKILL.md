---
name: shell-glob-safe-paths
description: Prevent zsh "no matches found" failures by safely handling bracketed and wildcard-like file paths in shell commands.
---

# Shell Glob Safe Paths

Use this when commands include arguments that may contain shell glob characters such as `[ ]`, `*`, `?`, `(`, `)`, or spaces. This includes file paths, API query strings, and inline JS/CSS selector snippets (for example `document.querySelector('[data-testid=foo]')`).

## Why this exists

`zsh` expands globs before the command runs. Unquoted bracketed paths are treated as patterns, causing:
- `zsh:1: no matches found: src/.../[id]/route.ts`
- `zsh:1: no matches found: (()=>{...querySelector('[data-testid=foo]')...`

## Guardrails

1. Quote literal paths
- Always wrap literal file paths in single quotes:
  - `sed -n '1,120p' 'src/app/api/users/[id]/route.ts'`
  - `rg --line-number 'TODO' 'app/(auth)/signin/[id]/page.tsx'`
  - `git show 'origin/main:app/signin/[id]/page.tsx'`
  - `sed -n '1,120p' 'app/dashboard/[[...path]]/page.tsx'`
  - `sed -n '1,120p' 'app/research/[slug]/page.tsx'`

2. Quote variable expansions
- `FILE='src/app/api/users/[id]/route.ts'`
- `sed -n '1,120p' "$FILE"`
- If path text comes from another command, keep it literal:
  - `printf '%s\n' "$FILE" | sed -n '1,120p'`

2a. Quote API endpoints with query strings
- In `zsh`, `?` is a single-character glob. Unquoted endpoint arguments can fail before the command runs.
- Always single-quote endpoint/query arguments:
  - `gh api 'repos/LienDeadline/liendeadline-api/milestones?state=open'`
  - `curl -sS 'https://api.example.com/items?state=open&per_page=100'`
- If the endpoint is in a variable, pass it quoted:
  - `ENDPOINT='repos/LienDeadline/liendeadline-api/milestones?state=open'`
  - `gh api "$ENDPOINT"`

2b. Quote IPv6 host URLs
- Bracketed IPv6 hosts (`[::1]`) are also glob-like to `zsh` and must be quoted.
- Always single-quote literal IPv6 URLs:
  - `curl -sS 'http://[::1]:3000/healthz.txt'`
  - `open 'http://[::1]:5173/'`
- If constructed dynamically, keep the full URL in a variable and expand with double quotes:
  - `URL='http://[::1]:3000/healthz.txt'`
  - `curl -sS "$URL"`

3. Strip Markdown wrappers before shell use
- Never paste Markdown link forms directly into shell commands:
  - Wrong: ``sed -n '1,80p' [route.ts](/repo/app/api/[id]/route.ts)``
  - Right: `sed -n '1,80p' '/repo/app/api/[id]/route.ts'`

4. Prefer null-safe path pipelines
- `find . -type f -name '*.ts' -print0 | xargs -0 rg --line-number 'pattern'`

5. Handle wildcard intent explicitly
- If wildcard matching is intended, keep the glob quoted and pass it to the tool:
  - `rg --files -g '**/*.test.tsx'`
- Avoid bare wildcard arguments in `zsh` (for example `**/*.test.tsx`) because `nomatch` can fail before the command runs.
- If literal `?` is intended in an argument (for example query strings), quote the full argument.

6. Avoid broad `noglob` usage
- Prefer quoting over global shell behavior changes.
- If needed for one command only:
  - `noglob ls src/app/api/users/[id]`

7. Verify before editing and before multi-target probes
- `test -f "$FILE" || { echo "Missing file: $FILE" >&2; exit 1; }`
- For git object specs:
  - `git cat-file -e "$SPEC" || { echo "Missing git object: $SPEC" >&2; exit 1; }`
- For multi-target probes (`rg ... path1 path2`, `ls path1 path2`), enforce hard preflight and block partial retries:
  - `existing=(); missing=0; for p in 'path1' 'path2'; do [ -e "$p" ] && existing+=("$p") || { echo "Missing path: $p" >&2; missing=$((missing+1)); }; done`
  - `[ ${#existing[@]} -gt 0 ] || { echo "No valid targets; fix cwd/repo root before retrying." >&2; exit 1; }`
  - `[ "$missing" -eq 0 ] || { echo "Mixed or missing target set; split by repo/cwd before running rg/ls." >&2; exit 1; }`
  - `rg --line-number 'pattern' "${existing[@]}"`
  - `Never rerun original failing target lists in the same run.`
  - `If any preflight fails, run one root-alignment probe (`pwd`; `git rev-parse --show-toplevel 2>/dev/null || true`) and stop path-level retries until root is corrected.`
- Apply the same stop rule for single-target probes; do not rerun `rg`/`sed`/`ls` against unresolved paths in the same run.

7a. One-shot discovery after first missing-path failure
- If a path-target command fails with `No such file or directory` once in a run, do exactly one discovery pass before any retry.
- Discovery must be root-scoped and non-destructive:
  - `pwd`
  - `git rev-parse --show-toplevel 2>/dev/null || true`
  - `find . -type f | rg -F '<stable-path-fragment>'`
- Pin one resolved candidate into a variable and verify it:
  - `RESOLVED_PATH='...'; [ -e "$RESOLVED_PATH" ] || { echo "Unresolved path after one-shot discovery." >&2; exit 1; }`
- Retry the original command once using the quoted variable.
- If that single discovery pass does not produce a valid path, stop path-level retries for the run and realign cwd/repo root first.

8. Pre-execution bracket-path check
- If any command argument contains `[` or `]`, require single-quoted literal paths before execution.
- This includes catch-all routes like `[[...path]]`; unquoted forms will trigger `zsh` `nomatch`.
- For bracket-route paths, pin once to a variable (for example `BRACKET_PATH='app/.../[id]/page.tsx'`) and reuse `"$BRACKET_PATH"` for all command calls in the run.
- After one bracket-path `nomatch` failure in a run, do not retry raw inline variants; rewrite to variable + quoted expansion first.

8a. Pre-execution querystring check
- If any command argument contains `?` or `&`, block execution unless the full argument is quoted.
- Hard-stop pattern: `gh api repos/org/repo/...?...` (unquoted) must be rewritten before execution.
- Preferred rewrite:
  - `ENDPOINT='repos/org/repo/milestones?state=open&per_page=100'; gh api "$ENDPOINT"`
  - `URL='https://api.github.com/repos/org/repo/commits?per_page=20'; curl -sS "$URL"`
- If this failure appears once in a run, do not retry unquoted variants in the same run.

8b. Pre-execution quote-balance check
- Before executing any composed shell command string, verify single and double quotes are balanced.
- If quotes are not balanced, do not run the command; rewrite using variables or a single-quoted heredoc.
- Preferred rewrite for complex inline payloads: move JSON/JS/CSS into `<<'EOF'` blocks to avoid escaping drift.

9. Prefer heredocs for inline code payloads
- Avoid passing long JS/CSS snippets directly in shell strings when they contain `[]`, `?`, or `*`.
- Use single-quoted heredocs so shell never interprets selector text:
  - `node <<'JS'`
  - `const el = document.querySelector('[data-testid=riddle-view-stream]');`
  - `JS`
- For one-liners, keep the entire snippet in a single-quoted variable and execute with double-quoted expansion:
  - `JS_SNIPPET='console.log(document.querySelector(\"[data-testid=riddle-view-stream]\"))'`
  - `node -e "$JS_SNIPPET"`

## Trigger heuristic

Apply this skill immediately when any command argument is a literal path containing at least one of:
- `[` or `]`
- `(` or `)`
- `*` or `?`
- whitespace

Also apply when command arguments include selector-like fragments such as:
- `querySelector(`, `querySelectorAll(`, `data-testid`, `aspect-[`
- URL/API fragments with `?state=` / `&per_page=`
- IPv6 host literals with brackets such as `http://[::1]:3000/...`

Default rewrite:
- wrap each literal path argument in single quotes, e.g. `'app/research/[slug]/page.tsx'`
- include catch-all route paths unchanged inside quotes, e.g. `'app/dashboard/[[...path]]/page.tsx'`
- include git object specs in the same rule, e.g. `'origin/main:app/research/[slug]/page.tsx'`

## Quick examples

Wrong:
- `sed -n '1,80p' src/app/api/contacts/[id]/route.ts`

Right:
- `sed -n '1,80p' 'src/app/api/contacts/[id]/route.ts'`
