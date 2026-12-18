# Contributing to pgedge-agent-handbook

Thank you for your interest in improving these skills. They are
knowledge-only: Markdown rules an agent reads, with no code to run.

## Getting Started

1. Fork the repository.
2. Create a branch from `main`, such as `feat/new-rule` or
   `fix/wrong-claim`.
3. Read [Authoring Skills](docs/authoring.md) before writing a rule.
4. Run `make test` and `make lint`.
5. Open a pull request against `main`, never `release`.

## Pull Request Guidelines

- One logical change per pull request.
- Use a conventional commit title (`feat:`, `fix:`, `docs:`,
  `chore:`).
- Every factual claim needs a source. A claim nobody can confirm goes
  in the pull request description, not in the skill.
- Add a user-facing line to `CHANGELOG.md` under the next version.
- Do not change a version or a marketplace `ref`. Releases do that; see
  [Releasing](RELEASING.md).

## Reporting Issues

- Use the [wrong or harmful rule template](.github/ISSUE_TEMPLATE/bug_report.md)
  for a rule that is incorrect.
- Use the [missing rule template](.github/ISSUE_TEMPLATE/feature_request.md)
  for a gap.
- Report a security vulnerability as [SECURITY.md](SECURITY.md)
  describes, not in a public issue.

## License

By contributing, you agree that your contributions will be licensed
under the [PostgreSQL License](LICENSE.md).
