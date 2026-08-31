---
name: research-ops
description: "Adaptive research for current facts, codebases, libraries, repositories, issues, PRs, websites, UI state, markets, competitors, and social discourse. Use to frame an investigation, choose the right live and local sources, and produce decision-ready evidence."
---

# Research Ops

## Quick Start
1. Identify the research target before choosing tools.
2. Use `references/strategy-matrix.md` to pick the smallest credible research path.
3. For public-web research, start phase 1 with a quick Linkup reconnaissance pass.
4. Use only enough evidence to support the answer.
5. Separate observed facts, cited claims, and inference.

## Core Rule
Do not start with a tool. Start with what is being researched.

Common target types:
- current public fact or company/product question
- library, framework, SDK, or API usage question
- repository, issue, pull request, or commit-history question
- live social discourse or account activity question
- page-state or UI question
- dynamic, rendered, or interaction-gated website question
- multi-step open-web research question where an answer API can do the retrieval for you

## Default Routing

### Public facts, products, markets, companies, people
- Start phase 1 with Linkup.
- Use Linkup to get a fast sourced reconnaissance answer or structured first-pass packet.
- Then use built-in `web` to verify, deepen, or pin the answer to primary sources when needed.
- Prefer official domains or primary sources for final confirmation when they exist.
- Use exact dates for current or recent claims.

### Libraries, frameworks, SDKs, and technical docs
- Start with a provider-specific docs skill or tool when one is already available for that ecosystem.
- Otherwise use the official-docs route:
  - pin the package, SDK, API, and version from local repo files when possible
  - check the docs root for `llms.txt` or `llms-full.txt`
  - use Linkup with official-domain constraints for quick reconnaissance
  - use built-in `web` with official-domain filters for traceable source verification
  - use `gh` / `git` for changelogs, examples, source, releases, and issue threads
- Do not depend on a local MCP for generic docs lookup.

### GitHub repos, issues, PRs, releases, and commit history
- Start with `gh` or `git`.
- Use local `git` when the repo is already present.
- Use `gh` when the answer depends on remote GitHub state, issue threads, PR metadata, or Actions checks.
- Use `web` only when the repo is not local and `gh` is not the right path.

### Live discourse, launches, reactions, and narrative tracking
- Start with X API.
- Use `scripts/x_recent_search.py` for repeatable shell access.
- Label results as social evidence, not objective truth.

### Attached browser tab already open in Chrome
- Use `$agent-browser` attached-Chrome mode when the human already has the relevant tab open and Codex should read it without taking over the browser.
- Prefer relay for read-oriented extraction from an attached tab.

### Dynamic sites, forms, login flows, screenshots, or interactive verification
- Use [$agent-browser](/Users/mathiasasberg/.agents/skills/agent-browser/SKILL.md).
- Prefer it only when normal search, official docs, gh/git, X, or relay reads are insufficient.

### Multi-step open-web research where you want the API to search and synthesize
- Use Linkup via `scripts/linkup_search.py`.
- Prefer:
  - `fast` for one fact
  - `standard` for a normal sourced answer
  - `deep` for multi-step or coverage-heavy asks

## Workflow
1. Classify the ask
- Identify:
  - target type
  - freshness requirement
  - whether the answer should be prose, JSON, links, screenshots, or raw evidence
  - whether the problem is read-only or requires interaction

2. Choose the first tool
- Use `references/strategy-matrix.md`.
- Pick one primary path first.
- For public-web research, that primary path is usually Linkup in phase 1.
- Add secondary tools only if the first path leaves a real gap.

3. Collect evidence
- Prefer 2 to 5 strong sources.
- Prefer primary or first-order sources.
- Stop when the answer is supported.

4. Cross-check when needed
- For unstable, high-stakes, or contentious claims:
  - confirm with a primary source
  - do not rely on one synthesized answer alone

5. Return a compact result
- Use this order:
1. `Answer`
2. `Why This Strategy`
3. `Evidence`
4. `Open Risks`
5. `Next Best Query`

## Tool Rules

### Built-in `web`
- Use after Linkup reconnaissance for live public facts and official links when verification or primary-source depth matters.
- Use domain filters when source quality matters.
- Use it when the final answer should include traceable citations.

### Official Docs And SDK Research
- Use provider-specific docs skills/tools first when already available, for example OpenAI, Vercel, Cloudflare, Stripe, or Supabase.
- For generic library and SDK questions, avoid local-MCP-only dependencies.
- Pin the user's installed version from local source files before reading latest docs when the version matters.
- Prefer official docs, `llms.txt`, changelogs, examples, source, releases, and issue threads over generic blog posts.
- Use Linkup with `--include-domain` for a fast official-domain reconnaissance pass.
- Use built-in `web` with domain filters when the final answer needs traceable citations.

### `gh` and `git`
- Use `git` for:
  - local commit history
  - blame
  - diff inspection
  - tags and branches
- Use `gh` for:
  - issue and PR metadata
  - review threads
  - Actions checks
  - release notes
  - remote repo state
- If the answer is really in the repo, do not browse the web first.

### X API
- Use for:
  - recent posts matching a query
  - account activity
  - counts and momentum checks
  - discourse around launches, incidents, products, or people
- Use `scripts/x_recent_search.py` for repeatable shell access.
- If older history than recent search is required, confirm your X access tier before assuming full-archive search is available.

### Linkup API
- Use when you want:
  - a direct sourced answer
  - structured JSON from a research prompt
  - multi-step open-web retrieval without manual orchestration
- Treat it as the default phase-1 reconnaissance tool for public-web research unless the source of truth is clearly somewhere else.
- Use `scripts/linkup_search.py`.

### `$agent-browser` attached-Chrome mode
- Use when:
  - the relevant tab is already open in a human browser
  - the goal is read-only extraction from that attached tab
  - you want to inspect a live page without direct browser control
- Follow the relay skill’s attach and doctor flow before reads.

### `$agent-browser`
- Use when:
  - the site requires interaction before the data appears
  - the answer depends on rendered page state
  - you need screenshots, downloads, or interaction traces
  - relay is not the right fit because Codex needs active browser control
- Re-snapshot after navigation or DOM changes.
- Close sessions when done.

## Hard Rules
- Do not default to browser automation for ordinary research.
- Do not use generic web results first when the question is really about a library and official docs, source, examples, or changelogs can answer it closer to the root.
- Do not use the web first when the answer is in local git history or GitHub metadata.
- Do not mix social evidence with objective fact without labeling it clearly.
- Do not claim freshness without an exact date or time window.
- Do not over-collect. The goal is a decision-ready answer, not maximum tabs.

## Resources
- `references/strategy-matrix.md`: route by research target
- `references/vendor-comparison.md`: answer-API and browser-tool tradeoffs
- `scripts/linkup_search.py`: minimal Linkup wrapper
- `scripts/x_recent_search.py`: minimal X search wrapper
