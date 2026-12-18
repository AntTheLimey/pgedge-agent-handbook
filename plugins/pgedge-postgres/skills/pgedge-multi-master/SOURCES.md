# Sources

Every source each rule was checked against. SKILL.md never loads
this file.

## conflict-delta-apply-counters

- [Spock conflicts](https://github.com/pgEdge/spock/blob/v6.0.0-beta.2/docs/conflicts.md)
- [Spock limitations](https://github.com/pgEdge/spock/blob/v6.0.0-beta.2/docs/limitations.md)
- [Spock apply source](https://github.com/pgEdge/spock/blob/v6.0.0-beta.2/src/spock_apply_heap.c)

## conflict-row-level-last-update-wins

- [Spock conflict types](https://github.com/pgEdge/spock/blob/v6.0.0-beta.2/docs/conflict_types.md)
- [Spock conflicts](https://github.com/pgEdge/spock/blob/v6.0.0-beta.2/docs/conflicts.md)
- [Spock configuration](https://github.com/pgEdge/spock/blob/v6.0.0-beta.2/docs/configuring.md)
- [Spock apply source](https://github.com/pgEdge/spock/blob/v6.0.0-beta.2/src/spock_apply_heap.c)

## conflict-track-commit-timestamp

- [Spock conflicts](https://github.com/pgEdge/spock/blob/v6.0.0-beta.2/docs/conflicts.md)
- [Spock conflict types](https://github.com/pgEdge/spock/blob/v6.0.0-beta.2/docs/conflict_types.md)
- [Spock configuration](https://github.com/pgEdge/spock/blob/v6.0.0-beta.2/docs/configuring.md)
- [Spock conflict source](https://github.com/pgEdge/spock/blob/v6.0.0-beta.2/src/spock_conflict.c)
- [Postgres replication settings](https://www.postgresql.org/docs/current/runtime-config-replication.html)

## conflict-write-locality

- [Spock conflict types](https://github.com/pgEdge/spock/blob/v6.0.0-beta.2/docs/conflict_types.md)
- [Spock limitations](https://github.com/pgEdge/spock/blob/v6.0.0-beta.2/docs/limitations.md)
- [Spock apply source](https://github.com/pgEdge/spock/blob/v6.0.0-beta.2/src/spock_common.c)
- [Postgres exclusion constraints](https://www.postgresql.org/docs/current/ddl-constraints.html#DDL-CONSTRAINTS-EXCLUSION)

## data-large-objects-lolor

- [Spock limitations](https://github.com/pgEdge/spock/blob/v6.0.0-beta.2/docs/limitations.md)
- [Spock reserved objects](https://github.com/pgEdge/spock/blob/v6.0.0-beta.2/sql/spock--6.0.0.sql)
- [LOLOR overview](https://github.com/pgEdge/lolor/blob/main/docs/index.md)
- [Configuring LOLOR](https://github.com/pgEdge/lolor/blob/main/docs/install_configure.md)
- [Postgres logical replication restrictions](https://www.postgresql.org/docs/current/logical-replication-restrictions.html)

## data-node-local-notify-locks-queues

- [Postgres NOTIFY](https://www.postgresql.org/docs/current/sql-notify.html)
- [Postgres advisory locks](https://www.postgresql.org/docs/current/explicit-locking.html#ADVISORY-LOCKS)
- [Postgres logical replication restrictions](https://www.postgresql.org/docs/current/logical-replication-restrictions.html)
- [Spock conflict types](https://github.com/pgEdge/spock/blob/v6.0.0-beta.2/docs/conflict_types.md)

## data-triggers-replica-role

- [Spock limitations](https://github.com/pgEdge/spock/blob/v6.0.0-beta.2/docs/limitations.md)
- [Postgres ALTER TABLE](https://www.postgresql.org/docs/current/sql-altertable.html)
- [Postgres session_replication_role](https://www.postgresql.org/docs/current/runtime-config-client.html#GUC-SESSION-REPLICATION-ROLE)

## data-unlogged-temp-tables

- [Spock limitations](https://github.com/pgEdge/spock/blob/v6.0.0-beta.2/docs/limitations.md)
- [Spock automatic DDL replication](https://github.com/pgEdge/spock/blob/v6.0.0-beta.2/docs/managing/spock_autoddl.md)
- [Spock AutoDDL source](https://github.com/pgEdge/spock/blob/v6.0.0-beta.2/src/spock_autoddl.c)
- [Postgres CREATE TABLE](https://www.postgresql.org/docs/current/sql-createtable.html)

## ddl-automatic-ddl-replication

- [Spock automatic DDL replication](https://github.com/pgEdge/spock/blob/v6.0.0-beta.2/docs/managing/spock_autoddl.md)
- [Spock configuration](https://github.com/pgEdge/spock/blob/v6.0.0-beta.2/docs/configuring.md)
- [Spock limitations](https://github.com/pgEdge/spock/blob/v6.0.0-beta.2/docs/limitations.md)
- [Spock AutoDDL source](https://github.com/pgEdge/spock/blob/v6.0.0-beta.2/src/spock_autoddl.c)
- [Spock DDL filter source](https://github.com/pgEdge/spock/blob/v6.0.0-beta.2/src/spock_functions.c)
- [Postgres logical replication restrictions](https://www.postgresql.org/docs/current/logical-replication-restrictions.html)

## ddl-replicate-ddl-function

- [Spock limitations](https://github.com/pgEdge/spock/blob/v6.0.0-beta.2/docs/limitations.md)
- [spock.replicate_ddl](https://github.com/pgEdge/spock/blob/v6.0.0-beta.2/docs/spock_functions/functions/spock_replicate_ddl.md)
- [Spock functions source](https://github.com/pgEdge/spock/blob/v6.0.0-beta.2/src/spock_functions.c)

## ddl-stop-writes-before-breaking-changes

- [Spock limitations](https://github.com/pgEdge/spock/blob/v6.0.0-beta.2/docs/limitations.md)
- [Spock sync events](https://github.com/pgEdge/spock/blob/v6.0.0-beta.2/docs/monitoring/spock_sync_event.md)

## ddl-truncate-list-tables

- [Spock limitations](https://github.com/pgEdge/spock/blob/v6.0.0-beta.2/docs/limitations.md)
- [Postgres TRUNCATE](https://www.postgresql.org/docs/current/sql-truncate.html)

## id-convert-existing-sequences

- [Converting a sequence](https://github.com/pgEdge/snowflake/blob/main/docs/converting.md)
- [Reviewing sequence definitions](https://github.com/pgEdge/snowflake/blob/main/docs/review_seq.md)
- [Postgres ALTER TABLE](https://www.postgresql.org/docs/current/sql-altertable.html)

## id-node-offset-sequences

- [Spock limitations](https://github.com/pgEdge/spock/blob/v6.0.0-beta.2/docs/limitations.md)
- [Postgres CREATE SEQUENCE](https://www.postgresql.org/docs/current/sql-createsequence.html)

## id-snowflake-sequences

- [Snowflake overview](https://github.com/pgEdge/snowflake/blob/main/docs/index.md)
- [Converting a sequence](https://github.com/pgEdge/snowflake/blob/main/docs/converting.md)
- [Creating a Snowflake sequence](https://github.com/pgEdge/snowflake/blob/main/docs/creating.md)
- [Snowflake README](https://github.com/pgEdge/snowflake/blob/main/README.md)
- [Using Spock with Snowflake](https://github.com/pgEdge/spock/blob/v6.0.0-beta.2/docs/managing/snowflake.md)

## id-uuidv7-keys

- [Postgres UUID functions](https://www.postgresql.org/docs/current/functions-uuid.html)
- [Postgres UUID type](https://www.postgresql.org/docs/current/datatype-uuid.html)
- [Postgres 18 release notes](https://www.postgresql.org/docs/18/release-18.html)

## monitor-ace-consistency

- [ACE overview](https://github.com/pgEdge/ace/blob/main/docs/index.md)
- [ACE best practices](https://github.com/pgEdge/ace/blob/main/docs/best_practices.md)
- [Spock FAQ](https://github.com/pgEdge/spock/blob/v6.0.0-beta.2/docs/FAQ.md)

## monitor-exception-log

- [Spock configuration](https://github.com/pgEdge/spock/blob/v6.0.0-beta.2/docs/configuring.md)
- [Spock troubleshooting](https://github.com/pgEdge/spock/blob/v6.0.0-beta.2/docs/troubleshooting.md)
- [Spock conflict types](https://github.com/pgEdge/spock/blob/v6.0.0-beta.2/docs/conflict_types.md)
- [Spock limitations](https://github.com/pgEdge/spock/blob/v6.0.0-beta.2/docs/limitations.md)

## monitor-resolutions-and-lag

- [Spock lag tracking](https://github.com/pgEdge/spock/blob/v6.0.0-beta.2/docs/monitoring/lag_tracking.md)
- [Spock configuration](https://github.com/pgEdge/spock/blob/v6.0.0-beta.2/docs/configuring.md)
- [Spock conflict types](https://github.com/pgEdge/spock/blob/v6.0.0-beta.2/docs/conflict_types.md)
- [Spock conflict source](https://github.com/pgEdge/spock/blob/v6.0.0-beta.2/src/spock_conflict.c)
- [Postgres pg_replication_slots](https://www.postgresql.org/docs/current/view-pg-replication-slots.html)

## schema-foreign-keys-on-apply

- [Spock limitations](https://github.com/pgEdge/spock/blob/v6.0.0-beta.2/docs/limitations.md)

## schema-non-deferrable-unique

- [Spock limitations](https://github.com/pgEdge/spock/blob/v6.0.0-beta.2/docs/limitations.md)
- [Spock index checks source](https://github.com/pgEdge/spock/blob/v6.0.0-beta.2/src/spock_common.c)
- [Postgres ALTER TABLE](https://www.postgresql.org/docs/current/sql-altertable.html)

## schema-one-unique-constraint

- [Spock limitations](https://github.com/pgEdge/spock/blob/v6.0.0-beta.2/docs/limitations.md)
- [Spock configuration](https://github.com/pgEdge/spock/blob/v6.0.0-beta.2/docs/configuring.md)
- [Spock conflicts](https://github.com/pgEdge/spock/blob/v6.0.0-beta.2/docs/conflicts.md)
- [Spock apply source](https://github.com/pgEdge/spock/blob/v6.0.0-beta.2/src/spock_apply_heap.c)
- [Spock index checks source](https://github.com/pgEdge/spock/blob/v6.0.0-beta.2/src/spock_common.c)

## schema-primary-key-or-replica-identity

- [Spock limitations](https://github.com/pgEdge/spock/blob/v6.0.0-beta.2/docs/limitations.md)
- [Spock automatic DDL replication](https://github.com/pgEdge/spock/blob/v6.0.0-beta.2/docs/managing/spock_autoddl.md)
- [Spock replication set source](https://github.com/pgEdge/spock/blob/v6.0.0-beta.2/src/spock_repset.c)
- [Spock AutoDDL source](https://github.com/pgEdge/spock/blob/v6.0.0-beta.2/src/spock_autoddl.c)
- [Postgres ALTER TABLE](https://www.postgresql.org/docs/current/sql-altertable.html)

## topo-database-encoding-versions

- [Spock limitations](https://github.com/pgEdge/spock/blob/v6.0.0-beta.2/docs/limitations.md)

## topo-replication-sets

- [Spock limitations](https://github.com/pgEdge/spock/blob/v6.0.0-beta.2/docs/limitations.md)
- [Spock automatic DDL replication](https://github.com/pgEdge/spock/blob/v6.0.0-beta.2/docs/managing/spock_autoddl.md)
- [Spock AutoDDL source](https://github.com/pgEdge/spock/blob/v6.0.0-beta.2/src/spock_autoddl.c)
- [spock.repset_add_table](https://github.com/pgEdge/spock/blob/v6.0.0-beta.2/docs/spock_functions/functions/spock_repset_add_table.md)
