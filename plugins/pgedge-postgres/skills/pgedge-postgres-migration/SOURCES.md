# Sources

Every source each rule was checked against. SKILL.md never loads
this file.

## assess-encoding-collation

- [Postgres: pg_database](https://www.postgresql.org/docs/current/catalog-pg-database.html)
- [Postgres: ALTER COLLATION](https://www.postgresql.org/docs/current/sql-altercollation.html)
- [Postgres: Collation Support](https://www.postgresql.org/docs/current/collation.html)
- [Spock limitations](https://github.com/pgEdge/spock/blob/v6.0.0-beta.2/docs/limitations.md)

## assess-extension-inventory

- [pgEdge Control Plane: Migrating a Database](https://github.com/pgEdge/control-plane/blob/main/docs/using/migrate-db.md)
- [pgEdge Starfleet: Installing Supported Extensions](https://github.com/pgEdge/pgedge-starfleet-docs/blob/main/docs/managed/using_database/managed_extensions.md)
- [Postgres: pg_depend](https://www.postgresql.org/docs/current/catalog-pg-depend.html)
- [Spock: Z0DAN](https://github.com/pgEdge/spock/blob/v6.0.0-beta.2/docs/modify/zodan/zodan_readme.md)
- [Spock: schema copy for a new node](https://github.com/pgEdge/spock/blob/v6.0.0-beta.2/src/spock_sync.c)
- [Spock: reserved objects](https://github.com/pgEdge/spock/blob/v6.0.0-beta.2/sql/spock--6.0.0.sql)

## assess-major-version

- [Postgres: pg_dump](https://www.postgresql.org/docs/current/app-pgdump.html)
- [Postgres 18 release notes](https://www.postgresql.org/docs/18/release-18.html)
- [Spock limitations](https://github.com/pgEdge/spock/blob/v6.0.0-beta.2/docs/limitations.md)
- [Spock overview](https://github.com/pgEdge/spock/blob/v6.0.0-beta.2/docs/index.md)

## assess-platform-roles-schemas

- [Postgres: CREATE ROLE](https://www.postgresql.org/docs/current/sql-createrole.html)
- [Postgres: pg_dump](https://www.postgresql.org/docs/current/app-pgdump.html)
- [pgEdge Control Plane: Migrating a Database](https://github.com/pgEdge/control-plane/blob/main/docs/using/migrate-db.md)
- [pgEdge Starfleet: Managing Database Roles](https://github.com/pgEdge/pgedge-starfleet-docs/blob/main/docs/managed/using_database/managed_roles.md)

## assess-size-write-rate

- [Postgres: Database Object Management Functions](https://www.postgresql.org/docs/current/functions-admin.html#FUNCTIONS-ADMIN-DBOBJECT)
- [Postgres: Cumulative Statistics](https://www.postgresql.org/docs/current/monitoring-stats.html)
- [Postgres: pg_dump](https://www.postgresql.org/docs/current/app-pgdump.html)
- [Postgres: Logical Replication Configuration Settings](https://www.postgresql.org/docs/current/logical-replication-config.html)

## cutover-freeze-writes

- [Postgres: Client Connection Defaults](https://www.postgresql.org/docs/current/runtime-config-client.html)
- [Postgres: Server Signaling Functions](https://www.postgresql.org/docs/current/functions-admin.html#FUNCTIONS-ADMIN-SIGNAL)
- [Postgres: pg_replication_slots](https://www.postgresql.org/docs/current/view-pg-replication-slots.html)
- [Postgres: DROP SUBSCRIPTION](https://www.postgresql.org/docs/current/sql-dropsubscription.html)

## cutover-sync-sequences

- [Postgres: Logical Replication Restrictions](https://www.postgresql.org/docs/current/logical-replication-restrictions.html)
- [Postgres: Sequence Manipulation Functions](https://www.postgresql.org/docs/current/functions-sequence.html)
- [Postgres: pg_sequences](https://www.postgresql.org/docs/current/view-pg-sequences.html)
- [pgEdge Snowflake](https://github.com/pgEdge/snowflake)

## ladder-single-node-first

- [pgEdge Control Plane: Migrating a Database](https://github.com/pgEdge/control-plane/blob/main/docs/using/migrate-db.md)
- [pgEdge Control Plane: Updating a Database](https://github.com/pgEdge/control-plane/blob/main/docs/using/update-db.md)
- [Spock: Adding a Node](https://github.com/pgEdge/spock/blob/v6.0.0-beta.2/docs/modify/index.md)
- [Spock: Z0DAN](https://github.com/pgEdge/spock/blob/v6.0.0-beta.2/docs/modify/zodan/zodan_readme.md)
- [Spock: Z0DAN procedures](https://github.com/pgEdge/spock/blob/v6.0.0-beta.2/samples/Z0DAN/zodan.sql)
- [Spock limitations](https://github.com/pgEdge/spock/blob/v6.0.0-beta.2/docs/limitations.md)

## move-large-objects

- [Postgres: pg_dump](https://www.postgresql.org/docs/current/app-pgdump.html)
- [Postgres: Logical Replication Restrictions](https://www.postgresql.org/docs/current/logical-replication-restrictions.html)
- [Postgres: Large Objects](https://www.postgresql.org/docs/current/largeobjects.html)
- [lolor](https://github.com/pgEdge/lolor)
- [Spock: lolor](https://github.com/pgEdge/spock/blob/v6.0.0-beta.2/docs/managing/lolor.md)
- [Spock: reserved objects](https://github.com/pgEdge/spock/blob/v6.0.0-beta.2/sql/spock--6.0.0.sql)
- [Spock limitations](https://github.com/pgEdge/spock/blob/v6.0.0-beta.2/docs/limitations.md)

## move-logical-replication

- [Postgres: Publication](https://www.postgresql.org/docs/current/logical-replication-publication.html)
- [Postgres: Logical Replication Restrictions](https://www.postgresql.org/docs/current/logical-replication-restrictions.html)
- [Postgres: Logical Replication Configuration Settings](https://www.postgresql.org/docs/current/logical-replication-config.html)
- [Postgres: CREATE SUBSCRIPTION](https://www.postgresql.org/docs/current/sql-createsubscription.html)
- [pgEdge Starfleet: Managing Database Roles](https://github.com/pgEdge/pgedge-starfleet-docs/blob/main/docs/managed/using_database/managed_roles.md)
- [Spock limitations](https://github.com/pgEdge/spock/blob/v6.0.0-beta.2/docs/limitations.md)

## move-restore-as-non-superuser

- [Postgres: pg_restore](https://www.postgresql.org/docs/current/app-pgrestore.html)
- [pgEdge Starfleet: Loading Data](https://github.com/pgEdge/pgedge-starfleet-docs/blob/main/docs/managed/using_database/managed_loading_data.md)
- [pgEdge Control Plane: Migrating a Database](https://github.com/pgEdge/control-plane/blob/main/docs/using/migrate-db.md)

## move-restore-in-passes

- [Postgres: pg_restore](https://www.postgresql.org/docs/current/app-pgrestore.html)
- [Postgres: pg_dump](https://www.postgresql.org/docs/current/app-pgdump.html)
- [Postgres: CREATE EXTENSION](https://www.postgresql.org/docs/current/sql-createextension.html)
- [pgEdge Starfleet: Loading Data](https://github.com/pgEdge/pgedge-starfleet-docs/blob/main/docs/managed/using_database/managed_loading_data.md)

## ready-node-local-features

- [Spock limitations](https://github.com/pgEdge/spock/blob/v6.0.0-beta.2/docs/limitations.md)
- [Postgres: NOTIFY](https://www.postgresql.org/docs/current/sql-notify.html)
- [Postgres: Advisory Locks](https://www.postgresql.org/docs/current/explicit-locking.html#ADVISORY-LOCKS)
- [Postgres: ALTER TABLE](https://www.postgresql.org/docs/current/sql-altertable.html)

## ready-primary-keys

- [Spock limitations](https://github.com/pgEdge/spock/blob/v6.0.0-beta.2/docs/limitations.md)
- [Spock: replication set membership](https://github.com/pgEdge/spock/blob/v6.0.0-beta.2/src/spock_repset.c)
- [Spock automatic DDL replication](https://github.com/pgEdge/spock/blob/v6.0.0-beta.2/docs/managing/spock_autoddl.md)
- [Postgres: ALTER TABLE](https://www.postgresql.org/docs/current/sql-altertable.html)

## ready-sequences-to-snowflake

- [pgEdge Snowflake: Converting a Sequence](https://github.com/pgEdge/snowflake/blob/main/docs/converting.md)
- [pgEdge Snowflake: Creating Snowflake Sequences](https://github.com/pgEdge/snowflake/blob/main/docs/creating.md)
- [pgEdge Snowflake](https://github.com/pgEdge/snowflake/blob/main/docs/index.md)
- [Spock limitations](https://github.com/pgEdge/spock/blob/v6.0.0-beta.2/docs/limitations.md)
- [Spock: reserved objects](https://github.com/pgEdge/spock/blob/v6.0.0-beta.2/sql/spock--6.0.0.sql)

## ready-unique-constraints

- [Spock limitations](https://github.com/pgEdge/spock/blob/v6.0.0-beta.2/docs/limitations.md)
- [Spock: insert conflict indexes](https://github.com/pgEdge/spock/blob/v6.0.0-beta.2/src/spock_common.c)
- [Spock: DDL that does not replicate](https://github.com/pgEdge/spock/blob/v6.0.0-beta.2/src/spock_functions.c)
- [Postgres: ALTER TABLE](https://www.postgresql.org/docs/current/sql-altertable.html)

## verify-analyze-and-indexes

- [Postgres: ANALYZE](https://www.postgresql.org/docs/current/sql-analyze.html)
- [Postgres 18: pg_dump](https://www.postgresql.org/docs/18/app-pgdump.html)
- [Postgres: pg_index](https://www.postgresql.org/docs/current/catalog-pg-index.html)
- [Postgres: REINDEX](https://www.postgresql.org/docs/current/sql-reindex.html)
- [pgEdge Starfleet: Managing Database Roles](https://github.com/pgEdge/pgedge-starfleet-docs/blob/main/docs/managed/using_database/managed_roles.md)

## verify-exact-row-counts

- [Postgres: pg_restore](https://www.postgresql.org/docs/current/app-pgrestore.html)
- [Postgres: XML Functions](https://www.postgresql.org/docs/current/functions-xml.html)
- [pgEdge Starfleet: Loading Data](https://github.com/pgEdge/pgedge-starfleet-docs/blob/main/docs/managed/using_database/managed_loading_data.md)

## verify-schema-objects

- [Postgres: pg_constraint](https://www.postgresql.org/docs/current/catalog-pg-constraint.html)
- [Postgres 18 release notes](https://www.postgresql.org/docs/18/release-18.html)
- [Postgres: ALTER DEFAULT PRIVILEGES](https://www.postgresql.org/docs/current/sql-alterdefaultprivileges.html)
