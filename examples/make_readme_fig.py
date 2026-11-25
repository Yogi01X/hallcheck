"""Generate the README illustration for hallcheck.

Two-panel quantitative figure:
  (a) conventional vs Q1D carrier density as a function of measured R_H,
      with reliability regimes and the PBTTT devices of Ma et al. 2026;
  (b) Q1D analytic R_H(h) against exact 2D tight-binding numerics.

Only visual styling lives here; all scientific values come from hallcheck.model.
Rerun: python examples/make_readme_fig.py
Output: docs/figures/q1d_curve.{png,svg,pdf}
"""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from hallcheck import model  # noqa: E402

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from figure_style import PALETTE as C, apply_style, normalise_svg  # noqa: E402

apply_style(base=10.2)
plt.rcParams.update({
    "font.family": "sans-serif",
    "font.sans-serif": ["Arial", "Helvetica", "Liberation Sans", "DejaVu Sans"],
    "svg.fonttype": "none",
    "pdf.fonttype": 42,
})
OUT = Path(__file__).resolve().parents[1] / "docs" / "figures"
OUT.mkdir(parents=True, exist_ok=True)

n_ref = model.site_density(13.5, 3.7, 20.2)          # m^-3, PBTTT
n_ref_cm3 = n_ref / 1e6                              # 9.91e20 cm^-3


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

fig, axes = plt.subplots(1, 2, figsize=(7.4, 4.0))
fig.subplots_adjust(wspace=0.35, left=0.085, right=0.985, top=0.77, bottom=0.24)

# ---------------- (a) conventional vs Q1D, with regimes ----------------
a = axes[0]
RH = np.logspace(-10, -7.5, 600)
n_conv = 1.0 / (model.E_CHARGE * RH) / 1e6           # cm^-3
n_q1d = np.array([model.n_q1d(r, n_ref) for r in RH]) / 1e6

a.axvspan(RH_2, RH_12, color=C["gold"], alpha=0.15, lw=0)
a.axvspan(RH.min(), RH_2, color=C["coral"], alpha=0.12, lw=0)
a.axvspan(RH_12, RH.max(), color=C["teal"], alpha=0.11, lw=0)

a.loglog(RH, n_conv, ls=(0, (4, 2)), color=C["conventional"], lw=1.8,
         label="conventional  $n=1/(qR_H)$")
a.loglog(RH, n_q1d, color=C["q1d"], lw=2.5, label="Q1D inversion")
a.axhline(n_ref_cm3, color=C["gold"], lw=1.2, ls=(0, (1.2, 1.8)))

# All four PBTTT devices contribute: one mean pair plus min–max range bars.
points = np.array([5.32e-9, 5.63e-9, 5.90e-9, 5.91e-9])
nc_all = 1.0 / (model.E_CHARGE * points) / 1e6
nq_all = np.array([model.n_q1d(rh, n_ref) for rh in points]) / 1e6
if np.any(points <= 0):
    raise ValueError("Geometric-mean R_H requires strictly positive device values")
rh_mean = np.exp(np.mean(np.log(points)))  # geometric mean on the log axis
nc_mean, nq_mean = nc_all.mean(), nq_all.mean()
a.errorbar(rh_mean, nc_mean,
           yerr=[[nc_mean - nc_all.min()], [nc_all.max() - nc_mean]],
           fmt="o", ms=6.0, mfc="white", mec=C["coral"], mew=1.4,
           ecolor=C["coral"], elinewidth=1.0, capsize=3, capthick=1.0, zorder=5)
a.errorbar(rh_mean, nq_mean,
           yerr=[[nq_mean - nq_all.min()], [nq_all.max() - nq_mean]],
           fmt="o", ms=5.0, color=C["coral"], mec="white", mew=0.6,
           ecolor=C["coral"], elinewidth=1.0, capsize=3, capthick=1.0, zorder=5)
a.annotate("", xy=(rh_mean, nq_mean), xytext=(rh_mean, nc_mean),
           arrowprops=dict(arrowstyle="<->", color=C["coral"], lw=1.1))
a.annotate("4 PBTTT devices · Ma et al. 2026\nmean; bars = min–max\n$V_G=-1.5$ V · Q1D lowers $n$ by 1.7$\\times$",
           xy=(rh_mean, 1.15e21), xytext=(2.60e-8, 3.2e22),
           fontsize=8.2, color="#A53F46", va="center", ha="right",
           bbox=dict(boxstyle="round,pad=0.32", fc="white", ec="#E8C6C8", lw=0.8),
           arrowprops=dict(arrowstyle="-", color=C["coral"], lw=0.9,
                           connectionstyle="arc3,rad=0.12"))

a.text(0.15, 1.015, "Q1D required", transform=a.transAxes, fontsize=8.4,
       color="#A53F46", va="bottom", ha="center", weight="bold",
       bbox=dict(boxstyle="round,pad=0.24", fc="white", ec="none", alpha=0.85))
a.text(0.57, 1.015, "filling matters", transform=a.transAxes, fontsize=8.4,
       color="#8B641C", va="bottom", ha="center", weight="bold",
       bbox=dict(boxstyle="round,pad=0.24", fc="white", ec="none", alpha=0.85))
a.text(0.88, 1.015, "textbook valid", transform=a.transAxes, fontsize=8.4,
       color="#24776E", va="bottom", ha="center", weight="bold",
       bbox=dict(boxstyle="round,pad=0.24", fc="white", ec="none", alpha=0.85))
a.text(RH.min() * 1.15, n_ref_cm3 * 1.35,
       "site density  $n_{ref}$\n(1 charge per monomer)",
       fontsize=8.2, color="#87621F", va="bottom", ha="left",
       bbox=dict(boxstyle="round,pad=0.22", fc="white", ec="none", alpha=0.85))

a.set_xlim(RH.min(), RH.max())
a.set_ylim(1e19, 1e23)
a.set_xlabel("measured $R_H$  (m$^3$ C$^{-1}$)")
a.set_ylabel("carrier density  $n$  (cm$^{-3}$)")
a.legend(loc="lower left", bbox_to_anchor=(0.02, 0.02), handlelength=2.2)
a.set_title("Textbook density inflates with band filling", loc="left", pad=31)
a.text(-0.15, 1.16, "a", transform=a.transAxes, fontsize=13, weight="bold",
       color=C["q1d"])

# ---------------- (b) R_H(h): Q1D analytic vs 2D numeric ----------------
a = axes[1]
h = np.linspace(0.04, 1.42, 400)
n = h * n_ref
RH_q1d = np.array([model.RH_from_n(ni, n_ref) for ni in n])
a.axvspan(1.0, 1.45, color=C["coral"], alpha=0.08, lw=0)
a.plot(h, RH_q1d / 1e-9, color=C["q1d"], lw=2.5, label="Q1D analytic", zorder=4)
hs = np.linspace(0.10, 1.30, 9)
for ratio, color, marker in [(0.2, C["teal"], "o"),
                              (0.5, C["gold"], "s"),
                              (1.0, C["coral"], "^")]:
    RHn = np.array([model.RH_2D_numeric(hi, ratio) for hi in hs]) / 1e-9
    a.plot(hs, RHn, marker, ms=5.0, mec="white", mew=0.55, color=color,
           label="2D numeric · $t_y/t_x=1:%g$" % (1 / ratio), zorder=5)
a.axhline(0, color="#7D8798", lw=0.9, zorder=1)
a.axvline(1.0, color=C["coral"], ls=(0, (2, 2)), lw=1.1, zorder=2)
a.text(1.03, 14.7, "beyond half filling", fontsize=8.2, color="#A53F46",
       va="top", ha="left")
a.set_xlim(0, 1.45)
a.set_ylim(-8, 16)
a.set_xlabel("band filling  $h$  (charges per monomer)")
a.set_ylabel("$R_H$  ($10^{-9}$ m$^3$ C$^{-1}$)")
a.legend(loc="upper left", bbox_to_anchor=(0.0, -0.30), ncol=2,
         handlelength=1.4, columnspacing=1.2, labelspacing=0.45)
a.set_title("Q1D agrees with exact 2D numerics", loc="left", pad=31)
a.text(-0.16, 1.16, "b", transform=a.transAxes, fontsize=13, weight="bold",
       color=C["q1d"])

fig.savefig(OUT / "q1d_curve.svg")
normalise_svg(OUT / "q1d_curve.svg")
fig.savefig(OUT / "q1d_curve.pdf")
fig.savefig(OUT / "q1d_curve.png", dpi=600)
plt.close(fig)
print("saved", OUT / "q1d_curve.png")
