"""CI and release run the gates. A gate a workflow never runs passes."""

import unittest
from pathlib import Path

WORKFLOWS = Path(__file__).resolve().parent.parent / ".github" / "workflows"


class WorkflowTest(unittest.TestCase):
    def test_workflows_run_the_gates(self):
        cases = [
            ("ci.yml", "make test"),
            ("ci.yml", "make lint"),
            ("ci.yml", "github.base_ref == 'release'"),
            ("release.yml", 'check_repo.py --tag "$GITHUB_REF_NAME"'),
            ("release.yml", "make test"),
            ("release.yml", "merge-base --is-ancestor"),
            ("release.yml", '"$GITHUB_SHA:refs/heads/release"'),
        ]
        for name, needle in cases:
            with self.subTest(workflow=name, needle=needle):
                self.assertIn(needle, (WORKFLOWS / name).read_text())

    def test_release_push_is_never_forced(self):
        text = (WORKFLOWS / "release.yml").read_text()
        self.assertNotIn("--force", text)
        self.assertNotIn("+$GITHUB_SHA", text)


if __name__ == "__main__":
    unittest.main()
