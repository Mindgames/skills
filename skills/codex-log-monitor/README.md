<div align="center">

# Codex Log Monitor

### Ship the change. Keep the evidence.

**A Codex-native skill that gives runtime logs their own persistent, read-only
watcher—while the main agent keeps working.**

<p>
  <img alt="Codex native" src="https://img.shields.io/badge/Codex-native-111827?style=for-the-badge&logo=openai&logoColor=white">
  <img alt="One hour minimum" src="https://img.shields.io/badge/monitor-%E2%89%A5_1_hour-7C3AED?style=for-the-badge">
  <img alt="Read only" src="https://img.shields.io/badge/mode-read--only-059669?style=for-the-badge">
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
- sends new issues to the parent immediately;
- returns directly to monitoring after every report;
- keeps clean cycles quiet;
- asks the parent whether to continue at each one-hour boundary;
- keeps monitoring while it waits for the answer.

An alert is a message, not a finish line.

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
flowchart TD
    A["Skill activates"] --> B{"Matching monitor already active?"}
    B -- "Yes" --> C["Reuse the existing child"]
    B -- "No" --> D{"Log authority supplied?"}
    D -- "No" --> E["Child reads governing AGENTS.md"]
    E --> F{"Usable source found?"}
    F -- "No" --> G["LOG_SOURCE_REQUIRED → parent"]
    G --> H["Parent verifies source and updates AGENTS.md"]
    H --> I["Start or resume child goal"]
    F -- "Yes" --> I
    D -- "Yes" --> I
    I --> J["First bounded query"]
    J --> K["Recurring 60-second cycles"]
    K --> L{"New issue or blocker?"}
    L -- "Yes" --> M["Notify parent immediately"]
    M --> K
    L -- "No" --> N{"One hour reached?"}
    N -- "No" --> K
    N -- "Yes" --> O["MONITOR_RENEWAL_REQUIRED"]
    O --> P{"Parent decision"}
    P -- "CONTINUE" --> K
    P -- "STOP" --> Q["Final continuity report"]
```

The same child owns the full lifecycle. It does not spawn a fresh agent tree
for every cycle, reset its deduplication watermark after alerts, or stop while
the parent investigates.

## The operating contract

| Property | Contract |
| --- | --- |
| Activation | Start immediately when Codex invokes the skill |
| Agent | One goal-backed `log_debugger` child |
| Duration | At least 3,600 seconds and 60 completed cycles |
| Cadence | One bounded cycle every 60 seconds |
| Alerts | Send only new or materially changed findings |
| After reporting | Return directly to monitoring |
| Renewal | Ask the parent at each one-hour boundary |
| While awaiting renewal | Keep monitoring without a coverage gap |
| Completion | Stop only after explicit `STOP` or an explicit user stop |
| Source authority | Explicit input or the governing `AGENTS.md` |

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
- ERROR 18:35:03 api - database connection timed out

Checked:
- application logs: WARN, last 75 seconds, collector current

Coverage gaps:
- traces: UNKNOWN - no trace id supplied

Sources:
- bounded provider query, 200-entry limit

Blocked:
- none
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

The child is deliberately boring about permissions:

- read-only log and source-health queries;
- bounded windows and result limits;
- no service starts, stops, restarts, builds, or deploys;
- no browser reloads, state clearing, or data deletion;
- no credentials or personal data in `AGENTS.md`;
- no `PASS` from an empty buffer unless reachability and freshness are proven;
- no remediation unless the user separately authorizes it.

## Requirements

- OpenAI Codex with sub-agents and collaboration messaging.
- Native goal lifecycle support.
- Read access to the authoritative log source.
- A repository or runtime with a resolvable log contract.

This first release is intentionally Codex-native. The machine-readable
workflow lives in [`SKILL.md`](./SKILL.md); package-level documentation lives
in the [Agent Skills catalog](../../README.md).
