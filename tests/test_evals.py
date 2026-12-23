"""The eval suite is well formed and runs against a scratch copy."""

import re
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

import eval_cases  # noqa: E402
import run_evals  # noqa: E402

SKILLS = ROOT / "plugins" / "pgedge-postgres" / "skills"


class EvalCasesTest(unittest.TestCase):
    """Checks the case table and the files it writes."""

    def test_cases_are_well_formed(self) -> None:
        """Names are unique, skills exist and each case has graders."""
        names = [case["name"] for case in eval_cases.CASES]
        self.assertEqual(len(names), len(set(names)))
        for case in eval_cases.CASES:
            with self.subTest(case=case["name"]):
                if case["skill"]:
                    self.assertTrue((SKILLS / case["skill"]).is_dir())
                else:
                    self.assertEqual(case["tags"], ["negative"])
                self.assertGreaterEqual(len(case["graders"]), 2)
                self.assertNotIn("skill-fired", case["graders"])
                self.assertNotIn("rule-read", case["graders"])

    def test_write_creates_every_case(self) -> None:
        """write() lays out a prompt, LLM graders and a skill check."""
        root = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, root)
        stale = root / "evals" / "cases" / "stale"
        stale.mkdir(parents=True)
        eval_cases.write(root)
        self.assertFalse(stale.exists())
        for case in eval_cases.CASES:
            case_dir = root / "evals" / "cases" / case["name"]
            prompt = (case_dir / "prompt.md").read_text()
            self.assertIn(f"name: {case['name']}", prompt)
            graders = sorted(p.stem for p in (case_dir / "graders").iterdir())
            self.assertEqual(
                graders, sorted([*case["graders"], "skill-fired", "rule-read"])
            )
            skill = (case_dir / "graders" / "skill-fired.md").read_text()
            self.assertIn(case["skill"] or "any pgEdge skill", skill)

    def test_negative_grader_matches_any_skill(self) -> None:
        """The negative indicator matches a pgEdge skill, not others."""
        pattern = re.search(
            r"input_match: '(.*)'", eval_cases.ANY_SKILL_GRADER
        )
        assert pattern
        regex = re.compile(pattern.group(1))
        self.assertTrue(regex.search('"skill": "pgedge-multi-master"'))
        self.assertTrue(
            regex.search('"skill":"pgedge-postgres:pgedge-postgres-ai"')
        )
        self.assertFalse(regex.search('"skill": "pdf"'))
        negatives = [c for c in eval_cases.CASES if not c["skill"]]
        self.assertGreaterEqual(len(negatives), 2)


class RunEvalsTest(unittest.TestCase):
    """Checks the runner builds a copy, cleans up and guards its flags."""

    def run_main(
        self, argv: list[str], effect: Any = None
    ) -> tuple[int, list[str], dict[str, bool]]:
        """Run main() with the eval mocked; record the build mid-run."""
        root = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, root)
        seen: dict[str, bool] = {}
        captured: list[str] = []

        def fake_call(cmd: list[str]) -> int:
            build = Path(cmd[3])
            captured.extend(cmd)
            seen["evals"] = (build / "evals").is_dir()
            seen["skills"] = (build / "skills").is_dir()
            if effect:
                effect(Path(cmd[cmd.index("--json") + 1]))
            return 3

        with (
            mock.patch.object(run_evals, "ROOT", root),
            mock.patch.object(run_evals.subprocess, "call", fake_call),
            mock.patch("sys.stdout", new=StringIO()),
            mock.patch("sys.stderr", new=StringIO()),
        ):
            code = run_evals.main(argv)
        return code, captured, seen

    def test_runs_against_a_copy(self) -> None:
        """The plugin and cases are copied, then the copy is removed."""
        code, cmd, seen = self.run_main(["--runs", "1"])
        self.assertEqual(code, 3)
        self.assertTrue(seen["evals"] and seen["skills"])
        self.assertFalse(Path(cmd[3]).exists())
        self.assertFalse((run_evals.PLUGIN / "evals").exists())
        self.assertIn("--runs", cmd)
        self.assertIn("--keep-temp", cmd)
        self.assertEqual(
            cmd[cmd.index("--model") + 1], run_evals.DEFAULT_MODEL
        )

    def test_model_override(self) -> None:
        """A --model argument replaces the default model."""
        _, cmd, _ = self.run_main(["--model", "other"])
        self.assertEqual(cmd.count("--model"), 1)
        self.assertEqual(cmd[cmd.index("--model") + 1], "other")

    def test_reserved_flags(self) -> None:
        """Flags the runner sets itself are refused."""
        for flag in (["--json", "x"], ["--output-dir=x"]):
            with self.subTest(flag=flag):
                code, cmd, _ = self.run_main(flag)
                self.assertEqual((code, cmd), (2, []))

    def test_metrics_failure_keeps_exit_code(self) -> None:
        """A result the metrics cannot read leaves the eval's status."""

        def bad_result(path: Path) -> None:
            path.parent.mkdir(parents=True)
            path.write_text("{}")

        code, _, _ = self.run_main([], bad_result)
        self.assertEqual(code, 3)


if __name__ == "__main__":
    unittest.main()
