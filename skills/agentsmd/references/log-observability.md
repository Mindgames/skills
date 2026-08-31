# Log skill and watcher contract

Use this reference when the target repository has a live runtime, operational logs, or runtime-facing code. The fixed watcher baseline comes from the root template. This reference determines the repository-derived log owner and scope.

## Select the log owner

Use this evidence order:

1. A domain or project router skill that explicitly owns logs and runtime evidence.
2. A repository-local log or observability skill.
3. A maintained repository runbook or wrapper script.
4. Raw platform commands only when no maintained owner exists.

Name the skill by its invocation name, such as `$grais-ops`, not by a personal absolute path. Verify that the skill is available and currently owns the required log surface. Do not name a generic logging skill when a domain router owns the workflow.

A skill name alone is not availability proof. Record the repository, sibling operations repository, plugin, or other portable owner that supplies it, plus the bounded fallback when that owner is unavailable. Do not require a personal global skill installation in committed repository instructions.

For a Grais repository, use `$grais-ops` as the log entry skill when it is available. Follow its current log mode and repository-owned commands. Do not copy its internal procedure into AGENTS.md. If its current monitoring authority conflicts with the canonical watcher baseline, mark the hierarchy partially aligned and state that skill alignment remains a gate.

## Write the repository log contract

Keep `Repository Log Contract` short. State:

- **Log skill:** exact invocation name, or that no designated skill was verified.
- **Primary sources:** owning services and preferred merged source, plus required source-health proof.
- **Watcher scope:** runtime-task trigger, affected services, environment, time window, and correlation identifiers.
- **Reporting:** semantic changes only; new findings go to the main agent immediately.
- **Fallback:** exact bounded commands when the skill, sub-agent runtime, collector, or primary source is unavailable.
- **Closeout:** final fresh read, coverage gaps, and explicit watcher stop.

Do not paste credentials, user data, long log queries, fragile operational recipes, or machine-specific paths into AGENTS.md. Point to the maintained skill, wrapper, or runbook.

## Watcher lifecycle

- Use exactly one watcher per owning task. Reuse it for the full task; do not overlap watchers.
- The watcher is session-local. Do not create a recurring automation, daemon, successor chain, or independent goal.
- Use bounded reads and waits so the main agent remains responsive.
- Preserve a baseline and report only material changes. Silence on unchanged evidence is correct.
- Empty output is `unknown` until producer reachability, collector health, time range, and expected signal are proven.
- The watcher never gains implementation, browser, service-control, deployment, or external-write authority.
- Stop the watcher at final handoff or when its owning task ends. Report the last successful observation time and any coverage loss.

When sub-agents are unavailable, the main agent performs the same scoped reads at the start, after relevant runtime actions, and before handoff. It must label this as bounded checking, not continuous observation.
