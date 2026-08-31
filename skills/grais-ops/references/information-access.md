# Grais Information Access

Use this gate before non-trivial diagnosis, implementation, production work, or
status reporting. The goal is complete access to the sources that can change
the decision, not indiscriminate collection from every Grais system.

## Access map

Create a compact internal map before acting:

| Claim or decision | Primary authority | Corroborating source | Required handles/auth | Access and freshness | Fallback or stop |
| --- | --- | --- | --- | --- | --- |
| What is happening now? | Exact live/runtime/provider surface | Bounded logs or API evidence for the same ids and window | Environment plus stable ids | `VERIFIED`, `UNKNOWN`, or `BLOCKED` | Use only an authority-equivalent fallback; otherwise stop the claim |

Mark a row `VERIFIED` only after the primary source was queried successfully
and its freshness is sufficient for the task. Service reachability alone is
not behavior proof. Mark unavailable auth, missing ids, stale collectors, or
conflicting evidence explicitly.

## Authority order

| Question | Primary authority | Required corroboration |
| --- | --- | --- |
| Current user-visible behavior | Exact production or local browser/native surface | Runtime/API/log evidence for the same action and time window |
| Backend behavior | Authenticated API response, event/history feed, or storage state | Owning `grais-api` source and bounded logs |
| Chrome behavior | Native side panel plus attached host tab in the existing profile | `preflight`, `snapshot`, extension/content logs, and API history when relevant |
| Website behavior | Exact route in the intended environment | `grais-website` source, server/API logs, and provider state when the flow crosses one |
| iOS or macOS behavior | Visible native runtime | Owning native repo plus backend evidence for crossed boundaries |
| Implementation contract | Owning sibling repo, current branch/diff, and local `AGENTS.md` | Targeted tests; central docs only for navigation/cross-repo prose |
| Architecture or prose contract | Current `grais-docs` HTML/Markdown authority page | Every owning code repo cited by the claim |
| Issue, PR, release, or project status | Live GitHub issue/PR/check/project state | Local branch/diff only when code provenance matters |
| Deployment or incident status | Deployed revision/config/traffic and provider logs | External smoke or visible user flow plus source revision |
| Billing, analytics, email, access, or referral state | Live provider/database/ledger surface | Owning code and user-visible outcome |
| Historical context | Memory or old issue/PR | Revalidate against a current authority before using it as present truth |

## Minimum source sets

- **Code change:** target repo status, local instructions, owning source,
  targeted checks, and the runtime surface that can falsify the fix.
- **Live extension:** exact tab and UI mode, relay attachment, `preflight`,
  post-repro `snapshot`, bounded logs, Chrome stored-error state when relevant,
  and authenticated history for replay/order claims.
- **History or storage:** visible transcript, `history?as_feed=true`, emitted
  event order, storage debug bundle, and client reducer/render state at the
  boundary where divergence first appears.
- **Production incident:** deployed revision and traffic, bounded provider
  logs, failing external action, owning source revision, and post-fix smoke.
- **GitHub delivery:** live issue/PR/review/check state, local diff and branch,
  required repository validation, and deployment proof when the claim is
  "live" rather than "merged".
- **Documentation:** current vault page or HTML artifact, its ownership metadata,
  and the cited implementation source. Report stale paths or verification dates.

## Recovery ladder

1. Re-discover current handles from the authoritative surface; do not reuse old
   tab, conversation, deployment, PR, or provider ids without verification.
2. Verify access without leaking credentials. For local extension auth use
   `node scripts/grais-extension-auth-status.mjs --json`; never print tokens.
3. Restore read-only observability where it is already in scope. Prefer Loki;
   use bounded compose logs when Loki is unavailable. An empty bridge cannot
   clear an isolated content-script console.
4. Use the existing Chrome profile. If relay attachment is down, wake the relay
   extension and retry; do not launch a second profile or infer native side
   panel state from host DOM.
5. If docs conflict with code, code owns behavior. Record the docs delta rather
   than silently normalizing the claim.
6. If the primary authority remains inaccessible, stop that diagnosis or
   mutation, state what is known, and name the exact access or user action that
   would unblock it.

## Closeout

Report the exact repos/branches, environment, stable ids, sources queried,
freshness window, access gaps, contradictions, skipped surfaces, and remaining
blockers. Use `PASS` only for verified coverage; distinguish `UNKNOWN` from a
confirmed failure.
