# Hallcheck usage (0.2)

The current model scope, units, examples and migration notes are maintained in
[README.md](../README.md) and [SHARED_SCHEMA.md](../SHARED_SCHEMA.md).

Use `hallcheck assess examples/record.json -o report.json` for a structured
database report. `analyze` is a conditional model calculation and does not certify
material applicability. Negative RH is passed as `--Rh=-5e-10`.

The Q1D inverse is finite at zero Hall; only the conventional reciprocal formula
diverges. A negative Hall sign does not establish above-half filling without an
explicit carrier convention and model justification. The old blanket applicability
and zero-Hall-conditioning statements are superseded.
