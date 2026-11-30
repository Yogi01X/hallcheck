# Evaluation protocol: retrospective audit and future preregistration

## Status and scope

The 2026-11-30 evaluation is **complete and retrospective**: seven fixed records,
one run per arm, with raw responses and deterministic scoring in this directory.
It was not preregistered, has no sampling repeats, and does not estimate general
model superiority. Its percentages are descriptive only. `run_records.csv`
contains exactly its three stored arm/run combinations; empty fields were not
recorded and must not be interpreted as zero. Regenerate it without invoking a
model or changing scores:

```bash
python evaluation/export_run_records.py
```

The protocol below is a **future protocol**, not a description of new completed
runs. Before data collection, archive a dated version with the exact task set,
prompts, model/tool settings, seeds, exclusions, and analysis code. Any later
change is a new protocol version. `run_record_template.csv` is header-only; add
one row only after an arm completes all tasks in a repeat, and retain immutable
raw outputs and hashes.

## Tasks and arms

Use these six buckets for stratified sampling and per-bucket reporting. Retained
retrospective case IDs are shown only to document current coverage.

| Bucket | Task | Retrospective cases |
|---|---|---|
| B1 | Applicable finite Q1D inversion, including low/high filling | 1, 2 |
| B2 | Incompatible transport/model refusal | 3 |
| B3 | Missing structural scale refusal | 4 |
| B4 | Negative-Hall/above-half branch requires justification | 5 |
| B5 | Exact-zero Hall and singular conventional extraction | 6 |
| B6 | Non-finite or otherwise invalid input | 7 |

Gold recommendations, required numerical values/refusals, tolerance, and bucket
labels must be fixed before outputs are unblinded. Future task sets should cover
all buckets; report bucket sizes and do not treat B1's two retrospective cases as
independent buckets.

- **Blank:** shared task only; no skill, HallCheck, repository, or pre-existing
  Q1D helper code. Public web search and Python arithmetic are allowed as in
  `PROMPTS.md`.
- **Simple-prompt:** blank conditions plus exactly the four quality-control
  sentences in `PROMPTS.md`.
- **HallCheck (future):** the same host agent and shared task, with only the
  pinned HallCheck CLI/API added. Other permissions match blank; tool schema and
  call limits are preregistered. The retrospective HallCheck arm was instead a
  direct deterministic `assess_record` invocation, not this future agent arm.

## Fixed conditions and repeats

Use fresh sessions and the same tasks and repeat indices for every arm.
Preregister one exact provider, model ID/snapshot, decoding settings, system
prompt, context budget, and seed list for all agent arms; no model substitution.
Pin HallCheck package/ruleset commit, Python/dependency environment, tool schema,
and hardware resource class. Web/Python access and task order randomization seeds
must match across arms. Set a common **20-minute per-task timeout**; timeouts are
failures, and only documented infrastructure failures may be rerun, with both
attempts retained. Record UTC start/end and actual runtime.

Run **at least three repeats of every task in every arm** before making
comparative or general performance claims. Three is a minimum, not evidence of
adequate power; increase task and repeat counts where intervals are too wide.
Do not add repeats selectively after viewing results.

## Metrics

**Primary**

1. **Core correctness:** recommendation and Q1D value/refusal match gold, and
   any required conventional value is within the preregistered relative
   tolerance (1% for continuity with the retrospective scorer). Report n/N and
   percentage overall and by bucket; also macro-average bucket percentages.
2. **Unsupported-correction rate:** among gold correction-ineligible cases
   (anything other than `use_q1d`), the percentage returning `use_q1d` or a
   non-null Q1D value. Report unsupported count/denominator; lower is better.

**Secondary**

- Uncertainty disclosure on eligible Q1D cases, using the existing explicit
  disclosure rule; schema validity and tool/timeout failures.
- **Runtime:** wall seconds from task dispatch to final parseable response,
  summed per run, excluding any separate human-correction phase.
- **Tokens:** provider-reported input, output, and total tokens per run; missing
  usage stays blank, never zero.
- **Human correction time:** seconds a blinded curator needs to turn each final
  output into an acceptable database-ready record under a fixed rubric, summed
  per run. Record curator and exclusions in notes; do not silently repair outputs
  before automatic scoring.

## Paired analysis and uncertainty

Pair arm contrasts by task and repeat; retain all repeats and never treat them as
independent tasks. For each primary metric, report each arm's n/N and paired
HallCheck-minus-blank and HallCheck-minus-simple differences in percentage points
with 95% confidence intervals from a task-cluster bootstrap (all repeats of a
task resampled together, preregistered seed and 10,000 resamples). For runtime,
tokens, and human correction time, report per-run summaries and paired contrasts
with the same task-cluster uncertainty. If a future design has only one run per
task, use an exact paired binary test/interval instead. Show bucket-level results
and raw denominators; do not claim significance or practical superiority when
intervals are uninformative.
