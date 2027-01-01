# Working in llms

Read [Contributing](CONTRIBUTING.md) for setup and checks. Use the smallest
check that exercises a change, then run `task check` before delivery.

- Test installers in temporary homes. Preserve user settings, permissions,
  backup recovery and launcher paths in existing installations.
- Use `skills:install` to reproduce pinned external skills. Only use
  `skills:update` when changing those pins is part of the request.
- Keep workflows in `skills/` and examples in [the guide](docs/skill-workflows.md).
  Use the [benchmark guide](bench/README.md) to check behavior and selection.
- Keep [repository starters](templates/repositories/README.md) independently
  copyable. Run their own checks when changing them.
- Use public examples. Keep private project details, credentials, machine
  paths and raw session transcripts out of commits.
