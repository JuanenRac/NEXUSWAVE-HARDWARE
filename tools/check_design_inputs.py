"""NEXUSWAVE-HARDWARE - checks the design inputs, the interfaces, the bench tests and the measurement records.

Copyright (C) 2026 JuanenRac (Electro Hobby 3D) <electrohobby3d@gmail.com>. GPL-3.0-or-later.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

DOCS = Path(__file__).resolve().parents[1] / "docs"
STATUSES = {"undecided", "candidate", "approved"}
INTERFACE_FIELDS = (
    "direction", "nominal_level", "maximum_level", "impedance", "balanced", "connector", "pinout", "protection", "ground_reference",
    "adjustment",
)
MEASUREMENT_FIELDS = ("id", "instrument", "setup", "calibration", "value", "unit", "kind")
KINDS = {"measured", "calculated", "estimated", "simulated"}
RESULTS = {"not run", "pass", "fail"}


def _repeated(entries: list[dict], key: str) -> list[str]:
    names = [entry.get(key) for entry in entries]
    return sorted({str(name) for name in names if names.count(name) > 1})


def _blank(value: object) -> bool:
    """Nothing stated: null or text without characters. False and zero are values."""
    return value is None or (isinstance(value, str) and not value.strip())


def check(data: dict) -> list[str]:
    """An approved item needs a record that says why."""
    problems = []
    for entry in data.get("items", []):
        if entry.get("status") not in STATUSES:
            problems.append(f"{entry.get('item')}: unknown status")
        if entry.get("status") == "approved" and not entry.get("record"):
            problems.append(f"{entry.get('item')}: approved without a record")
    problems += [f"{name}: listed twice" for name in _repeated(data.get("items", []), "item")]
    if not data.get("items"):
        problems.append("no items")
    return problems


def check_interfaces(data: dict) -> list[str]:
    """Every interface states every field, even as null; an approved one has no null and has a record."""
    entries = data.get("interfaces", [])
    problems = [f"{name}: listed twice" for name in _repeated(entries, "name")]
    for entry in entries:
        name = entry.get("name")
        problems += [f"{name}: field {field} is missing" for field in INTERFACE_FIELDS if field not in entry]
        if entry.get("status") not in STATUSES:
            problems.append(f"{name}: unknown status")
        if entry.get("status") == "approved":
            problems += [f"{name}: approved without {field}" for field in (*INTERFACE_FIELDS, "record") if _blank(entry.get(field))]
    return problems if entries else ["no interfaces"]


def check_measurements(data: dict) -> list[str]:
    """A record states instrument, setup, calibration, value, unit and how the value was obtained."""
    entries = data.get("measurements", [])
    problems = [f"{name}: listed twice" for name in _repeated(entries, "id")]
    for entry in entries:
        name = entry.get("id")
        problems += [f"{name}: {field} is missing" for field in MEASUREMENT_FIELDS if _blank(entry.get(field))]
        if entry.get("kind") not in KINDS:
            problems.append(f"{name}: unknown kind")
    return problems


def check_bench(data: dict, measurements: dict) -> list[str]:
    """A result needs a criterion written before it and records of real measurements, never of a simulation."""
    kinds = {entry.get("id"): entry.get("kind") for entry in measurements.get("measurements", [])}
    entries = data.get("tests", [])
    problems = [f"{name}: listed twice" for name in _repeated(entries, "id")]
    for entry in entries:
        name, result, used = entry.get("id"), entry.get("result"), entry.get("measurements", [])
        if result not in RESULTS:
            problems.append(f"{name}: unknown result")
        elif result != "not run":
            if not entry.get("criterion"):
                problems.append(f"{name}: a result without a criterion")
            if not used or any(kinds.get(record) != "measured" for record in used):
                problems.append(f"{name}: a result needs measured records")
    return problems if entries else ["no tests"]


def _load(name: str) -> dict:
    return json.loads((DOCS / name).read_text(encoding="utf-8"))


def main() -> int:
    measurements = _load("measurements.json")
    problems = check(_load("design_inputs.json"))
    problems += check_interfaces(_load("interfaces.json"))
    problems += check_measurements(measurements)
    problems += check_bench(_load("bench_tests.json"), measurements)
    for problem in problems:
        print(problem)
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
