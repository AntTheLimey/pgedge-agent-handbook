# Rule Index

Each rule: file, consequence if ignored, topology, title.

- `breaks`: errors, wrong or lost data, a security gap, or a
  stalled cluster.
- `degrades`: works, but slower, larger or holding locks longer.
- `hygiene`: harder to maintain, diagnose or audit.

## Roles and grants (`role-`)

- [role-column-grants](role-column-grants.md): breaks, distributed-caution. Grant Sensitive Tables Column by Column
- [role-dedicated-login](role-dedicated-login.md): breaks, distributed-caution. Give Each Agent Its Own Login Role
- [role-read-only-grants](role-read-only-grants.md): breaks, distributed-caution. Grant Read Access with Default Privileges for the Owning Role
- [role-restricted-views](role-restricted-views.md): breaks, distributed-caution. Expose a Separate Schema of Views to the Agent
- [role-row-level-security](role-row-level-security.md): breaks, distributed-caution. Scope Agent Rows with Policies Keyed to the Role

## Session controls (`session-`)

- [session-enforce-read-only](session-enforce-read-only.md): breaks, distributed-caution. Treat a Read-Only Setting as a Default, Not a Boundary
- [session-timeouts-and-limits](session-timeouts-and-limits.md): degrades, distributed-caution. Set Timeouts and a Connection Limit on the Agent Role

## pgEdge MCP Server (`mcp-`)

- [mcp-narrow-server-surface](mcp-narrow-server-surface.md): breaks, any. Narrow the MCP Server's Tools, Users and Connections
- [mcp-role-is-boundary](mcp-role-is-boundary.md): breaks, distributed-caution. Connect the MCP Server as a Role That Cannot Write

## Query guardrails (`guard-`)

- [guard-approve-writes](guard-approve-writes.md): breaks, any. Put Agent Writes Behind Human Approval
- [guard-bound-exploration](guard-bound-exploration.md): degrades, any. Bound Exploratory Queries and Name Their Columns
- [guard-explain-first](guard-explain-first.md): degrades, any. Run Plain EXPLAIN Before a Heavy Agent Query

## Data exposure (`data-`)

- [data-anonymize-copies](data-anonymize-copies.md): breaks, distributed-caution. Give Non-Production Agents an Anonymized Copy
- [data-keep-secrets-unreadable](data-keep-secrets-unreadable.md): breaks, distributed-caution. Keep Secrets Out of Anything the Agent Can Read

## Audit and tracing (`audit-`)

- [audit-log-agent-statements](audit-log-agent-statements.md): hygiene, distributed-caution. Log Every Statement the Agent Role Runs
