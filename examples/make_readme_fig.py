"""Generate the README illustration for hallcheck.

Nature-style two-panel figure:
  (a) Q1D analytic R_H(h) against exact 2D tight-binding numerics
      (paper fig. S14 analogue);
  (b) systematic error tan(x)/x of the conventional formula n = 1/(q R_H).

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
    "axes.linewidth": 0.7,
    "axes.spines.top": False,
    "axes.spines.right": False,
    "xtick.labelsize": 8,
    "ytick.labelsize": 8,
    "xtick.major.width": 0.7,
    "ytick.major.width": 0.7,
    "xtick.major.size": 3.0,
    "ytick.major.size": 3.0,
    "legend.fontsize": 7.0,
    "legend.frameon": False,
    "lines.linewidth": 1.5,
    "savefig.dpi": 400,
    "savefig.bbox": "tight",
    "mathtext.default": "regular",
})

RED, BLUE, GREEN = "#E64B35", "#3C5488", "#00A087"
OUT = Path(__file__).resolve().parents[1] / "docs" / "figures"
OUT.mkdir(parents=True, exist_ok=True)

n_ref = model.site_density(13.5, 3.7, 20.2)

fig, ax = plt.subplots(1, 2, figsize=(7.2, 2.7))
fig.subplots_adjust(wspace=0.34, left=0.075, right=0.99, top=0.90, bottom=0.17)

# ---------------- (a) R_H(h): Q1D analytic vs 2D numeric ----------------
a = ax[0]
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
a.text(1.02, 12.3, "half filling", fontsize=7.2, color="0.35", rotation=90,
       va="top")
a.text(-0.16, 1.04, "(a)", transform=a.transAxes, fontsize=10, weight="bold")
a.set_xlim(0, 1.45)
a.set_ylim(-8, 14)
a.set_xlabel("Filling level (charges per monomer)")
a.set_ylabel("$R_H$ ($10^{-9}$ m$^3$ C$^{-1}$)")
a.legend(loc="lower left", handlelength=1.4, ncols=1)

# ---------------- (b) overestimation factor ----------------
a = ax[1]
hs2 = np.linspace(0.02, 0.995, 400)
x = np.pi * hs2 / 2
over = np.tan(x) / x
a.semilogy(hs2, over, color="k", lw=1.8)
for frac, dy in [(1.2, 8), (2.0, 8), (10.0, 8)]:
    idx = int(np.argmin(np.abs(over - frac)))
    a.plot(hs2[idx], over[idx], "o", ms=3.4, color=RED, mec="none")
    a.annotate("%.3g$\\times$" % frac, (hs2[idx], over[idx]),
               xytext=(7, dy), textcoords="offset points",
               fontsize=7.4, color="0.25")
a.axhline(1.0, color="0.75", lw=0.6, zorder=0)
a.text(-0.16, 1.04, "(b)", transform=a.transAxes, fontsize=10, weight="bold")
a.set_xlim(0, 1.0)
a.set_ylim(0.9, 80)
a.set_xlabel("Filling level (charges per monomer)")
a.set_ylabel("Overestimation $\\tan(x)/x$")
a.set_yticks([1, 2, 10, 100])
a.set_yticklabels(["1", "2", "10", "100"])

fig.savefig(OUT / "q1d_curve.png")
print("saved", OUT / "q1d_curve.png")
