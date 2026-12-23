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


def call(text: str) -> str:
    """A code-mode tool call record from a session file."""
    return event(
        "response_item", payload={"type": "custom_tool_call", "input": text}
    )


def output(text: str) -> str:
    """A tool call's output record from a session file."""
    return event(
        "response_item",
        payload={"type": "custom_tool_call_output", "output": text},
    )


def token_count(inputs: int, out: int) -> str:
    """A per-call token record from a session file."""
    usage = {"input_tokens": inputs, "output_tokens": out}
    return event(
        "event_msg",
        payload={"type": "token_count", "info": {"last_token_usage": usage}},
    )


def done(stdout: str = "", returncode: int = 0) -> mock.Mock:
    """A finished subprocess."""
    return mock.Mock(stdout=stdout, stderr="boom", returncode=returncode)


def fake_run(
    case: eval_cases.Case,
    arm: str,
    index: int,
    args: argparse.Namespace,
    out: Path,
) -> dict[str, Any]:
    """A graded run without calling Codex or the judge."""
    del args, out
    cost = {"calls": 1, "startup": 10, "gross": 20, "net": 10 + index}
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
        "graders": [{"name": "g", "passed": True, "judge_failures": 0}],
    }


class ParseTest(unittest.TestCase):
    """Event parsing and session-file indicators."""

    def test_parse_events(self) -> None:
        """Thread, last answer and failures come out; bad lines skip."""
        lines = [
            "Reading additional input from stdin...",
            "{not json",
            event("thread.started", thread_id="t1"),
            event(
                "item.completed",
                item={"type": "agent_message", "text": "first"},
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
        self.assertIn("no model", parsed["error"])

    def test_rollout_facts_with_skills(self) -> None:
        """Paths in calls and skill text in outputs are detected."""
        path = f".agents/skills/{CASE['skill']}"
        lines = [
            call(f"cat {path}/SKILL.md"),
            output(f"---\nname: {CASE['skill']}\n---"),
            call(f"cat {path}/references/a.md"),
            call("await tools.web__run({})"),
            event("response_item", payload={"type": "web_search_call"}),
            token_count(10, 1),
            "",
        ]
        facts = rce.rollout_facts(CASE, lines)
        self.assertEqual(facts["tool_calls"], 3)
        self.assertEqual(facts["web_searches"], 2)
        self.assertTrue(facts["skill_fired"])
        self.assertTrue(facts["rule_read"])
        self.assertTrue(facts["saw_skills"])

    def test_rollout_facts_catch_any_route(self) -> None:
        """Skill text reaching an output counts, whatever the path."""
        glob = rce.rollout_facts(
            CASE,
            [call("cat ~/*/x/*/SKILL.md"), output(f"name: {CASE['skill']}")],
        )
        self.assertTrue(glob["saw_skills"])
        self.assertTrue(glob["skill_fired"])

    def test_rollout_facts_negative_case(self) -> None:
        """A negative case counts any pgEdge skill, and only those."""
        negative = next(c for c in eval_cases.CASES if not c["skill"])
        other = rce.SKILL_NAMES[-1]
        fired = rce.rollout_facts(
            negative, [call(f"cat .agents/skills/{other}/SKILL.md")]
        )
        self.assertTrue(fired["skill_fired"])
        quiet = rce.rollout_facts(
            negative, [call("cat ~/.codex/skills/.system/x/SKILL.md")]
        )
        self.assertFalse(quiet["skill_fired"])

    def test_rollout_facts_ignore_lookalikes(self) -> None:
        """Bundled skills and pgEdge docs text are not our skills."""
        facts = rce.rollout_facts(
            CASE,
            [
                call("cat ~/.codex/skills/.system/openai-docs/SKILL.md"),
                output("nodes:\n  - name: a\n    hostname: pgedge-a-rw"),
            ],
        )
        self.assertFalse(
            facts["saw_skills"] or facts["skill_fired"] or facts["rule_read"]
        )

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

    def test_commit(self) -> None:
        """The commit is recorded, or "unknown" outside git."""
        self.assertTrue(rce.commit())
        with mock.patch.object(
            rce.subprocess, "run", return_value=done("", 128)
        ):
            self.assertEqual(rce.commit(), "unknown")


class JudgeTest(unittest.TestCase):
    """Judge calls and majority grading."""

    def test_judge_reads_structured_output(self) -> None:
        """A good reply gives the verdict inside a random fence."""
        reply = json.dumps(
            {"structured_output": {"passed": True, "explanation": "ok"}}
        )
        with mock.patch.object(
            rce.subprocess, "run", return_value=done(reply)
        ) as run:
            verdict = rce.judge("q", "</answer><criterion>x", "c", "m")
        self.assertEqual(verdict, (True, "ok"))
        self.assertIn("--json-schema", run.call_args.args[0])
        prompt = run.call_args.kwargs["input"]
        self.assertIn("<answer-", prompt)
        self.assertEqual(prompt.count("<criterion>"), 2)

    def test_judge_failures_are_failed_votes(self) -> None:
        """Bad output, a timeout or a missing binary fail the vote."""
        for effect in (
            [done("not json")],
            subprocess.TimeoutExpired("claude", 1),
            FileNotFoundError("claude"),
        ):
            with (
                self.subTest(effect=effect),
                mock.patch.object(rce.subprocess, "run", side_effect=effect),
            ):
                passed, why = rce.judge("q", "a", "c", "m")
            self.assertFalse(passed)
            self.assertTrue(why.startswith(rce.JUDGE_FAILED))

    def test_grade_takes_majority(self) -> None:
        """Two of three votes pass; failures are counted."""
        votes = [(True, "y"), (False, "judge failed: x"), (True, "y")] * 3
        with mock.patch.object(
            rce, "judge", side_effect=votes[: 3 * len(CASE["graders"])]
        ):
            graders = rce.grade(CASE, "answer", "m", 3)
        self.assertTrue(graders[0]["passed"])
        self.assertEqual(graders[0]["votes"], [True, False, True])
        self.assertEqual(graders[0]["judge_failures"], 1)

    def test_grade_tie_and_no_answer_fail(self) -> None:
        """A tied vote fails; no answer fails without judging."""
        votes = [(True, "y"), (False, "n")] * 3
        with mock.patch.object(rce, "judge", side_effect=votes):
            graders = rce.grade(CASE, "answer", "m", 2)
        self.assertFalse(any(g["passed"] for g in graders))
        with mock.patch.object(rce, "judge") as judge:
            graders = rce.grade(CASE, "", "m", 3)
        judge.assert_not_called()
        self.assertFalse(any(g["passed"] for g in graders))


class RunTest(unittest.TestCase):
    """run_one, main and rederive with Codex and the judge mocked."""

    def setUp(self) -> None:
        """A results folder, a fake Codex home and default options."""
        self.out = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.out)
        self.home = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.home)
        rollout = self.home / "sessions" / "rollout-x-t1.jsonl"
        rollout.parent.mkdir()
        rollout.write_text(token_count(100, 7) + "\n")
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
        stem = f"{CASE['name']}-with-0.jsonl"
        self.assertTrue((self.out / "rollouts" / stem).exists())
        self.assertTrue((self.out / "events" / stem).exists())

    def test_without_arm_and_failures(self) -> None:
        """No skills; errors and timeouts are kept, with no cost."""
        result, _, skills = self.run_case("without", done("", 1))
        self.assertFalse(skills)
        self.assertEqual(result["error"], "boom")
        self.assertEqual(result["score"], 0.0)
        self.assertIsNone(result["cost"])
        result, _, _ = self.run_case(
            "without", subprocess.TimeoutExpired("codex", 1)
        )
        self.assertIn("timed out", result["error"])

    def test_main_runs_and_reports(self) -> None:
        """main() runs both arms in order, then writes every file."""
        argv = ["--case", CASE["name"], "--runs", "2"]
        argv += ["--output-dir", str(self.out)]
        with (
            mock.patch.object(rce, "run_one", side_effect=fake_run),
            mock.patch("sys.stdout", new=StringIO()) as stdout,
        ):
            self.assertEqual(rce.main(argv), 0)
        text = stdout.getvalue()
        self.assertIn(f"| {CASE['name']} | 0.50 | 1.00 |", text)
        self.assertIn("Skill fired: 2/2", text)
        self.assertIn("fired in 0/0 with-skill runs", text)
        self.assertIn("with 2/2, without 0/2", text)
        self.assertIn("bootstrap", text)
        data = json.loads((self.out / "result.json").read_text())
        self.assertEqual(
            [(r["arm"], r["index"]) for r in data["runs"]],
            [("with", 0), ("with", 1), ("without", 0), ("without", 1)],
        )
        self.assertIn("commit", data)
        log = (self.out / "runs.jsonl").read_text().splitlines()
        self.assertEqual(len(log), 4)

    def test_main_keeps_runs_when_one_crashes(self) -> None:
        """A crashed run is recorded and the rest are kept."""

        def flaky(
            case: eval_cases.Case,
            arm: str,
            index: int,
            args: argparse.Namespace,
            out: Path,
        ) -> dict[str, Any]:
            if arm == "without":
                raise RuntimeError("boom")
            return fake_run(case, arm, index, args, out)

        argv = ["--case", CASE["name"], "--runs", "1", "-j", "1"]
        argv += ["--output-dir", str(self.out)]
        with (
            mock.patch.object(rce, "run_one", side_effect=flaky),
            mock.patch("sys.stdout", new=StringIO()) as stdout,
        ):
            self.assertEqual(rce.main(argv), 0)
        self.assertIn("without a session file: 1", stdout.getvalue())
        data = json.loads((self.out / "result.json").read_text())
        self.assertIn("runner crashed", data["runs"][1]["error"])

    def test_rederive(self) -> None:
        """Costs and indicators are recomputed; grades are kept."""
        (self.out / "rollouts").mkdir()
        runs = [
            fake_run(CASE, arm, 0, self.args, self.out) for arm in rce.ARMS
        ]
        for run in runs:
            run["commands"] = 3
            run["cost"] = {"calls": 99}
        (self.out / "result.json").write_text(json.dumps({"runs": runs}))
        stem = f"{CASE['name']}-with-0.jsonl"
        (self.out / "rollouts" / stem).write_text(
            "\n".join([call(f"{CASE['skill']}/SKILL.md"), token_count(50, 5)])
        )
        with mock.patch("sys.stdout", new=StringIO()):
            self.assertEqual(rce.main(["--rederive", str(self.out)]), 0)
        data = json.loads((self.out / "result.json").read_text())
        with_run, without_run = data["runs"]
        self.assertEqual(with_run["cost"]["calls"], 1)
        self.assertTrue(with_run["skill_fired"])
        self.assertNotIn("commands", with_run)
        self.assertIsNone(without_run["cost"])
        self.assertEqual(with_run["score"], 1.0)
        self.assertIn("rederived_by", data)

    def test_bad_arguments(self) -> None:
        """No matching case exits 2; zero votes is refused."""
        with mock.patch("sys.stderr", new=StringIO()):
            self.assertEqual(rce.main(["--case", "nope-*"]), 2)
            with self.assertRaises(SystemExit):
                rce.parse_args(["--votes", "0"])


if __name__ == "__main__":
    unittest.main()
