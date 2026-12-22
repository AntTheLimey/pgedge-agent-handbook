"""gen_sections.py keeps the rule index inside each SKILL.md current."""

import shutil
import sys
import tempfile
import unittest
from io import StringIO
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

import gen_sections  # noqa: E402

SKILL = f"""---
name: demo
---

# Demo

## Rules

{gen_sections.BEGIN}

### Schema (`schema-`)
{gen_sections.END}
"""

RULE = """---
title: Index Foreign Keys
consequence: degrades
topology: any
---
"""


class GenSectionsTest(unittest.TestCase):
    """Checks the committed indexes and the generator's failures."""

    def setUp(self) -> None:
        """A repo with one skill and one rule."""
        self.root = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.root)
        self.skill = self.root / gen_sections.SKILLS / "demo"
        (self.skill / "references").mkdir(parents=True)
        (self.root / gen_sections.SKILLS / ".gitkeep").write_text("")
        (self.skill / "SKILL.md").write_text(SKILL)
        (self.skill / "references" / "schema-fk.md").write_text(RULE)

    def run_main(self, *extra: str) -> int:
        """Run main() against the temporary repo, capturing output."""
        with mock.patch("sys.stdout", new=StringIO()):
            return gen_sections.main(["--root", str(self.root), *extra])

    def test_indexes_are_current(self) -> None:
        """--check finds nothing stale in the real repo."""
        args = ["--root", str(ROOT), "--check"]
        self.assertEqual(gen_sections.main(args), 0)

    def test_writes_then_passes_check(self) -> None:
        """A stale index fails --check, is written, then passes."""
        self.assertEqual(self.run_main("--check"), 1)
        self.assertEqual(self.run_main(), 0)
        text = (self.skill / "SKILL.md").read_text()
        self.assertIn(
            "- [Index Foreign Keys](references/schema-fk.md): degrades, any",
            text,
        )
        self.assertTrue(text.startswith("---\nname: demo"))
        self.assertEqual(self.run_main("--check"), 0)

    def test_failures(self) -> None:
        """Missing markers, headings or a category stop the run."""
        rule = self.skill / "references" / "other-x.md"
        rule.write_text(RULE)
        with self.assertRaisesRegex(SystemExit, "no category"):
            self.run_main()
        rule.unlink()
        (self.skill / "SKILL.md").write_text(
            f"{gen_sections.BEGIN}\n{gen_sections.END}\n"
        )
        with self.assertRaisesRegex(SystemExit, "no category headings"):
            self.run_main()
        (self.skill / "SKILL.md").write_text("# No markers\n")
        with self.assertRaisesRegex(SystemExit, "demo: SKILL.md has no"):
            self.run_main()
        twice = "### Schema (`schema-`)\n"
        (self.skill / "SKILL.md").write_text(
            f"{gen_sections.BEGIN}\n{twice}{twice}{gen_sections.END}\n"
        )
        with self.assertRaisesRegex(SystemExit, "heading repeats"):
            self.run_main()

    def test_error_writes_nothing(self) -> None:
        """One broken skill stops the run before any file is written."""
        other = self.root / gen_sections.SKILLS / "zzz"
        other.mkdir()
        (other / "SKILL.md").write_text("# No markers\n")
        with self.assertRaises(SystemExit):
            self.run_main()
        self.assertEqual((self.skill / "SKILL.md").read_text(), SKILL)

    def test_field_reads_frontmatter_only(self) -> None:
        """A title: line in the body is not the rule's title."""
        self.assertEqual(
            gen_sections.field("no front\ntitle: x\n", "title"), ""
        )
        text = "---\ntopology: any\n---\ntitle: body\n"
        self.assertEqual(gen_sections.field(text, "title"), "")
        self.assertEqual(gen_sections.field(text, "topology"), "any")


if __name__ == "__main__":
    unittest.main()
