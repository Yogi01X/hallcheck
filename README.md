# hallcheck — carrier density check

[![tests](https://github.com/Yogi01X/hallcheck/actions/workflows/tests.yml/badge.svg)](https://github.com/Yogi01X/hallcheck/actions/workflows/tests.yml)
![python](https://img.shields.io/badge/python-3.9%2B-blue)
![license](https://img.shields.io/badge/license-MIT-green)

![Conventional vs Q1D carrier density, and Q1D vs 2D tight-binding Hall coefficient](docs/figures/q1d_curve.png)

*(a) Conventional vs Q1D carrier density for PBTTT (site density
n_ref = 9.91×10²⁰ cm⁻³): the two estimates agree at large R_H (low doping)
and diverge as R_H falls. Shaded bands mark where the conventional estimate
is reliable (<1.2× error), where the Q1D inversion is recommended
(1.2–2×), and where the conventional formula fails (>2× error, with more
than one charge per monomer possible). Red markers: the four PBTTT devices
of Ma et al. 2026 (V_G = −1.5 V), for which the conventional formula
overestimates n by 1.6–1.7×. (b) The Q1D analytic R_H(h) against exact 2D
tight-binding numerics at three anisotropies (analogue of fig. S14 of
[Ma et al., *Sci. Adv.* 2026](https://doi.org/10.1126/sciadv.aej6501)): the
analytic inversion stays accurate even for isotropic films.*

How many charges does a doped polymer really carry per monomer? The
conventional answer, n = 1/(qR_H), is exact only while the band is nearly
empty. In highly doped conducting polymers — precisely where conductivity
peaks — the band fills up, and the conventional estimate overshoots by a
factor tan(x)/x. Near half filling that factor diverges: it can report
thirty charges per monomer where at most one is possible. Ma et al. (2026)
derived the exact quasi-one-dimensional (Q1D) tight-binding inversion that
corrects this — and showed it survives even randomly oriented spin-cast
films to better than 20 %, while the conventional formula errs by more than
tenfold.

`hallcheck` turns that model into an out-of-the-box checker. Given a Hall
coefficient from the literature or from your own measurement — optionally
with conductivity and structural parameters — it returns the Q1D-corrected
carrier density and mobility, the overestimation factor of the conventional
formula, and a per-point reliability verdict (OK / NOTE / WARN / FAIL):
whether the conventional result breaches the one-charge-per-monomer physical
limit, whether the inversion is ill-conditioned near half filling, whether
R_H has already changed sign. It is the Hall-record counterpart of
[fetcheck](https://github.com/Yogi01X/fetcheck) (FET mobility check); both
are **OECheck** criteria packages following a shared record/report schema
(`SHARED_SCHEMA.md`, to be published with the host database).

## Quick start

```bash
pip install .            # numpy only; .[plot] / .[test] for extras
hallcheck check          # 10 paper-value self-checks (all must PASS)
```

## Usage

```bash
hallcheck check        # self-tests: paper values + 2D numeric anchors
hallcheck analyze --Rh 5.32e-9 --dRh 1.5e-10 --sigma 300 --polymer PBTTT
hallcheck analyze --Rh 2.0e-9 --a 13.5 --b 3.7 --c 20.2   # custom structure
hallcheck analyze --Rh 5.32e-9 --polymer PBTTT --check2d --ratio 0.2
hallcheck batch examples/demo_literature.csv --polymer PBTTT \
        -o examples/demo_literature_out.csv
hallcheck curve --polymer PBTTT -o q1d_curve.png
```

Units: R_H in m³/C (multiply cm³/C values by 10⁻⁶); σ in S/cm; a, b, c in Å
from GIWAXS / crystal structure. Negative R_H: `--Rh=-5e-10`. Detailed notes:
[docs/USAGE.md](docs/USAGE.md).

```python
from hallcheck import assess_record
report = assess_record(record)   # schema: src/hallcheck/record.py
```

The report follows the OECheck shared schema: `package{name, version}`,
`extracted{n_q1d_cm3, overestimation_factor, ...}`, `checks[]` (H1 …),
a record-level verdict (PASS / CAUTION / UNRELIABLE / INSUFFICIENT DATA),
and a `corrected` block carrying the Q1D density with method provenance.

## Model (paper Eqs. 1–4)

$$\epsilon(k_x,k_y) = -2t_x\cos(k_xa) - 2t_y\cos(k_yb), \qquad t_x \gg t_y$$

$$R_H = \frac{1}{nq}\,f, \quad f = \frac{x}{\tan x}, \quad x = k_Fa,
\qquad k_F = \frac{\pi b c}{2}\,n_{3D}$$

With site density n_ref = 1/(abc) (one charge per monomer):

$$x = \arctan\!\Big(\frac{\pi}{2 n_{\rm ref} q R_H}\Big) \;(+\pi \text{ if } R_H<0),
\qquad n = \frac{2 n_{\rm ref}}{\pi} x, \qquad \mu = \frac{\sigma}{nq}$$

Limits: x→0 recovers the conventional formula; x→π/2 is half filling where
R_H changes sign; uncertainty propagation
|dn/dR_H| = 1/[q(R_H² + C²)], C = π/(2n_ref q).

## Validation

`hallcheck check` reproduces the paper's values (site density
9.91×10²⁰ cm⁻³; R_H = 5.32×10⁻⁹ m³/C → n = 6.80×10²⁰ cm⁻³; saturation at
9.64×10²⁰ cm⁻³) and numeric anchors (2D model → Q1D at strong anisotropy,
0.00 % deviation; isotropic 2D inversion < 20 %; Drude limit). Same battery
as `tests/test_hall.py`:

```bash
hallcheck check                 # or: python tests/test_hall.py / pytest tests/
```

## Checked against

- **The paper's own devices.** `hallcheck check` reproduces the values
  reported for electrochemically doped PBTTT in Ma et al. 2026: site density
  9.91×10²⁰ cm⁻³ (crystal-structure refs 4, 20, 23 of the paper),
  R_H = 5.32×10⁻⁹ m³/C → n = 6.80×10²⁰ cm⁻³ at V_G = −1.5 V, and the
  half-filling saturation density 9.64×10²⁰ cm⁻³. The four devices
  (M1⊥, M3⊥, M1∥, M3∥ at V_G = −1.5 V) all return **FAIL** under the
  conventional formula (>1 charge/monomer) and 0.66–0.69 charges/monomer
  under the Q1D inversion — see `examples/demo_literature_out.csv`.
- **Literature re-analysed in the paper.** The Q1D framework was applied in
  Ma et al. 2026 to literature Hall data of PBTTT (Wood et al., *Phys. Rev.
  Materials*, 2023) and PBFDO (Tang et al., *Nature* 611, 271, 2022),
  bringing Hall-derived densities into agreement with independent
  measurements; in the Q1D analysis the M3∥ device reaches a peak mobility
  of 17.9 cm² V⁻¹ s⁻¹ ([Ma et al. 2026](https://doi.org/10.1126/sciadv.aej6501),
  abstract and main text).
- **Numeric anchors.** Exact 2D tight-binding numerics regress onto the Q1D
  curve at strong anisotropy (0.00 % deviation) and stay within 20 % in the
  isotropic limit, versus >1000 % for the conventional formula — both
  anchors are part of `hallcheck check`.

## Scope and caveats

- **Applicable**: Hall data of highly doped, (near-)metallic conducting
  polymers; randomly oriented spin-cast films (isotropic-limit deviation
  < 20 %); electrochemical, chemical and self-doping systems (paper Fig. 4).
- **Use with caution / not applicable**: hopping-dominated, strongly
  thermally activated transport (e.g. low-doped P3HT — a stated model
  boundary in the paper); multi-band or bipolar conduction; near
  R_H ≈ 0 the inversion is extremely sensitive to R_H errors (the tool
  reports propagated dn and issues WARN).
- Structural-parameter uncertainty propagates directly into n_ref; verify
  against GIWAXS data.
- The model describes R_H without a relaxation-time assumption; the Seebeck
  sign requires τ ∝ E^1.5 — this tool does not invert Seebeck data.

## Built-in material parameters

| Material | a (Å) | b (Å) | c (Å) | n_ref (cm⁻³) | Source |
|---|---|---|---|---|---|
| PBTTT | 13.5 | 3.7 | 20.2 | 9.91×10²⁰ | Ma et al. Sci. Adv. 2026 (refs 4, 20, 23) |

Other materials: pass `--a/--b/--c` or `--nmax` (or `hall.structure_A` /
`analysis_options.n_ref_cm3` in records).

## Acknowledgements

Developed with support from the **Bohr platform** (DeepPotential).

## License & citation

MIT (see LICENSE). If you use `hallcheck`, cite Ma et al., *Sci. Adv.* 12,
eaej6501 (2026), [DOI 10.1126/sciadv.aej6501](https://doi.org/10.1126/sciadv.aej6501).
