# hallcheck — carrier density check

![Q1D vs 2D tight-binding Hall coefficient, and the systematic error of the conventional formula](docs/figures/q1d_curve.png)

How many charges does a doped polymer really carry per monomer? The
conventional answer, $n = 1/(qR_H)$, is exact only while the band is nearly
empty. In highly doped conducting polymers — precisely where conductivity
peaks — the band fills up, and the conventional estimate overshoots by a
factor $\tan(x)/x$. Near half filling that factor diverges: it can report
thirty charges per monomer where at most one is possible (right panel).
[Ma et al., *Sci. Adv.* 2026](https://doi.org/10.1126/sciadv.aej6501)
derived the exact quasi-one-dimensional (Q1D) tight-binding inversion that
corrects this — and showed it survives even randomly oriented spin-cast
films to better than 20%, while the conventional formula errs by more than
tenfold (left panel: the analytic Q1D curve against exact 2D numerics).

`hallcheck` turns that model into an out-of-the-box checker. Given a Hall
coefficient from the literature or from your own measurement — optionally
with conductivity and structural parameters — it returns the Q1D-corrected
carrier density and mobility, the overestimation factor of the conventional
formula, and a per-point reliability verdict (OK / NOTE / WARN / FAIL):
whether the conventional result breaches the one-charge-per-monomer physical
limit, whether the inversion is ill-conditioned near half filling, whether
$R_H$ has already changed sign. It is the Hall-record counterpart of
[fetcheck](https://github.com/Yogi01X/fetcheck) (FET mobility check); both
are **OECheck** criteria packages following a shared record/report schema
(`SHARED_SCHEMA.md`, to be published with the host database).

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
