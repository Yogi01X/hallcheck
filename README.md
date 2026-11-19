# hallcheck — carrier density check (Q1D Hall)

**Carrier density check**: Q1D tight-binding Hall re-extraction and
reliability screening for highly doped conducting polymers — a modular
criteria package for literature-extracted organic-electronics databases.

## Introduction

**What this is.** `hallcheck` is an open-source criteria package that takes
a literature-extracted Hall record — measured $R_H$, optionally conductivity
and structural parameters — and returns the carrier density and mobility
re-derived with the quasi-one-dimensional (Q1D) tight-binding Hall model
(Ma et al. 2026), a reliability verdict, and the corrected density with full
provenance. It is one member of the **OECheck** family of criteria packages,
each built around a published, quantitative critique of how a common figure
of merit is extracted from measurements.

**Why.** In the band-filling regime of doped conducting polymers the
conventional formula $n = 1/(qR_H)$ overestimates the carrier density by
$\tan(x)/x$, diverging near half filling and becoming unphysical once it
implies more than one charge per monomer. Ma et al. (2026) demonstrated this
quantitatively and provided the Q1D inversion that corrects it — including
for randomly oriented spin-cast films, where it still holds to better than
20% while the conventional formula errs by more than a factor of ten. A
database that stores conventionally extracted densities inherits this
overestimation, largest exactly where the materials are most conducting.

**Why it matters.** Literature-derived databases increasingly feed
meta-analysis and machine-learning models, where a systematic bias in the
target quantity corrupts every conclusion drawn from it. Embedding a
versioned, citable correction layer at ingestion keeps both the as-reported
value (for auditability) and the corrected value (for analysis), together
with an explicit reliability verdict and the framework reference — so the
database's numbers can be defended, reproduced, and re-corrected when the
criteria improve.

`hallcheck` implements the quasi-one-dimensional (Q1D) tight-binding Hall
model of Ma, Ren, Fan, Hoek & Sirringhaus, *Sci. Adv.* **12**, eaej6501
(2026) ([DOI: 10.1126/sciadv.aej6501](https://doi.org/10.1126/sciadv.aej6501))
as an out-of-the-box tool. Given a measured Hall coefficient $R_H$ from the
literature or from experiment (optionally with conductivity $\sigma$ and
structural parameters), it automatically:

1. **Q1D-inverts**: $R_H \rightarrow n$ (carrier density), $\mu = \sigma/(nq)$;
2. **compares with the conventional formula**: overestimation factor
   $\tan(x)/x$ of $n_{\rm conv} = 1/(qR_H)$;
3. **flags reliability** (OK / NOTE / WARN / FAIL): whether the conventional
   result exceeds the one-charge-per-monomer physical limit, whether the
   inversion is ill-conditioned near half filling, sign change, etc.;
4. **2D numeric cross-check**: exact 2D tight-binding solution for arbitrary
   anisotropy $t_y/t_x$ (even isotropic: < 20% deviation, vs >1000% for the
   conventional formula).

It is the Hall-record counterpart of
[fetcheck](../fetcheck/README.md) (FET mobility criteria); both follow the
[OECheck shared schema](../organic-db-schema/SHARED_SCHEMA.md).
Detailed Chinese usage notes: [docs/USAGE_zh.md](docs/USAGE_zh.md).

## Why

In the band-filling regime of doped conducting polymers the conventional
Hall formula $n = 1/(qR_H)$ systematically overestimates the carrier
density by $\tan(x)/x$ ($x = k_F a$), diverging near half filling
($R_H \to 0$), and becomes unphysical once it implies more than one charge
per monomer. The Q1D inversion corrects this quantitatively and remains
accurate for randomly oriented spin-cast films.

## Model (paper Eqs. 1–4)

$$\epsilon(k_x,k_y) = -2t_x\cos(k_xa) - 2t_y\cos(k_yb), \qquad t_x \gg t_y$$

$$R_H = \frac{1}{nq}\,f, \quad f = \frac{x}{\tan x}, \quad x = k_Fa,
\qquad k_F = \frac{\pi b c}{2}\,n_{3D}$$

With site density $n_{\rm ref} = 1/(abc)$ (one charge per monomer):

$$x = \arctan\!\Big(\frac{\pi}{2 n_{\rm ref} q R_H}\Big) \;(+\pi \text{ if } R_H<0),
\qquad n = \frac{2 n_{\rm ref}}{\pi} x, \qquad \mu = \frac{\sigma}{nq}$$

Limits: $x\to0$ recovers the conventional formula; $x\to\pi/2$ is half
filling where $R_H$ changes sign; uncertainty propagation
$|dn/dR_H| = 1/[q(R_H^2 + C^2)]$, $C = \pi/(2n_{\rm ref}q)$.

## Install

```bash
pip install .          # core (numpy only)
pip install .[plot]    # + matplotlib for `hallcheck curve`
pip install .[test]    # + pytest
```

## Usage

Same interface pattern as `fetcheck` (subcommands `check` / `analyze` /
`batch` / `curve`; shared flag vocabulary **OK / NOTE / WARN / FAIL**):

```bash
hallcheck check                # built-in self-tests (paper values, ~1 min)
hallcheck analyze --Rh 5.32e-9 --dRh 1.5e-10 --sigma 300 --polymer PBTTT
hallcheck analyze --Rh 2.0e-9 --a 13.5 --b 3.7 --c 20.2   # custom structure
hallcheck analyze --Rh 5.32e-9 --polymer PBTTT --check2d --ratio 0.2
hallcheck batch examples/demo_literature.csv --polymer PBTTT \
        -o examples/demo_literature_out.csv
hallcheck curve --polymer PBTTT -o q1d_curve.png
```

Units: $R_H$ in m³/C (multiply cm³/C values by 1e-6); $\sigma$ in S/cm;
$a,b,c$ in Å. Negative $R_H$: `--Rh=-5e-10`.

### Database pipeline API (record → report)

```python
from hallcheck import assess_record
report = assess_record(record)   # record: dict, schema in hallcheck/record.py
```

The report follows the OECheck shared schema: `package{name, version}`,
`extracted{n_q1d_cm3, overestimation_factor, ...}`, `checks[]` with flags
`H1`..., `verdict` (PASS / CAUTION / UNRELIABLE / INSUFFICIENT DATA), and a
`corrected` block carrying the Q1D carrier density with method provenance.

## Scope and caveats

- **Applicable**: Hall data of highly doped, (near-)metallic conducting
  polymers; randomly oriented spin-cast films (isotropic-limit deviation
  <20%); electrochemical, chemical and self-doping systems (paper Fig. 4).
- **Use with caution / not applicable**: hopping-dominated, strongly
  thermally activated transport (e.g. low-doped P3HT — stated model
  boundary in the paper); multi-band or bipolar conduction; the inversion
  near $R_H \approx 0$ is extremely sensitive to $R_H$ errors (the tool
  reports propagated $dn$ and issues WARN).
- Structural-parameter uncertainty propagates directly into $n_{\rm ref}$;
  check against GIWAXS/crystal data.
- The model describes $R_H$ without a relaxation-time assumption; the
  Seebeck sign requires $\tau \propto E^{1.5}$ — not inverted here.

## Validation

`hallcheck check` reproduces the paper's values (site density
9.91×10²⁰ cm⁻³; $R_H = 5.32\times10^{-9}$ m³/C → $n = 6.8\times10^{20}$
cm⁻³; saturation at 9.64×10²⁰ cm⁻³) and numeric anchors (2D model → Q1D
at strong anisotropy, 0.00% deviation; isotropic 2D inversion <20%;
Drude limit). Same battery as `tests/test_hall.py`:

```bash
hallcheck check                 # or: python tests/test_hall.py / pytest tests/
```

## Built-in material parameters

| Material | a (Å) | b (Å) | c (Å) | n_ref (cm⁻³) | Source |
|---|---|---|---|---|---|
| PBTTT | 13.5 | 3.7 | 20.2 | 9.91×10²⁰ | Ma et al. Sci. Adv. 2026 (refs 4, 20, 23) |

Other materials: pass `--a/--b/--c` or `--nmax` (or `hall.structure_A` /
`analysis_options.n_ref_cm3` in records).

## Roadmap

- [ ] input field names aligned to the canonical OECheck record envelope
- [ ] batch JSON-report output (CSV adapter already conforms)
- [ ] more material presets with GIWAXS provenance
- [ ] Zenodo DOI for citability

## License & citation

MIT (see LICENSE). If you use `hallcheck`, cite Ma et al. 2026
(DOI: 10.1126/sciadv.aej6501).
