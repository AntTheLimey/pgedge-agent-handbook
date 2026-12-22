# Changelog

Each release lists what changed for someone using the skills. The pull
request holds the detail.

## [Unreleased]

### Added

- `pgedge-multi-master` reviews a schema or migration for a Spock
  cluster and reports each problem with the rule that fixes it.

### Changed

- Each skill lists its rules in `SKILL.md`, so an agent opens only the
  rules it needs instead of an index file first.
- The best-practices, AI and multi-master skills load on requests
  phrased in everyday words, such as "insert it if missing".

## [0.1.0] 2026-12-18

### Added

- First drafts of six skills: `pgedge-postgres-best-practices`,
  `pgedge-multi-master`, `pgedge-postgres-ai`,
  `pgedge-agent-database-access`, `pgedge-postgres-migration` and
  `pgedge-postgres-operations`.
- Spock rules target Spock 6.0.0-beta.2.
