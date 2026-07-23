<div align="center">

# Codex Log Monitor

### Ship the change. Keep the evidence.

**A Codex-native background observer that keeps watching runtime logs without
blocking the main agent's mission or handoff.**

<p>
  <img alt="Codex native" src="https://img.shields.io/badge/Codex-native-111827?style=for-the-badge&logo=openai&logoColor=white">
  <img alt="One hour minimum" src="https://img.shields.io/badge/monitor-%E2%89%A5_1_hour-7C3AED?style=for-the-badge">
  <img alt="Non-mutating" src="https://img.shields.io/badge/mode-non--mutating-059669?style=for-the-badge">
  <img alt="Recurring checks" src="https://img.shields.io/badge/cadence-60_seconds-0284C7?style=for-the-badge">
</p>

[Install](#install) · [How it works](#how-it-works) ·
[Log authority](#log-authority-contract) · [Safety](#safety-model)

</div>

---

## Why this exists

Most log checks are snapshots: query once, report once, disappear.

Codex Log Monitor creates one dedicated monitoring child that:

- starts its first bounded query as soon as log authority is proven;
- checks recurring deltas every 60 seconds for at least one hour;
- distills new issues into decision-relevant evidence;
- sends essential findings to the parent immediately;
- returns directly to monitoring after every report;
- keeps clean cycles quiet;
- never blocks the main task's implementation or final response;
- asks the parent whether to continue at each one-hour boundary;
- keeps monitoring while it waits for the answer.

An alert is a message, not a finish line.

> [!NOTE]
> **Non-mutating describes access to the monitored runtime, logs, and
> repository—not communication.** Reporting to the parent is required. The
> child may read and synthesize evidence, but it may not remediate, restart,
> deploy, edit, or delete anything.

## Install

```bash
npx skills add Mindgames/skills@codex-log-monitor -g
```

Then activate it from Codex:

```text
Use $codex-log-monitor to monitor the API logs while I continue working.
```

> [!IMPORTANT]
> Installation does not launch a background daemon. Monitoring starts on the
> first Codex turn where the skill is activated.

## How it works

```mermaid
flowchart LR
    A["Skill activates"] --> B["Start or reuse one direct monitor"]
    B --> P["Parent resumes primary mission"]
    P --> Q["Implement and verify"]
    Q --> Z["Deliver primary result immediately"]

    B --> C["Child resolves documented log authority"]
    C --> D["Run bounded query on real cadence"]
    D --> E{"New finding?"}
    E -- "Yes" --> F["Send distilled report"]
    F --> D
    E -- "No" --> D
    D --> G{"One-hour boundary?"}
    G -- "No" --> D
    G -- "Yes" --> H["Request renewal in later check-in"]
    H -- "Continue" --> D
    H -- "Stop" --> I["Final continuity report"]
```

The parent starts the monitor directly. The monitor never invokes this skill
again or spawns another agent. The same child owns the full lifecycle without
resetting its deduplication watermark after alerts or stopping while the parent
investigates.

The two branches are independent. The parent delivers the original task as
soon as that work is complete; it never waits for the monitor's hour or cycle
target. If Codex cannot preserve the child after that handoff, the monitor
reports `BACKGROUND_MONITOR_UNSUPPORTED` and stops instead of trapping the
parent in a supervision loop.

## The operating contract

| Property | Contract |
| --- | --- |
| Activation | Start immediately when Codex invokes the skill |
| Topology | Parent → one direct goal-backed `log_debugger`; no nested child |
| Primary mission | Never blocked, delayed, or replaced by monitoring |
| Parent handoff | Deliver as soon as the original task is complete |
| Target access | Non-mutating log and source-health queries only |
| Reporting | Active outbound synthesis to the parent is required |
| Duration | At least 3,600 seconds and 60 completed cycles |
| Cadence | One real bounded query every 60 seconds |
| Cycle accounting | Count queries, never agent turns or goal continuations |
| Alerts | Send only new or materially changed findings |
| After reporting | Return directly to monitoring |
| Clean cycles | Stay inside the monitoring turn; emit no heartbeat |
| Renewal | Ask the parent at each one-hour boundary |
| While awaiting renewal | Keep monitoring without a coverage gap |
| Completion | Stop only after explicit `STOP` or an explicit user stop |
| Source authority | Explicit input or the governing `AGENTS.md` |
| Unsupported background | Report the limitation and stop; never simulate it |

## Log authority contract

The monitor never guesses where logs live. Supply the source in the task or
document it in the nearest `AGENTS.md` governing the runtime:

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

If this contract is missing, the child sends `LOG_SOURCE_REQUIRED`. The parent
then verifies the real source, documents it, and resumes the child. The
one-hour monitoring clock begins only after the first successful query.

## What the parent receives

```text
Logs: WARN

Issues:
- ERROR 18:35:03 api - database connection timed out; impact: requests may
  fail; evidence: three timeouts in the bounded window; confidence: high;
  fingerprint: api-db-timeout

Checked:
- application logs: WARN, last 75 seconds, collector current

Coverage gaps:
- traces: UNKNOWN - no trace id supplied

Sources:
- bounded provider query, 200-entry limit

Blocked:
- none

Parent action:
- inspect database connection-pool saturation; no remediation authorized
```

Raw log dumps, secrets, and unnecessary personal content stay out of the
report.

At the one-hour boundary:

```text
MONITOR_RENEWAL_REQUIRED
Elapsed: 3600 seconds
Cycles: 61
Maximum cadence gap: 2 seconds
Current status: WARN
Issues: database-timeout × 3
Coverage gaps: traces unavailable
Source health: reachable and current
Decision required: CONTINUE <seconds> | STOP
```

The monitor continues running while the parent decides.

## Safety model

The child is deliberately boring about target-system permissions and precise
about communication:

- non-mutating log and source-health queries;
- distilled outbound reports for new findings, blockers, and renewal;
- bounded windows and result limits;
- no service starts, stops, restarts, builds, or deploys;
- no browser reloads, state clearing, or data deletion;
- no credentials or personal data in `AGENTS.md`;
- no `PASS` from an empty buffer unless reachability and freshness are proven;
- no remediation unless the user separately authorizes it.

## Requirements

- OpenAI Codex with sub-agents and collaboration messaging.
- Native goal lifecycle support.
- A wait mechanism capable of keeping one monitoring turn alive across cycles.
- Child activity that can continue after the parent delivers its primary result.
- Read access to the authoritative log source.
- A repository or runtime with a resolvable log contract.

This first release is intentionally Codex-native. The machine-readable
workflow lives in [`SKILL.md`](./SKILL.md); package-level documentation lives
in the [Agent Skills catalog](../../README.md).
