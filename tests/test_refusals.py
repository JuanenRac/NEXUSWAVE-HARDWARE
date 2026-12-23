"""NEXUSWAVE-HARDWARE - every refusal of the design checks, one broken field at a time.

Copyright (C) 2026 JuanenRac (Electro Hobby 3D) <electrohobby3d@gmail.com>. GPL-3.0-or-later.
"""
import contextlib
import io
import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import check_design_inputs as checks

FIELDS = checks.INTERFACE_FIELDS
APPROVED = {"name": "out", "status": "approved", "record": "r1", **dict.fromkeys(FIELDS, "stated")}
RECORD = {"id": "m1", "instrument": "i", "setup": "s", "calibration": "c", "value": 1.5, "unit": "V", "kind": "measured"}
TEST = {"id": "mpx", "criterion": "written", "result": "pass", "measurements": ["m1"]}


def interfaces(**changes):
    return checks.check_interfaces({"interfaces": [{**APPROVED, **changes}]})


def bench(records=(RECORD,), **changes):
    return checks.check_bench({"tests": [{**TEST, **changes}]}, {"measurements": list(records)})


class ItemTest(unittest.TestCase):
    def test_a_status_outside_the_list_is_refused(self):
        for status in (None, "", "Approved", "done"):
            self.assertEqual(checks.check({"items": [{"item": "x", "status": status}]}), ["x: unknown status"], status)

    def test_an_empty_record_does_not_approve(self):
        for record in (None, ""):
            entry = {"item": "x", "status": "approved", "record": record}
            self.assertEqual(checks.check({"items": [entry]}), ["x: approved without a record"])


class InterfaceTest(unittest.TestCase):
    def test_a_complete_approved_interface_passes(self):
        self.assertEqual(interfaces(), [])
        self.assertEqual(interfaces(balanced=False, adjustment=0), [], "false and zero are values")

    def test_each_field_of_an_approved_interface_needs_a_value(self):
        for field in (*FIELDS, "record"):
            for empty in (None, "", "   "):
                self.assertEqual(interfaces(**{field: empty}), [f"out: approved without {field}"], f"{field}={empty!r}")

    def test_names_and_status(self):
        self.assertEqual(interfaces(status="maybe"), ["out: unknown status"])
        self.assertEqual(checks.check_interfaces({"interfaces": [APPROVED, APPROVED]}), ["out: listed twice"])
        self.assertEqual(checks.check_interfaces({}), ["no interfaces"])


class MeasurementAndBenchTest(unittest.TestCase):
    def test_each_missing_field_of_a_record_is_named(self):
        for field in checks.MEASUREMENT_FIELDS:
            for empty in (None, "", "  "):
                record = {**RECORD, field: empty}
                self.assertIn(f"{record['id']}: {field} is missing", checks.check_measurements({"measurements": [record]}))

    def test_a_record_listed_twice(self):
        self.assertEqual(checks.check_measurements({"measurements": [RECORD, RECORD]}), ["m1: listed twice"])

    def test_a_result_needs_a_known_word_and_every_record(self):
        self.assertEqual(bench(), [])
        self.assertEqual(bench(result="fail"), [])
        self.assertEqual(bench(result="passed"), ["mpx: unknown result"])
        for used in ([], ["m2"], ["m1", "m2"], None):
            self.assertEqual(bench(measurements=used), ["mpx: a result needs measured records"], used)
        self.assertEqual(bench(criterion=""), ["mpx: a result without a criterion"])
        self.assertEqual(bench(result="not run", criterion=None, measurements=[]), [])

    def test_tests_are_listed_once_and_there_is_at_least_one(self):
        self.assertEqual(checks.check_bench({"tests": [TEST, TEST]}, {"measurements": [RECORD]}), ["mpx: listed twice"])
        self.assertEqual(checks.check_bench({}, {}), ["no tests"])


class CommandTest(unittest.TestCase):
    def test_the_command_prints_each_problem_and_fails(self):
        files = {
            "design_inputs.json": {"items": [{"item": "x", "status": "approved"}]},
            "interfaces.json": {"interfaces": [APPROVED]},
            "measurements.json": {"measurements": [{**RECORD, "kind": "simulated"}]},
            "bench_tests.json": {"tests": [TEST]},
        }
        with tempfile.TemporaryDirectory() as folder:
            for name, data in files.items():
                (Path(folder) / name).write_text(json.dumps(data), encoding="utf-8")
            printed = io.StringIO()
            with mock.patch.object(checks, "DOCS", Path(folder)), contextlib.redirect_stdout(printed):
                self.assertEqual(checks.main(), 1)
        self.assertEqual(printed.getvalue().splitlines(),
                         ["x: approved without a record", "mpx: a result needs measured records"])


if __name__ == "__main__":
    unittest.main()
