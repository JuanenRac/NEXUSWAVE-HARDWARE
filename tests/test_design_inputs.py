"""NEXUSWAVE-HARDWARE - tests of the design input checks.

Copyright (C) 2026 JuanenRac (Electro Hobby 3D) <electrohobby3d@gmail.com>. GPL-3.0-or-later.
"""
import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

sys.path.insert(0, str(ROOT / "tools"))
from check_design_inputs import check, main


class DesignInputsTest(unittest.TestCase):
    def test_the_list_of_the_repository_passes(self):
        self.assertEqual(main(), 0)

    def test_approval_needs_a_record(self):
        self.assertTrue(check({"items": [{"item": "x", "status": "approved"}]}))
        self.assertTrue(check({"items": []}))


if __name__ == "__main__":
    unittest.main()
