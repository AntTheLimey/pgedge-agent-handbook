"""The committed rule indexes match what gen_sections.py generates."""

import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

import gen_sections  # noqa: E402


class GenSectionsTest(unittest.TestCase):
    def test_indexes_are_current(self):
        self.assertEqual(gen_sections.main(["--root", str(ROOT), "--check"]), 0)


if __name__ == "__main__":
    unittest.main()
