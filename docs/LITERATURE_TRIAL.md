# External literature trial — three Hall records

Purpose: run `hallcheck assess` on Hall data points from three published
papers (outside the reference study of Ma et al. 2026) exactly as a database
ingestion pipeline would. Inputs are the JSON records in this directory
(`*.record.json`); outputs are the untouched tool reports (`reports/`).

Method note: all three papers report conventionally extracted densities
n_conv = 1/(qR_H) (or σ and μ_H, from which R_H = μ_H/σ). The equivalent
measured R_H is therefore back-computed exactly as R_H = 1/(q·n_conv); this
assumption is recorded in each record's `source.limitations`. Structural
parameters use the built-in PBTTT preset (a = 13.5 Å, b = 3.7 Å, c = 20.2 Å,
n_ref = 9.91×10²⁰ cm⁻³).

## Results

| paper | system | conventional n (cm⁻³) | conv. charges/monomer | Q1D n (cm⁻³) | Q1D charges/monomer | overestimation | verdict |
|---|---|---|---|---|---|---|---|
| Kang et al. 2016, *Nat. Mater.*, [DOI 10.1038/nmat4634](https://doi.org/10.1038/nmat4634) | PBTTT/F4-TCNQ, 300 K | 8.7×10²⁰ | 0.87 | 5.9×10²⁰ | 0.60 | 1.46× | CAUTION |
| Yamashita et al. 2019 (quoted in [Wood et al. 2023](https://arxiv.org/abs/2303.14053)) | PBTTT, IEx doping | 1.4×10²¹ | 1.41 | 7.2×10²⁰ | 0.73 | 1.93× | CAUTION |
| Wood et al. 2023, *Phys. Rev. Materials*, [DOI 10.1103/PhysRevMaterials.7.034603](https://doi.org/10.1103/PhysRevMaterials.7.034603) | PBTTT-C14, IEx, 200 K | 8.0×10²¹ | 8.07 | 9.4×10²⁰ | 0.95 | 8.5× | UNRELIABLE |

Notes on the three cases:

- **Kang 2016** — with the reported σ = 250 S/cm the tool also corrects the
  mobility: μ_conv = 1.8 → μ_Q1D = 2.6 cm² V⁻¹ s⁻¹. The conventional
  density stays below one charge per monomer but is overestimated by 46 %;
  the verdict is CAUTION, and the corrected density is what a database
  should store.
- **Yamashita 2019** — the conventionally extracted 1.4×10²¹ cm⁻³ exceeds
  one charge per monomer (1.41) but sits in the WARN band of the 0.2
  ruleset; the Q1D inversion brings it to 0.73 charges/monomer, consistent
  with the ~8×10²⁰ cm⁻³ obtained by independent XPS/NMR measurements
  (Jacobs et al. 2022, quoted in Wood et al. 2023).
- **Wood 2023** — the paper itself calls conventional densities like
  8×10²¹ cm⁻³ (≈8 charges/monomer) "chemically impossible"; the tool
  independently returns UNRELIABLE and a Q1D density of 0.95
  charges/monomer — the densest PBTTT case, just below half filling.

## Caveats

- These are reported-point checks, not raw-data validations: the equivalent
  R_H is back-computed, and no R_H uncertainty is available from the
  accessible text.
- The Wood 2023 point is a 200 K value; the paper's own deflectability
  analysis (not the Q1D model) is that work's preferred correction — the
  two frameworks address different aspects of Hall screening.
- Kang 2016's n_conv here derives from σ and μ_H rather than a directly
  quoted density; provenance is stated in the record.
