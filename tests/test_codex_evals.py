"""The Codex runner parses events, grades by vote and isolates arms."""

import argparse
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from io import StringIO
from pathlib import Path
from typing import Any
from unittest import mock

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

import eval_cases  # noqa: E402
import run_codex_evals as rce  # noqa: E402

CASE = eval_cases.CASES[0]


def event(kind: str, **fields: Any) -> str:
    """One codex exec --json event line."""
    return json.dumps({"type": kind, **fields})


def done(stdout: str = "", returncode: int = 0) -> mock.Mock:
    """A finished subprocess."""
    return mock.Mock(stdout=stdout, stderr="boom", returncode=returncode)


class ParseTest(unittest.TestCase):
    """Event parsing and indicators."""

    def test_parse_events(self) -> None:
        """Thread, last answer, commands and failures are pulled out."""
        lines = [
            "Reading additional input from stdin...",
            event("thread.started", thread_id="t1"),
            event(
                "item.completed",
                item={"type": "agent_message", "text": "first"},
            ),
            event(
                "item.completed",
                item={"type": "command_execution", "command": "cat x"},
            ),
            event(
                "item.completed",
                item={"type": "agent_message", "text": "final"},
            ),
            event("turn.failed", error={"message": "no model"}),
        ]
        parsed = rce.parse_events(lines)
        self.assertEqual(parsed["thread"], "t1")
        self.assertEqual(parsed["answer"], "final")
        self.assertEqual(parsed["commands"], ["cat x"])
        self.assertIn("no model", parsed["error"])

    def test_indicators(self) -> None:
        """Skill firing, rule reads and skill exposure are detected."""
        path = f".agents/skills/{CASE['skill']}"
        fired = rce.indicators(
            CASE, [f"cat {path}/SKILL.md", f"cat {path}/references/a.md"]
        )
        self.assertEqual(
            fired, {"skill_fired": True, "rule_read": True, "saw_skills": True}
        )
        clean = rce.indicators(
            CASE, ["ls", "cat ~/.codex/skills/.system/openai-docs/SKILL.md"]
        )
        self.assertFalse(any(clean.values()))

    def test_web_searches(self) -> None:
        """Both forms of web search call are counted."""
        lines = [
            event("response_item", payload={"type": "web_search_call"}),
            event(
                "response_item",
                payload={
                    "type": "custom_tool_call",
                    "input": "await tools.web__run({})",
                },
            ),
            event(
                "response_item",
                payload={"type": "custom_tool_call", "input": "exec"},
            ),
            event("event_msg", payload={"type": "token_count"}),
            "",
        ]
        self.assertEqual(rce.web_searches(lines), 2)

    def test_find_rollout(self) -> None:
        """The session file is found by thread id under CODEX_HOME."""
        home = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, home)
        rollout = home / "sessions" / "2026" / "rollout-x-t9.jsonl"
        rollout.parent.mkdir(parents=True)
        rollout.write_text("")
        with mock.patch.dict(os.environ, {"CODEX_HOME": str(home)}):
            self.assertEqual(rce.find_rollout("t9"), rollout)
            self.assertIsNone(rce.find_rollout("missing"))
        self.assertIsNone(rce.find_rollout(""))


class JudgeTest(unittest.TestCase):
    """Judge calls and majority grading."""

    def test_judge_reads_structured_output(self) -> None:
        """A good reply gives the verdict; a bad one fails safe."""
        reply = json.dumps(
            {"structured_output": {"passed": True, "explanation": "ok"}}
        )
        with mock.patch.object(
            rce.subprocess, "run", return_value=done(reply)
        ) as run:
            self.assertEqual(rce.judge("q", "a", "c", "m"), (True, "ok"))
        self.assertIn("--json-schema", run.call_args.args[0])
        with mock.patch.object(
            rce.subprocess, "run", return_value=done("not json")
        ):
            passed, why = rce.judge("q", "a", "c", "m")
        self.assertFalse(passed)
        self.assertIn("judge failed", why)

    def test_grade_takes_majority(self) -> None:
        """Two of three votes pass; no answer fails without judging."""
        votes = [(True, "y"), (False, "n"), (True, "y")] * 3
        with mock.patch.object(
            rce, "judge", side_effect=votes[: 3 * len(CASE["graders"])]
        ):
            graders = rce.grade(CASE, "answer", "m", 3)
        self.assertTrue(graders[0]["passed"])
        self.assertEqual(graders[0]["votes"], [True, False, True])
        with mock.patch.object(rce, "judge") as judge:
            graders = rce.grade(CASE, "", "m", 3)
        judge.assert_not_called()
        self.assertFalse(any(g["passed"] for g in graders))


class RunTest(unittest.TestCase):
    """run_one, report and main with Codex and the judge mocked."""

    def setUp(self) -> None:
        """A results folder, a fake Codex home and default options."""
        self.out = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.out)
        self.home = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.home)
        rollout = self.home / "sessions" / "rollout-x-t1.jsonl"
        rollout.parent.mkdir()
        usage = {"input_tokens": 100, "output_tokens": 7}
        rollout.write_text(
            json.dumps(
                {
                    "type": "event_msg",
                    "payload": {
                        "type": "token_count",
                        "info": {"last_token_usage": usage},
                    },
                }
            )
            + "\n"
        )
        patcher = mock.patch.dict(os.environ, {"CODEX_HOME": str(self.home)})
        patcher.start()
        self.addCleanup(patcher.stop)
        self.args = rce.parse_args([])
        self.codex_out = "\n".join(
            [
                event("thread.started", thread_id="t1"),
                event(
                    "item.completed",
                    item={"type": "agent_message", "text": "answer"},
                ),
            ]
        )

    def run_case(
        self, arm: str, reply: Any
    ) -> tuple[dict[str, Any], list[str], bool]:
        """Run CASE in one arm with Codex and the judge mocked.

        Returns the result, the Codex command and whether the run's
        folder held skills while Codex ran.
        """
        seen: dict[str, Any] = {}

        def codex(cmd: list[str], **_: Any) -> Any:
            work = Path(cmd[cmd.index("--cd") + 1])
            seen["cmd"] = cmd
            seen["skills"] = (work / ".agents" / "skills").is_dir()
            if isinstance(reply, BaseException):
                raise reply
            return reply

        with (
            mock.patch.object(rce.subprocess, "run", side_effect=codex),
            mock.patch.object(rce, "judge", return_value=(True, "ok")),
        ):
            result = rce.run_one(CASE, arm, 0, self.args, self.out)
        return result, seen["cmd"], seen["skills"]

    def test_with_arm_gets_skills(self) -> None:
        """The with arm has skills; cost comes from the session file."""
        result, cmd, skills = self.run_case("with", done(self.codex_out))
        self.assertTrue(skills)
        self.assertIn("--ignore-user-config", cmd)
        self.assertFalse(Path(cmd[cmd.index("--cd") + 1]).exists())
        self.assertEqual(result["score"], 1.0)
        self.assertEqual(result["cost"]["calls"], 1)
        self.assertTrue(
            (self.out / "rollouts" / f"{CASE['name']}-with-0.jsonl").exists()
        )

    def test_without_arm_and_failures(self) -> None:
        """The without arm has no skills; errors and timeouts are kept."""
        result, _, skills = self.run_case("without", done("", 1))
        self.assertFalse(skills)
        self.assertEqual(result["error"], "boom")
        self.assertEqual(result["score"], 0.0)
        result, _, _ = self.run_case(
            "without", subprocess.TimeoutExpired("codex", 1)
        )
        self.assertIn("timed out", result["error"])

    def test_main_runs_and_reports(self) -> None:
        """main() runs both arms, then writes the result and report."""

        def fake(
            case: eval_cases.Case,
            arm: str,
            index: int,
            args: argparse.Namespace,
            out: Path,
        ) -> dict[str, Any]:
            del args, out
            cost = {"calls": 1, "startup": 10, "gross": 20, "net": 10}
            return {
                "case": case["name"],
                "arm": arm,
                "index": index,
                "score": 1.0 if arm == "with" else 0.5,
                "correct": arm == "with",
                "cost": cost,
                "skill_fired": arm == "with",
                "rule_read": False,
                "saw_skills": False,
                "web_searches": 1 if arm == "with" else 0,
                "error": "",
            }

        argv = ["--case", CASE["name"], "--runs", "2"]
        argv += ["--output-dir", str(self.out)]
        with (
            mock.patch.object(rce, "run_one", side_effect=fake),
            mock.patch("sys.stdout", new=StringIO()) as stdout,
        ):
            self.assertEqual(rce.main(argv), 0)
        self.assertIn(f"| {CASE['name']} | 0.50 | 1.00 |", stdout.getvalue())
        self.assertIn("Skill fired: 2/2", stdout.getvalue())
        self.assertIn("with 2/2, without 0/2", stdout.getvalue())
        data = json.loads((self.out / "result.json").read_text())
        self.assertEqual(len(data["runs"]), 4)

    def test_main_rejects_unknown_case(self) -> None:
        """A glob that matches no case exits 2."""
        with mock.patch("sys.stderr", new=StringIO()):
            self.assertEqual(rce.main(["--case", "nope-*"]), 2)


if __name__ == "__main__":
    unittest.main()
