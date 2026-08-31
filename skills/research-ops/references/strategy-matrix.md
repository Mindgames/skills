# Strategy Matrix

Use this file to choose the first research path based on what is being investigated.

## Matrix

| Research target | First tool | Why | Escalate when |
| --- | --- | --- | --- |
| Current fact, company, product, person, market | Linkup | Fast answer-first reconnaissance with cited synthesis | primary-source verification, social evidence, or page interaction is needed |
| Library, framework, SDK, API usage | Provider docs skill/tool, then official-docs route | Official docs, versioned source, examples, and changelogs beat generic search for implementation questions | docs are insufficient, behavior diverges, or issue threads matter |
| Repo, issue, PR, checks, release | `gh` / `git` | Source of truth is code and GitHub state | repo is absent locally or remote state needs corroboration |
| Live discourse, launches, reactions, momentum | X API | Native source for post-level evidence | results need wider public-web corroboration |
| Already-open human browser tab | `$agent-browser-relay` | Read the live tab without taking over the browser | relay is unavailable or interaction is needed |
| Dynamic site, form, screenshot, interaction-gated content | `$agent-browser` | Active browser control is required | direct browser control still cannot access the answer |
| Multi-step sourced answer from the open web | Linkup | Let the API search and synthesize | critical claims need primary-source cross-checking |

## Pattern Recognition

### If the user asks
- “What is the latest pricing / policy / CEO / release?”
  - Start with Linkup, then verify with `web` if the claim matters.
- “How do I use this library / API / SDK?”
  - Start with an available provider docs skill/tool when the ecosystem has one; otherwise pin the installed version and use official docs via Linkup or `web` domain filters.
- “What happened in this repo / PR / issue?”
  - Start with `git` or `gh`.
- “What are people saying about this on X?”
  - Start with X API.
- “Read the page I already have open.”
  - Start with `$agent-browser-relay`.
- “Click through this site / inspect the rendered UI / take a screenshot.”
  - Start with `$agent-browser`.
- “Research this topic and just give me a grounded answer.”
  - Start with Linkup or `web`, depending on whether synthesis or traceable manual sourcing matters more.

## Escalation Order
1. Start with the narrowest credible source.
2. For public-web and generic official-docs research, do a quick Linkup reconnaissance first, constrained to official domains when possible.
3. Add one second source if the first answer is incomplete or high risk.
4. Escalate to browser tooling only when normal retrieval paths cannot answer the question.

## Output Discipline
- Separate:
  - direct observation
  - sourced claim
  - inference
- Use exact dates for current claims.
- Keep the answer compact unless the user asks for a dossier.
