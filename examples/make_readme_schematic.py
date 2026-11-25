"""Generate a three-step hallcheck band-filling illustration.

1. Monomer packing defines n_ref = 1/(abc), the one-charge-per-monomer scale.
2. Doping raises E_F and fills the Q1D cosine band up to k_F.
3. The same Q1D model gives R_H = 0 and a sign reversal at half filling.

Rerun: python examples/make_readme_schematic.py
Output: docs/figures/fig_band_schematic.{png,svg,pdf}
"""

import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from hallcheck import model  # noqa: E402

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch
from figure_style import PALETTE as C, apply_style, normalise_svg

apply_style(base=10.4)
plt.rcParams.update({
    "font.family": "sans-serif",
    "font.sans-serif": ["Arial", "Helvetica", "Liberation Sans", "DejaVu Sans"],
    "svg.fonttype": "none",
    "pdf.fonttype": 42,
})
OUT = Path(__file__).resolve().parents[1] / "docs" / "figures"
OUT.mkdir(parents=True, exist_ok=True)

fig, axes = plt.subplots(1, 3, figsize=(8.6, 3.25),
                         width_ratios=[1.00, 1.20, 1.00])
fig.subplots_adjust(wspace=0.38, left=0.04, right=0.985, top=0.77, bottom=0.18)

# ---------------- 1: monomer packing -> site density ----------------
a = axes[0]
a.set_xlim(0, 10)
a.set_ylim(0, 7)
a.axis("off")
a.set_title("1 · Define the $a,b,c$ coordinates", loc="left", pad=13)
a.text(5.0, 6.55,
       "$n_{ref}=1/(abc)=9.91\\times10^{20}$ cm$^{-3}$\n"
       "one charge per monomer",
       ha="center", va="top", fontsize=10.2, color=C["ink"],
       bbox=dict(boxstyle="round,pad=0.38", fc=C["pale_blue"],
                 ec="#CFDDED", lw=0.8))
for i in range(4):
    x = 0.9 + 1.45 * i
    a.add_patch(FancyBboxPatch((x, 3.05), 1.12, 1.55,
                               boxstyle="round,pad=0.02,rounding_size=0.10",
                               fc=C["pale_blue"], ec=C["q1d"], lw=1.2))
    a.plot([x + 0.24, x + 0.88], [3.82, 3.82], color=C["teal"], lw=2.0,
           solid_capstyle="round")
a.text(3.08, 2.80, "monomer repeat units", ha="center", va="top",
       fontsize=9.4, color=C["muted"])
a.add_patch(FancyArrowPatch((0.9, 2.10), (6.37, 2.10), arrowstyle="<->",
                            color=C["ink"], lw=1.0, mutation_scale=11))
a.text(6.55, 2.10, "$a$", ha="left", va="center", fontsize=11.0,
       color=C["ink"], weight="bold")
# Coordinate triad with a shared origin: backbone, pi–pi and lamellar axes.
origin = (7.15, 3.35)
a.plot(*origin, "o", ms=3.5, color=C["muted"])
a.add_patch(FancyArrowPatch(origin, (6.55, 3.35), arrowstyle="-|>",
                            color=C["ink"], lw=1.2, mutation_scale=12))
a.text(6.38, 3.35, "$a$", ha="right", va="center", fontsize=11.0,
       color=C["ink"], weight="bold")
a.add_patch(FancyArrowPatch(origin, (8.55, 2.75), arrowstyle="-|>",
                            color=C["q1d"], lw=1.2, mutation_scale=12))
a.text(8.72, 2.65, "$b$", ha="left", va="center", fontsize=11.0,
       color=C["q1d"], weight="bold")
a.add_patch(FancyArrowPatch(origin, (7.15, 4.85), arrowstyle="-|>",
                            color=C["coral"], lw=1.2, mutation_scale=12))
a.text(7.15, 5.02, "$c$", ha="center", va="bottom", fontsize=11.0,
       color=C["coral"], weight="bold")
a.text(5.0, 1.38,
       "$a$ = 13.5 Å · backbone direction\n"
       "$b$ = 3.7 Å · $\\pi$–$\\pi$ stacking direction\n"
       "$c$ = 20.2 Å · lamellar direction",
       ha="center", va="top", fontsize=9.3, color=C["muted"], linespacing=1.5)

# ---------------- 2: doping fills the Q1D band ----------------
a = axes[1]
k = np.linspace(-np.pi, np.pi, 400)
e = -2.0 * np.cos(k)
kf = 0.72 * np.pi
ef = -2 * np.cos(kf)
mask = np.abs(k) <= kf
a.fill_between(k[mask] / np.pi, e[mask], ef, color=C["teal"], alpha=0.25, lw=0)
a.plot(k / np.pi, e, color=C["q1d"], lw=2.5)
a.axhline(ef, color=C["coral"], lw=1.2, ls=(0, (3, 2)))
a.text(0.0, ef + 0.18, "$E_F$", ha="center", fontsize=10.8,
       color=C["coral"], weight="bold")
a.text(0.0, -1.55, "filled states\n$|k_x|\\leq k_F$", ha="center",
       va="bottom", fontsize=9.6, color="#216E67")
a.add_patch(FancyArrowPatch((0.84, -1.55), (0.84, ef - 0.10), arrowstyle="-|>",
                            color=C["coral"], lw=1.2, mutation_scale=12))
a.text(0.94, -0.20, "doping", ha="center", va="center", rotation=90,
       fontsize=9.4, color=C["coral"])
a.set_xlim(-1.05, 1.05)
a.set_ylim(-2.55, 2.65)
a.set_xticks([-1, 0, 1])
a.set_xticklabels(["$-\\pi/a$", "0", "$\\pi/a$"])
a.set_yticks([])
a.set_xlabel("crystal momentum  $k_x$")
a.set_ylabel("$\\epsilon(k_x)=-2t_x\\cos(k_xa)$")
a.set_title("2 · Fill the Q1D band", loc="left", pad=13)

# ---------------- 3: Hall coefficient crosses zero at half filling ----------------
a = axes[2]
n_ref = model.site_density(13.5, 3.7, 20.2)
h = np.linspace(0.04, 1.38, 400)
rh = np.array([model.RH_from_n(hi * n_ref, n_ref) for hi in h]) / 1e-9
a.axvspan(1.0, 1.42, color=C["pale_coral"], alpha=0.75, lw=0)
a.plot(h, rh, color=C["q1d"], lw=2.5)
a.axhline(0, color=C["conventional"], lw=0.9)
a.axvline(1.0, color=C["coral"], lw=1.1, ls=(0, (2, 2)))
a.plot([1.0], [0.0], "o", ms=6.0, color=C["coral"], mec="white", mew=0.8,
       zorder=5)
a.annotate("half filling\n$h=1$,  $R_H=0$", xy=(1.0, 0.0), xytext=(0.36, -4.3),
           fontsize=9.5, color=C["coral"], ha="center", va="center",
           bbox=dict(boxstyle="round,pad=0.30", fc="white", ec="#E8C6C8", lw=0.8),
           arrowprops=dict(arrowstyle="->", color=C["coral"], lw=1.0))
a.text(0.12, 12.2, "$R_H>0$", fontsize=9.8, color=C["q1d"], weight="bold")
a.text(1.10, -5.8, "$R_H<0$", fontsize=9.8, color=C["coral"], weight="bold")
a.set_xlim(0, 1.42)
a.set_ylim(-8, 16)
a.set_xlabel("band filling  $h$  (charges per monomer)")
a.set_ylabel("$R_H$  ($10^{-9}$ m$^3$ C$^{-1}$)")
a.set_title("3 · Cross half filling", loc="left", pad=13)

fig.savefig(OUT / "fig_band_schematic.svg")
normalise_svg(OUT / "fig_band_schematic.svg")
fig.savefig(OUT / "fig_band_schematic.pdf")
fig.savefig(OUT / "fig_band_schematic.png", dpi=600)
plt.close(fig)
print("saved", OUT / "fig_band_schematic.png")
