"""Generate the hallcheck band-filling schematic as SVG (Nature style).

(a) monomer packing defines the site density n_ref = 1/(abc), i.e. the
    one-charge-per-monomer scale;
(b) doping fills the Q1D cosine band up to k_F; at half filling
    (1 charge/monomer) R_H changes sign.

Rerun: python examples/make_readme_schematic.py
Output: docs/figures/fig_band_schematic.svg
"""

from pathlib import Path

import numpy as np

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch, Rectangle

plt.rcParams.update({
    "font.family": "sans-serif",
    "font.sans-serif": ["Arial", "Helvetica", "Liberation Sans", "DejaVu Sans"],
    "font.size": 9,
    "svg.fonttype": "none",
    "pdf.fonttype": 42,
    "savefig.dpi": 600,
    "savefig.bbox": "tight",
})

BLUE, RED, FILL = "#3C5488", "#E64B35", "#4DBBD5"

OUT = Path(__file__).resolve().parents[1] / "docs" / "figures"
OUT.mkdir(parents=True, exist_ok=True)


def save_svg(fig, path):
    """Write an editable SVG with stable LF endings and no trailing spaces."""
    fig.savefig(path)
    cleaned = "\n".join(line.rstrip() for line in path.read_text(encoding="utf-8").splitlines()) + "\n"
    with path.open("w", encoding="utf-8", newline="\n") as handle:
        handle.write(cleaned)

fig, axes = plt.subplots(1, 2, figsize=(7.2, 2.6), width_ratios=[1.05, 1.35])
fig.subplots_adjust(wspace=0.18, left=0.03, right=0.97, top=0.84, bottom=0.13)

# ---------------- (a) monomer packing ----------------
a = axes[0]
a.set_xlim(0, 10)
a.set_ylim(0, 6)
a.axis("off")
for i in range(4):
    a.add_patch(Rectangle((0.8 + 1.35 * i, 2.0), 1.15, 1.9, fc=FILL,
                          alpha=0.85, ec="white", lw=1.0))
a.text(3.5, 1.72, "monomer repeat units", ha="center", fontsize=8,
       color="0.35")
a.add_patch(FancyArrowPatch((0.8, 1.35), (6.2, 1.35), arrowstyle="<->",
            color="0.25", lw=0.9, mutation_scale=10))
a.text(3.5, 0.85, "$a$ = 13.5 $\\AA$  (backbone repeat)", ha="center",
       fontsize=8.5)
a.add_patch(FancyArrowPatch((6.7, 2.6), (8.6, 2.6), arrowstyle="->",
            color=BLUE, lw=0.9, mutation_scale=10))
a.text(7.65, 2.95, "$b$ $\\pi$–$\\pi$ stacking", ha="center", fontsize=8,
       color=BLUE)
a.add_patch(FancyArrowPatch((6.7, 3.4), (8.6, 4.4), arrowstyle="->",
            color=RED, lw=0.9, mutation_scale=10))
a.text(8.1, 4.55, "$c$ lamellar", ha="left", fontsize=8, color=RED)
a.text(4.2, 5.6,
       "site density  $n_{ref}$ = 1/($abc$) = 9.91$\\times$10$^{20}$ cm$^{-3}$\n"
       "= one charge per monomer",
       ha="center", va="top", fontsize=8.5)
a.text(0.15, 5.9, "(a)", fontsize=10, weight="bold")

# ---------------- (b) Q1D band filling ----------------
a = axes[1]
k = np.linspace(-np.pi, np.pi, 400)
e = -2.0 * np.cos(k)
kf = 0.72 * np.pi
mask = np.abs(k) <= kf
a.plot(k / np.pi, e, color="k", lw=1.8)
a.fill_between(k[mask] / np.pi, e[mask], -2 * np.cos(kf), color=FILL,
               alpha=0.45, lw=0)
a.axhline(-2 * np.cos(kf), color="0.55", lw=0.8, ls=(0, (2, 2)))
a.text(0.0, -2 * np.cos(kf) + 0.18, "$E_F$", ha="center", fontsize=8.5,
       color="0.35")
a.text(0.0, -1.62, "filled states\n($|k_x| \\leq k_F$)", ha="center",
       va="bottom", fontsize=8, color="0.2")
a.set_xlim(-1.05, 1.05)
a.set_ylim(-2.55, 2.9)
a.set_xticks([-1, -0.5, 0, 0.5, 1])
a.set_xticklabels(["$-\\pi/a$", "$-\\pi/2a$", "0", "$\\pi/2a$", "$\\pi/a$"],
                  fontsize=8)
a.set_yticks([])
for s in ("top", "right", "left"):
    a.spines[s].set_visible(False)
a.set_xlabel("$k_x$", fontsize=9)
a.set_ylabel("$\\epsilon(k_x) = -2t_x\\cos(k_x a)$", fontsize=9)
a.text(-1.02, 2.62, "(b)", fontsize=10, weight="bold")
a.text(0.0, 2.55, "doping raises $E_F$ — at half filling\n"
       "(1 charge/monomer) $R_H$ changes sign", ha="center", va="top",
       fontsize=8.5, color=RED)

save_svg(fig, OUT / "fig_band_schematic.svg")
fig.savefig(OUT / "fig_band_schematic.pdf")
fig.savefig(OUT / "fig_band_schematic.png", dpi=600)
plt.close(fig)
print("saved", OUT / "fig_band_schematic.svg")
