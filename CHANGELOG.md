# Changelog

Each release lists what changed for someone using the skills. The pull
request holds the detail.

## [0.2.1] 2026-12-23

### Fixed

- `npx skills add` installs all six skills. It skipped
  `pgedge-multi-master`, `pgedge-postgres-ai` and
  `pgedge-postgres-operations`, whose descriptions were invalid YAML,
  and installing one of them by name failed.

## [0.2.0] 2026-12-23

### Added

- `pgedge-multi-master` reviews a schema or migration for a Spock
  cluster. Ask whether a schema is cluster-ready, and the agent checks
  it against 14 known failure modes. It answers with a table of each
  problem, the rule behind it and the fix, then lists what it found
  clean and what the SQL alone cannot show.

### Changed

- Each skill lists its rules in `SKILL.md`, with the consequence and
  topology of each rule. An agent opens only the rules it needs,
  without reading an index file first.
- The best-practices, AI and multi-master skills load on requests that
  describe the problem rather than name the feature, such as "saving a
  row that may already exist", "writes go to more than one Postgres
  node or region" or "a vector query with a WHERE filter that returns
  fewer rows than its LIMIT".
- `pgedge-postgres-best-practices` loads for SQL in a Postgres project
  when the request does not name the database.

### Removed

- `references/_sections.md` in each skill. The rule index in
  `SKILL.md` replaces it. Update any link that pointed at it.

## [0.1.0] 2026-12-18

### Added

- First drafts of six skills: `pgedge-postgres-best-practices`,
  `pgedge-multi-master`, `pgedge-postgres-ai`,
  `pgedge-agent-database-access`, `pgedge-postgres-migration` and
  `pgedge-postgres-operations`.
- Spock rules target Spock 6.0.0-beta.2.
