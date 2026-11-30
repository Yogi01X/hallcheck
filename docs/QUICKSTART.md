# HallCheck quickstart

## 1. View validated examples without Python

Download or clone the repository and open
`docs/literature_trial/dashboard.html` in a browser. The page contains nine
literature records, verdicts, extracted values and manual review checkboxes.
No installation is required for this step.

## 2. Install

Python 3.9 or later is required.

```bash
python -m pip install .
```

For tests and visual assets:

```bash
python -m pip install ".[test,plot]"
```

## 3. Run the built-in checks and one example

```bash
hallcheck check
hallcheck assess examples/record.json -o report.json
```

The example is a reported PBTTT point, not an independent raw-data validation.
The report contains `verdict`, `corrected`, `checks` and `provenance`.

## 4. Assess a new record

Copy `examples/record.json` and replace the Hall coefficient, source and
scientific options. A minimal applicable record has this structure:

```json
{
  "schema_version": "0.2.0",
  "record_id": "my_sample_300K",
  "source": {
    "type": "measured_point",
    "location": "local experiment, measurement identifier",
    "limitations": "State extraction and experimental limitations here."
  },
  "measurement": {"technique": "hall", "temperature_K": 300},
  "hall": {
    "RH_m3_C": 5.32e-9,
    "sigma_S_cm": 300.0
  },
  "analysis_options": {
    "material_preset": "PBTTT",
    "carrier_type": "hole",
    "transport_regime": "near_metallic",
    "band_model": "q1d_single_band",
    "model_evidence": "Document the evidence for these assumptions."
  }
}
```

Run:

```bash
hallcheck assess my_record.json -o my_report.json
```

For a negative value on the command line, use `--Rh=-5e-10`; JSON accepts the
signed number directly.

## 5. Read the result before database ingestion

- `corrected` is non-null only when input and model applicability are valid.
- `UNRELIABLE` can refer to conventional extraction, not necessarily the Hall
  measurement itself.
- `INSUFFICIENT DATA` identifies missing structure, applicability or branch
  justification; do not fill these fields by guesswork.
- `NOT APPLICABLE` means the selected Q1D framework is outside its scope.
- Missing uncertainty is listed under `hall.uncertainty`; it is not zero.

For directory batch processing:

```bash
hallcheck assess records/ -o reports/
```

Each input produces a separate `<source-name>.report.json`. Invalid rows do not
overwrite the input records. HallCheck writes database-ready JSON but does not
connect to or write into a database itself.
