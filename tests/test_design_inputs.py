"""NEXUSWAVE-HARDWARE - tests of the design input checks.

Copyright (C) 2026 JuanenRac (Electro Hobby 3D) <electrohobby3d@gmail.com>. GPL-3.0-or-later.
"""
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
from check_design_inputs import check, check_bench, check_interfaces, check_measurements, main


class DesignInputsTest(unittest.TestCase):
    def test_the_list_of_the_repository_passes(self):
        self.assertEqual(main(), 0)

    def test_approval_needs_a_record(self):
        self.assertTrue(check({"items": [{"item": "x", "status": "approved"}]}))
        self.assertTrue(check({"items": []}))

    def test_an_item_is_listed_once(self):
        entry = {"item": "x", "status": "undecided"}
        self.assertEqual(check({"items": [entry, entry]}), ["x: listed twice"])

    def test_an_approved_interface_has_every_field_and_a_record(self):
        fields = ("direction", "nominal_level", "maximum_level", "impedance", "balanced", "connector", "pinout", "protection",
                  "ground_reference", "adjustment")
        entry = {"name": "out", "status": "undecided", **dict.fromkeys(fields)}
        self.assertEqual(check_interfaces({"interfaces": [entry]}), [])
        self.assertEqual(len(check_interfaces({"interfaces": [{**entry, "status": "approved"}]})), len(fields) + 1)
        del entry["pinout"]
        self.assertEqual(check_interfaces({"interfaces": [entry]}), ["out: field pinout is missing"])
        self.assertTrue(check_interfaces({"interfaces": []}))

    def test_a_measurement_states_how_it_was_obtained(self):
        record = {"id": "m1", "instrument": "i", "setup": "s", "calibration": "c", "value": 0, "unit": "V", "kind": "measured"}
        self.assertEqual(check_measurements({"measurements": [record]}), [])
        self.assertEqual(check_measurements({"measurements": [{**record, "kind": "guessed"}]}), ["m1: unknown kind"])
        self.assertEqual(check_measurements({"measurements": [{**record, "unit": ""}]}), ["m1: unit is missing"])

    def test_a_simulation_never_passes_a_bench_test(self):
        test = {"id": "mpx", "criterion": "written", "result": "pass", "measurements": ["m1"]}
        for kind, problems in (("measured", 0), ("simulated", 1), ("estimated", 1)):
            found = check_bench({"tests": [test]}, {"measurements": [{"id": "m1", "kind": kind}]})
            self.assertEqual(len(found), problems, kind)
        self.assertEqual(len(check_bench({"tests": [{**test, "criterion": None, "measurements": []}]}, {})), 2)


if __name__ == "__main__":
    unittest.main()
