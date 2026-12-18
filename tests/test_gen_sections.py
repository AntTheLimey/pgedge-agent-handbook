"""The committed rule indexes match what gen_sections.py generates."""

import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

import gen_sections  # noqa: E402


class GenSectionsTest(unittest.TestCase):
    """Checks the committed indexes against the generator."""

    def test_indexes_are_current(self) -> None:
        """--check finds nothing stale."""
        args = ["--root", str(ROOT), "--check"]
        self.assertEqual(gen_sections.main(args), 0)


if __name__ == "__main__":
    unittest.main()
