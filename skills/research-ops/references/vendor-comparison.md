# Vendor And Tool Comparison

Research baseline last updated: `2026-04-14`

This file explains why the skill routes the way it does. Re-check current pricing and limits before major automation rollout.

## Default Stack
- `web` for live public facts
- provider docs skills/tools plus official docs for library and framework docs
- `gh` / `git` for repo truth
- X API for discourse
- Linkup for answer-first web research
- `$agent-browser-relay` for read-only extraction from an attached tab
- `$agent-browser` for active browser control

## Why Official Docs Are First For Technical Docs
- Local MCP availability is not a stable dependency for generic research routing.
- Provider-specific docs skills/tools are useful when already available for the ecosystem.
- Otherwise, constrain retrieval to official docs, `llms.txt`, changelogs, examples, source, releases, and issue threads before using generic search results.

## Why `gh` And `git` Matter
- A lot of “research” in engineering work is actually repository inspection.
- Web search is inferior when the real source of truth is the local repo, GitHub PR metadata, commit history, or issue discussion.

## Why Relay And Browser Are Different
- `$agent-browser-relay` is better when the page is already open and you want read-only extraction from an attached human browser tab.
- `$agent-browser` is better when Codex must actively navigate, click, type, or capture screenshots.

## Why Linkup Is The First Paid Answer API
- It fits the “do the research and give me the answer” use case better than crawl-first tools.
- It supports sourced answers and structured output with less orchestration than scrape/crawl-heavy platforms.

## Why X API Is Separate
- X is not a substitute for factual web research.
- It is the right source for reaction, momentum, and discourse.

## Practical Rule
Choose the source that is naturally closest to the truth you need:
- docs question -> provider docs skill/tool if available, otherwise official docs via Linkup or `web` domain filters
- repo question -> `gh` / `git`
- public fact -> `web`
- discourse question -> X
- open tab -> relay
- interactive site -> browser
- synthesized multi-step web research -> Linkup
