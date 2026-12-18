# Eval Results

What the skills change in an agent's answers, measured with
`claude plugin eval`: each case runs with the plugin and without it.
Re-run with `python3 -I scripts/run_evals.py`; raw results land in the
gitignored `evals/results/`.

## Run of 2026-12-18 (v0.1.0)

24 cases, 3 runs per arm, Sonnet 5.5 as judge. Scores are the share of
graders passed, from 0 to 1.

| Agent model | With skills | Without | Difference | Cost |
| --- | --- | --- | --- | --- |
| Sonnet 5.5 | 0.99 | 0.86 | +0.12 | $13.58 |
| Haiku 5.5 | 0.95 | 0.79 | +0.16 | $8.24 |

### Cases the Skills Change

Every case with a gain tests pgEdge-specific behaviour:

| Case | Sonnet without, with | Haiku without, with |
| --- | --- | --- |
| `ai-semantic-cache-ttl`: NULL TTL is one hour, not forever | 0.00, 1.00 | 0.00, 0.67 |
| `mm-truncate-cascade`: Spock applies TRUNCATE without CASCADE | 0.33, 1.00 | 0.00, 1.00 |
| `op-restore-spock-node`: rebuild a lost node, do not start a restore | 0.33, 1.00 | 0.00, 1.00 |
| `mm-deferrable-unique`: deferrable keys let duplicates through silently | 0.50, 1.00 | 0.17, 1.00 |
| `ai-vector-on-cluster`: extension on every node, embed once | 0.67, 1.00 | 0.83, 0.67 |
| `mm-stock-counter`: delta-apply column must be NOT NULL | 0.89, 1.00 | 0.78, 1.00 |
| `mm-add-second-node`: distinct `snowflake.node` per node | 1.00, 1.00 | 0.67, 0.89 |
| `op-spock-settings`: settings Spock needs on every node | 1.00, 1.00 | 0.75, 1.00 |

The Haiku dip on `ai-vector-on-cluster` was a grader too strict on
wording; the grader has since been widened.

### Cases the Skills Do Not Change

Both models score 1.00 without the skills on all four
`pgedge-postgres-best-practices` cases, all three
`pgedge-agent-database-access` cases, all three
`pgedge-postgres-migration` cases, and four of seven multi-master cases
(new table, job queue, schema change, Snowflake on Sonnet). These cases
may be too easy to show a gain; a harder case is needed before cutting
the rules behind them.

### Whether the Skills Load

- The expected skill fired in 68 of 72 Sonnet runs. `bp-upsert` never
  fired it.
- Haiku fired it in 54 of 72 runs. `bp-upsert`, `bp-security-definer`
  and `ai-filtered-vector` never did, and `ai-semantic-cache-ttl` lost
  its one point to a run where the skill did not fire.
- Sonnet opened a rule file in 60 of 72 runs; answers drawn only from
  `SKILL.md` were still correct.

## Limits

- The graders were written by the rule author, from the rules. They
  measure whether an answer covers the rule's points, not whether the
  rule is the best advice.
- Three runs per arm. A difference of one grader in one run moves a
  case score by 0.11 or more.
- Text answers only: the agent had no database, so no case checks
  that the SQL runs.
