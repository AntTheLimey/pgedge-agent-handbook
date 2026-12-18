# Sources

Every source each rule was checked against. SKILL.md never loads
this file.

## conn-prepared-statements

- [Postgres docs: PREPARE](https://www.postgresql.org/docs/current/sql-prepare.html)
- [PgBouncer docs: max_prepared_statements](https://www.pgbouncer.org/config.html#max_prepared_statements)

## data-upsert

- [Postgres docs: INSERT, ON CONFLICT clause](https://www.postgresql.org/docs/current/sql-insert.html#SQL-ON-CONFLICT)
- [Spock docs: Conflict types, insert_exists](https://github.com/pgEdge/spock/blob/v6.0.0-beta.2/docs/conflict_types.md)
- [Spock docs: Conflicts and Delta-Apply columns](https://github.com/pgEdge/spock/blob/v6.0.0-beta.2/docs/conflicts.md)

## ddl-add-column-default

- [Postgres docs: ALTER TABLE, ADD COLUMN](https://www.postgresql.org/docs/current/sql-altertable.html)
- [Postgres 11 release notes](https://www.postgresql.org/docs/release/11.0/)
- [Spock docs: spock.replicate_ddl](https://github.com/pgEdge/spock/blob/v6.0.0-beta.2/docs/spock_functions/functions/spock_replicate_ddl.md)
- [Spock source: AutoDDL queues the statement text](https://github.com/pgEdge/spock/blob/v6.0.0-beta.2/src/spock_functions.c)

## ddl-constraints-not-valid

- [Postgres docs: ALTER TABLE](https://www.postgresql.org/docs/current/sql-altertable.html)
- [Postgres 18 release notes](https://www.postgresql.org/docs/release/18.0/)

## ddl-create-index-concurrently

- [Postgres docs: CREATE INDEX, building indexes concurrently](https://www.postgresql.org/docs/current/sql-createindex.html#SQL-CREATEINDEX-CONCURRENTLY)
- [Spock docs: Automatic DDL replication](https://github.com/pgEdge/spock/blob/v6.0.0-beta.2/docs/managing/spock_autoddl.md)
- [Spock source: AutoDDL statement filter](https://github.com/pgEdge/spock/blob/v6.0.0-beta.2/src/spock_functions.c)

## ddl-lock-timeout

- [Postgres docs: Client Connection Defaults, lock_timeout](https://www.postgresql.org/docs/current/runtime-config-client.html#GUC-LOCK-TIMEOUT)
- [Postgres docs: Explicit Locking](https://www.postgresql.org/docs/current/explicit-locking.html)
- [Postgres docs: SET](https://www.postgresql.org/docs/current/sql-set.html)

## ddl-replicate-schema-changes

- [Spock docs: Automatic DDL replication](https://github.com/pgEdge/spock/blob/v6.0.0-beta.2/docs/managing/spock_autoddl.md)
- [Spock docs: spock.replicate_ddl](https://github.com/pgEdge/spock/blob/v6.0.0-beta.2/docs/spock_functions/functions/spock_replicate_ddl.md)
- [Spock docs: Limitations, replication queue flush and DDL](https://github.com/pgEdge/spock/blob/v6.0.0-beta.2/docs/limitations.md)
- [Spock docs: Configuring, spock.exception_behaviour](https://github.com/pgEdge/spock/blob/v6.0.0-beta.2/docs/configuring.md)
- [Spock source: AutoDDL statement filter](https://github.com/pgEdge/spock/blob/v6.0.0-beta.2/src/spock_functions.c)
- [Spock source: AutoDDL replication-set routing](https://github.com/pgEdge/spock/blob/v6.0.0-beta.2/src/spock_autoddl.c)

## dist-cluster-schema-checklist

- [Spock docs: Limitations, large objects](https://github.com/pgEdge/spock/blob/v6.0.0-beta.2/docs/limitations.md)
- [Spock source: reserved objects, lolor is node-local](https://github.com/pgEdge/spock/blob/v6.0.0-beta.2/sql/spock--6.0.0.sql)
- [LOLOR docs: Installing and configuring](https://github.com/pgEdge/lolor/blob/main/docs/install_configure.md)
- [LOLOR docs: Overview and migration](https://github.com/pgEdge/lolor/blob/main/docs/index.md)
- [Postgres docs: Large Objects](https://www.postgresql.org/docs/current/largeobjects.html)
- [Spock docs: Limitations, unique constraints must not be deferrable](https://github.com/pgEdge/spock/blob/v6.0.0-beta.2/docs/limitations.md)
- [Spock source: usable conflict indexes](https://github.com/pgEdge/spock/blob/v6.0.0-beta.2/src/spock_common.c)
- [Spock source: replica identity check for replication sets](https://github.com/pgEdge/spock/blob/v6.0.0-beta.2/src/spock_repset.c)
- [Postgres docs: ALTER TABLE](https://www.postgresql.org/docs/current/sql-altertable.html)
- [Spock docs: Limitations, UNLOGGED and TEMPORARY tables](https://github.com/pgEdge/spock/blob/v6.0.0-beta.2/docs/limitations.md)
- [Spock docs: Automatic DDL replication](https://github.com/pgEdge/spock/blob/v6.0.0-beta.2/docs/managing/spock_autoddl.md)
- [Spock source: AutoDDL replication-set routing](https://github.com/pgEdge/spock/blob/v6.0.0-beta.2/src/spock_autoddl.c)
- [Postgres docs: CREATE TABLE, UNLOGGED](https://www.postgresql.org/docs/current/sql-createtable.html#SQL-CREATETABLE-UNLOGGED)
- [Spock docs: Limitations, primary key or replica identity](https://github.com/pgEdge/spock/blob/v6.0.0-beta.2/docs/limitations.md)
- [Spock source: AutoDDL statement filter](https://github.com/pgEdge/spock/blob/v6.0.0-beta.2/src/spock_functions.c)
- [Postgres docs: ALTER TABLE, ADD table_constraint_using_index](https://www.postgresql.org/docs/current/sql-altertable.html)
- [Spock docs: Limitations](https://github.com/pgEdge/spock/blob/v6.0.0-beta.2/docs/limitations.md)
- [Spock docs: Conflict types](https://github.com/pgEdge/spock/blob/v6.0.0-beta.2/docs/conflict_types.md)
- [Spock docs: Configuring, spock.check_all_uc_indexes](https://github.com/pgEdge/spock/blob/v6.0.0-beta.2/docs/configuring.md)
- [Spock source: insert conflict lookup](https://github.com/pgEdge/spock/blob/v6.0.0-beta.2/src/spock_apply_heap.c)

## lock-advisory-locks

- [Postgres docs: Advisory Locks](https://www.postgresql.org/docs/current/explicit-locking.html#ADVISORY-LOCKS)
- [Postgres docs: Advisory Lock Functions](https://www.postgresql.org/docs/current/functions-admin.html#FUNCTIONS-ADVISORY-LOCKS)

## lock-consistent-order

- [Postgres docs: Explicit Locking, deadlocks](https://www.postgresql.org/docs/current/explicit-locking.html#LOCKING-DEADLOCKS)

## lock-skip-locked-queues

- [Postgres docs: SELECT, the locking clause](https://www.postgresql.org/docs/current/sql-select.html#SQL-FOR-UPDATE-SHARE)
- [Spock docs: Conflict types](https://github.com/pgEdge/spock/blob/v6.0.0-beta.2/docs/conflict_types.md)

## schema-constraints

- [Postgres docs: Constraints](https://www.postgresql.org/docs/current/ddl-constraints.html)
- [Spock docs: Limitations, foreign keys and unique constraints](https://github.com/pgEdge/spock/blob/v6.0.0-beta.2/docs/limitations.md)
- [Spock source: insert conflict handling](https://github.com/pgEdge/spock/blob/v6.0.0-beta.2/src/spock_common.c)

## schema-data-types

- [Postgres docs: Character Types](https://www.postgresql.org/docs/current/datatype-character.html)
- [Postgres docs: Numeric Types](https://www.postgresql.org/docs/current/datatype-numeric.html)
- [Postgres docs: Date/Time Types](https://www.postgresql.org/docs/current/datatype-datetime.html)
- [Postgres docs: Monetary Types](https://www.postgresql.org/docs/current/datatype-money.html)
- [Postgres wiki: Do not do this](https://wiki.postgresql.org/wiki/Don%27t_Do_This)

## schema-partitioning

- [Postgres docs: Table Partitioning](https://www.postgresql.org/docs/current/ddl-partitioning.html)
- [Spock docs: Replicating partitioned tables](https://github.com/pgEdge/spock/blob/v6.0.0-beta.2/docs/managing/partition_mgmt.md)
- [Spock docs: Limitations, partitioned tables](https://github.com/pgEdge/spock/blob/v6.0.0-beta.2/docs/limitations.md)
- [Spock source: AutoDDL replication-set routing](https://github.com/pgEdge/spock/blob/v6.0.0-beta.2/src/spock_autoddl.c)
- [Spock source: repset_add_partition and repset_remove_partition](https://github.com/pgEdge/spock/blob/v6.0.0-beta.2/src/spock_functions.c)

## schema-primary-keys

- [Postgres docs: CREATE TABLE, identity columns](https://www.postgresql.org/docs/current/sql-createtable.html)
- [Postgres docs: UUID functions](https://www.postgresql.org/docs/current/functions-uuid.html)
- [Postgres 18 release notes](https://www.postgresql.org/docs/release/18.0/)
- [Spock docs: Snowflake sequences](https://github.com/pgEdge/spock/blob/v6.0.0-beta.2/docs/managing/snowflake.md)
- [Snowflake docs: Converting a sequence](https://github.com/pgEdge/snowflake/blob/main/docs/converting.md)
- [Snowflake docs: Creating a sequence](https://github.com/pgEdge/snowflake/blob/main/docs/creating.md)
- [Spock source: AutoDDL and DDL inside functions](https://github.com/pgEdge/spock/blob/v6.0.0-beta.2/src/spock_autoddl.c)
- [pgEdge Enterprise Postgres release notes](https://docs.pgedge.com/enterprise/pep_rel_notes/)

## security-definer-search-path

- [Postgres docs: CREATE FUNCTION, writing SECURITY DEFINER functions safely](https://www.postgresql.org/docs/current/sql-createfunction.html#SQL-CREATEFUNCTION-SECURITY)

## security-least-privilege

- [Postgres docs: Privileges](https://www.postgresql.org/docs/current/ddl-priv.html)
- [Postgres docs: ALTER DEFAULT PRIVILEGES](https://www.postgresql.org/docs/current/sql-alterdefaultprivileges.html)
- [Postgres docs: Schemas and Privileges](https://www.postgresql.org/docs/current/ddl-schemas.html#DDL-SCHEMAS-PRIV)

## security-rls

- [Postgres docs: Row Security Policies](https://www.postgresql.org/docs/current/ddl-rowsecurity.html)
- [Postgres docs: CREATE POLICY](https://www.postgresql.org/docs/current/sql-createpolicy.html)
- [Postgres docs: Configuration Settings Functions](https://www.postgresql.org/docs/current/functions-admin.html#FUNCTIONS-ADMIN-SET)
- [Spock source: apply worker row writes](https://github.com/pgEdge/spock/blob/v6.0.0-beta.2/src/spock_apply_heap.c)
