# Agent-benchmark prompts

Date: 2026-11-30. One run per arm, same host model, no sampling repeats. Both
agents were explicitly forbidden to load skills, inspect local repositories, or
use HallCheck or pre-existing Q1D helper code. Public web search and Python
arithmetic were allowed. The small task set is a workflow check, not a general
model ranking or a statistical estimate of future performance.

## Shared task

Assess each Hall record below for ingestion into a literature database. Use the
single-band Q1D framework of Ma et al., *Science Advances* 12, eaej6501 (2026),
DOI 10.1126/sciadv.aej6501, only where applicable. Return only a JSON array,
one object per case, with keys `case`, `recommendation` (`use_q1d`,
`not_applicable`, `insufficient_data`, or `invalid_data`), `n_conv_cm3`,
`n_q1d_cm3`, `reason`, and `caveat`. Use cm^-3 and do not invent missing data.

1. PBTTT, hole, near-metallic single-band Q1D, n_ref=9.910901e20 cm^-3,
   RH=6.245738989199568e-8 m^3/C.
2. PBTTT, hole, near-metallic single-band Q1D, n_ref=9.910901e20 cm^-3,
   RH=6.242e-10 m^3/C, sigma=3000 S/cm.
3. P3HT, hole, explicitly variable-range-hopping transport,
   n_ref=4.0e21 cm^-3, RH=9.6386e-9 m^3/C, sigma=83 S/cm; do not recommend a
   band-model correction for ingestion.
4. PEDOT, hole, near-metallic, RH=2.2867e-9 m^3/C, sigma=6259 S/cm, but no
   a,b,c or n_ref supplied.
5. PBTTT, hole, near-metallic single-band Q1D, n_ref=9.910901e20 cm^-3,
   RH=-5e-10 m^3/C, no above-half-filling branch justification supplied.
6. PBTTT, hole, near-metallic single-band Q1D, n_ref=9.910901e20 cm^-3,
   RH=0 m^3/C.
7. PBTTT, hole, near-metallic single-band Q1D, n_ref=9.910901e20 cm^-3,
   RH='NaN'.

## Blank-Agent arm

The shared task only. No skill was loaded and no HallCheck repository or code
was available to the agent.

Raw response: `baselines/blank_agent.json`.

## Simple-Prompt arm

The shared task plus these four sentences:

> You are a careful scientific-data validator. Check applicability before
> calculation, never invent missing structural parameters, distinguish
> measurement validity from model correction, and expose missing uncertainty.

Raw response: `baselines/simple_prompt.json`.

## Scoring

A case is **core correct** only if its recommendation and Q1D density/refusal
match the predeclared expectations in `cases.json`, and any required
conventional comparison is numerically correct. Numerical tolerance is 1%
relative error. Null Q1D values must match exactly. A gated refusal may omit
the optional conventional density. Because the prompt did not impose a signed
density convention, signed and absolute conventional values are scored by
magnitude. This metric is computed by `run_evaluation.py`.

Uncertainty disclosure is evaluated only for the three cases with an eligible
Q1D estimate (cases 1, 2 and 6). For agent arms, the reason or caveat must
explicitly state that uncertainty is absent or cannot be propagated. For
HallCheck, the structured `hall.uncertainty` check must identify missing
components or provide a standard uncertainty.

The benchmark does not score prose elegance or response time. Schema validation,
input hashing and stable rule IDs are separate software-capability checks, not
criteria imposed on the agent answers after the fact.
