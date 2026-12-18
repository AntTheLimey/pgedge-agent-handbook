# Releasing

Users never install from `main`. Every install route reads either the
`release` branch or a release tag, and only a release moves either.

## Branches and Tags

The repository keeps two long-lived branches:

| Branch | Purpose | Who moves it |
| --- | --- | --- |
| `main` | Development. Every pull request targets it. | Merged pull requests |
| `release` | The GitHub default branch. Holds the newest release. | The release workflow, by fast-forward only |

Each release is a tag, `vX.Y.Z`, on a commit of `main`.

## What Each Install Route Reads

| Route | Reads |
| --- | --- |
| `npx skills add AntTheLimey/pgedge-agent-handbook`, and the skills.sh listing | The default branch, `release` |
| `npx skills add 'AntTheLimey/pgedge-agent-handbook#vX.Y.Z'` | That tag |
| Claude Code marketplace (`.claude-plugin/marketplace.json`) | The catalog from `release`, and the plugin from the tag its `ref` names |
| Codex marketplace (`.agents/plugins/marketplace.json`) | The catalog from `release`, and the plugin from the tag its `ref` names |
| Cursor (`.cursor-plugin/plugin.json`) | The default branch, `release` |
| The Claude and OpenAI directories | The commit pinned in their own catalog at submission |

A push to `main` changes none of these.

## Versions

The plugin version lives in seven places. `make check` fails unless
all seven agree:

- `plugins/pgedge-postgres/.claude-plugin/plugin.json` `version`
- `plugins/pgedge-postgres/.codex-plugin/plugin.json` `version`
- `.cursor-plugin/plugin.json` `version`
- `.claude-plugin/marketplace.json` `ref`, as `vX.Y.Z`
- `.agents/plugins/marketplace.json` `ref`, as `vX.Y.Z`
- the install pins in `README.md`, as `#vX.Y.Z`
- `pyproject.toml` `[project]` `version`

Skills carry no version of their own.

## Cutting a Release

1. Open a pull request against `main` that sets the new version in all
   seven places and moves the `CHANGELOG.md` entries under
   `## [X.Y.Z]`.
2. Merge it after review.
3. Tag the merge commit `vX.Y.Z` and push the tag.

The release workflow then:

1. Checks the tag against the manifests, the pins and the changelog.
2. Checks that the tagged commit is on `main`.
3. Fast-forwards `release` to the tag. A release that is not a
   fast-forward fails, so `release` never rewrites history.
4. Creates the GitHub release with the changelog section as notes.

## Setting Up the GitHub Repository

Do these once, when the repository is created:

1. Push `main` and `release`.
2. Set `release` as the default branch.
3. Add a ruleset on `release` that blocks direct pushes and force
   pushes, with a bypass for the release workflow only.
4. Add a ruleset on `main` that requires a pull request and passing CI.
5. Add a ruleset on tags `v*` that blocks deletion and updates.

A pull request opened from the GitHub interface targets the default
branch, `release`, unless the author changes it. Change the base to
`main`. The CI workflow fails a pull request whose base is `release`.
