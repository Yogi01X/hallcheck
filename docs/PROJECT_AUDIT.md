# HallCheck project audit

Baseline commit: `7573a1a`. Audit scale: 0 = no evidence; 5 = strong,
independently reproducible evidence. This is a pre-optimization snapshot.
External-user recruitment was **not performed** and is explicitly excluded from
the current execution scope.

| Area | Score | Evidence and limitation |
|---|---:|---|
| Existing-solutions research | 3/5 | `docs/EVALUATION.md` records a dated GitHub search and four adjacent projects; `docs/LITERATURE_TRIAL.md` covers nine literature records. Search queries, complete result sets, inclusion criteria and archived revisions are not yet systematic. |
| Demonstrated differences | 3/5 | Applicability gates, finite zero-Hall handling and versioned provenance are implemented in `src/hallcheck/`. These establish feature/workflow differences, not superior performance over every existing solution. |
| Evaluation with baselines | 3/5 | `evaluation/` contains exact prompts, raw responses, expectations, scoring and CI replay. The Agent comparison remains seven cases and one run per arm; the simple-Prompt arm ties HallCheck on the measured metrics. |
| End-to-end workflow | 4/5 | JSON, batch, CLI, plugin and dashboard artifacts exist. At baseline, runtime envelope validation was not called by `finish`, and dashboard review state was not persistent. |
| Continuous external-user use | 1/5 | No external-user deployment, repeated usage or user failure logs are present. Nine external literature records are not external-user evidence. Recruitment is not performed in this phase. |
| Interaction weight | 3/5 | Single-command assessment and batch processing exist. Scientific assumptions remain appropriately caller-supplied. The baseline dashboard contained an unsupported timing statement and nonpersistent checkboxes. |
| Open reproducibility | 2/5 | Source, prompts, records and reports are internally reproducible. The private repository prevents open external reproduction; exact baseline model and sampling metadata are not exposed by the runner. |
| Unresolved hard constraints | 2/5 | Independent raw curve data, repeated multi-model Agent runs and caller-justified applicability remain unresolved. Reported-point checks are not raw-curve validation. |

**Total: 21/40.**

## Weakest areas and minimum permitted actions

1. **External-user use:** maintain an internal failure register during this phase;
   do not represent it as external-user evidence and do not initiate recruitment.
2. **Reproducibility:** retain exact prompts, available environment metadata and
   commit identifiers; state that the exact host model identifier and sampling
   settings are unavailable. Private access remains a user-controlled constraint.
3. **Hard constraints:** expand deterministic boundary coverage now. Raw
   curve-level validation remains blocked until a genuinely independent dataset
   is available; another reported point is not a substitute.

## Engineering corrections triggered by the audit

- Invoke the portable report-envelope validator whenever a report is finished.
- Remove the unsupported dashboard timing claim.
- Persist review checkboxes locally in the browser and allow a JSON state export;
  no remote telemetry or scientific-data upload is introduced.
- Add deterministic boundary tests for false acceptance, false refusal and
  numerical accuracy.

## Execution status after the baseline audit

- Report-envelope validation is now invoked by `finish`.
- Dashboard review state is browser-local and exportable; the unsupported timing
  claim has been removed.
- The deterministic boundary suite passes 70/70 with zero false acceptance or
  refusal and is included in CI.
- Quickstart, artifact flow, failure recovery, search log and available runtime
  metadata are now documented.
- External-user recruitment and independent raw-curve validation remain
  unexecuted. A 24-task, three-repeat same-host Agent pilot is now complete;
  larger multi-model confirmatory evaluation remains open. No external-use claim
  is made.
