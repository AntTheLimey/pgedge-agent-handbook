# Agent Skills Repository

Knowledge-only agent skills from pgEdge, shipped as the
`pgedge-postgres` plugin. `AGENTS.md` is a symlink to this file.

## Read First

- [Authoring Skills](docs/authoring.md) before writing or changing a
  skill.
- [Releasing](RELEASING.md) before touching a version, a manifest, a
  marketplace file or a workflow.

## Rules

- Branch from `main` and open a pull request against `main`. Never
  target `release`. Only the release workflow moves it.
- Never change a version or a marketplace `ref` outside a release pull
  request. `make test` holds all five copies to one value.
- Skills stay knowledge-only: no shell code blocks, no install steps,
  no links to install scripts or raw files. `make test` enforces it.
- Each skill is self-contained. No skill reads another skill's files.
- Every factual claim has a source. Claims nobody could confirm go in
  the pull request description, never in the skill.
- Record each user-visible change in `CHANGELOG.md` under the next
  version, in one or two lines written for the user.

## Commands

| Command | Runs |
| --- | --- |
| `make test` | The checker's tests, the real-repo check and the workflow guards |
| `make lint` | The repository checker, then markdownlint on every Markdown file |
| `make check` | The repository checker alone |
| `make sections` | Regenerate each skill's rule index from its rules |

Run `make test` and `make lint` before every commit. Never trim their
output.
