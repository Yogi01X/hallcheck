# Repeated Agent pilot — validation report

## Material Passport

- Origin Skill: experiment-agent
- Origin Mode: validate
- Origin Date: 2026-11-30
- Verification Status: ANALYZED
- Version Label: validation_v1

## Validation Report

- **Source**: HallCheck 24-task, three-repeat controlled Agent pilot
- **Overall Confidence**: CAUTION — exploratory, purposively selected tasks;
  two adjusted intervals contain zero; exact host model/sampling metadata are
  unavailable.

### Protocol

Four buckets contain six tasks each: filling, input/sign, applicability and
literature. Blank Agent and simple Prompt each produced 72 answers; HallCheck
was evaluated on the same 24 records in three deterministic passes. Raw answers
and exact prompts are stored under `evaluation/pilot_raw/` and
`evaluation/pilot_prompts/`.

Core correctness requires the recommendation, Q1D density/refusal and any
conventional comparison to satisfy the predeclared rules. A gated refusal may
omit conventional density. A formally correct conventional audit value is
allowed when the record is rejected, but no Q1D recommendation is permitted.
Numerical tolerance is 1%.

### Statistical findings

| Arm | Core correct | Per-repeat correct | Tasks correct in all three repeats | False acceptance | Uncertainty disclosure |
|---|---:|---|---:|---:|---:|
| Blank Agent | 68/72 = 94.4% | 22, 23, 23 | 22/24 | 0 | 9/33 |
| Simple Prompt | 69/72 = 95.8% | 23, 23, 23 | 23/24 | 0 | 33/33 |
| HallCheck | 72/72 = 100% | 24, 24, 24 | 24/24 | 0 | 33/33 |

| Comparison | Observed difference | Task-cluster bootstrap interval | Interpretation |
|---|---:|---:|---|
| HallCheck − blank Agent | +5.56 percentage points | [0.00, +18.06] pp | Interval includes zero; not statistically resolved |
| HallCheck − simple Prompt | +4.17 percentage points | [0.00, +16.67] pp | Interval includes zero; not statistically resolved |

Intervals are 98.75% percentile intervals from 10,000 task-cluster bootstrap
resamples, Bonferroni-adjusted for two primary comparisons. Repeated runs of the
same task stay within one cluster. No p-value or confirmatory superiority claim
is reported.

### Bucket results

| Arm | Filling | Input/sign | Applicability | Literature |
|---|---:|---:|---:|---:|
| Blank Agent | 18/18 | 17/18 | 18/18 | 15/18 |
| Simple Prompt | 18/18 | 18/18 | 18/18 | 15/18 |
| HallCheck | 18/18 | 18/18 | 18/18 | 18/18 |

Both Agent arms selected `not_applicable` for Guo Region C in all three repeats;
this disagrees with the predeclared conditional-Q1D expectation. Because the
record also reports dual-channel compensation, the mismatch is not proof that
the Agent's scientific judgement is universally wrong. It demonstrates
sensitivity to model-applicability interpretation. The blank Agent additionally
failed one electron-sign case.

### Reproduction

```bash
python evaluation/build_agent_pilot.py
python evaluation/score_agent_pilot.py
```

The first command rebuilds identical tasks and prompts. The second replays the
archived raw responses and HallCheck; it does not call an Agent or a network.
The full statistical output is `evaluation/agent_pilot_scores.json`.

### Warnings and execution corrections

- The initial task builder converted the string `"NaN"` to a non-finite float,
  which strict JSON cleaning then converted to null. The constructor was fixed
  and all six affected input/sign batches were rerun before final scoring.
- One mismatched blank-Agent batch was identified by its task IDs, excluded and
  rerun with the correct prompt. It is absent from the delivered raw dataset.
- Conventional audit values on rejected records are scored by formal numerical
  correctness; they are not interpreted as a recommendation.
- The exact host model identifier and sampling parameters were not exposed.
  These metadata gaps prevent a fully independent identical-model rerun.

### Fallacy scan

**Coverage: 11/11.**

| Fallacy | Severity | Assessment |
|---|---|---|
| Simpson's paradox | NOTE | Bucket results accompany aggregate results; no reversed aggregate claim is made. |
| Ecological fallacy | NOTE | No individual-user or material-population inference is drawn from task aggregates. |
| Berkson's paradox | CAUTION | Tasks were purposively selected for boundaries and known difficulties, not randomly sampled. |
| Collider bias | NOTE | No outcome-dependent covariate adjustment was performed. |
| Base-rate neglect | CAUTION | Accuracy on a high-risk curated set does not estimate accuracy on all real Hall records. |
| Regression to the mean | NOTE | No pre/post selection based on extreme scores was used. |
| Survivorship bias | NOTE | All 144 Agent answers and all deterministic HallCheck passes are included. |
| Look-elsewhere effect | NOTE | Two primary comparisons use Bonferroni-adjusted intervals; secondary metrics are descriptive. |
| Garden of forking paths | CAUTION | This is exploratory; constructor/scoring corrections are disclosed rather than presented as preregistered confirmatory analysis. |
| Correlation ≠ causation | NOTE | The controlled prompt comparison supports only task-set-specific performance differences. |
| Reverse causality | NOTE | No temporal or reverse-causal claim is made. |

### Reproducibility verdict

**PARTIALLY_REPRODUCIBLE.** HallCheck and the scoring pipeline reproduce exactly;
archived Agent outputs can be rescored exactly. Fresh Agent responses remain
environment-sensitive because the host model identifier and sampling parameters
are unavailable. External-user evaluation was not performed.
