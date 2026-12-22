"""Measure what an eval run cost, beside what it scored.

Every model call resends the conversation, starting with the system
prompt, tool definitions and skill listing. That startup context is the
first call's input. Net tokens are what a run spends beyond resending
it: each call's input less the startup, plus all output. Each arm's own
startup is subtracted, so the skill listing's cost on every call shows
in startup and gross tokens, not in net: report gross beside net.
A context that shrinks mid-run, such as after compaction, lowers net.

A run with no trace or session file has no cost; it counts toward the
score but stays out of every cost figure.

Token counts are comparable between arms of one harness, never between
harnesses: Claude Code and Codex count them differently.

Run on a Claude result: python3 -I scripts/eval_metrics.py RESULT.json
"""

from __future__ import annotations

import json
import random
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
    costed: int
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


def _mean(values: Sequence[float]) -> float:
    """Mean, or 0 for no values."""
    return statistics.fmean(values) if values else 0.0


def summarise(runs: Sequence[dict[str, Any]]) -> ArmSummary:
    """Summarise runs that each carry score, correct and cost fields.

    Cost figures cover only runs with a cost; net per correct divides
    their net tokens by how many of them passed.
    """
    if not runs:
        raise ValueError("no runs to summarise")
    costed = [run for run in runs if run["cost"] is not None]
    costs: list[RunCost] = [run["cost"] for run in costed]
    net = [c["net"] for c in costs]
    correct_costed = sum(1 for run in costed if run["correct"])
    return {
        "runs": len(runs),
        "costed": len(costed),
        "correct": sum(1 for run in runs if run["correct"]),
        "score": statistics.fmean(run["score"] for run in runs),
        "calls": _mean([c["calls"] for c in costs]),
        "net": _mean(net),
        "net_median": statistics.median(net) if net else 0.0,
        "startup": _mean([c["startup"] for c in costs]),
        "gross": _mean([c["gross"] for c in costs]),
        "net_per_correct": (
            sum(net) / correct_costed if correct_costed else None
        ),
    }


def table(arms: dict[str, ArmSummary]) -> str:
    """Render arm summaries as a Markdown table."""
    rows = [
        "| Arm | Score | Correct | Calls | Net tokens (mean, median) "
        "| Gross tokens | Startup | Net per correct |",
        "| --- | --- | --- | --- | --- | --- | --- | --- |",
    ]
    for name, arm in arms.items():
        per = arm["net_per_correct"]
        rows.append(
            f"| {name} | {arm['score']:.2f} "
            f"| {arm['correct']}/{arm['runs']} | {arm['calls']:.1f} "
            f"| {arm['net']:,.0f}, {arm['net_median']:,.0f} "
            f"| {arm['gross']:,.0f} | {arm['startup']:,.0f} "
            f"| {'n/a' if per is None else f'{per:,.0f}'} |"
        )
    uncosted = [
        f"{name} {arm['runs'] - arm['costed']}"
        for name, arm in arms.items()
        if arm["costed"] < arm["runs"]
    ]
    if uncosted:
        rows.append(f"\nRuns with no cost data: {', '.join(uncosted)}.")
    return "\n".join(rows)


def _ratio(numerator: float, denominator: float) -> float | None:
    """Divide, or None when the denominator is zero."""
    return numerator / denominator if denominator else None


def _stats(runs: Sequence[dict[str, Any]]) -> dict[str, float | None]:
    """With-versus-without differences for one set of runs."""
    arm = {
        name: [r for r in runs if r["arm"] == name]
        for name in ("with", "without")
    }
    if not arm["with"] or not arm["without"]:
        return {"score": None, "net": None, "gross": None, "per": None}
    summary = {name: summarise(arm[name]) for name in arm}
    w, wo = summary["with"], summary["without"]
    per_w, per_wo = w["net_per_correct"], wo["net_per_correct"]
    return {
        "score": w["score"] - wo["score"],
        "net": _ratio(w["net"], wo["net"]),
        "gross": _ratio(w["gross"], wo["gross"]),
        "per": (
            _ratio(per_w, per_wo)
            if per_w is not None and per_wo is not None
            else None
        ),
    }


def uncertainty(
    runs: Sequence[dict[str, Any]], resamples: int = 4000, seed: int = 0
) -> str:
    """Bootstrap the with-versus-without differences over cases.

    Cases, not runs, are resampled, since runs of one case share its
    difficulty. Returns a sentence with each estimate and its 95%
    interval.
    """
    cases = sorted({r["case"] for r in runs})
    by_case = {c: [r for r in runs if r["case"] == c] for c in cases}
    point = _stats(runs)
    rng = random.Random(seed)
    draws: dict[str, list[float]] = {k: [] for k in point}
    for _ in range(resamples):
        sample = [
            r for c in rng.choices(cases, k=len(cases)) for r in by_case[c]
        ]
        for key, value in _stats(sample).items():
            if value is not None:
                draws[key].append(value)

    def interval(key: str) -> tuple[float, float] | None:
        values = sorted(draws[key])
        if not values:
            return None
        return values[int(0.025 * len(values))], values[
            int(0.975 * len(values)) - 1
        ]

    def show(key: str, label: str, ratio: bool) -> str:
        value, bounds = point[key], interval(key)
        if value is None or bounds is None:
            return f"{label} n/a"

        def fmt(x: float) -> str:
            return f"{(x - 1) * 100:+.0f}%" if ratio else f"{x:+.2f}"

        return f"{label} {fmt(value)} ({fmt(bounds[0])} to {fmt(bounds[1])})"

    return (
        f"With versus without, 95% intervals from {resamples:,} bootstrap "
        f"resamples of the {len(cases)} cases: "
        + "; ".join(
            [
                show("score", "score", False),
                show("net", "net tokens", True),
                show("gross", "gross tokens", True),
                show("per", "net tokens per correct run", True),
            ]
        )
        + "."
    )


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
                kept = traces / f"{case['name']}-{arm}-{index}.jsonl"
                source = Path(run.get("tracePath") or "")
                cost = None
                if run.get("tracePath") and source.is_file():
                    kept.parent.mkdir(parents=True, exist_ok=True)
                    shutil.copyfile(source, kept)
                    cost = claude_cost(kept.read_text().splitlines())
                score = scored_score(run.get("graders", []))
                arms.setdefault(arm, []).append(
                    {
                        "case": case["name"],
                        "arm": arm,
                        "score": score,
                        "correct": score == 1.0,
                        "cost": cost,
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
    if {"with", "without"} <= arms.keys():
        print("\n" + uncertainty([r for runs in arms.values() for r in runs]))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
