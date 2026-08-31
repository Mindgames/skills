### Ruby

- Use Bundler and repository Rake or script wrappers. Preserve the configured Ruby version and formatter, linter, and type-signature system.
- Prefer keyword arguments for option-rich calls and explicit value objects or symbols for closed states.
- Keep metaprogramming narrow and justified by a stable framework boundary. Do not use dynamic dispatch to hide ordinary control flow or ownership.
- Avoid mutable global and class state. Give background jobs, callbacks, and subscriptions an explicit lifecycle owner.
- Rescue the narrowest expected exception and preserve causes. Do not use `rescue StandardError` as routine control flow.
- Keep persistence callbacks thin. Place policy and transitions in an owned service or domain object.
- Control time and background jobs deterministically in the repository's RSpec or Minitest harness.
