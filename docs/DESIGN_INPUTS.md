# Design inputs

The list is in `design_inputs.json`. Candidates are not decisions. An item becomes `approved` only with a `record` that says why.

The external interfaces are in `interfaces.json`: each one states direction, levels, impedance, balance, connector, pinout, protection, ground reference and adjustment, `null` while unknown. `python tools/check_design_inputs.py` refuses an approved interface with an unknown field.
