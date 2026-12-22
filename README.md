# pgEdge Agent Handbook

[![CI](https://github.com/AntTheLimey/pgedge-agent-handbook/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/AntTheLimey/pgedge-agent-handbook/actions/workflows/ci.yml)

Agent skills from pgEdge that teach a coding agent to write Postgres
that holds on a single node and on a pgEdge multi-master cluster. The
skills follow the [Agent Skills](https://agentskills.io/) format and
work with Claude Code, Codex, Cursor and other agents that read it.

The skills are knowledge-only. They run no commands, install nothing
and fetch nothing at run time.

## What the Skills Change

A coding agent already writes sound general Postgres. On those
questions it scores as well without the skills as with them. It goes
wrong on how pgEdge and Spock behave, which it has no way to know. These
requests come from the [eval suite](evals/RESULTS.md). Each score is
the share of the request's checks an answer passed, over three runs:

| Request | What the skill adds | Claude Sonnet 5.5 | Codex, GPT-6.1 |
| --- | --- | --- | --- |
| A Spock node died. Bring it back from last night's backup. | Remove the lost node from the cluster and add a fresh one. A restored copy starts with a Spock catalog that is no longer valid. | 0.33 → 1.00 | 0.56 → 1.00 |
| Is a deferrable unique key safe on the cluster? | No. Spock writes a replicated duplicate with no error and no `spock.exception_log` row. Make the key non-deferrable. | 0.50 → 1.00 | 0.33 → 0.67 |
| What expiry does a semantic cache entry get with a `NULL` TTL? | One hour, not forever: `pg_semantic_cache` treats `NULL` as 3600 seconds. | 0.00 → 1.00 | 0.50 → 1.00 |

Each score pair is without the skills, then with them.

## Skills

The `pgedge-postgres` plugin holds these skills:

| Skill | Covers |
| --- | --- |
| `pgedge-postgres-best-practices` | Schema, keys, live schema changes, locking, upserts, queues and security, limited to rules with a concrete failure mode and each marked for whether it holds on a multi-master cluster. |
| `pgedge-multi-master` | Designing for and running Spock multi-master replication: IDs, conflicts, DDL replication and monitoring. Reviews whether a schema or migration is ready for a cluster. |
| `pgedge-postgres-ai` | Vector search with pgvector, embedding pipelines, RAG table design and semantic caching. |
| `pgedge-agent-database-access` | Giving an AI agent safe access to a database: roles, read-only sessions, timeouts and audit. |
| `pgedge-postgres-migration` | Moving an existing database to pgEdge and preparing a schema for multi-master. |
| `pgedge-postgres-operations` | High availability, backups, upgrades and audit logging for self-managed Postgres. |

## Installing the Skills

Install every skill for your user with the `skills` installer:

```text
npx skills add AntTheLimey/pgedge-agent-handbook --global
```

Install one skill by name:

```text
npx skills add AntTheLimey/pgedge-agent-handbook --skill pgedge-multi-master
```

Pin a release by naming its tag:

```text
npx skills add 'AntTheLimey/pgedge-agent-handbook#v0.1.0' --global
```

In Claude Code, add the marketplace and install the plugin:

```text
/plugin marketplace add AntTheLimey/pgedge-agent-handbook
/plugin install pgedge-postgres@pgedge-agent-handbook
```

Every route installs released skills only. See
[Releasing](RELEASING.md) for how a release reaches each route.

## Contributing

Read [Authoring Skills](docs/authoring.md) before you write or change a
skill. Target `main` with every pull request, and run `make test` and
`make lint` first.

## License

The skills are released under the [PostgreSQL License](LICENSE.md).
