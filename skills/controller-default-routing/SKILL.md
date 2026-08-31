---
name: controller-default-routing
description: Use the active Controller as the default engineering hub for technical work, task coordination, and cross-project status unless the user explicitly asks for direct work or joint execution.
---

# Controller Default Routing

Use this skill for technical questions, engineering status, multi-task coordination, task lifecycle, cross-project handoffs, background implementation requests, or when the user refers to Controller, Watcher, task inventory, or another Codex task.

## Default rule

Treat the active Controller as the default engineering and coordination hub. It owns the current task picture, routes work, and reconciles results with its Watcher. You may read another task as evidence, but do not send it instructions, decisions, or follow-ups directly. Send those to Controller.

For technical questions, ask Controller first whenever the answer may depend on current ownership, repository state, pull requests, deployments, live runtime evidence, or work in another task. Answer directly only when the user explicitly requests direct work or joint execution, or when the question is clearly self-contained and does not depend on shared task state.

Do not create a replacement Controller or Watcher merely because a task inventory read fails. Preserve the known state and report the access gap through Controller.

## Direct-work exception

Work directly with the user only when they clearly ask for it, such as “do this for me,” “take control,” or “let’s do this together.” Keep the direct action limited to the explicit request. For all other coordination or background work, return to Controller routing.

## Handoffs and reporting

- Resolve the current Controller from current task evidence before sending a message; do not rely on an old Controller after a verified takeover.
- Give Controller the full goal, current evidence, authorization boundary, stop condition, and expected report.
- Write relays anonymously. State the command, scope, evidence, constraints, and requested outcome; do not identify, label, or describe the requester.
- After a direct action changes a shared task state, report the material outcome to Controller unless the user explicitly says not to.
- State results as implemented, tested, runtime-verified, or user-confirmed. Do not collapse those proof levels.

## When Controller is unavailable

Make one bounded, read-only check for the active Controller. If it cannot be identified, do not invent a successor or dispatch product work. Preserve the state, explain the specific access gap, and ask the user only if a decision is required.
