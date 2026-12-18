"""The eval suite is well formed and runs against a scratch copy."""

import shutil
import sys
import tempfile
import unittest
from pathlib import Path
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
                self.assertTrue((SKILLS / case["skill"]).is_dir())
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
            self.assertIn(case["skill"], skill)


class RunEvalsTest(unittest.TestCase):
    """Checks the runner builds a copy and passes arguments through."""

    def test_runs_against_a_copy(self) -> None:
        """The plugin and cases are copied; the repo plugin is untouched."""
        with mock.patch.object(
            run_evals.subprocess, "call", return_value=0
        ) as call:
            self.assertEqual(run_evals.main(["--runs", "1"]), 0)
        cmd = call.call_args.args[0]
        build = Path(cmd[3])
        self.addCleanup(shutil.rmtree, build.parent)
        self.assertTrue((build / "evals").is_dir())
        self.assertTrue((build / "skills").is_dir())
        self.assertFalse((run_evals.PLUGIN / "evals").exists())
        self.assertIn("--runs", cmd)
        self.assertEqual(
            cmd[cmd.index("--model") + 1], run_evals.DEFAULT_MODEL
        )

    def test_model_override(self) -> None:
        """A --model argument replaces the default model."""
        with mock.patch.object(
            run_evals.subprocess, "call", return_value=0
        ) as call:
            run_evals.main(["--model", "other"])
        cmd = call.call_args.args[0]
        self.addCleanup(shutil.rmtree, Path(cmd[3]).parent)
        self.assertEqual(cmd.count("--model"), 1)
        self.assertEqual(cmd[cmd.index("--model") + 1], "other")


if __name__ == "__main__":
    unittest.main()
