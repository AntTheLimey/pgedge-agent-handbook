---
title: Restore in Passes, Extensions First
consequence: breaks
topology: any
---

## Restore in Passes, Extensions First

A dump limited to one schema with `pg_dump --schema` contains no `CREATE
EXTENSION` for the extensions that schema uses, so the first table with
an extension type fails to load. A one-pass restore also hides failures:
by default, `pg_restore` continues past errors and reports only a count
at the end.

**Avoid:** restoring a schema whose extension type does not exist yet

```sql
-- Statement from the dump's pre-data section, on a target without vector
CREATE TABLE public.documents (
    document_id bigint PRIMARY KEY,
    embedding   public.vector(1536)
);
-- ERROR:  type "public.vector" does not exist
```

**Use:** creating each extension first, in the schema the dump names

```sql
-- Before the pre-data pass, as a role that may install the extension
CREATE EXTENSION IF NOT EXISTS vector WITH SCHEMA public;
```

Load the dump in three passes, with `pg_restore --section`:

1. `pre-data`: tables, types, functions and other definitions.
2. `data`: table rows, sequence values and large objects.
3. `post-data`: indexes, triggers, rules and most constraints.

Check exact row counts after the `data` pass and before `post-data`. See
`verify-exact-row-counts`. A missing table is cheaper to reload before
its indexes and foreign keys exist.

Choose one way to stop on the first error:

- Add `--single-transaction`, which also implies `--exit-on-error`.
  This option cannot run with `--jobs`.
- Add `--jobs` for a parallel restore with `--exit-on-error`. Parallel
  restore needs the custom or directory format, and it cannot read
  from a pipe.

A dump of the `public` schema contains `CREATE SCHEMA public`, which the
target already has. Under `--single-transaction`, that first statement
stops the whole restore. To skip it:

1. Write the archive's table of contents with `pg_restore --list`.
2. Comment out the entries for the `public` schema and its comment,
   with a leading `;`.
3. Restore with `pg_restore --use-list`.

A dump sets `statement_timeout` to zero for the restore session, so an
index build that completes under `pg_restore` can still time out
elsewhere. Through psql or a migration tool, the same statement runs
under the target's default `statement_timeout`.

On pgEdge Starfleet Managed, install the extensions that only `admin`
can install, such as `vector`, as `admin` first. Then install the rest,
load the schema and load the data as `app`.

Reference: [Postgres: pg_restore](https://www.postgresql.org/docs/current/app-pgrestore.html)
