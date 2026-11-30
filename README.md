# HallCheck: Q1D tight-binding Hall inversion for highly doped polymers — model-aware, applicability-gated reliability checks

[![tests](https://github.com/Yogi01X/hallcheck/actions/workflows/tests.yml/badge.svg)](https://github.com/Yogi01X/hallcheck/actions/workflows/tests.yml)
[![python ≥3.9](https://img.shields.io/badge/python-%E2%89%A53.9-blue.svg)](https://www.python.org/downloads/)
[![version 0.2.1](https://img.shields.io/badge/version-0.2.1-informational.svg)]()
[![license MIT](https://img.shields.io/badge/license-MIT-green.svg)](LICENSE)

<img src="docs/figures/workflow_flow.gif" alt="Five-step HallCheck workflow: Hall record, applicability, Q1D inversion, audit and database-ready report" width="1000">

*Applicability first: only validated, model-compatible records produce a
recommended Q1D density. Conceptual workflow; no measured data are shown.
[Static poster](docs/figures/workflow_flow.png).*

**Conventional and Q1D Hall carrier density — computed side by side from a
Hall record, gated on the transport model the caller supplies, and returned
with an applicability-aware verdict and, where the evidence allows, a
corrected density with full provenance.**

`hallcheck` is an **OECheck** package (version 0.2.1, release candidate).
It implements the Q1D tight-binding Hall framework of
[Ma et al., Science Advances 2026](https://doi.org/10.1126/sciadv.aej6501).
It compares conventional and Q1D estimates conditionally on the chosen model.

## Why it matters

Conventional extraction, n = 1/(qR_H), is exact only in the low-filling limit;
near half filling it can report tens of charges per monomer when the model scale
is near one charge. HallCheck turns the Q1D inversion into an applicability-gated, auditable database check for
researchers analysing highly doped polymers and teams curating transport data.

**Measured physical effect.** Against independent XPS densities from Guo et al.
(2024), the absolute relative errors change as follows:

| Reported-point case | Conventional error | Q1D error | Error reduction |
|---|---:|---:|---:|
| PBTTT region B | 40.0% | 10.0% | 30.0 percentage points |
| PBTTT region C | 899.9% | 4.9% | 895.1 percentage points |

These are literature reported-point checks, not raw-curve reanalyses. **Repeated
Agent pilot:** across 24 tasks and three repeats, core correctness was 68/72 for
a blank Agent, 69/72 for a simple Prompt and 72/72 for HallCheck. The observed
HallCheck gains were 5.56 and 4.17 percentage points, respectively; both
Bonferroni-adjusted task-cluster intervals include zero, so this is exploratory,
not evidence of statistically resolved superiority. HallCheck also provides
schema validation, stable rule IDs, input hashing, batch ingestion and regression
tests. No direct public Q1D Hall SKILL was found for a fair top-skill comparison.

[Full business value, methods, benchmark evidence, adjacent GitHub projects and
attribution](docs/EVALUATION.md) · [Repeated Agent pilot](docs/AGENT_PILOT.md).

[Quickstart](docs/QUICKSTART.md) · [Workflow and failure recovery](docs/WORKFLOW.md) ·
[Evidence-based project audit](docs/PROJECT_AUDIT.md) · [Search log](docs/SEARCH_LOG.md)

## Contents

- [Why it matters](#why-it-matters)
- [Quickstart and workflow](#install-and-run)
- [What hallcheck compares](#what-hallcheck-compares)
- [Install and run](#install-and-run)
- [Model and applicability](#model-and-applicability)
- [Uncertainty and provenance](#uncertainty-and-provenance)
- [Migration and validation](#migration-and-validation)

## What hallcheck compares

![Conventional vs Q1D carrier density](docs/figures/q1d_curve.png)

*(a) Conventional vs Q1D carrier density for PBTTT (site density
n_ref = 9.91×10²⁰ cm⁻³): the estimates agree at low doping and diverge as
the band fills; shaded bands mark where the conventional formula is reliable
(<1.2× error), where the Q1D inversion is recommended (1.2–2×), and where it
fails. Red markers: the mean and min–max range of the four PBTTT devices of
Ma et al. 2026 (V_G = −1.5 V), overestimated by 1.6–1.7× under the conventional
formula. (b) Q1D analytic
R_H(h) against exact 2D tight-binding numerics. Numeric agreement at
selected model anchors does not establish applicability to every randomly
oriented film, transport regime or material.*

**Where the density scale comes from**

<img src="docs/figures/fig_band_schematic.png" alt="monomer packing and Q1D band schematic" width="820">

*Three steps: the coordinate triad defines a (backbone), b (π–π stacking)
and c (lamellar direction), setting n_ref = 1/(abc); doping raises E_F and
fills the Q1D band up to k_F; at h = 1 (one charge per monomer) the Hall
coefficient crosses zero and reverses sign. Regenerate with
`examples/make_readme_schematic.py`.*

**Band filling in motion: three stages**

<img src="docs/figures/anim_filling.gif" alt="conventional and Q1D density diverging as the band fills" width="560">

*Watch the bright traces advance from left to right: the two methods agree at
low filling, separate as the band fills, and end with the conventional estimate
exceeding n_ref near half filling. Regenerate with
`examples/make_readme_anim.py`. Each generator also
writes a high-resolution PNG plus editable SVG and PDF companion; the
animation includes a static poster.*

## Install and run

Python >=3.9, NumPy >=1.21. Matplotlib and Pillow are optional plotting extras.

```shell
python -m pip install .
python -m pip install ".[plot]"  # only needed to regenerate visual assets
hallcheck check
hallcheck assess examples/record.json -o report.json
hallcheck analyze --Rh 5.32e-9 --polymer PBTTT
hallcheck batch examples/demo_literature.csv --polymer PBTTT -o results.csv
hallcheck curve --polymer PBTTT -o q1d_curve.png
```

`analyze` is a conditional model calculation, not database certification.
For database use prefer JSON `assess` or Python `assess_record`. CSV batch
keeps candidate estimates but does not recommend them unless applicability is
supplied with --carrier-type, --transport-regime and --band-model.
A bad row is isolated. Negative values use `--Rh=-5e-10`.
Exit status 1 indicates invalid batch inputs; 2 indicates invocation errors.

```python
from hallcheck import assess_record
report = assess_record(record)
```

## Model and applicability

With site density n_ref=1/(abc), C=pi/(2*n_ref*q), the reference hole-band
inversion is x=atan2(C,RH), n=2*n_ref*x/pi. The electron convention reverses
the reference Hall sign. Supply carrier_type (hole/electron), transport_regime
(metallic/near_metallic), and band_model=q1d_single_band, with evidence, before
a result becomes eligible for recommendation. Hopping and incompatible
multiband models are outside this adapter. Above-half continuation needs
explicit allow_above_half=true.

A negative Hall coefficient is not intrinsically unreliable. One charge per
reference site denotes half filling in this model; it is not a universal
material upper bound. A separate max_charge_per_site option is allowed when
independently justified for the material.

At RH=0 the conventional 1/(q*RH) estimate is undefined, but Q1D gives n=n_ref.
The derivative |dn/dRH|=1/[q*(RH^2+C^2)] remains finite. Hall-sign resolution,
background offsets, model choice and structural uncertainty must be assessed
separately; the Q1D inverse does not mathematically diverge at zero Hall.

Input RH: m^3/C; sigma: S/cm; a,b,c: angstrom. Density reports use cm^-3.
m^3/C to cm^3/C multiplies by 1e6. PBTTT parameters are an explicit preset,
not a default material assumption. Custom 2D calculations use the same a,b,c
and reject inconsistent density or targets outside the sampled branch.

## Uncertainty and provenance

Optional dRH_m3_C, structure_uncertainty_A (a,b,c), or dn_ref_cm3 propagate
independent first-order components. Missing uncertainty is recorded as missing,
not set to zero. Structural and RH contributions are retained separately.
Covariance, model discrepancy and systematic experimental uncertainties are
not inferred. dsigma_S_cm contributes to mobility uncertainty when supplied.

See [SHARED_SCHEMA.md](SHARED_SCHEMA.md) and bundled JSON schemas. Reports retain
original values, all estimates, stable check IDs, rule targets, package/ruleset
versions, configuration and an input hash. A conventional-extraction FAIL
does not invalidate the measured Hall voltage.

Computed estimates may still be retained for audit when input validity or model
applicability is incomplete, but they are marked `eligible: false` and cannot
populate `corrected`.

The oecheck.checks entry point exposes hallcheck.plugin:plugin. The optional
OECheck host discovers independent installed check packages by technique.
Adding a new check does not require editing hallcheck.

## Migration and validation

0.2 requires explicit scientific applicability for database recommendations.
Unverified original values never populate corrected. Density unit is now
cm^-3 (previously ambiguous cm3), check IDs are stable names rather than
position-dependent H1/H2, and verdicts distinguish invalid, missing and
not-applicable records. Full detail: [CHANGELOG.md](CHANGELOG.md).

```shell
python -m pip install ".[test]"
python -m pytest tests -q
```

Tests cover paper-value anchors, model limits, zero Hall, non-finite input,
sign conventions, structure uncertainty, custom 2D geometry, strict schema
and batch isolation. The 39-test suite includes a deterministic 70-case
boundary evaluation with 40 filling anchors, 20 invalid/missing inputs and 10
applicability/sign cases; all 70 pass with zero false acceptance or refusal.
A separate 24-task, three-repeat Agent pilot and its clustered intervals are
reported in [docs/AGENT_PILOT.md](docs/AGENT_PILOT.md). examples/record.json is a single reported-value anchor;
illustrative entries in demo_literature.csv are not independent measured datasets.
An external trial of nine records includes Kang 2016, Yamashita 2019, Wood 2023,
independent Guo 2024 XPS comparisons and explicit out-of-scope refusals; see
[docs/LITERATURE_TRIAL.md](docs/LITERATURE_TRIAL.md). The quantitative project
audit and attribution are in [docs/EVALUATION.md](docs/EVALUATION.md).
Independent multi-condition raw-data validation remains future work.

[CONTRIBUTING.md](CONTRIBUTING.md) describes scientific and code contributions.
License: MIT. Cite software via CITATION.cff and the framework paper separately.
Developed with support from the Bohr platform (DeepPotential).
