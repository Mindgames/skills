### Shell

- Declare the intended shell. Do not use Bash syntax under `/bin/sh`.
- For standalone Bash scripts, use strict mode only when its failure semantics fit the script. Do not add `set -euo pipefail` blindly to sourced libraries or scripts that intentionally inspect failures.
- Quote expansions, use arrays for argument lists, and avoid `eval`.
- Validate destructive targets before mutation. Do not rely on unresolved globs or broad environment variables.
- Use `trap` for owned temporary resources and cleanup.
- Parse machine-readable output instead of human-formatted command output when available.
- Run the repository's ShellCheck and formatting commands when configured.
