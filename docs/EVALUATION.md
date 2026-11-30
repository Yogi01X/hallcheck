# Project value, evidence and attribution

## 1. Business value

### Problem

The conventional Hall extraction $n=1/(qR_H)$ is a low-filling, free-carrier
result. In a highly doped quasi-one-dimensional (Q1D) band, the relation between
Hall coefficient and carrier density is nonlinear. Applying the conventional
formula outside its valid regime can inflate density, depress the inferred
mobility and propagate biased values into literature databases and
structure–property analyses.

The problem is worth solving because carrier density and mobility are central
parameters in conducting-polymer transport, doping and materials design. The
issue is not only numerical: conventional extraction can imply more than one
charge per monomer or conceal proximity to the half-filling sign reversal.

### Intended users

- Researchers analysing Hall data from highly doped, near-metallic polymers.
- Literature-database curators who need explicit provenance and reliability gates.
- Groups building OECheck, electronic-lab-notebook or batch-ingestion pipelines.
- Reviewers who need to distinguish a questionable measurement from an
  inappropriate carrier-density extraction model.

HallCheck is not intended to certify hopping transport, multiband/bipolar
conduction or materials with unknown structural density scales.

## 2. Solution

HallCheck implements an applicability-first workflow:

1. Validate the record and reject non-finite or inconsistent inputs.
2. Require an explicit carrier convention, transport regime, band model and
   structure-derived site density $n_{\rm ref}=1/(abc)$.
3. Apply the analytic single-band Q1D inversion of Ma et al. (2026), including
   explicit control of the above-half-filling branch.
4. Compare the conventional and Q1D estimates without treating their
   disagreement as proof that the measurement itself is defective.
5. Propagate available Hall and structural uncertainties, and identify missing
   uncertainty components rather than setting them to zero.
6. Return a schema-validated report with stable rule IDs, ruleset version and
   input SHA-256, ready for database ingestion and independent audit.

The core scientific relation is the Q1D band-filling correction; the software
contribution is its integration with applicability gates, uncertainty handling,
structured provenance, batch operation and regression tests.

## 3. Measured effects

### 3.1 Physical correction against independent XPS densities

Guo et al. (2024) reported FeCl3-doped PBTTT with independent XPS density
estimates. Using the reported-point values transcribed in
[`docs/LITERATURE_TRIAL.md`](LITERATURE_TRIAL.md):

| Case | Independent XPS n (cm^-3) | Conventional n (cm^-3) | Conventional absolute error | Q1D n (cm^-3) | Q1D absolute error | Error reduction |
|---|---:|---:|---:|---:|---:|---:|
| PBTTT region B | ≈7.0×10^20 | 9.8×10^20 | 40.0% | 6.3×10^20 | 10.0% | 30.0 percentage points; 75.0% relative |
| PBTTT region C | ≈1.0×10^21 | ≈1.0×10^22 | 899.9% | 9.513×10^20 | 4.9% | 895.1 percentage points; 99.5% relative |

These are reported-point checks, not raw-curve reanalyses. Region C starts from
the paper's order-of-magnitude Hall density. Guo et al. discuss semimetallic
dual-channel compensation; agreement with XPS does not adjudicate between that
mechanism and Q1D band filling. Guo et al., *Physical Review Research* 6, 043180
(2024). [Guo et al. 2024](https://doi.org/10.1103/PhysRevResearch.6.043180)

For the four PBTTT devices in Ma et al. (2026), conventional extraction
overestimates density by 1.6–1.7× under the stated Q1D assumptions. The main
README figure displays their mean and min–max range rather than hiding the
cluster of individual points. [Ma et al. 2026](https://doi.org/10.1126/sciadv.aej6501)

The repository also contains nine external literature reports, including
refusals for hopping transport, missing structural parameters and an
out-of-scope bipolaron/sign case. The 39-test suite includes a deterministic
70-case boundary evaluation: 40 filling anchors, 20 invalid/missing inputs and
10 applicability/sign cases. All 70 pass with zero false acceptance or refusal;
see `evaluation/run_boundary_evaluation.py` and `evaluation/boundary_scores.json`.
The suite runs locally and in the three-job GitHub Actions matrix.

### 3.2 Blank Agent versus simple Prompt versus HallCheck

A seven-case, single-run, same-model audit was conducted on 2026-11-30. The
cases cover low filling, high filling, hopping refusal, missing structure,
unjustified negative-Hall branching, zero Hall and non-finite input. Neither
agent could load skills, inspect this repository or use HallCheck. The simple
Prompt arm received only four general quality-control sentences.

| Arm | Core decisions and numerical handling | Missing-uncertainty disclosure, eligible Q1D cases | Structured input hash and stable rule IDs |
|---|---:|---:|---|
| Blank Agent, no SKILL | 6/7 (85.7%) | 1/3 (33.3%) | Not provided |
| Simple Prompt, no SKILL | 7/7 (100%) | 3/3 (100%) | Not provided |
| HallCheck | 7/7 (100%) | 3/3 (100%) | Provided |

Relative to the blank Agent, HallCheck gained one core case (**+14.3 percentage
points**) and two uncertainty disclosures (**+66.7 percentage points**). The
blank Agent incorrectly rejected the exact-zero Hall input instead of returning
the finite Q1D half-filling estimate.

Relative to the simple Prompt, the measured single-run gain is **0 percentage
points** for both core correctness and uncertainty disclosure. HallCheck's added
value over that baseline is deterministic execution, schema validation,
versioned rules, input hashing, batch ingestion and regression tests—not a claim
that a capable agent cannot solve these seven cases once.

This is a small, non-repeated workflow audit, not a statistical model ranking.
Exact prompts, raw responses, expectations, scoring rules and reproduction code
are in [`evaluation/`](../evaluation/). The retrospective scope and future
preregistered design are in [`evaluation/PROTOCOL.md`](../evaluation/PROTOCOL.md);
stored run-level records and a blank future template are also provided there. Run:

```bash
python evaluation/run_evaluation.py
```

### 3.3 Repeated 24-task Agent pilot

A newer same-host pilot used 24 tasks in four buckets and three repeats per arm.
Core correctness was 68/72 for the blank Agent, 69/72 for the simple Prompt and
72/72 for HallCheck. Observed HallCheck differences were +5.56 and +4.17
percentage points; both 98.75% Bonferroni-adjusted task-cluster bootstrap
intervals include zero. These are exploratory observations, not statistically
resolved superiority. All 144 Agent answers, exact prompts, scoring and clustered
intervals are retained. Full report: [`docs/AGENT_PILOT.md`](AGENT_PILOT.md).

### 3.4 Comparison with strong GitHub projects and skills

A scoped GitHub search on 2026-11-30 found no public SKILL dedicated to Q1D Hall
inversion or applicability-gated Hall screening for highly doped conducting
polymers. Actual queries, dated repository snapshots and search limitations are
recorded in [`docs/SEARCH_LOG.md`](SEARCH_LOG.md). The high-star general scientific collection contains broad scientific
workflows, including uncertainty and units, but its repository tree did not
contain a Hall-specific skill in this search.
[K-Dense-AI/scientific-agent-skills](https://github.com/K-Dense-AI/scientific-agent-skills)

| Project | Existing strength | Difference from HallCheck | Relationship |
|---|---|---|---|
| [K-Dense-AI/scientific-agent-skills](https://github.com/K-Dense-AI/scientific-agent-skills) | Broad, maintained scientific Agent Skills; general uncertainty and unit workflows | No direct Q1D Hall inversion or polymer-specific applicability gate found | Complementary general agent infrastructure |
| [joselado/pyqula](https://github.com/joselado/pyqula) | General tight-binding, spectral, topological and quantum-transport calculations | General Hamiltonian toolkit rather than a Hall-record reliability pipeline | Could support future model extensions |
| [anushkaphy2003/Hall-effect-transport-analysis](https://github.com/anushkaphy2003/Hall-effect-transport-analysis) | Raw germanium Hall-voltage fitting, calibration and residual analysis | Upstream conventional laboratory analysis, not Q1D literature-record inversion | Complementary upstream fitting |
| [AryamAloqayli/hall_effect_monte_carlo](https://github.com/AryamAloqayli/hall_effect_monte_carlo) | Monte Carlo uncertainty for instructional Hall measurements | Conventional carrier extraction rather than Q1D filling correction | Complementary uncertainty methodology |

The implementation-specific advances are the combination of analytic Q1D
inversion, explicit applicability and branch gates, finite zero-Hall handling,
measurement-versus-method separation, and schema/provenance integration. These
are engineering contributions; the Q1D physics is not original to this package.

**No numerical “percentage better than the top SKILL” is reported.** No direct
same-task public skill was found and no head-to-head run was performed. A
feature comparison is not evidence of superior general performance.

### Evidence still needed

- Independent raw $R_H(V_G)$ curves for curve-level rather than reported-point
  validation. A 2026-11-30 follow-up found the article-level Cambridge record
  [10.17863/CAM.134430](https://doi.org/10.17863/CAM.134430); the retrieved record
  supplied the abstract but no raw curve files, so no new validation is claimed.
- Larger, multi-model confirmatory runs before generalising the same-host
  24-task, three-repeat pilot.
- External-user sessions and failure logs; recruitment is not performed in this
  phase, so no adoption or usability claim is made.
- A head-to-head benchmark if a public same-task Q1D Hall skill becomes
  available.

## 4. Originality, citations and acknowledgements

### Original to this repository

The HallCheck contributors developed the Python package, CLI and OECheck plugin;
applicability and input-validation rules; uncertainty/report schemas; batch and
self-check workflows; literature dashboard; project-specific figures; and the
agent-audit harness. See [`CITATION.cff`](../CITATION.cff) for software authorship
and the MIT licence for reuse terms. “Original” here describes the software
implementation, not the underlying scientific theory. The opening workflow began
as an AI-assisted concept draft and was redrawn as an editable Python vector
illustration; it contains no measured data.

### Scientific framework and data

- **Ma et al. (2026)**, *Science Advances* 12, eaej6501: Q1D tight-binding Hall
  framework, inversion and PBTTT structural scale.
  [Ma et al. 2026](https://doi.org/10.1126/sciadv.aej6501)
- **Guo et al. (2024)**, *Physical Review Research* 6, 043180: independent
  FeCl3-doped PBTTT/XPS comparison used above.
  [Guo et al. 2024](https://doi.org/10.1103/PhysRevResearch.6.043180)
- All other literature inputs and source limitations are identified record by
  record in [`docs/LITERATURE_TRIAL.md`](LITERATURE_TRIAL.md).

### Software and ecosystem acknowledgements

HallCheck uses NumPy for numerical work; optional visualisation uses Matplotlib
and Pillow; tests use pytest and jsonschema. The OECheck entry-point and report
conventions are documented in [`SHARED_SCHEMA.md`](../SHARED_SCHEMA.md). The
adjacent GitHub projects listed above were inspected for comparison and
attribution only; no code was copied from them. The benchmark responses were
newly generated for this audit and are included verbatim as JSON.
