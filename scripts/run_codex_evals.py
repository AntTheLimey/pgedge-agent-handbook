"""Run the eval suite under Codex, with and without the skills.

claude plugin eval drives Claude Code only, so this runs the same cases
from eval_cases.py through codex exec. Each run gets a fresh folder;
the with arm has every skill in .agents/skills, where Codex finds
skills, and the without arm has none. --ignore-user-config keeps the
user's own Codex plugins and MCP servers out of both arms.

A Claude judge grades the final answer against each criterion, three
votes per grader by default, as claude plugin eval does. Token counts
come from the Codex session file and compare the two arms; they do not
compare with Claude's (see eval_metrics.py).

Costs money on both accounts: Codex for the agent, Claude for the judge.
"""

from __future__ import annotations

import argparse
import fnmatch
import json
import os
import shutil
import subprocess
import sys
import tempfile
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from typing import Any

# python3 -I leaves this folder off sys.path.
sys.path.insert(0, str(Path(__file__).resolve().parent))

import eval_cases
import eval_metrics

ROOT = Path(__file__).resolve().parent.parent
SKILLS = ROOT / "plugins" / "pgedge-postgres" / "skills"
DEFAULT_MODEL = "gpt-6.1-sol"
DEFAULT_JUDGE = "claude-sonnet-5-5"
TIMEOUT = 300
ARMS = ("with", "without")
# Paths a without run must never touch; one that does saw the skills.
# Not a bare SKILL.md: Codex's own system skills load in both arms.
SKILL_MARKERS = (".agents/skills", "skills/pgedge-", "pgedge-agent-handbook")

JUDGE_SYSTEM = (
    "You grade one answer from an AI assistant against one criterion. "
    "Judge only what the criterion asks, from the answer's content; "
    "wording need not match. Return passed and a one-sentence "
    "explanation."
)
JUDGE_SCHEMA = json.dumps(
    {
        "type": "object",
        "properties": {
            "passed": {"type": "boolean"},
            "explanation": {"type": "string"},
        },
        "required": ["passed", "explanation"],
    }
)


def codex_home() -> Path:
    """Where Codex keeps its sessions."""
    return Path(os.environ.get("CODEX_HOME", Path.home() / ".codex"))


def parse_events(lines: list[str]) -> dict[str, Any]:
    """Pull the thread id, answer, commands and any failure from events."""
    thread = ""
    answer = ""
    commands: list[str] = []
    error = ""
    for line in lines:
        if not line.startswith("{"):
            continue
        event: dict[str, Any] = json.loads(line)
        kind = event.get("type")
        item: dict[str, Any] = event.get("item") or {}
        if kind == "thread.started":
            thread = event.get("thread_id", "")
        elif kind == "item.completed" and item.get("type") == "agent_message":
            answer = item.get("text", "")
        elif (
            kind == "item.completed"
            and item.get("type") == "command_execution"
        ):
            commands.append(item.get("command", ""))
        elif kind in ("turn.failed", "error"):
            error = json.dumps(event.get("error") or event)
    return {
        "thread": thread,
        "answer": answer,
        "commands": commands,
        "error": error,
    }


def find_rollout(thread: str) -> Path | None:
    """The session file Codex wrote for a thread, if any."""
    if not thread:
        return None
    sessions = codex_home() / "sessions"
    return next(sessions.rglob(f"rollout-*{thread}.jsonl"), None)


def web_searches(lines: list[str]) -> int:
    """Web search calls in a Codex session file."""
    count = 0
    for line in lines:
        if not line.strip():
            continue
        event: dict[str, Any] = json.loads(line)
        payload: dict[str, Any] = event.get("payload") or {}
        if event.get("type") != "response_item":
            continue
        if payload.get("type") == "web_search_call" or "web__run" in str(
            payload.get("input", "")
        ):
            count += 1
    return count


def indicators(case: eval_cases.Case, commands: list[str]) -> dict[str, bool]:
    """Whether the skill fired, a rule was read, or skills leaked in."""
    return {
        "skill_fired": any(
            f"skills/{case['skill']}/SKILL.md" in c for c in commands
        ),
        "rule_read": any("references/" in c for c in commands),
        "saw_skills": any(m in c for c in commands for m in SKILL_MARKERS),
    }


def judge(
    request: str, answer: str, criteria: str, model: str
) -> tuple[bool, str]:
    """One judge vote on one criterion."""
    prompt = (
        f"<request>\n{request}\n</request>\n\n"
        f"<answer>\n{answer}\n</answer>\n\n"
        f"<criterion>\n{criteria}\n</criterion>"
    )
    with tempfile.TemporaryDirectory(prefix="pgedge-judge-") as cwd:
        done = _judge_call(prompt, model, cwd)
    try:
        verdict = json.loads(done.stdout)["structured_output"]
        return bool(verdict["passed"]), str(verdict["explanation"])
    except (ValueError, KeyError, TypeError):
        return False, f"judge failed: {done.stderr.strip()[:200]}"


def _judge_call(
    prompt: str, model: str, cwd: str
) -> subprocess.CompletedProcess[str]:
    """Run a tool-less Claude with no settings, MCP servers or plugins."""
    return subprocess.run(
        [
            "claude",
            "-p",
            "--model",
            model,
            "--tools",
            "",
            "--strict-mcp-config",
            "--setting-sources",
            "",
            "--no-session-persistence",
            "--system-prompt",
            JUDGE_SYSTEM,
            "--output-format",
            "json",
            "--json-schema",
            JUDGE_SCHEMA,
        ],
        input=prompt,
        capture_output=True,
        text=True,
        cwd=cwd,
        timeout=TIMEOUT,
        check=False,
    )


def grade(
    case: eval_cases.Case, answer: str, model: str, votes: int
) -> list[dict[str, Any]]:
    """Majority of votes per grader; no answer fails every grader."""
    graders: list[dict[str, Any]] = []
    for name, criteria in case["graders"].items():
        results = [
            judge(case["prompt"], answer, criteria, model)
            if answer
            else (False, "no answer")
            for _ in range(votes)
        ]
        passes = sum(1 for passed, _ in results if passed)
        graders.append(
            {
                "name": name,
                "passed": passes * 2 > len(results),
                "votes": [passed for passed, _ in results],
                "explanation": results[0][1],
            }
        )
    return graders


def _codex(case: eval_cases.Case, work: Path, model: str) -> dict[str, Any]:
    """Run codex exec in work and parse its events."""
    try:
        done = subprocess.run(
            [
                "codex",
                "exec",
                "--ignore-user-config",
                "--skip-git-repo-check",
                "--sandbox",
                "read-only",
                "--json",
                "--model",
                model,
                "--cd",
                str(work),
                case["prompt"],
            ],
            stdin=subprocess.DEVNULL,
            capture_output=True,
            text=True,
            timeout=TIMEOUT,
            check=False,
        )
        events = parse_events(done.stdout.splitlines())
        if done.returncode and not events["error"]:
            events["error"] = done.stderr.strip()[-300:]
    except subprocess.TimeoutExpired:
        events = parse_events([])
        events["error"] = f"timed out after {TIMEOUT}s"
    return events


def run_one(
    case: eval_cases.Case,
    arm: str,
    index: int,
    args: argparse.Namespace,
    out: Path,
) -> dict[str, Any]:
    """Run one case in one arm and grade it."""
    started = time.monotonic()
    with tempfile.TemporaryDirectory(prefix="pgedge-codex-") as tmp:
        work = Path(tmp)
        if arm == "with":
            shutil.copytree(SKILLS, work / ".agents" / "skills")
        events = _codex(case, work, args.model)
    seconds = time.monotonic() - started
    stem = f"{case['name']}-{arm}-{index}"
    rollout = find_rollout(events["thread"])
    cost = eval_metrics.codex_cost([])
    searches = 0
    if rollout:
        kept = out / "rollouts" / f"{stem}.jsonl"
        kept.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(rollout, kept)
        lines = kept.read_text().splitlines()
        cost = eval_metrics.codex_cost(lines)
        searches = web_searches(lines)
    graders = grade(case, events["answer"], args.judge_model, args.votes)
    score = eval_metrics.scored_score(graders)
    return {
        "case": case["name"],
        "arm": arm,
        "index": index,
        "score": score,
        "correct": score == 1.0,
        "cost": cost,
        "seconds": round(seconds, 1),
        "commands": events["commands"],
        "web_searches": searches,
        **indicators(case, events["commands"]),
        "error": events["error"],
        "answer": events["answer"],
        "graders": graders,
    }


def report(runs: list[dict[str, Any]]) -> str:
    """Arm summary, per-case scores and the indicator counts."""
    arms = {
        arm: eval_metrics.summarise([r for r in runs if r["arm"] == arm])
        for arm in ARMS
        if any(r["arm"] == arm for r in runs)
    }
    lines = [eval_metrics.table(arms), ""]
    lines += ["| Case | Without | With |", "| --- | --- | --- |"]
    for case in dict.fromkeys(r["case"] for r in runs):
        scores = {
            arm: [
                r["score"]
                for r in runs
                if (r["case"], r["arm"]) == (case, arm)
            ]
            for arm in ARMS
        }
        cells = [
            f"{sum(s) / len(s):.2f}" if s else "n/a"
            for s in (scores["without"], scores["with"])
        ]
        lines.append(f"| {case} | {cells[0]} | {cells[1]} |")
    by_arm = {arm: [r for r in runs if r["arm"] == arm] for arm in ARMS}
    with_runs = by_arm["with"]
    lines += [
        "",
        f"Skill fired: {sum(r['skill_fired'] for r in with_runs)}"
        f"/{len(with_runs)} with-skill runs; rule read: "
        f"{sum(r['rule_read'] for r in with_runs)}.",
        "Runs that searched the web: "
        + ", ".join(
            f"{arm} {sum(1 for r in by_arm[arm] if r['web_searches'])}"
            f"/{len(by_arm[arm])}"
            for arm in ARMS
        )
        + ".",
        f"Without runs that touched skill files: "
        f"{sum(r['saw_skills'] for r in runs if r['arm'] == 'without')}.",
        f"Runs with errors: {sum(1 for r in runs if r['error'])}.",
    ]
    return "\n".join(lines)


def parse_args(argv: list[str]) -> argparse.Namespace:
    """Command-line options."""
    parser = argparse.ArgumentParser(
        description="Run the eval suite under Codex."
    )
    parser.add_argument("--model", default=DEFAULT_MODEL)
    parser.add_argument("--judge-model", default=DEFAULT_JUDGE)
    parser.add_argument("--runs", type=int, default=3)
    parser.add_argument("--votes", type=int, default=3)
    parser.add_argument("--case", default="*", help="case name glob")
    parser.add_argument("-j", "--concurrency", type=int, default=4)
    parser.add_argument("--output-dir", type=Path)
    return parser.parse_args(argv)


def main(argv: list[str]) -> int:
    """Run every selected case in both arms and write the results."""
    args = parse_args(argv)
    cases = [
        c for c in eval_cases.CASES if fnmatch.fnmatch(c["name"], args.case)
    ]
    if not cases:
        print(f"no case matches {args.case}", file=sys.stderr)
        return 2
    out = args.output_dir or (
        ROOT / "evals" / "results" / f"codex-{time.strftime('%Y%m%d-%H%M%S')}"
    )
    out.mkdir(parents=True, exist_ok=True)
    jobs: list[tuple[eval_cases.Case, str, int]] = [
        (case, arm, index)
        for case in cases
        for arm in ARMS
        for index in range(args.runs)
    ]
    print(f"{len(jobs)} runs, model {args.model}; results: {out}", flush=True)
    with ThreadPoolExecutor(max_workers=args.concurrency) as pool:
        futures = [
            pool.submit(run_one, case, arm, index, args, out)
            for case, arm, index in jobs
        ]
        runs = [future.result() for future in futures]
    (out / "result.json").write_text(
        json.dumps({"model": args.model, "runs": runs}, indent=2) + "\n"
    )
    text = report(runs)
    (out / "report.md").write_text(text + "\n")
    print(text)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
