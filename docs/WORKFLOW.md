# End-to-end workflow and interaction boundaries

## Artifact flow

| Stage | Input | Output | Automatic or manual | Failure recovery |
|---|---|---|---|---|
| Record preparation | Source DOI/location, measured Hall values and units | One strict JSON record | Manual source transcription; automatic schema shape checks | Correct the original JSON; do not edit generated reports |
| Input validation | `hall`, `measurement`, `analysis_options` | Input validity and named checks | Automatic | Fix the exact named field and rerun the same record |
| Applicability gate | Carrier type, transport regime, band model and evidence | Applicability state | Caller supplies; HallCheck enforces | Add evidence or stop; do not infer applicability from sign alone |
| Structure scale | `a,b,c`, `n_ref_cm3` or explicit preset | Site density and configuration | Automatic after caller selects source | Supply the missing scale; never substitute another material's preset |
| Q1D analysis | Valid applicable record | Candidate density, conventional comparison and mobility when available | Automatic | Inspect `hall.branch` and `hall.conventional_comparison` |
| Uncertainty | Optional Hall and structural components | Separate uncertainty components or explicit missing list | Automatic propagation; caller supplies measurements | Add missing components and rerun; absent uncertainty is not zero |
| Report | Completed analysis | Schema-checked JSON with input hash and rule versions | Automatic | The source record remains unchanged; rerun idempotently |
| Human review | JSON report and source | Browser-local review checklist and optional exported review JSON | Manual | Checkboxes persist locally where browser storage is available; export state for audit |
| Database handoff | Original record, JSON report and review state | Database-ready files | External host responsibility | HallCheck does not perform direct database writes |

## Minimal closed loop

```bash
hallcheck assess examples/record.json -o report.json
python examples/make_trial_dashboard.py
```

For new records, keep `record.json`, `report.json` and the exported review state
as separate versioned artifacts. Re-running assessment never requires copying
values manually from one report into the next step.

## Interaction simplification

### Automated

- Unit conversion, finite-input checks and strict JSON serialisation.
- Site-density calculation after the caller chooses its source.
- Q1D inversion, conventional comparison and first-order uncertainty propagation.
- Input hashing, stable rule IDs, schema validation and batch row isolation.

### One consolidated scientific confirmation

The caller must supply or confirm `carrier_type`, `transport_regime`,
`band_model`, structural scale and, where relevant, `allow_above_half`. These
choices can be reviewed together in the same record, but must not be silently
guessed by an Agent.

### Optional/advanced

Custom two-dimensional numerics, material-specific charge limits and figure
regeneration are not required for the standard assessment path.

## Scope boundaries

The workflow starts with a structured Hall point, not raw Hall-voltage curve
fitting. It ends with database-ready files, not a direct database transaction.
Independent raw-curve validation, external-user evaluation and remote telemetry
are not part of the current execution. No scientific record or review state is
uploaded by the dashboard.
