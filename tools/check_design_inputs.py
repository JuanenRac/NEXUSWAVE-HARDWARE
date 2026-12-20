"""NEXUSWAVE-HARDWARE - checks the design input list.

Copyright (C) 2026 JuanenRac (Electro Hobby 3D) <electrohobby3d@gmail.com>. GPL-3.0-or-later.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

STATUSES = {"undecided", "candidate", "approved"}


def check(data: dict) -> list[str]:
    """An approved item needs a record that says why."""
    problems = []
    for entry in data.get("items", []):
        if entry.get("status") not in STATUSES:
            problems.append(f"{entry.get('item')}: unknown status")
        if entry.get("status") == "approved" and not entry.get("record"):
            problems.append(f"{entry.get('item')}: approved without a record")
    if not data.get("items"):
        problems.append("no items")
    return problems


def main() -> int:
    path = Path(__file__).resolve().parents[1] / "docs" / "design_inputs.json"
    problems = check(json.loads(path.read_text(encoding="utf-8")))
    for problem in problems:
        print(problem)
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
