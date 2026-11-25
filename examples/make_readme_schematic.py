"""Generate the hallcheck band-filling schematic.

(a) Monomer packing defines n_ref = 1/(abc), the one-charge-per-monomer scale.
(b) Doping fills the Q1D cosine band up to k_F; at half filling R_H changes sign.

Rerun: python examples/make_readme_schematic.py
Output: docs/figures/fig_band_schematic.{png,svg,pdf}
"""

from pathlib import Path

import numpy as np

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch
from figure_style import PALETTE as C, apply_style, normalise_svg

apply_style(base=11.4)
plt.rcParams.update({
    "font.family": "sans-serif",
    "font.sans-serif": ["Arial", "Helvetica", "Liberation Sans", "DejaVu Sans"],
    "svg.fonttype": "none",
    "pdf.fonttype": 42,
})
OUT = Path(__file__).resolve().parents[1] / "docs" / "figures"
OUT.mkdir(parents=True, exist_ok=True)

fig, axes = plt.subplots(1, 2, figsize=(7.4, 2.95), width_ratios=[1.04, 1.30])
fig.subplots_adjust(wspace=0.18, left=0.035, right=0.975, top=0.77, bottom=0.15)

# ---------------- (a) monomer packing ----------------
a = axes[0]
a.set_xlim(0, 10)
a.set_ylim(0, 6.6)
a.axis("off")
for i in range(4):
    x = 0.8 + 1.35 * i
    a.add_patch(FancyBboxPatch((x, 2.35), 1.05, 1.85,
                               boxstyle="round,pad=0.02,rounding_size=0.10",
                               fc=C["pale_blue"], ec=C["q1d"], lw=1.2))
    a.plot([x + 0.22, x + 0.83], [3.28, 3.28], color=C["teal"], lw=2.0,
           solid_capstyle="round")
a.text(3.35, 2.08, "monomer repeat units", ha="center", va="top",
       fontsize=10.2, color=C["muted"])
a.add_patch(FancyArrowPatch((0.8, 1.42), (5.9, 1.42), arrowstyle="<->",
                            color=C["ink"], lw=1.0, mutation_scale=11))
a.text(3.35, 0.78, "$a$ = 13.5 Å  ·  backbone repeat", ha="center",
       fontsize=10.5, color=C["ink"])
a.add_patch(FancyArrowPatch((6.45, 2.85), (8.45, 2.85), arrowstyle="-|>",
                            color=C["q1d"], lw=1.2, mutation_scale=12))
a.text(7.45, 2.30, r"$b$: $\pi$–$\pi$ stacking", ha="center", va="top",
       fontsize=9.8, color=C["q1d"])
a.add_patch(FancyArrowPatch((6.45, 3.65), (8.00, 4.65), arrowstyle="-|>",
                            color=C["coral"], lw=1.2, mutation_scale=12))
a.text(8.20, 4.65, "$c$ lamellar", ha="left", va="center", fontsize=9.8,
       color=C["coral"])
a.text(4.20, 6.15,
       "$n_{ref}=1/(abc)=9.91\\times10^{20}$ cm$^{-3}$\n"
       "one charge per monomer",
       ha="center", va="top", fontsize=10.8, color=C["ink"],
       bbox=dict(boxstyle="round,pad=0.38", fc=C["pale_blue"],
                 ec="#CFDDED", lw=0.8))
a.set_title("Site density sets the scale", loc="left", pad=12)
a.text(-0.08, 1.13, "a", transform=a.transAxes, fontsize=13.5,
       weight="bold", color=C["q1d"])

# ---------------- (b) Q1D band filling ----------------
a = axes[1]
k = np.linspace(-np.pi, np.pi, 400)
e = -2.0 * np.cos(k)
kf = 0.72 * np.pi
ef = -2 * np.cos(kf)
mask = np.abs(k) <= kf
a.fill_between(k[mask] / np.pi, e[mask], ef, color=C["teal"], alpha=0.25, lw=0)
a.plot(k / np.pi, e, color=C["q1d"], lw=2.5)
a.axhline(ef, color=C["coral"], lw=1.2, ls=(0, (3, 2)))
a.text(0.0, ef + 0.18, "$E_F$", ha="center", fontsize=11.2,
       color=C["coral"], weight="bold")
a.text(0.0, -1.60, "filled states\n$|k_x|\\leq k_F$", ha="center",
       va="bottom", fontsize=10.4, color="#216E67")
a.add_patch(FancyArrowPatch((0.88, -1.55), (0.88, ef - 0.10), arrowstyle="-|>",
                            color=C["coral"], lw=1.2, mutation_scale=12))
a.text(0.96, -0.20, "doping", ha="center", va="center", rotation=90,
       fontsize=10.0, color=C["coral"])
a.text(0.0, 2.52, "half filling: $R_H$ changes sign", ha="center", va="top",
       fontsize=10.6, color=C["coral"], weight="bold")
a.set_xlim(-1.05, 1.05)
a.set_ylim(-2.55, 2.9)
a.set_xticks([-1, -0.5, 0, 0.5, 1])
a.set_xticklabels(["$-\\pi/a$", "$-\\pi/2a$", "0", "$\\pi/2a$", "$\\pi/a$"])
a.set_yticks([])
a.spines["left"].set_visible(False)
a.set_xlabel("crystal momentum  $k_x$")
a.set_ylabel("$\\epsilon(k_x)=-2t_x\\cos(k_xa)$")
a.set_title("Doping fills the Q1D band", loc="left", pad=12)
a.text(-0.15, 1.13, "b", transform=a.transAxes, fontsize=13.5,
       weight="bold", color=C["q1d"])

fig.savefig(OUT / "fig_band_schematic.svg")
normalise_svg(OUT / "fig_band_schematic.svg")
fig.savefig(OUT / "fig_band_schematic.pdf")
fig.savefig(OUT / "fig_band_schematic.png", dpi=600)
plt.close(fig)
print("saved", OUT / "fig_band_schematic.png")
