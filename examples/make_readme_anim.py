"""Generate an easy-to-follow hallcheck README animation (GIF).

Three steps with fixed axes:
1. At low band filling, conventional and Q1D densities agree.
2. As filling rises, the conventional estimate grows too quickly.
3. Near half filling, it can exceed the one-charge-per-monomer scale.

Rerun: python examples/make_readme_anim.py   (needs pillow)
Output: docs/figures/anim_filling.gif and a static poster in PNG/SVG/PDF.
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
from figure_style import normalise_svg

plt.rcParams.update({
    "font.family": "sans-serif",
    "font.sans-serif": ["Arial", "Helvetica", "Liberation Sans", "DejaVu Sans"],
    "font.size": 10,
    "axes.labelsize": 10,
    "axes.titlesize": 11,
    "axes.linewidth": 0.8,
    "axes.spines.top": True,
    "axes.spines.right": True,
    "axes.grid": False,
    "xtick.labelsize": 9,
    "ytick.labelsize": 9,
    "legend.fontsize": 9,
    "legend.frameon": False,
    "svg.fonttype": "none",
    "pdf.fonttype": 42,
    "savefig.dpi": 600,
    "mathtext.default": "regular",
})

OUT = Path(__file__).resolve().parents[1] / "docs" / "figures"
OUT.mkdir(parents=True, exist_ok=True)
# Match the static figures: slate = conventional, blue = Q1D.
ORANGE, GREEN, RED, INK, GRAY = (
    "#6F7C91", "#245A9C", "#D45757", "#17233B", "#667085")

n_ref = model.site_density(13.5, 3.7, 20.2) / 1e6     # cm^-3
H = np.linspace(0.03, 0.98, 400)
N_Q1D = H * n_ref
N_CONV = np.array([
    1.0 / (model.E_CHARGE * model.RH_from_n(h * n_ref * 1e6, n_ref * 1e6))
    / 1e6 for h in H
])

fig, ax = plt.subplots(figsize=(6.7, 4.4))
fig.subplots_adjust(left=0.13, right=0.965, top=0.65, bottom=0.21)
fig.text(0.065, 0.96, "Why $1/(qR_H)$ can overestimate carrier density",
         fontsize=15, weight="bold", color=INK, va="top")
fig.text(0.065, 0.895, "PBTTT parameters  |  Q1D model calculation  |  "
         r"$n_{ref}=9.91\times10^{20}$ cm$^{-3}$",
         fontsize=9.5, color=GRAY, va="top")
step_texts = [fig.text(x, 0.815, label, ha="center", fontsize=10,
                       color="#b5bec4")
              for x, label in zip((0.26, 0.52, 0.78),
                                  ("1  Low filling", "2  Band fills",
                                   "3  Conventional fails"))]
stage_text = fig.text(0.5, 0.735, "", ha="center", fontsize=12,
                      weight="bold")
takeaway = fig.text(0.5, 0.035, "", ha="center", fontsize=10, color=INK)

# Faint full curves provide context; bright traces reveal the transition.
ax.semilogy(H, N_CONV, color=ORANGE, lw=1.4, ls=(0, (4, 2)), alpha=0.22)
ax.semilogy(H, N_Q1D, color=GREEN, lw=1.4, alpha=0.22)
(trace_conv,) = ax.semilogy([], [], color=ORANGE, lw=2.3, ls=(0, (4, 2)),
                            label="conventional $n=1/(qR_H)$")
(trace_q1d,) = ax.semilogy([], [], color=GREEN, lw=2.5, label="Q1D inversion")
ax.axhline(n_ref, color=GRAY, lw=1.0, ls=(0, (3, 2)))
ax.text(0.04, n_ref * 1.35, "$n_{ref}$: one charge per monomer",
        fontsize=8.5, color=GRAY)
ax.set_xlim(0, 1.03)
ax.set_ylim(3e18, 1e23)
ax.set_xlabel("band filling $h$  (0 = empty, 1 = half filling)")
ax.set_ylabel("estimated $n$ (cm$^{-3}$)")
ax.legend(loc="lower right")
(pt_conv,) = ax.plot([], [], "o", ms=8.0, mfc="white", mec=ORANGE, mew=1.6)
(pt_q1d,) = ax.plot([], [], "o", ms=5.8, color=GREEN, mec="white", mew=0.8)
guide = ax.axvline(0.1, color="#9aa6ad", lw=0.9, ls=":")
(connector,) = ax.plot([], [], color=RED, lw=1.7, alpha=0.85)
value_box = ax.text(0.04, 0.94, "", transform=ax.transAxes, fontsize=10,
                    ha="left", va="top",
                    bbox=dict(boxstyle="round,pad=0.4", fc="white",
                              ec="#ccd5da", lw=0.8))

frames = ([(1, 0.10)] * 24
          + [(2, float(h)) for h in np.linspace(0.10, 0.90, 72)]
          + [(3, 0.90)] * 36)
last_stage = None


def frame(state):
    global last_stage
    stage, h = state
    rh = model.RH_from_n(h * n_ref * 1e6, n_ref * 1e6)
    n_conv = 1.0 / (model.E_CHARGE * abs(rh)) / 1e6
    n_q1d = h * n_ref
    over = n_conv / n_q1d
    pt_conv.set_data([h], [n_conv])
    pt_q1d.set_data([h], [n_q1d])
    visible = H <= h
    trace_conv.set_data(H[visible], N_CONV[visible])
    trace_q1d.set_data(H[visible], N_Q1D[visible])
    connector.set_data([h, h], [n_q1d, n_conv])
    guide.set_xdata([h, h])
    titles = {
        1: "Start: at low filling, both methods agree",
        2: "Watch left → right: the conventional estimate pulls away",
        3: "End: near half filling, the conventional estimate exceeds $n_{ref}$",
    }
    colors = {1: "#24968B", 2: "#C99532", 3: RED}
    stage_text.set_text(titles[stage])
    stage_text.set_color(colors[stage])
    for index, text in enumerate(step_texts, start=1):
        text.set_color(colors[stage] if index == stage else "#b5bec4")
        text.set_weight("bold" if index == stage else "normal")
    value_box.set_text(rf"filling $h={h:.2f}$" + "\n"
                       + rf"conventional / Q1D = {over:.2f} ×")
    if stage == 1:
        takeaway.set_text("Start here: at low filling, the two markers nearly coincide.")
    elif stage == 2:
        takeaway.set_text("Watch the bright traces grow left to right; the red gap is the overestimation.")
    else:
        takeaway.set_text(rf"At $h=0.90$: conventional = {over:.1f} × Q1D; "
                          "the model-aware correction is essential.")
    last_stage = stage
    return (pt_conv, pt_q1d, trace_conv, trace_q1d, connector, guide,
            value_box, stage_text, takeaway)


frame((3, 0.90))
fig.savefig(OUT / "anim_filling_poster.png", dpi=600)
fig.savefig(OUT / "anim_filling_poster.svg")
normalise_svg(OUT / "anim_filling_poster.svg")
fig.savefig(OUT / "anim_filling_poster.pdf")
anim = FuncAnimation(fig, frame, frames=frames, interval=100,
                     blit=False)
anim.save(OUT / "anim_filling.gif", writer=PillowWriter(fps=10),
          dpi=760 / fig.get_size_inches()[0])
plt.close(fig)
print("saved", OUT / "anim_filling.gif")
