# hallcheck — detailed usage notes

(English translation of the original Chinese usage guide for the
predecessor tool `q1d_hall`; all functionality is unchanged.)

An out-of-the-box tool implementing the quasi-one-dimensional (Q1D)
tight-binding Hall model of Ma, Ren, Fan, Hoek & Sirringhaus, *Sci. Adv.*
**12**, eaej6501 (2026) (DOI: 10.1126/sciadv.aej6501). Given a Hall
coefficient $R_H$ measured from the literature or from experiment
(optionally with conductivity $\sigma$ and structural parameters), it
automatically:

1. **Q1D-inverts**: $R_H \rightarrow n$ (carrier density), $\mu = \sigma/(nq)$;
2. **compares with the conventional formula**: overestimation factor
   $\tan(x)/x$ of $n_{\rm conv} = 1/(qR_H)$;
3. **flags reliability** (OK / NOTE / WARN / FAIL): whether the conventional
   result exceeds the one-charge-per-monomer physical limit, whether the
   inversion is ill-conditioned near half filling, sign change, etc.;
4. **2D numeric cross-check**: exact 2D tight-binding solution for arbitrary
   anisotropy $t_y/t_x$ (even isotropic: < 20% deviation, vs >1000% for the
   conventional formula).

## Model formulas (paper Eqs. 1–4)

$$\epsilon(k_x,k_y) = -2t_x\cos(k_x a) - 2t_y\cos(k_y b), \qquad t_x \gg t_y$$

$$R_H = \frac{1}{nq}\,f, \qquad f = \frac{k_F a}{\tan(k_F a)}, \qquad
k_F = \frac{\pi b c}{2}\,n_{3D}$$

Defining the site density $n_{\rm ref} = 1/(abc)$ (one charge per monomer)
and $x = k_F a$, then $n_{3D} = \frac{2n_{\rm ref}}{\pi}x$, giving the
single-variable equation $R_H = \frac{\pi}{2 n_{\rm ref} q \tan x}$, whose
inversion is the core of the tool:

$$x = \arctan\!\left(\frac{\pi}{2 n_{\rm ref} q R_H}\right)
\;(+\pi\ \text{if}\ R_H<0), \qquad
n = \frac{2n_{\rm ref}}{\pi}\,x, \qquad
\mu = \frac{\sigma}{nq}$$

Limiting behavior: $x\to 0$ recovers the conventional formula; $x \to \pi/2$
(half filling = one charge per monomer) $R_H \to 0$ and changes sign;
uncertainty propagation $|dn/dR_H| = 1/[q(R_H^2 + C^2)]$ with
$C = \pi/(2n_{\rm ref}q)$.

## Installation and running

Python + NumPy only (matplotlib needed for plotting). On Windows consoles,
UTF-8 output is configured automatically by the CLI.

### 1. Self-check (reproduces paper values, ~1 minute)

```powershell
hallcheck check
```

10 tests: site density 9.91×10²⁰ cm⁻³; low-filling limit; forward/inverse
round trip; sign change at half filling; paper data point
($R_H=5.32\times10^{-9}$ m³/C → $n=6.80\times10^{20}$ cm⁻³); saturation
(→ 9.64×10²⁰ cm⁻³, the paper's M1⊥ value); 2D numeric model regression to
Q1D (0.00% deviation); free-electron Drude limit; isotropic 2D inversion
deviation <20% (paper Suppl. Disc. 3); uncertainty formula; overestimation
identity.

### 2. Analyse a single data point

```powershell
hallcheck analyze --Rh 5.32e-9 --dRh 1.5e-10 --sigma 300 --polymer PBTTT
hallcheck analyze --Rh 2.0e-9 --a 13.5 --b 3.7 --c 20.2   # custom structure
hallcheck analyze --Rh 2.0e-9 --nmax 9.91e20              # site density directly (cm^-3)
hallcheck analyze --Rh 5.32e-9 --polymer PBTTT --check2d --ratio 0.2  # 2D cross-check
```

- $R_H$ in m³/C (multiply literature cm³/C values by 10⁻⁶); $\sigma$ in S/cm;
  $a,b,c$ in Å ($a$ = backbone repeat length, $b$ = π–π stacking distance,
  $c$ = lamellar distance, all from GIWAXS / crystal structure).
- Negative $R_H$ with equals syntax: `--Rh=-5e-10`.

### 3. Batch validation of literature data (CSV)

```powershell
hallcheck batch examples/demo_literature.csv --polymer PBTTT -o report.csv
```

Input columns: `label, RH, [dRH], [sigma], [a], [b], [c]` (header
case-insensitive; per-row `a,b,c` override the default material). The
output gives each point's $n_{\rm conv}$, $n_{\rm Q1D}$, charges per
monomer, overestimation factor, both mobilities, a verdict (OK/WARN/FAIL)
and flag details. See `examples/demo_literature.csv` /
`examples/demo_literature_out.csv`.

### 4. Diagnostic curves (paper fig. S14 + error-factor plot)

```powershell
hallcheck curve --polymer PBTTT -o q1d_curve.png
```

## Scope and caveats

- **Applicable**: Hall re-extraction for highly doped, (near-)metallic
  conducting polymers; randomly oriented spin-cast films equally well
  (isotropic limit: n deviation <20%, vs >1000% for the conventional
  formula); electrochemical, chemical and self-doping systems all validated
  (paper Fig. 4).
- **Use with caution / not applicable**: hopping-dominated, strongly
  thermally activated transport (e.g. low-doped P3HT — a stated model
  boundary in the paper); multi-band or bipolar conduction; near
  $R_H \approx 0$ the inversion is extremely sensitive to $R_H$ errors
  (the tool reports propagated $dn$ and issues WARN).
- Structural-parameter uncertainty propagates directly into $n_{\rm ref}$;
  verify against GIWAXS data.
- The model describes $R_H$ without a relaxation-time assumption (constant
  $\tau$ suffices); the Seebeck sign requires $\tau \propto E^{1.5}$
  (ionized-impurity scattering) — this tool does not invert Seebeck data.

## Built-in material parameters

| Material | a (Å) | b (Å) | c (Å) | n_ref (cm⁻³) | Source |
|---|---|---|---|---|---|
| PBTTT | 13.5 | 3.7 | 20.2 | 9.91×10²⁰ | paper refs 4, 20, 23 |

Other materials: pass `--a/--b/--c` or `--nmax`.
