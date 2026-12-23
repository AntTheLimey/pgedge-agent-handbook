# Authoring Skills

This guide sets the shape, writing rules and gates for every skill in
this repository. The skills are knowledge-only: they teach an agent how
to write good Postgres, and they never run, install or fetch anything.

## Layout

Each skill is one self-contained folder, because `npx skills` copies
only the skill folder and nothing beside it:

```text
plugins/pgedge-postgres/skills/<skill-name>/
    SKILL.md                (rule index generated inside)
    references/
        <prefix>-<rule-slug>.md
    SOURCES.md
```

- No skill reads a file in another skill. Repeat a short fact instead.
- `SKILL.md` routes, and the rules hold the detail. Keep `SKILL.md`
  under 6 KB, not counting its generated rule index. Keep every
  reference file under 25 KB.
- Keep a fact inline in `SKILL.md` only when nearly every use needs it
  and it is under 500 bytes. Each extra file read costs the agent
  tokens.

## SKILL.md

The frontmatter holds these fields and no others:

```yaml
---
name: <skill-name>
description: "<one line, at most 1024 characters>"
license: PostgreSQL
metadata:
  author: pgEdge
---
```

- `name` matches the folder name, lowercase and hyphenated.
- No `version` field. The plugin manifests carry the only version.
- Wrap the description in double quotes. Unquoted, a colon or `#` next
  to a space in it is invalid YAML, and the `skills` installer skips
  the whole skill. `make check` rejects it.
- The description decides when an agent loads the skill. Write it as a
  trigger list: "Use when ..." with the concrete tasks, objects and
  symptoms that should load it, then "Not for ... (use `<skill>`)".
- Lead with the problem in the words a developer would use, then the
  terms of art. A request says "insert it if missing, otherwise update
  it", not "upsert", and an agent matches the request to the
  description. Name SQL objects, extensions and error symptoms an agent
  would see after that.

The body opens with one sentence on what the skill covers. Then:

1. When to apply: a short list of tasks.
2. The topology legend (see below), in the same words in every skill.
3. How to use: find the task's rules in the index and read only those
   files. Name a whole category only for a task that needs all of it,
   such as every `ddl-` rule for a schema change on a cluster.
4. `## Rules`: the generated rule index (see Rule Index below).

A skill may add a workflow section for a job, such as reviewing a
schema. A workflow names the rules it checks and the shape of the
answer: a table with named columns, what was checked and found clean,
and what the input cannot show. Each check must say what the rule
says, so a correct schema is not reported as a problem.

## Rule Files

Each rule file covers one rule. Its frontmatter:

```yaml
---
title: <imperative title, such as "Index Foreign Key Columns">
consequence: breaks | degrades | hygiene
topology: any | single-node-only | distributed-caution
---
```

The body follows this order:

1. `## <title>`, then the problem and why it matters, in one or two
   lines.
2. `**Avoid:** <what is wrong>` and a SQL block.
3. `**Use:** <what fixes it>` and a SQL block.
4. Any context, edge case or trade-off the reader acts on.
5. `**On a multi-master cluster:**` and a paragraph, whenever the
   topology is not `any`.
6. `Reference:` with one link: the documentation page an agent should
   read when the rule is not enough.

Each rule teaches one transformation, from the bad pattern to the good
one. Show exact SQL. Use meaningful table and column names, such as
`orders.customer_id`, never `t1.col1`. Include the `CREATE TABLE` a
reader needs to follow the example.

### Consequence

Every rule declares what happens when an agent ignores it:

| Value | Meaning |
| --- | --- |
| `breaks` | Errors, wrong or lost data, a security gap, or a stalled cluster. |
| `degrades` | It works, but slower, larger or holding locks longer. |
| `hygiene` | Harder to maintain, diagnose or audit. |

### Rule Index

The index sits in `SKILL.md` between the `rule-index` markers, so an
agent sees every rule title without opening a second file. Its `###`
headings, such as ``### Conflicts (`conflict-`)``, set the categories
and their order; `scripts/gen_sections.py` fills in one line per rule
from its frontmatter. To add a category, add its heading between the
markers; anything else written between the markers is replaced. Run
`make sections` after adding, renaming or retitling a rule. `make test`
fails when an index is stale.

### Topology

Every rule declares one topology value:

| Value | Meaning |
| --- | --- |
| `any` | The rule holds on a single node and on a multi-master cluster. |
| `single-node-only` | The rule is correct on one node and wrong on a multi-master cluster. The multi-master paragraph gives the replacement. |
| `distributed-caution` | The rule holds on a cluster with an extra condition, which the multi-master paragraph states. |

### Figures

Quote a figure only when a script in `bench/` produces it, and name the
PostgreSQL version and row count beside it. Without a script, describe
the gain in words ("avoids a sequential scan on every lookup"). Never
copy an EXPLAIN cost or a speed-up figure from another source.

## Knowledge-Only Rules

The skills.sh audits flag a skill that runs or installs software, or
that follows instructions fetched at run time. `make test` enforces
these rules:

- No shell code blocks. Use `sql`, `text`, `ini` (for
  `postgresql.conf`), `yaml`, `json`, `python`, `typescript` or `go`.
- No install steps: no `curl`, `wget`, `npx`, `pip install`,
  `brew install`, `go install` or package-manager commands.
- No link to an install script, an `INSTALL.md` or a raw file. Link
  only to documentation pages.
- When a rule depends on a setting, name the setting and its value.
  Do not tell the agent to change a server it has not been asked to
  change.
- An extension is named as a requirement ("needs the `vector`
  extension"), with `CREATE EXTENSION` in SQL where the rule needs it.

## Facts and Sources

Spock claims target Spock 6, checked against the `v6.0.0-beta.2` tag.
Spock links point at that tag, not at `main`.

- Every claim about Spock, Snowflake, LOLOR, pgvector or another
  extension comes from that project's own documentation or source. List
  every source a rule used under its filename in the skill's
  `SOURCES.md`. `SKILL.md` never links to that file, so an agent never
  loads it.
- Every PostgreSQL claim names the version it applies to when versions
  differ, such as a function added in PostgreSQL 18.
- A claim with no source stays out. List a claim you could not confirm
  in the pull request description for a reviewer, not in the skill.
- Never copy 15 or more consecutive words from any source. Write the
  rule in your own words.

## Writing

The reader is an agent. Write for correct action at the lowest token
cost, not for a human reading the page end to end. The `pgedge-compactor`
skill's rules apply to every file.

Keep, because they decide what the agent does:

- One instruction per sentence or bullet, with its condition first. An
  agent often acts on only half of a compound instruction.
- The same term for the same thing every time.
- Every example, threshold, version number, setting name and function
  name, exactly. Examples are the most valuable bytes in a rule.
- The reason, when it changes what the agent does.
- Pointers to another skill by name, such as "use the
  pgedge-multi-master skill".

Cut, because they cost tokens and change nothing:

- Introductions, transitions and restatements.
- Prose for parallel items. Use a table.
- Full sentences where a directive or fragment carries the same meaning.

Product rules:

- Never name a competitor or another vendor's product. Name the
  open-source tools a reader uses, such as psql or pg_dump.
- Write "pgEdge Starfleet", never "Starfleet" alone. Keep pgEdge
  Starfleet and pgEdge Enterprise Postgres in separate paragraphs. A
  pgEdge Starfleet note never mentions on-premises, Kubernetes or VM
  deployment.
- Make a product-specific claim only when product documentation
  supports it. Otherwise keep the rule product-neutral.
- Banned words, which `make test` rejects: leverage, utilize, ensure,
  synergy, best-in-class, paradigm shift, load-bearing.

## Gates

Run these before you hand back a draft:

- `make test` and `make lint` in the repository root.
- The `pgedge-compactor` skill on every skill you changed, before the
  pull request. Review its diff, because it never touches frontmatter,
  examples or thresholds but can drop a nuance in prose.
