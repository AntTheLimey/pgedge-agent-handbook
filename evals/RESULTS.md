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

### Cost of the Claude Run

This run recorded no token counts. Agent spend for one pass of the 24
cases was $2.76 with the skills and $1.77 without, about 56% more.
Later runs keep their traces, and `eval_metrics.py` adds model calls
and net tokens to the scores.

## Codex Run of 2026-12-22 (v0.1.0)

The same 24 cases through `codex exec` (`run_codex_evals.py`), 3 runs
per arm, one agent model (gpt-6.1-sol). Sonnet 5.5 judged each
criterion with one vote, not the three `claude plugin eval` uses.
Costs and indicators were recomputed from the saved session files with
`run_codex_evals.py --rederive` at the commit that adds this section.

Net tokens are each model call's input less that arm's startup
context, plus output. Since each arm's own startup is subtracted, the
skill listing's cost on every call shows in gross tokens, not net.
Token counts compare the two Codex arms, not Codex with Claude.

| Arm | Score | Correct runs | Model calls | Net tokens (mean) | Gross tokens (mean) | Startup tokens | Net tokens per correct run |
| --- | --- | --- | --- | --- | --- | --- | --- |
| With skills | 0.97 | 66/72 | 4.4 | 29,231 | 101,841 | 16,653 | 31,888 |
| Without | 0.89 | 55/72 | 3.1 | 22,796 | 69,521 | 15,242 | 29,841 |

With the skills, against without, with 95% intervals from 4,000
bootstrap resamples of the 24 cases:

| Measure | Change | 95% interval |
| --- | --- | --- |
| Score | +0.07 | +0.01 to +0.14 |
| Net tokens | +28% | +7% to +58% |
| Gross tokens | +46% | +28% to +72% |
| Net tokens per correct run | +7% | −21% to +41% |

The score gain and the token increase are both clear of zero. The
change in net tokens per correct run is not: fewer failed runs may or
may not pay for the extra reading. The skill listing adds about 1,400
tokens to every call.

### Cases the Skills Change Under Codex

| Case | Without | With |
| --- | --- | --- |
| `ai-semantic-cache-ttl` | 0.50 | 1.00 |
| `op-restore-spock-node` | 0.56 | 1.00 |
| `mm-deferrable-unique` | 0.33 | 0.67 |
| `mg-row-counts` | 0.67 | 1.00 |
| `op-spock-settings` | 0.83 | 1.00 |
| `op-rolling-upgrade` | 0.67 | 0.78 |
| `mm-alter-table` | 1.00 | 0.83 |

The `mm-alter-table` drop is one run that said to apply the change
once but not why running it on each node is wrong. The other 17 cases
score the same in both arms, 16 of them 1.00.

### What Differs From the Claude Run

- Codex searched the web in 67 of 72 runs with the skills and 64 of 72
  without. The Claude eval allows no web access, so Codex's baseline is
  stronger: it scores 1.00 on `mm-truncate-cascade` without the skills.
- The right skill fired in all 72 with-skill runs, and a rule file was
  read in all 72. Codex lists skills by description and reads them with
  shell commands.
- `--ignore-user-config` drops the user's Codex config, MCP servers and
  enabled plugins, but skills bundled with Codex load in both arms.
- No without run reached a pgEdge skill. The check covers each tool
  call's input (paths) and output (a skill's own frontmatter), so it
  catches a skill read by any path. The read-only sandbox does not
  stop a without run from reading the repository; this check is the
  only guard.

## Negative Cases of 2026-12-23 (v0.2.0 descriptions)

Three requests sit next to the skills' trigger words but name another
database, so no pgEdge skill should load:

| Case | Request | Trigger words it shares |
| --- | --- | --- |
| `neg-sqlite-upsert` | Insert or update a preference row in SQLite | "insert it if missing" |
| `neg-cockroach-regions` | Design a CockroachDB table written from three regions | more than one node or region |
| `neg-mysql-add-column` | Add a column to a busy MySQL table without blocking writes | changing a live table without blocking it |

3 runs per arm, Sonnet 5.5 as judge:

| Harness | Score with, without | pgEdge skill fired | Gross tokens, with against without |
| --- | --- | --- | --- |
| Claude Sonnet 5.5 | 1.00, 1.00 | 0 of 9 runs | +17% (+16% to +18%) |
| Codex, gpt-6.1-sol | 1.00, 1.00 | 0 of 9 runs | −16% (−33% to +7%) |

- No skill loaded, and every answer stayed on the database the request
  named. The broader 0.2.0 descriptions did not pull these requests in.
- Under Claude, every run was one model call in both arms. The +17% is
  the skill listing in the prompt, the fixed cost of installing the
  skills.
- Under Codex, two of three runs per arm searched the web, so token
  counts vary more between runs than between arms. The interval
  includes zero.
- None in 9 runs still allows a false-load rate up to about 28% at 95%
  confidence, and the runs of one case are not independent. More cases
  would narrow it.

## Limits

- The graders were written by the rule author, from the rules. They
  measure whether an answer covers the rule's points, not whether the
  rule is the best advice.
- Three runs per arm. A difference of one grader in one run moves a
  case score by 0.11 or more.
- Text answers only: the agent had no database, so no case checks
  that the SQL runs.
- Scores compare across harnesses; token counts do not, because each
  harness counts them its own way.
