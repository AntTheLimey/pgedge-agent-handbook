# Agent Skills Repository

Knowledge-only agent skills from pgEdge, shipped as the
`pgedge-postgres` plugin. `AGENTS.md` is a symlink to this file.

## Read First

- [Authoring Skills](docs/authoring.md) before writing or changing a
  skill.
- [Releasing](RELEASING.md) before touching a version, a manifest, a
  marketplace file or a workflow.

## Rules

- Branch from `main` and open a pull request against `main`. Never
  target `release`. Only the release workflow moves it.
- Never change a version or a marketplace `ref` outside a release pull
  request. `make check` holds all seven copies to one value.
- Skills stay knowledge-only: no shell code blocks, no install steps,
  no links to install scripts or raw files. `make test` enforces it.
- Each skill is self-contained. No skill reads another skill's files.
- Every factual claim has a source. Claims nobody could confirm go in
  the pull request description, never in the skill.
- Record each user-visible change in `CHANGELOG.md` under the next
  version, in one or two lines written for the user.

## Architecture

| Path | Holds |
| --- | --- |
| `plugins/pgedge-postgres/skills/<skill>/SKILL.md` | The skill's entry point: frontmatter, when to use it, the rule index link |
| `plugins/pgedge-postgres/skills/<skill>/references/` | One rule per file, plus the generated `_sections.md` index |
| `plugins/pgedge-postgres/skills/<skill>/SOURCES.md` | The sources behind each rule |
| `plugins/pgedge-postgres/.claude-plugin/`, `.codex-plugin/` | Plugin manifests |
| `.claude-plugin/`, `.agents/plugins/`, `.cursor-plugin/` | Marketplace catalogs and the Cursor manifest |
| `scripts/` | `check_repo.py` (repository checker), `gen_sections.py` (rule indexes) and the eval runners |
| `docs/spock-doc-bugs.md` | Every place a pgEdge doc disagrees with source |

## Commands

| Command | Runs |
| --- | --- |
| `make test` | The checker's tests, the real-repo check and the workflow guards |
| `make coverage` | The tests under coverage, failing below 75% |
| `make lint` | The repository checker, markdownlint, ruff, pyright (strict) and interrogate |
| `make check` | The repository checker alone |
| `make sections` | Regenerate each skill's rule index from its rules |
| `make build` | `sections` then `check`: what a release ships |
| `make clean` | Remove caches and coverage output |
| `make evals` | Regenerate `evals/cases/` from `scripts/eval_cases.py` |
| `python3 -I scripts/run_evals.py [flags]` | Run the agent eval suite with and without the plugin (costs money; see Testing) |
| `python3 -I scripts/run_codex_evals.py [flags]` | Run the same suite under Codex, with and without the skills (costs money on both accounts) |
| `python3 -I scripts/eval_metrics.py RESULT.json` | Add model calls and net tokens to a Claude eval result |

Run `make test` and `make lint` before every commit. Never trim their
output. CI also fails if `make sections` changes any file.

## Testing

- `tests/` uses the standard library `unittest`; the scripts import
  nothing outside it, because they run under `python3 -I`.
- Rule content has no automated test of correctness. Check facts
  against source with the `postgres-expert` agent before merging.
- `evals/cases/` measures whether the skills change what an agent does:
  `claude plugin eval` runs each case with and without the plugin and
  reports the score difference. Edit cases in `scripts/eval_cases.py`,
  never the generated files. The suite lives outside the plugin so it
  never ships; `run_evals.py` copies both into a temporary folder. A
  full run (24 cases, 3 runs per arm, Sonnet) costs about $10; raw
  results go to the gitignored `evals/results/`.
- Every eval reports cost beside score: model calls, net tokens (each
  call's input less the startup context, plus output), startup tokens
  and net tokens per correct answer. `eval_metrics.py` computes them
  from the Claude traces and the Codex session files. Compare tokens
  between the arms of one harness only; Claude Code and Codex count
  them differently.
- `run_codex_evals.py` runs the cases through `codex exec`. The with
  arm has the skills in `.agents/skills`; the without arm has none, and
  a without run whose tool calls reach a skill is flagged. A Claude
  judge grades the final answer, `--votes` times per grader. Each run
  is logged as it finishes; `--rederive DIR` recomputes costs,
  indicators and the report from a finished run's session files.
- Publish results only from committed code: `result.json` records the
  commit that ran or re-derived it.

## Agents

`.claude/agents/` holds `postgres-expert` (fact checks),
`documentation-writer` (rule format), `python-expert` (tooling) and
`security-auditor` (rules and workflows). Specs go in
`.claude/specs/`, plans in `.claude/plans/`.
