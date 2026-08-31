---
name: browser-harness
description: "Control Chrome/CDP with the installed Browser Use browser-harness. Use when the user explicitly requests browser-harness or direct real-Chrome automation, screenshots, scraping, forms, visible testing, or remote Browser Use cloud browsers."
---

# Browser Harness

Use this skill when Codex needs direct browser control through the locally installed `browser-harness` command.

This local skill is a stable wrapper around the checkout at:

`/Users/mathiasasberg/Projects/external/browser-harness`

Read the upstream instructions from that checkout when doing real browser work:

- `/Users/mathiasasberg/Projects/external/browser-harness/SKILL.md`
- `/Users/mathiasasberg/Projects/external/browser-harness/install.md` for setup/bootstrap problems
- `/Users/mathiasasberg/Projects/external/browser-harness/helpers.py` before writing non-trivial harness code

## Quick Check

Before assuming setup is broken, run:

```bash
command -v browser-harness
browser-harness <<'PY'
print("browser-harness ready")
PY
```

The expected command path on this machine is:

`/Users/mathiasasberg/.local/bin/browser-harness`

## Basic Use

Run harness snippets from any directory:

```bash
browser-harness <<'PY'
new_tab("https://example.com")
wait_for_load()
print(page_info())
PY
```

Prefer `new_tab(url)` for first navigation. Do not use `goto(url)` as the first action unless the user explicitly wants the current active tab replaced.

## Discovery Rules

1. Search the upstream checkout before inventing site-specific logic:

```bash
cd /Users/mathiasasberg/Projects/external/browser-harness
rg --files domain-skills interaction-skills
rg -n "target-site-or-mechanic" domain-skills interaction-skills
```

2. Read the relevant `interaction-skills/*.md` file only when that mechanic matters.
3. Read the relevant `domain-skills/<site>/*.md` file only when working on that site.
4. Keep secrets, cookies, tokens, and user-specific state out of any domain skill notes.

## Local Install Shape

The installed Codex skill lives at:

`/Users/mathiasasberg/.codex/skills/browser-harness`

The runtime repo lives at:

`/Users/mathiasasberg/Projects/external/browser-harness`

If the skill disappears from future sessions, check this local wrapper first instead of reinstalling blindly.
