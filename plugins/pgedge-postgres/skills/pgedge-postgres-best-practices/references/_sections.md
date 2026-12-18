# Rule Index

Each rule: file, consequence if ignored, topology, title.

- `breaks`: errors, wrong or lost data, a security gap, or a
  stalled cluster.
- `degrades`: works, but slower, larger or holding locks longer.
- `hygiene`: harder to maintain, diagnose or audit.

## Schema Design (`schema-`)

- [schema-constraints](schema-constraints.md): breaks, distributed-caution. Declare Constraints in the Database
- [schema-data-types](schema-data-types.md): breaks, any. Pick Column Types That Store Values Exactly
- [schema-partitioning](schema-partitioning.md): degrades, distributed-caution. Partition Very Large Tables by the Column Queries Filter On
- [schema-primary-keys](schema-primary-keys.md): breaks, single-node-only. Generate Primary Keys That Stay Unique Across Nodes

## Multi-Master Essentials (`dist-`)

- [dist-cluster-schema-checklist](dist-cluster-schema-checklist.md): breaks, distributed-caution. Check Five Schema Choices Before a Table Runs on a Spock Cluster

## Safe Schema Changes (`ddl-`)

- [ddl-add-column-default](ddl-add-column-default.md): breaks, distributed-caution. Add Columns with Constant Defaults, Backfill Volatile Values
- [ddl-constraints-not-valid](ddl-constraints-not-valid.md): degrades, any. Add Constraints as NOT VALID, Then Validate Them
- [ddl-create-index-concurrently](ddl-create-index-concurrently.md): degrades, distributed-caution. Build Indexes on Live Tables with CREATE INDEX CONCURRENTLY
- [ddl-lock-timeout](ddl-lock-timeout.md): degrades, any. Set lock_timeout Before Schema Changes
- [ddl-replicate-schema-changes](ddl-replicate-schema-changes.md): breaks, distributed-caution. Send Schema Changes Through Spock DDL Replication

## Security (`security-`)

- [security-definer-search-path](security-definer-search-path.md): breaks, any. Fix search_path on SECURITY DEFINER Functions
- [security-least-privilege](security-least-privilege.md): breaks, any. Connect the Application with a Least-Privilege Role
- [security-rls](security-rls.md): breaks, any. Isolate Tenants with Row-Level Security

## Concurrency and Locking (`lock-`)

- [lock-advisory-locks](lock-advisory-locks.md): breaks, distributed-caution. Use Transaction-Level Advisory Locks for Application Mutexes
- [lock-consistent-order](lock-consistent-order.md): breaks, any. Lock Rows in a Consistent Order
- [lock-skip-locked-queues](lock-skip-locked-queues.md): breaks, distributed-caution. Claim Queue Jobs with FOR UPDATE SKIP LOCKED

## Data Access Patterns (`data-`)

- [data-upsert](data-upsert.md): breaks, distributed-caution. Write Upserts with INSERT ... ON CONFLICT

## Connection Management (`conn-`)

- [conn-prepared-statements](conn-prepared-statements.md): breaks, any. Match Prepared Statements to the Pooling Mode
