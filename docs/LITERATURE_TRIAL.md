# External literature trial — nine records in three rounds

Purpose: run `hallcheck assess` on Hall data points from published papers
(including systems outside the reference study of Ma et al. 2026) exactly as a
database ingestion pipeline would. Inputs are the JSON records in this directory
(`*.record.json`); outputs are the untouched tool reports (`reports/`).

Method note: the first three papers report conventionally extracted densities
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

## Round 2 — papers outside the framework citation network

Independent set, added 2026-11-21. Selection criterion: the papers are
absent from Zhang et al. 2025's full text and reference list (verified by
text search) and come from author groups disjoint from both framework
studies; the framework papers re-analysed the Wood-PBTTT and Tang-PBFDO
datasets, not these. All three records are from
Guo et al., *Phys. Rev. Research* 6, 043180 (2024),
[DOI 10.1103/PhysRevResearch.6.043180](https://doi.org/10.1103/PhysRevResearch.6.043180)
(CAS Institute of Microelectronics, Beijing), which reports FeCl₃-doped
PBTTT and PDPP-4T with an independent XPS carrier-density cross-check.

| record | system | conventional n (cm⁻³) | conv. charges/monomer | Q1D n (cm⁻³) | overestimation | verdict | independent reference |
|---|---|---|---|---|---|---|---|
| guo2024_pbttt_fecl3_regionB | PBTTT:FeCl₃, σ > 100 S/cm | 9.80×10²⁰ | 0.99 | 6.30×10²⁰ | 1.55× | CAUTION | XPS density ≈ 7.0×10²⁰: Q1D is 10 % below it, conventional 40 % above |
| guo2024_pbttt_fecl3_regionC | PBTTT:FeCl₃, σ > 3000 S/cm (metallic) | 1.00×10²² | 10.1 | 9.51×10²⁰ | 10.5× | UNRELIABLE | XPS density ≈ 1×10²¹: Q1D is 5 % below it; μ_Q1D = 19.7 cm² V⁻¹ s⁻¹ vs the paper's own 21–30 cm² V⁻¹ s⁻¹ estimate at assumed n = 1×10²¹ |
| guo2024_pdpp4t_fecl3_rt | PDPP-4T:FeCl₃, RT | −1.8×10²¹ (reported) | — | — | — | INSUFFICIENT DATA | no PDPP-4T structure parameters supplied → the applicability gate refuses to invert; the paper itself attributes the sign to semimetallic dual-channel transport, outside the single-band Q1D model |

Two observations:

- **Region B** (α = n_Hall/n_XPS = 1.3–1.5 in the paper): the Q1D
  inversion lands at 6.3×10²⁰ cm⁻³, ten percent below the independent XPS
  density, while the conventional value overshoots it by 40 %.
- **Region C** (metallic, α > 10): the conventional density implies 10
  charges per monomer; Q1D gives 0.96 charges/monomer — within 5 % of the
  XPS value — and a corrected mobility of 19.7 cm² V⁻¹ s⁻¹, consistent
  with the authors' independent estimate of 21–30 cm² V⁻¹ s⁻¹ under the
  assumed half-filling density. This is an external, group-independent
  cross-validation of the Q1D correction.

Caveats: equivalent R_H is back-computed from the reported n_Hall
(midpoint α = 1.4 for region B; order-of-magnitude 10²² for region C);
σ is the paper's stated lower bound for region B. Guo et al. attribute
the anomaly to semimetallic dual-channel compensation, a different
mechanism from Q1D band filling — the agreement above does not adjudicate
between the two mechanisms, it shows the Q1D map from R_H to density
recovers the XPS values in the single-band regime.

## Round 3 — applicability gates on independent data (2026-11-21)

This round deliberately targets the model boundaries: three records that
the pipeline should *refuse* for a specific, documented reason, plus one
conditional calculation showing what the Q1D map itself says.

| record | paper | system | tool response | why |
|---|---|---|---|---|
| wang2012_p3ht_iongel_highest_doping | Wang et al. 2012, *Nat. Commun.* 3, 1210, [DOI 10.1038/ncomms2213](https://doi.org/10.1038/ncomms2213) (U. Minnesota) | ion-gel-gated P3HT, σ = 83 S/cm, μ_Hall ≈ 0.8 cm² V⁻¹ s⁻¹, p = 8×10²⁰ cm⁻³ | NOT APPLICABLE | transport_regime = hopping (VRH at all densities, no IMT down to 1.5 K) — outside the Q1D band-transport scope |
| wang2018_ocvd_pedot_300C_faceon | Wang et al. 2018, *Sci. Adv.* 4, eaat5780, [DOI 10.1126/sciadv.aat5780](https://doi.org/10.1126/sciadv.aat5780) (MIT) | oCVD PEDOT, n_Hall = 2.73×10²¹, μ_Hall = 26.6 cm² V⁻¹ s⁻¹, σ = 6259 S/cm | INSUFFICIENT DATA | no PEDOT structure parameters supplied and none assumed — the tool refuses to invert without a site-density scale |
| guo2024_pbttt_lowdoping_bps | Guo et al. 2024, PRR 6, 043180 | PBTTT:FeCl₃ low doping, n_Hall = −7×10¹⁷ below 100 K | NOT APPLICABLE | electron sign from bipolaron states in a hopping regime (the paper: conduction nearly vanishes below 100 K) — outside the single-band model |

The conditional calculation for the P3HT record (run with the paper's own
site-density conversion, 0.2 holes/thiophene ring ↔ 4×10²¹ cm⁻³) shows
what the Q1D map itself says: n_conv = 6.48×10²⁰ vs n_Q1D = 6.34×10²⁰,
an overestimation of only 1.02×, with the flag "Low filling: conventional
and Q1D values agree within 5 %". At 0.16 charges per monomer the
band-filling correction is negligible — so the Hall anomaly the paper
reports cannot be a band-filling artifact, consistent with its own
hopping-screening conclusion. The gate refusal and the conditional
calculation together partition the problem correctly: Q1D fixes band
filling where the band is full; it does not claim to fix hopping
screening where it is empty.

## Human-review ergonomics and the surrounding ecosystem

`examples/make_trial_dashboard.py` renders all nine reports into one
self-contained page — [dashboard.html](literature_trial/dashboard.html) —
with verdict badges, extracted numbers, flags, DOIs and a checkbox
checklist per record (DOI resolves; numbers match the source; structure
transcribed correctly; assumptions accepted; verdict consistent with
flags). The verdict pipeline stays mechanical; the five human steps are
reduced to ticking boxes on one page.

Survey of adjacent projects (2026-11-21): the OFET-side ecosystem has
literature databases and raw-data importers (OFET-Database, ofetdb_public,
ofet_import/ivplot; see the fetcheck LITERATURE_TRIAL.md Round 4 section),
but for Hall-effect transport data on conducting polymers no comparable
criteria/QA tooling was found — the closest resources are the Apollo raw
datasets behind the framework papers themselves. The main remaining gap
on this side is the same one round 4 closed for fetcheck: a raw R_H(V_G)
dataset from an independent group, which would allow a curve-level (not
reported-point) trial of the Q1D inversion. The Apollo repository for the
Ma et al. 2026 paper is the first place to check when its data files are
published.
