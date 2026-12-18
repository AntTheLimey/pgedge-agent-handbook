# pgEdge Agent Handbook

[![CI](https://github.com/AntTheLimey/pgedge-agent-handbook/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/AntTheLimey/pgedge-agent-handbook/actions/workflows/ci.yml)

Agent skills from pgEdge that teach a coding agent to write Postgres
that holds on a single node and on a pgEdge multi-master cluster. The
skills follow the [Agent Skills](https://agentskills.io/) format and
work with Claude Code, Codex, Cursor and other agents that read it.

The skills are knowledge-only. They run no commands, install nothing
and fetch nothing at run time.

## Skills

The `pgedge-postgres` plugin holds these skills:

| Skill | Covers |
| --- | --- |
| `pgedge-postgres-best-practices` | Schema, keys, live schema changes, locking, upserts, queues and security, limited to rules with a concrete failure mode and each marked for whether it holds on a multi-master cluster. |
| `pgedge-multi-master` | Designing for and running Spock multi-master replication: IDs, conflicts, DDL replication and monitoring. |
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
