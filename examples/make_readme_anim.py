"""Generate the hallcheck README animation (GIF).

Doping a PBTTT-like Q1D band from low filling towards half filling: a
marker pair travels along the conventional and Q1D density curves and the
overestimation factor grows until the conventional estimate crosses the
one-charge-per-monomer limit.

Rerun: python examples/make_readme_anim.py   (needs pillow)
Output: docs/figures/anim_filling.gif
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
from matplotlib.animation import FuncAnimation, PillowWriter

plt.rcParams.update({
    "font.family": "sans-serif",
    "font.sans-serif": ["Arial", "Helvetica", "Liberation Sans", "DejaVu Sans"],
    "font.size": 9,
    "axes.labelsize": 9,
    "axes.linewidth": 0.8,
    "xtick.labelsize": 8,
    "ytick.labelsize": 8,
    "legend.fontsize": 7.5,
    "legend.frameon": False,
    "svg.fonttype": "none",
    "pdf.fonttype": 42,
    "savefig.dpi": 600,
    "mathtext.default": "regular",
})

OUT = Path(__file__).resolve().parents[1] / "docs" / "figures"
OUT.mkdir(parents=True, exist_ok=True)
GIF_WIDTH_PX = 594  # Screen asset; pixel dimensions matter more than print DPI.


def save_svg(fig, path):
    """Write an editable SVG with stable LF endings and no trailing spaces."""
    fig.savefig(path)
    cleaned = "\n".join(line.rstrip() for line in path.read_text(encoding="utf-8").splitlines()) + "\n"
    with path.open("w", encoding="utf-8", newline="\n") as handle:
        handle.write(cleaned)

n_ref = model.site_density(13.5, 3.7, 20.2) / 1e6     # cm^-3
H = np.linspace(0.03, 0.98, 400)
N_Q1D = H * n_ref
N_CONV = np.array([1.0 / (model.E_CHARGE * model.RH_from_n(h * n_ref * 1e6,
                                                           n_ref * 1e6))
                   / 1e6 for h in H])

fig, ax = plt.subplots(figsize=(5.4, 3.4))
fig.subplots_adjust(left=0.14, right=0.97, top=0.93, bottom=0.17)
GIF_DPI = GIF_WIDTH_PX / fig.get_size_inches()[0]
ax.semilogy(H, N_CONV, ls=(0, (4, 2)), color="0.35", lw=1.4,
            label="conventional $n$ = 1/($qR_H$)")
ax.semilogy(H, N_Q1D, color="k", lw=1.8, label="Q1D inversion")
ax.axhline(n_ref, color="0.55", lw=0.8, ls=(0, (1, 1.5)))
ax.text(0.035, n_ref * 1.3, "$n_{ref}$ (1 charge/monomer)", fontsize=7.5,
        color="0.35")
ax.axvline(1.0, color="0.55", lw=0.8, ls=(0, (2, 2)))
ax.text(0.985, 4.2e18, "half filling", fontsize=7.0, color="0.35",
        rotation=90, ha="right", va="bottom")
(pt_conv,) = ax.plot([], [], "o", ms=6, mfc="none", mec="#E64B35", mew=1.4)
(pt_q1d,) = ax.plot([], [], "o", ms=5, color="#E64B35", mec="none")
txt = ax.text(0.045, 0.945, "", transform=ax.transAxes, fontsize=8.5,
              va="top",
              bbox=dict(boxstyle="round,pad=0.35", fc="white", ec="0.7",
                        lw=0.6))
ax.set_xlim(0, 1.05)
ax.set_ylim(3e18, 1e23)
ax.set_xlabel("filling level (charges per monomer)")
ax.set_ylabel("$n$ (cm$^{-3}$)")
ax.legend(loc="lower right", handlelength=1.6, frameon=True,
          facecolor="white", edgecolor="none", framealpha=0.92)

frames = np.concatenate([np.linspace(0.05, 0.95, 70),
                         np.linspace(0.95, 0.05, 30)])


def frame(h):
    rh = model.RH_from_n(h * n_ref * 1e6, n_ref * 1e6)
    n_conv = 1.0 / (model.E_CHARGE * abs(rh)) / 1e6
    pt_conv.set_data([h], [n_conv])
    pt_q1d.set_data([h], [h * n_ref])
    over = n_conv / (h * n_ref)
    status = "below site-density limit" if n_conv < n_ref else "exceeds site-density limit"
    txt.set_text("filling = %.2f charges/monomer\n"
                 "conventional / Q1D density = %.1f$\\times$\n%s"
                 % (h, over, status))
    return pt_conv, pt_q1d, txt


frame(0.90)
fig.savefig(OUT / "anim_filling_poster.png", dpi=600)
save_svg(fig, OUT / "anim_filling_poster.svg")
fig.savefig(OUT / "anim_filling_poster.pdf")
anim = FuncAnimation(fig, frame, frames=frames, interval=70, blit=True)
anim.save(OUT / "anim_filling.gif", writer=PillowWriter(fps=14), dpi=GIF_DPI)
plt.close(fig)
print("saved", OUT / "anim_filling.gif")
