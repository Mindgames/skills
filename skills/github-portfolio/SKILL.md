---
name: github-portfolio
description: Reconcile GitHub issues against pull requests, classify agent-ready work, plan milestones and cycles, and process explicitly authorized issue queues across repositories. Use for multi-issue, milestone, project-board, reconciliation, or portfolio operations. Use github-issue for authoring one issue and github-delivery for one repository change.
---

# GitHub Portfolio

## Select the mode

Load only the reference for the requested portfolio operation:

- Reconcile issues with merged PR evidence: [issue-pr-reconcile-mode.md](references/issue-pr-reconcile-mode.md)
- Classify issues for autonomous execution: [agent-label-mode.md](references/agent-label-mode.md)
- Plan or operate milestones and cycles: [milestone-cycle-mode.md](references/milestone-cycle-mode.md)
- Process an explicitly authorized Agent issue queue: [agent-issue-sweep-mode.md](references/agent-issue-sweep-mode.md)

The bundled scripts preserve the deterministic discovery and classification
paths from the retired specialist entrypoints. Read their matching reference
before running them.

## Core contract

1. Establish exact repository, issue, PR, milestone, board, and authentication
   access required for the requested scope.
2. Default to read-only reconciliation. Labels, comments, milestones, board
   changes, closures, and issue execution each require authority.
3. Use current GitHub state as evidence; cached planning documents do not
   override it.
4. Keep one-issue authoring in `$github-issue` and one-repository delivery in
   `$github-delivery`.
5. Preserve ambiguous items and surface the missing decision instead of
   manufacturing certainty.
6. Report exact mutations, unchanged items, blockers, and remaining gates.
