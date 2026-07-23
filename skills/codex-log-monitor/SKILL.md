---
name: codex-log-monitor
description: Start a dedicated read-only Codex log-monitoring sub-agent on activation, establish missing log authority in the governing AGENTS.md, run recurring bounded checks for at least one hour, immediately relay new issues without stopping, and ask the parent whether to continue at each one-hour boundary. Use after runtime changes, when a user asks to check, inspect, tail, watch, or monitor logs, or when independent live-log validation should continue while the parent does other work.
---

# Codex Log Monitor

On activation, immediately delegate recurring log inspection to one read-only
sub-agent. Keep source discovery, repository edits, renewal decisions, and
final synthesis with the parent.

Activation means the first Codex turn in which this skill is invoked, not skill
installation. A skill cannot launch an install-time daemon by itself.

## Source Gate

Require one of these before the child queries logs:

1. An explicit log contract in the parent prompt.
2. A usable log contract in the `AGENTS.md` instructions governing the target
   project or service.

A usable contract identifies:

- the project root and runtime environment;
- the exact working directory;
- the authoritative log path, read-only command, or provider query;
- a bounded time window and result limit;
- a source-health or freshness check;
- any required service, deployment, request, trace, conversation, or tab id;
- fallback sources and their authority limits;
- sensitive fields that must be redacted.

Treat an empty buffer as `UNKNOWN` unless source reachability, collector health,
and freshness are proven for the stated window.

## Parent Workflow

1. Identify the target project, runtime surfaces touched, environment, and
   relevant time window. Capture stable ids from current context; never guess
   them.
2. Find the `AGENTS.md` files governing the target path. Pass their exact paths
   to the child.
3. Check the current agent tree for a live monitor with the same project,
   environment, and scope. Reuse it when present; never create duplicate
   monitors for the same authority.
4. Otherwise spawn one goal-backed sub-agent with
   `agent_type: "log_debugger"` when available. Use a read-only general
   sub-agent only when it supports the same recurring lifecycle. Do not
   delegate final status.
5. Give the child an explicit log contract when one is already available.
   Otherwise require it to read the governing `AGENTS.md` files before running
   any log command.
6. If the child reports `LOG_SOURCE_REQUIRED`, establish the authority using
   the recovery workflow below, document it, then use `followup_task` on the
   same child or dispatch one replacement child.
7. Keep the child handle. Respond promptly to every
   `MONITOR_RENEWAL_REQUIRED` message with `CONTINUE <seconds>` or `STOP`. If
   the decision requires the user, ask while the child keeps monitoring.
8. Verify surprising failures against the named primary source. Synthesize the
   result for the user using the report contract without ending the child goal.

If Codex sub-agents or native goals are unavailable, report that blocker. Do
not silently replace the required recurring check with a parent-only or
one-shot check.

## Child Contract

Give the child this task, filled with current values:

```text
/goal: Monitor the request-relevant runtime logs read-only for at least 3,600
seconds. Run the first bounded query immediately after resolving log authority,
then start each later cycle on a 60-second cadence. Send every new issue or
observability blocker to the parent immediately and return directly to
monitoring. Do not wait for acknowledgement and do not finish because an issue
was reported.

Project root: <absolute path>
Environment: <local, staging, production, or other>
Scope: <services, surfaces, and behavior being verified>
Time window: <bounded window>
Stable ids: <only ids already established, or none>
Governing AGENTS.md: <exact paths>
Log authority: <explicit contract, or "read governing AGENTS.md">
Minimum active duration: 3,600 seconds after the first successful query
Cadence: 60 seconds

First resolve the authoritative log source. If the prompt does not provide a
usable source, read the listed AGENTS.md files. Do not guess a path or command.
If no usable contract exists, send LOG_SOURCE_REQUIRED to the parent with the
AGENTS.md files checked, missing contract fields, and any clearly labeled
candidate sources. Do not query logs yet.

After authority is resolved, prove reachability and freshness, then run only
bounded read-only queries. Do not edit files, start or stop services, build,
deploy, reload, clear state, delete data, print secrets, or broaden scope.
Query bounded deltas with a small overlap and keep a timestamp/fingerprint
watermark so repeated cycles do not duplicate alerts. Start cycles from the
original schedule, not 60 seconds after the previous query ends.

After every issue or observability-blocker report, continue the same goal
immediately. After every parent message except `STOP`, return directly to
monitoring. A report is never a completion condition. Keep clean cycles quiet.
If missing authority makes log queries unsafe, keep the goal active while the
parent resolves `LOG_SOURCE_REQUIRED`, then start the first cycle immediately.

After at least 3,600 seconds and 60 completed cycles, send
MONITOR_RENEWAL_REQUIRED with elapsed time, completed cycles, maximum cadence
gap, sources checked, issue fingerprints/counts, coverage gaps, and current
source health. Ask the parent for CONTINUE <seconds> or STOP. Keep monitoring
on the same cadence while awaiting the answer. On CONTINUE, begin the requested
extension without resetting the watermark. On STOP, send a final continuity
summary and complete the goal.
```

Require the child to activate this contract with the native `create_goal`
tool. It must keep that goal active across notifications and renewal checks and
must not mark it complete until the parent says `STOP` or relays an explicit
user stop.

When collaboration messaging is available, require the child to send
`LOG_SOURCE_REQUIRED`, new issues, observability blockers, and renewal requests
to the parent immediately. If messaging is unavailable, report that as a
blocker because the required recurring parent check-in cannot be completed.

## Recover Missing Log Authority

When the child reports `LOG_SOURCE_REQUIRED`:

1. Inspect only decision-relevant repository and runtime sources, such as
   service scripts, compose files, process-manager config, provider config,
   observability config, and current development documentation.
2. Verify the candidate source with a bounded read-only query. A filename,
   script name, or stale document alone is not proof.
3. Ask the user for the missing access detail when multiple sources remain
   plausible or the primary source cannot be reached. Do not substitute a
   lower-authority source.
4. Add or update this section in the nearest `AGENTS.md` that governs the
   runtime. Create a project-root `AGENTS.md` only when no governing file
   exists:

```markdown
## Runtime log authority

- Scope: `<service or runtime surface>`
- Environment: `<local, staging, production, or other>`
- Working directory: `<exact path>`
- Primary source: `<log path, read-only command, or provider query>`
- Bounded status query: `<time-bounded and result-limited command>`
- Health and freshness check: `<how collection is proven current>`
- Fallback: `<secondary source and its limitations, or none>`
- Required handles: `<service/deployment/request/trace ids, or none>`
- Redaction: `<secret and sensitive fields to omit>`
- Prohibited monitor actions: `<mutating commands the child must not run>`
```

5. Never place credentials, tokens, personal data, or machine-specific secrets
   in `AGENTS.md`.
6. If the current request is strictly read-only, obtain permission before
   editing or creating `AGENTS.md`. Keep the log conclusion blocked until the
   contract is documented or explicitly supplied.
7. Re-dispatch the child and require it to resolve the newly documented source
   from `AGENTS.md`.

## Mandatory Recurring Lifecycle

Run every activation as recurring monitoring, including requests phrased as
check, inspect, query, status, tail, watch, or monitor:

1. Run the first bounded query immediately after authority is proven. Start the
   one-hour clock with that successful query; source-discovery time does not
   count toward monitoring coverage.
2. Run at least 60 cycles over at least 3,600 seconds. Use one child for the
   entire lifecycle; do not spawn a new child tree each minute.
3. Notify the parent only for new or materially changed issues, source-health
   regressions, observability blockers, and the one-hour renewal boundary.
4. After sending any notification, return directly to the scheduled monitoring
   loop. Never wait for the parent to acknowledge an issue report.
5. At the one-hour boundary, ask the parent whether to continue, but keep
   monitoring until the parent explicitly replies `STOP`.
6. On `CONTINUE <seconds>`, extend the same goal and preserve source handles,
   schedule, and deduplication watermarks.
7. On `STOP`, send the final report and complete the goal.

An issue does not authorize remediation and is never a stop condition.

## Report Contract

Require the child to return:

```text
Logs: PASS | WARN | FAIL | UNKNOWN | BLOCKED

Issues:
- <severity> <timestamp> <service/surface> - <summary>

Checked:
- <source/surface>: <status>, <window>, <freshness evidence>

Coverage gaps:
- <source/surface>: <unknown or inaccessible authority>

Skipped:
- <source/surface>: <reason>

Sources:
- <read-only paths, commands, or provider queries used>

Blocked:
- <none or exact missing access, handle, service, or tool>
```

Use this renewal message at each one-hour boundary:

```text
MONITOR_RENEWAL_REQUIRED
Elapsed: <seconds>
Cycles: <completed count>
Maximum cadence gap: <seconds>
Current status: <PASS | WARN | FAIL | UNKNOWN | BLOCKED>
Issues: <new fingerprints and counts>
Coverage gaps: <none or exact gaps>
Source health: <current reachability and freshness>
Decision required: CONTINUE <seconds> | STOP
```

Do not paste raw logs unless the user asks. Redact secrets and unnecessary
personal or message content.

## Hard Stops

- Do not infer a log location from convention alone.
- Do not let the child edit `AGENTS.md` or any repository file.
- Do not run unbounded log dumps or indefinite tails.
- Do not start collectors or services as part of a read-only check.
- Do not report `PASS` from stale, unreachable, or unproven collection paths.
- Do not finish after reporting an issue, blocker, or interim status.
- Do not wait for acknowledgement before resuming the next monitoring cycle.
- Do not stop at the one-hour boundary until the parent explicitly says
  `STOP`.
- Do not let the child decide the final user-facing conclusion.
