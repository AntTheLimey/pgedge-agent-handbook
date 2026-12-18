# Rule Index

Each rule: file, consequence if ignored, topology, title.

- `breaks`: errors, wrong or lost data, a security gap, or a
  stalled cluster.
- `degrades`: works, but slower, larger or holding locks longer.
- `hygiene`: harder to maintain, diagnose or audit.

## Schema requirements (`schema-`)

- [schema-foreign-keys-on-apply](schema-foreign-keys-on-apply.md): breaks, distributed-caution. Do Not Rely on Foreign Keys Across Nodes
- [schema-non-deferrable-unique](schema-non-deferrable-unique.md): breaks, distributed-caution. Make Primary Keys and Unique Constraints Non-Deferrable
- [schema-one-unique-constraint](schema-one-unique-constraint.md): breaks, distributed-caution. Keep One Unique Constraint on Tables Written on Several Nodes
- [schema-primary-key-or-replica-identity](schema-primary-key-or-replica-identity.md): breaks, distributed-caution. Give Every Replicated Table a Primary Key

## Key generation (`id-`)

- [id-convert-existing-sequences](id-convert-existing-sequences.md): breaks, distributed-caution. Convert Existing Sequences to Snowflake Before Writing on Several Nodes
- [id-node-offset-sequences](id-node-offset-sequences.md): breaks, distributed-caution. Do Not Replicate Ordinary Sequences, Offset Them per Node
- [id-snowflake-sequences](id-snowflake-sequences.md): breaks, distributed-caution. Generate Keys with pgEdge Snowflake Sequences
- [id-uuidv7-keys](id-uuidv7-keys.md): breaks, any. Use UUIDv7 When a Key Must Be Made Outside the Database

## Conflicts (`conflict-`)

- [conflict-delta-apply-counters](conflict-delta-apply-counters.md): breaks, distributed-caution. Make Counters and Balances Delta-Apply Columns
- [conflict-row-level-last-update-wins](conflict-row-level-last-update-wins.md): breaks, distributed-caution. Expect Whole-Row Last-Update-Wins, Not a Merge of Columns
- [conflict-track-commit-timestamp](conflict-track-commit-timestamp.md): breaks, distributed-caution. Turn On track_commit_timestamp on Every Node
- [conflict-write-locality](conflict-write-locality.md): breaks, distributed-caution. Write Each Row on One Node, Its Home Region

## DDL replication (`ddl-`)

- [ddl-automatic-ddl-replication](ddl-automatic-ddl-replication.md): breaks, distributed-caution. Turn On Automatic DDL Replication Only on Matching Schemas
- [ddl-replicate-ddl-function](ddl-replicate-ddl-function.md): breaks, distributed-caution. Send One-Off Schema Changes with spock.replicate_ddl
- [ddl-stop-writes-before-breaking-changes](ddl-stop-writes-before-breaking-changes.md): breaks, distributed-caution. Stop Writes and Wait for Replication Before a Breaking Schema Change
- [ddl-truncate-list-tables](ddl-truncate-list-tables.md): breaks, distributed-caution. Name Every Table in TRUNCATE Instead of Using CASCADE

## Node-local data (`data-`)

- [data-large-objects-lolor](data-large-objects-lolor.md): breaks, distributed-caution. Store Binary Data in bytea, or Use LOLOR for Large Objects
- [data-node-local-notify-locks-queues](data-node-local-notify-locks-queues.md): breaks, distributed-caution. Treat NOTIFY, Advisory Locks and Job Queues as Node-Local
- [data-triggers-replica-role](data-triggers-replica-role.md): breaks, distributed-caution. Leave Data-Changing Triggers as Origin-Only
- [data-unlogged-temp-tables](data-unlogged-temp-tables.md): breaks, distributed-caution. Keep Shared Data out of Unlogged and Temporary Tables

## Replication topology (`topo-`)

- [topo-database-encoding-versions](topo-database-encoding-versions.md): breaks, distributed-caution. Match Encoding and Versions, and Replicate One Database at a Time
- [topo-replication-sets](topo-replication-sets.md): breaks, distributed-caution. Put Every Shared Table in the Right Replication Set

## Monitoring (`monitor-`)

- [monitor-ace-consistency](monitor-ace-consistency.md): hygiene, distributed-caution. Confirm That Nodes Match with ACE After Any Incident
- [monitor-exception-log](monitor-exception-log.md): hygiene, distributed-caution. Read spock.exception_log and Know What exception_behaviour Does
- [monitor-resolutions-and-lag](monitor-resolutions-and-lag.md): hygiene, distributed-caution. Watch Conflict Resolutions, Lag and Slot Retention Together
