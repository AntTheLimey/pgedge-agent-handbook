# Rule Index

Each rule: file, consequence if ignored, topology, title.

- `breaks`: errors, wrong or lost data, a security gap, or a
  stalled cluster.
- `degrades`: works, but slower, larger or holding locks longer.
- `hygiene`: harder to maintain, diagnose or audit.

## High availability (`ha-`)

- [ha-patroni-fencing](ha-patroni-fencing.md): breaks, distributed-caution. Let Patroni and a DCS Decide Which Node Is Primary
- [ha-route-to-primary](ha-route-to-primary.md): breaks, distributed-caution. Route Writes to the Current Primary, Not a Fixed Host
- [ha-spock-slot-failover](ha-spock-slot-failover.md): breaks, distributed-caution. Synchronize Spock Slots to Each Node's Standby
- [ha-standby-slots-after-promotion](ha-standby-slots-after-promotion.md): breaks, distributed-caution. Clear Orphaned synchronized_standby_slots After a Promotion
- [ha-sync-vs-async](ha-sync-vs-async.md): breaks, any. Choose Synchronous Replication When Committed Writes Must Survive Failover

## Backups and recovery (`backup-`)

- [backup-pgbackrest-archiving](backup-pgbackrest-archiving.md): breaks, distributed-caution. Archive WAL Continuously With pgBackRest
- [backup-rebuild-spock-node](backup-rebuild-spock-node.md): breaks, distributed-caution. Rebuild a Lost Spock Node Instead of Starting a Restored Copy
- [backup-retention-policy](backup-retention-policy.md): breaks, any. Set a Retention Policy That Covers Your Recovery Window
- [backup-test-restore-pitr](backup-test-restore-pitr.md): breaks, distributed-caution. Test Restores and Stop Recovery at a Named Target

## Upgrades (`upgrade-`)

- [upgrade-minor-releases](upgrade-minor-releases.md): breaks, distributed-caution. Apply Minor Releases Promptly and Keep Nodes on the Same Minor
- [upgrade-pg-upgrade-modes](upgrade-pg-upgrade-modes.md): breaks, distributed-caution. Choose the pg_upgrade Transfer Mode Deliberately and Rebuild Statistics
- [upgrade-rolling-spock](upgrade-rolling-spock.md): breaks, distributed-caution. Upgrade a Spock Cluster One Node at a Time

## Server configuration (`config-`)

- [config-spock-required-settings](config-spock-required-settings.md): breaks, distributed-caution. Set the Server Settings Spock Requires on Every Node
- [config-spock-sizing](config-spock-sizing.md): breaks, distributed-caution. Size Workers, Slots and WAL Senders From the Cluster Shape

## Audit and logging (`audit-`)

- [audit-pgaudit-classes](audit-pgaudit-classes.md): hygiene, distributed-caution. Audit the Statement Classes You Need, Not Everything
