---
name: agent-email-alert
description: "Send an urgent email alert through the bundled deterministic script when a critical production, automation, repository, auth, or tool-access failure needs immediate attention beyond the normal task response. Do not use for routine progress, minor failures, or summaries."
---

# Agent Email Alert

## Overview

Send a concise email when a major agent-run issue needs user attention outside the current thread. Use AgentMail only; do not use Resend for agent alerts.

## Alert Gate

Only send email when all are true:

- The issue is `major`, `critical`, or `blocked`.
- The issue needs human attention before the user is likely to read the thread.
- You have current evidence from the relevant data sources, not stale memory.
- The email body contains a concrete next action.

Do not email for routine progress, normal local check failures, speculative risk, or anything that can wait for the final response. Do not include secrets, API keys, cookies, personal data, or unredacted tokens.

## Data Sources

Before sending, identify and read the issue's real source of truth:

- Current failing command output, logs, browser state, API response, CI/local check output, or automation artifact.
- Repo/worktree state when code or docs are involved.
- Run/thread/automation identifiers when the issue comes from a recurring run.
- Relevant queue, ledger, evidence, or dashboard artifact for ops workflows.

If you cannot establish current evidence, say that in the email and make the next action explicit.

## Configure

Default config files are loaded in this order:

1. `agent-email-alert.env` next to this `SKILL.md`
2. `$HOME/.codex/agent-email-alert.env`
3. `$HOME/.config/agent-email-alert/env`

Environment variables override config-file values. Preferred secure config file:

```bash
mkdir -p "$HOME/.codex"
chmod 700 "$HOME/.codex"
cat > "$HOME/.codex/agent-email-alert.env" <<'EOF'
AGENT_ALERT_TO=mathias@example.com
AGENT_ALERT_PROVIDER=agentmail
AGENTMAIL_API_KEY=replace_with_agentmail_api_key
AGENTMAIL_INBOX_ID=agent@example.agentmail.to
EOF
chmod 600 "$HOME/.codex/agent-email-alert.env"
```

Environment variables override config-file values. `AGENT_ALERT_PROVIDER` must be `agentmail` when set.

## Send

Run a dry config check before the first live send:

```bash
python3 scripts/send_agent_email_alert.py \
  --severity major \
  --subject "QuizJuice upload path blocked" \
  --body "Dry run only." \
  --dry-run \
  --json
```

Send a real alert:

```bash
python3 scripts/send_agent_email_alert.py \
  --severity blocked \
  --subject "Grais API local checks blocked" \
  --project "grais-api" \
  --evidence "bash scripts/run-local-pr-checks.sh failed on Redis localhost:6379" \
  --next-action "Start Redis locally or confirm this baseline is acceptable." \
  --idempotency-key "grais-api-local-checks-20260606" \
  --body-file /tmp/agent-alert-body.txt \
  --json
```

When using this from another working directory, call the script by absolute path or resolve it relative to this skill folder.

## References

Read `references/providers.md` for the provider rationale and AgentMail reference links.
