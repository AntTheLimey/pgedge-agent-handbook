# Rule Index

Each rule: file, consequence if ignored, topology, title.

- `breaks`: errors, wrong or lost data, a security gap, or a
  stalled cluster.
- `degrades`: works, but slower, larger or holding locks longer.
- `hygiene`: harder to maintain, diagnose or audit.

## Assess the source and target (`assess-`)

- [assess-encoding-collation](assess-encoding-collation.md): breaks, distributed-caution. Match Encoding and Collation
- [assess-extension-inventory](assess-extension-inventory.md): breaks, distributed-caution. Inventory Extensions Against the Target
- [assess-major-version](assess-major-version.md): breaks, distributed-caution. Compare Major Versions Before You Move
- [assess-platform-roles-schemas](assess-platform-roles-schemas.md): breaks, any. Find Roles and Schemas the Source Platform Owns
- [assess-size-write-rate](assess-size-write-rate.md): degrades, any. Measure Size and Write Rate to Choose a Method

## Move the schema and data (`move-`)

- [move-large-objects](move-large-objects.md): breaks, distributed-caution. Carry Large Objects Across Explicitly
- [move-logical-replication](move-logical-replication.md): breaks, distributed-caution. Check Replica Identity Before a Logical Replication Move
- [move-restore-as-non-superuser](move-restore-as-non-superuser.md): breaks, any. Restore Without Superuser Privileges
- [move-restore-in-passes](move-restore-in-passes.md): breaks, any. Restore in Passes, Extensions First

## Cut over (`cutover-`)

- [cutover-freeze-writes](cutover-freeze-writes.md): breaks, any. Freeze Writes and Keep the Source for Rollback
- [cutover-sync-sequences](cutover-sync-sequences.md): breaks, distributed-caution. Set Sequences Before the Target Takes Writes

## Verify the result (`verify-`)

- [verify-analyze-and-indexes](verify-analyze-and-indexes.md): degrades, any. Analyze Tables and Check Indexes After the Load
- [verify-exact-row-counts](verify-exact-row-counts.md): breaks, any. Compare Exact Row Counts
- [verify-schema-objects](verify-schema-objects.md): breaks, any. Compare Schema Objects Per Column, Not Per Catalog Row

## Multi-master readiness (`ready-`)

- [ready-node-local-features](ready-node-local-features.md): breaks, distributed-caution. Find Node-Local Tables, Notifications and Locks
- [ready-primary-keys](ready-primary-keys.md): breaks, distributed-caution. Give Every Replicated Table a Primary Key
- [ready-sequences-to-snowflake](ready-sequences-to-snowflake.md): breaks, distributed-caution. Convert Key Sequences to Snowflake
- [ready-unique-constraints](ready-unique-constraints.md): breaks, distributed-caution. Keep Unique Constraints Non-Deferrable and Few

## The adoption ladder (`ladder-`)

- [ladder-single-node-first](ladder-single-node-first.md): hygiene, distributed-caution. Land on One Node, Then Add Nodes
