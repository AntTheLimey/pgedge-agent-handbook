"""Measure what an eval run cost, beside what it scored.

Every model call resends the conversation, starting with the system
prompt, tool definitions and skill listing. That startup context is the
first call's input. Net tokens are what a run spends beyond resending
it: each call's input less the startup, plus all output. Startup is
reported on its own, so the skill listing's fixed cost stays visible.

Token counts are comparable between arms of one harness, never between
harnesses: Claude Code and Codex count them differently.

Run on a Claude result: python3 -I scripts/eval_metrics.py RESULT.json
"""

from __future__ import annotations

import json
import shutil
import statistics
import sys
from collections.abc import Iterable, Sequence
from pathlib import Path
from typing import Any, TypedDict

USAGE = "usage: python3 -I scripts/eval_metrics.py RESULT.json"


class RunCost(TypedDict):
    """What one agent run spent."""

    calls: int
    startup: int
    gross: int
    net: int
    output: int


class ArmSummary(TypedDict):
    """One arm's runs, summarised."""

    runs: int
    correct: int
    score: float
    calls: float
    net: float
    net_median: float
    startup: float
    gross: float
    net_per_correct: float | None


def _cost(inputs: Sequence[int], output: int) -> RunCost:
    """Build a RunCost from per-call input sizes and total output."""
    startup = inputs[0] if inputs else 0
    return {
        "calls": len(inputs),
        "startup": startup,
        "gross": sum(inputs) + output,
        "net": sum(i - startup for i in inputs) + output,
        "output": output,
    }


def claude_cost(lines: Iterable[str]) -> RunCost:
    """Cost of a Claude Code run from its stream-json trace.

    A call is a distinct assistant message id: the trace repeats a
    message once per content block, and num_turns counts user messages.
    Per-message output counts are partial while streaming, so output
    comes from the final result record.
    """
    inputs: dict[str, int] = {}
    output = 0
    for line in lines:
        if not line.strip():
            continue
        event = json.loads(line)
        if event.get("type") == "assistant":
            message = event["message"]
            usage = message.get("usage", {})
            inputs.setdefault(
                message["id"],
                usage.get("input_tokens", 0)
                + usage.get("cache_read_input_tokens", 0)
                + usage.get("cache_creation_input_tokens", 0),
            )
        elif event.get("type") == "result":
            output = event.get("usage", {}).get("output_tokens", 0)
    return _cost(list(inputs.values()), output)


def codex_cost(lines: Iterable[str]) -> RunCost:
    """Cost of a Codex run from its session rollout file.

    Codex writes one token_count event per model call. Its input count
    already includes cached input.
    """
    inputs: list[int] = []
    output = 0
    for line in lines:
        if not line.strip():
            continue
        event: dict[str, Any] = json.loads(line)
        payload: dict[str, Any] = event.get("payload") or {}
        if event.get("type") != "event_msg":
            continue
        if payload.get("type") != "token_count":
            continue
        info: dict[str, Any] = payload.get("info") or {}
        last: dict[str, int] | None = info.get("last_token_usage")
        if not last:
            continue
        inputs.append(last.get("input_tokens", 0))
        output += last.get("output_tokens", 0)
    return _cost(inputs, output)


def summarise(runs: Sequence[dict[str, Any]]) -> ArmSummary:
    """Summarise runs that each carry score, correct and cost fields."""
    if not runs:
        raise ValueError("no runs to summarise")
    correct = sum(1 for run in runs if run["correct"])
    net = [run["cost"]["net"] for run in runs]
    return {
        "runs": len(runs),
        "correct": correct,
        "score": statistics.fmean(run["score"] for run in runs),
        "calls": statistics.fmean(run["cost"]["calls"] for run in runs),
        "net": statistics.fmean(net),
        "net_median": statistics.median(net),
        "startup": statistics.fmean(run["cost"]["startup"] for run in runs),
        "gross": statistics.fmean(run["cost"]["gross"] for run in runs),
        "net_per_correct": sum(net) / correct if correct else None,
    }


def table(arms: dict[str, ArmSummary]) -> str:
    """Render arm summaries as a Markdown table."""
    rows = [
        "| Arm | Score | Correct | Calls | Net tokens (mean, median) "
        "| Startup | Net per correct |",
        "| --- | --- | --- | --- | --- | --- | --- |",
    ]
    for name, arm in arms.items():
        per = arm["net_per_correct"]
        rows.append(
            f"| {name} | {arm['score']:.2f} "
            f"| {arm['correct']}/{arm['runs']} | {arm['calls']:.1f} "
            f"| {arm['net']:,.0f}, {arm['net_median']:,.0f} "
            f"| {arm['startup']:,.0f} "
            f"| {'n/a' if per is None else f'{per:,.0f}'} |"
        )
    return "\n".join(rows)


def scored_score(graders: Sequence[dict[str, Any]]) -> float:
    """Share of scored graders passed; unscored indicators excluded."""
    scored = [g for g in graders if g.get("scored", True)]
    if not scored:
        return 0.0
    return sum(1 for g in scored if g["passed"]) / len(scored)


def claude_result(path: Path) -> dict[str, list[dict[str, Any]]]:
    """Read a claude plugin eval result and cost each run.

    Each trace is copied beside the result, since the kept scaffold
    folders it comes from are temporary.
    """
    result = json.loads(path.read_text())
    traces = path.parent / "traces"
    arms: dict[str, list[dict[str, Any]]] = {}
    for case in result["cases"]:
        for arm, runs in case["arms"].items():
            for index, run in enumerate(runs):
                source = Path(run["tracePath"])
                kept = traces / f"{case['name']}-{arm}-{index}.jsonl"
                kept.parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(source, kept)
                score = scored_score(run["graders"])
                arms.setdefault(arm, []).append(
                    {
                        "case": case["name"],
                        "score": score,
                        "correct": score == 1.0,
                        "cost": claude_cost(kept.read_text().splitlines()),
                    }
                )
    return arms


def main(argv: list[str]) -> int:
    """Cost a Claude result file and write metrics.json beside it."""
    if len(argv) != 1:
        print(USAGE, file=sys.stderr)
        return 2
    path = Path(argv[0])
    arms = claude_result(path)
    summary = {arm: summarise(runs) for arm, runs in arms.items()}
    (path.parent / "metrics.json").write_text(
        json.dumps({"summary": summary, "runs": arms}, indent=2) + "\n"
    )
    print(table(summary))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
