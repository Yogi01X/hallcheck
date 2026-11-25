"""Generate the README illustration for hallcheck.

Nature-style, boxed axes, two panels:
  (a) conventional vs Q1D carrier density as a function of the measured
      R_H, with the working/failing regimes shaded and the PBTTT devices
      of Ma et al. 2026 marked;
  (b) Q1D analytic R_H(h) against exact 2D tight-binding numerics
      (validity across anisotropies / orientations; cf. paper fig. S14).

Rerun: python examples/make_readme_fig.py
Output: docs/figures/q1d_curve.png
"""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from hallcheck import model  # noqa: E402

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

plt.rcParams.update({
    "font.family": "sans-serif",
    "font.sans-serif": ["Arial", "Helvetica", "Liberation Sans", "DejaVu Sans"],
    "font.size": 8.5,
    "axes.labelsize": 9,
    "axes.linewidth": 0.8,
    "xtick.labelsize": 8,
    "ytick.labelsize": 8,
    "xtick.major.width": 0.8,
    "ytick.major.width": 0.8,
    "xtick.major.size": 3.0,
    "ytick.major.size": 3.0,
    "legend.fontsize": 7.0,
    "legend.frameon": False,
    "lines.linewidth": 1.5,
    "svg.fonttype": "none",
    "pdf.fonttype": 42,
    "savefig.dpi": 600,
    "savefig.bbox": "tight",
    "mathtext.default": "regular",
})

RED, BLUE, GREEN, AMBER = "#E64B35", "#3C5488", "#00A087", "#F39B7F"
OUT = Path(__file__).resolve().parents[1] / "docs" / "figures"
OUT.mkdir(parents=True, exist_ok=True)


def save_svg(fig, path):
    """Write an editable SVG with stable LF endings and no trailing spaces."""
    fig.savefig(path)
    cleaned = "\n".join(line.rstrip() for line in path.read_text(encoding="utf-8").splitlines()) + "\n"
    with path.open("w", encoding="utf-8", newline="\n") as handle:
        handle.write(cleaned)

n_ref = model.site_density(13.5, 3.7, 20.2)          # m^-3, PBTTT
n_ref_cm3 = n_ref / 1e6                              # 9.91e20 cm^-3

# --- regime boundaries: R_H at which the overestimation reaches 1.2x / 2x
def rh_at_overestimation(fac):
    """R_H where tan(x)/x = fac (p-type branch, fac > 1)."""
    lo, hi = 1e-6, np.pi / 2 - 1e-6
    for _ in range(200):
        mid = 0.5 * (lo + hi)
        if np.tan(mid) / mid > fac:
            hi = mid
        else:
            lo = mid
    x = 0.5 * (lo + hi)
    n = 2 * x / np.pi * n_ref
    return model.RH_from_n(n, n_ref)

RH_12, RH_2 = rh_at_overestimation(1.2), rh_at_overestimation(2.0)

fig, ax = plt.subplots(1, 2, figsize=(7.2, 3.15))
fig.subplots_adjust(wspace=0.36, left=0.085, right=0.98, top=0.90, bottom=0.17)

# ---------------- (a) conventional vs Q1D, with regimes ----------------
a = ax[0]
RH = np.logspace(-10, -7.5, 600)
n_conv = 1.0 / (model.E_CHARGE * RH) / 1e6           # cm^-3
n_q1d = np.array([model.n_q1d(r, n_ref) for r in RH]) / 1e6

a.axvspan(RH_2, RH_12, color=AMBER, alpha=0.18, lw=0)
a.axvspan(RH.min(), RH_2, color=RED, alpha=0.15, lw=0)
a.axvspan(RH_12, RH.max(), color=GREEN, alpha=0.13, lw=0)
a.text(0.12, 0.90, "conventional fails\n($>$2$\\times$ error; >1 charge\nper monomer possible)",
       transform=a.transAxes, fontsize=6.8, color=RED, va="top", ha="left",
       bbox=dict(boxstyle="round,pad=0.2", fc="white", ec="none", alpha=0.78))
a.text(0.70, 0.86, "use Q1D\n(1.2–2$\\times$ error)", transform=a.transAxes,
       fontsize=6.8, color="#A45A19", va="top", ha="center",
       bbox=dict(boxstyle="round,pad=0.2", fc="white", ec="none", alpha=0.78))
a.text(0.88, 0.06, "conventional\nreliable\n($<$1.2$\\times$)", transform=a.transAxes,
       fontsize=6.8, color="#2F6B4F", va="bottom", ha="center")

a.loglog(RH, n_conv, ls=(0, (4, 2)), color="0.35", lw=1.4,
         label="conventional $n$ = 1/($qR_H$)")
a.loglog(RH, n_q1d, color="k", lw=1.8, label="Q1D inversion (this tool)")
a.axhline(n_ref_cm3, color="0.5", lw=0.8, ls=(0, (1, 1.5)))
a.text(0.83, 0.47, "site density $n_{ref}$\n(1 charge/monomer)",
       transform=a.transAxes, fontsize=6.8, color="0.35", va="top", ha="center",
       bbox=dict(boxstyle="round,pad=0.2", fc="white", ec="none", alpha=0.82))

# PBTTT devices of Ma et al. 2026 (V_G = -1.5 V), from the paper's data
points = [5.32e-9, 5.63e-9, 5.90e-9, 5.91e-9]
for rh in points:
    nq = model.n_q1d(rh, n_ref) / 1e6
    nc = 1.0 / (model.E_CHARGE * rh) / 1e6
    a.plot(rh, nc, "o", ms=4.5, mfc="none", mec=RED, mew=1.0)
    a.plot(rh, nq, "o", ms=3.6, color=RED, mec="none")
a.annotate("PBTTT devices, Ma et al. 2026\n$V_G$ = $-$1.5 V\nQ1D lowers $n$ by 1.7$\\times$",
           xy=(5.45e-9, 9.8e20), xytext=(1.0e-9, 7.0e19),
           fontsize=6.8, color=RED, va="bottom", ha="left",
           bbox=dict(boxstyle="round,pad=0.22", fc="white", ec="none", alpha=0.86),
           arrowprops=dict(arrowstyle="-", color=RED, lw=0.7,
                           connectionstyle="arc3,rad=-0.2"))
a.annotate("", xy=(5.32e-9, model.n_q1d(5.32e-9, n_ref) / 1e6),
           xytext=(5.32e-9, 1.0 / (model.E_CHARGE * 5.32e-9) / 1e6),
           arrowprops=dict(arrowstyle="<->", color=RED, lw=0.9))
a.text(-0.14, 1.04, "(a)", transform=a.transAxes, fontsize=10, weight="bold")
a.set_xlim(RH.min(), RH.max())
a.set_ylim(1e19, 1e23)
a.set_xlabel("measured $R_H$ (m$^3$ C$^{-1}$)")
a.set_ylabel("$n$ (cm$^{-3}$)")
a.legend(loc="lower left", bbox_to_anchor=(0.02, 0.02), handlelength=1.8)

# ---------------- (b) R_H(h): Q1D analytic vs 2D numeric ----------------
a = ax[1]
h = np.linspace(0.04, 1.42, 400)
n = h * n_ref
RH_q1d = np.array([model.RH_from_n(ni, n_ref) for ni in n])
a.plot(h, RH_q1d / 1e-9, color="k", lw=1.8, label="Q1D analytic")
hs = np.linspace(0.05, 1.3, 27)
for ratio, c, m in [(0.2, BLUE, "o"), (0.5, GREEN, "s"), (1.0, RED, "^")]:
    RHn = np.array([model.RH_2D_numeric(hi, ratio) for hi in hs]) / 1e-9
    a.plot(hs, RHn, m, ms=3.2, mec="none", color=c,
           label="2D numeric, $t_y/t_x$ = 1:%g" % (1 / ratio))
a.axhline(0, color="0.75", lw=0.6, zorder=0)
a.axvline(1.0, color="0.6", ls=(0, (2, 2)), lw=0.8)
a.text(1.02, 12.3, "half filling", fontsize=7.2, color="0.35",
       rotation=90, va="top")
a.text(-0.14, 1.04, "(b)", transform=a.transAxes, fontsize=10, weight="bold")
a.set_xlim(0, 1.45)
a.set_ylim(-8, 16)
a.set_xlabel("Filling level (charges per monomer)")
a.set_ylabel("$R_H$ ($10^{-9}$ m$^3$ C$^{-1}$)")
a.legend(loc="lower left", handlelength=1.4)

fig.savefig(OUT / "q1d_curve.png", dpi=600)
save_svg(fig, OUT / "q1d_curve.svg")
fig.savefig(OUT / "q1d_curve.pdf")
plt.close(fig)
print("saved", OUT / "q1d_curve.png")
