---
name: github-pull-request
description: Compatibility entrypoint for explicit $github-pull-request invocations. Create or reuse a pull request through github-delivery pull-request mode. Do not invoke implicitly or use for review resolution, CI stabilization, or merge.
---

# GitHub Pull Request

Preserve the previous explicit skill name without duplicating its workflow.

1. Read and follow [GitHub Delivery](../github-delivery/SKILL.md).
2. Load its [pull-request mode](../github-delivery/references/pull-request-mode.md).
3. Treat this invocation as authority to create or reuse the pull request only.
4. Stop after verifying and reporting the pull request. Do not resolve reviews,
   stabilize CI, or merge unless the user separately authorizes that boundary.
