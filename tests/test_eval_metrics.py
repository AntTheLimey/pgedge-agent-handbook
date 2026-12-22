"""Cost measures for Claude traces and Codex session files."""

import json
import shutil
import sys
import tempfile
import unittest
from io import StringIO
from pathlib import Path
from typing import Any
from unittest import mock

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

import eval_metrics  # noqa: E402


def claude_call(msg_id: str, cached: int, created: int) -> str:
    """One assistant record of a Claude stream-json trace."""
    usage = {
        "input_tokens": 2,
        "cache_read_input_tokens": cached,
        "cache_creation_input_tokens": created,
        "output_tokens": 5,
    }
    return json.dumps(
        {"type": "assistant", "message": {"id": msg_id, "usage": usage}}
    )


def codex_call(inputs: int, output: int) -> str:
    """One token_count record of a Codex session file."""
    usage = {"input_tokens": inputs, "output_tokens": output}
    return json.dumps(
        {
            "type": "event_msg",
            "payload": {
                "type": "token_count",
                "info": {"last_token_usage": usage},
            },
        }
    )


def run(score: float, net: int) -> dict[str, Any]:
    """A costed run for summarise()."""
    cost = {"calls": 2, "startup": 100, "gross": 300, "net": net}
    return {"score": score, "correct": score == 1.0, "cost": cost}


class CostTest(unittest.TestCase):
    """Calls, startup and net tokens from each harness's records."""

    def test_claude_counts_distinct_messages(self) -> None:
        """Repeated message ids are one call; output comes from result."""
        lines = [
            json.dumps({"type": "system"}),
            claude_call("a", 100, 0),
            claude_call("b", 100, 40),
            claude_call("b", 100, 40),
            "",
            json.dumps({"type": "result", "usage": {"output_tokens": 30}}),
        ]
        cost = eval_metrics.claude_cost(lines)
        self.assertEqual(cost["calls"], 2)
        self.assertEqual(cost["startup"], 102)
        self.assertEqual(cost["net"], 40 + 30)
        self.assertEqual(cost["gross"], 102 + 142 + 30)

    def test_codex_counts_token_events(self) -> None:
        """Each token_count event is a call; others are skipped."""
        lines = [
            json.dumps({"type": "session_meta", "payload": {}}),
            json.dumps(
                {"type": "event_msg", "payload": {"type": "task_started"}}
            ),
            json.dumps(
                {
                    "type": "event_msg",
                    "payload": {"type": "token_count", "info": None},
                }
            ),
            codex_call(1000, 10),
            codex_call(1500, 20),
            "",
        ]
        cost = eval_metrics.codex_cost(lines)
        self.assertEqual(cost["calls"], 2)
        self.assertEqual(cost["startup"], 1000)
        self.assertEqual(cost["net"], 500 + 30)

    def test_empty_run_costs_nothing(self) -> None:
        """A run with no calls has zero cost."""
        self.assertEqual(eval_metrics.codex_cost([])["gross"], 0)


class SummaryTest(unittest.TestCase):
    """Arm summaries and their table."""

    def test_net_per_correct(self) -> None:
        """All runs' net tokens divided by the runs that passed."""
        arm = eval_metrics.summarise([run(1.0, 100), run(0.5, 300)])
        self.assertEqual(arm["correct"], 1)
        self.assertEqual(arm["net_per_correct"], 400)
        self.assertEqual(arm["score"], 0.75)

    def test_no_correct_run(self) -> None:
        """No passing run leaves net per correct undefined."""
        arm = eval_metrics.summarise([run(0.0, 100)])
        self.assertIsNone(arm["net_per_correct"])
        self.assertIn("n/a", eval_metrics.table({"without": arm}))

    def test_no_runs(self) -> None:
        """Summarising nothing is an error."""
        with self.assertRaises(ValueError):
            eval_metrics.summarise([])

    def test_runs_without_cost(self) -> None:
        """Runs with no cost count toward the score, not the costs."""
        missing = {"score": 0.0, "correct": False, "cost": None}
        arm = eval_metrics.summarise([run(1.0, 100), missing])
        self.assertEqual((arm["runs"], arm["costed"]), (2, 1))
        self.assertEqual(arm["score"], 0.5)
        self.assertEqual(arm["net"], 100)
        self.assertIn("no cost data: x 1", eval_metrics.table({"x": arm}))
        empty = eval_metrics.summarise([missing])
        self.assertEqual(empty["net"], 0.0)

    def test_uncertainty(self) -> None:
        """Bootstrap over cases gives each estimate an interval."""
        runs: list[dict[str, Any]] = []
        for number in range(6):
            for arm, score, net in (("with", 1.0, 150), ("without", 0.5, 100)):
                runs.append(
                    {"case": f"c{number}", "arm": arm} | run(score, net)
                )
        text = eval_metrics.uncertainty(runs, resamples=200)
        self.assertIn("score +0.50 (+0.50 to +0.50)", text)
        self.assertIn("net tokens +50%", text)
        self.assertIn("net tokens per correct run n/a", text)
        one_arm = [r for r in runs if r["arm"] == "with"]
        self.assertIn("score n/a", eval_metrics.uncertainty(one_arm, 10))

    def test_scored_score_skips_indicators(self) -> None:
        """Unscored graders do not count toward the score."""
        graders = [
            {"passed": True},
            {"passed": False, "scored": True},
            {"passed": False, "scored": False},
        ]
        self.assertEqual(eval_metrics.scored_score(graders), 0.5)
        self.assertEqual(eval_metrics.scored_score([]), 0.0)


class ClaudeResultTest(unittest.TestCase):
    """main() costs a claude plugin eval result and keeps its traces."""

    def test_main_writes_metrics(self) -> None:
        """Traces are copied beside the result and metrics written."""
        root = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, root)
        trace = root / "scaffold" / "trace.jsonl"
        trace.parent.mkdir()
        trace.write_text(claude_call("a", 50, 0) + "\n")
        graders = [{"passed": True, "scored": True}]
        result = {
            "cases": [
                {
                    "name": "c1",
                    "arms": {
                        "with": [{"tracePath": str(trace), "graders": graders}]
                    },
                }
            ]
        }
        path = root / "out" / "result.json"
        path.parent.mkdir()
        path.write_text(json.dumps(result))
        with mock.patch("sys.stdout", new=StringIO()) as out:
            self.assertEqual(eval_metrics.main([str(path)]), 0)
        self.assertIn("| with | 1.00 | 1/1 |", out.getvalue())
        self.assertTrue((root / "out" / "traces" / "c1-with-0.jsonl").exists())
        metrics = json.loads((root / "out" / "metrics.json").read_text())
        self.assertEqual(metrics["summary"]["with"]["calls"], 1)

    def test_missing_traces_have_no_cost(self) -> None:
        """A run without a trace path, or whose trace is gone, is kept."""
        root = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, root)
        graders = [{"passed": True}]
        result: dict[str, Any] = {
            "cases": [
                {
                    "name": "c1",
                    "arms": {
                        "with": [
                            {"graders": graders},
                            {"tracePath": str(root / "gone"), "graders": []},
                        ],
                        "without": [{"tracePath": None, "graders": graders}],
                    },
                }
            ]
        }
        path = root / "result.json"
        path.write_text(json.dumps(result))
        arms = eval_metrics.claude_result(path)
        self.assertEqual([r["cost"] for r in arms["with"]], [None, None])
        with mock.patch("sys.stdout", new=StringIO()) as out:
            self.assertEqual(eval_metrics.main([str(path)]), 0)
        self.assertIn("bootstrap", out.getvalue())

    def test_main_needs_one_path(self) -> None:
        """Wrong arguments print usage and exit 2."""
        with mock.patch("sys.stderr", new=StringIO()):
            self.assertEqual(eval_metrics.main([]), 2)


if __name__ == "__main__":
    unittest.main()
