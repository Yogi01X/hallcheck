"""Draw and animate the five-stage HallCheck workflow with editable vector text.

The AI-generated concept draft was redrawn in Python so that labels, colours,
spacing, exports and animation frames remain deterministic and editable.
"""
from io import BytesIO
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.patches import Arc, Ellipse, FancyArrowPatch, FancyBboxPatch, Rectangle
from PIL import Image

from figure_style import PALETTE as C, apply_style, normalise_svg

OUT = Path(__file__).resolve().parents[1] / "docs" / "figures"
apply_style(base=12)
plt.rcParams.update({
    "font.family": "sans-serif",
    "font.sans-serif": ["Arial", "Helvetica", "Liberation Sans", "DejaVu Sans"],
    "svg.fonttype": "none",
    "pdf.fonttype": 42,
})

CENTRES = [0.105, 0.295, 0.485, 0.675, 0.865]
CARD_WIDTH = 0.16
HEADINGS = ["HALL RECORD", "APPLICABILITY", "Q1D INVERSION", "AUDIT", "REPORT"]
LINES = [
    ("$R_H$ + conductivity", "carrier + structure"),
    ("near-metallic?", "single-band Q1D?"),
    ("band-filling correction", "explicit branch"),
    ("uncertainty", "rules + input hash"),
    ("verdict + density", "database-ready JSON"),
]


def checkmark(ax, x, y, scale, color, lw=1.8):
    ax.plot([x - 0.010 * scale, x - 0.002 * scale, x + 0.013 * scale],
            [y, y - 0.015 * scale, y + 0.018 * scale],
            color=color, lw=lw, solid_capstyle="round", solid_joinstyle="round",
            zorder=4)


def draw_icon(ax, index, cx, color):
    """Draw a compact line icon inside each card in axes coordinates."""
    if index == 0:  # Hall record document
        ax.add_patch(FancyBboxPatch(
            (cx - 0.021, 0.265), 0.042, 0.105,
            boxstyle="round,pad=0.002,rounding_size=0.004",
            fc="none", ec=color, lw=1.8))
        ax.plot([cx + 0.007, cx + 0.007, cx + 0.020],
                [0.370, 0.350, 0.350], color=color, lw=1.4)
        ax.text(cx, 0.314, "{ }", ha="center", va="center", fontsize=20,
                color=color, family="monospace")
    elif index == 1:  # Applicability gate
        for offset, height in [(-0.035, 0.070), (-0.012, 0.095),
                               (0.012, 0.095), (0.035, 0.070)]:
            ax.plot([cx + offset, cx + offset], [0.270, 0.270 + height],
                    color=color, lw=2.0, solid_capstyle="round")
        ax.plot([cx - 0.044, cx + 0.044], [0.270, 0.270], color=color, lw=1.6)
        ax.scatter([cx], [0.315], s=650, facecolors="white", edgecolors=color,
                   linewidths=1.8, zorder=3)
        checkmark(ax, cx, 0.320, 0.65, color, lw=2.0)
    elif index == 2:  # Q1D inversion curve
        x = np.linspace(cx - 0.045, cx + 0.045, 100)
        y = 0.285 + 0.065 / (1.0 + np.exp(-180 * (x - cx)))
        ax.plot(x, y, color=color, lw=2.2)
        ax.scatter([cx - 0.043, cx + 0.043], [0.286, 0.349], s=85,
                   color=color, edgecolors="white", linewidths=0.6, zorder=3)
    elif index == 3:  # Audit checklist and hash
        ax.add_patch(FancyBboxPatch(
            (cx - 0.032, 0.265), 0.052, 0.105,
            boxstyle="round,pad=0.002,rounding_size=0.004",
            fc="none", ec=color, lw=1.8))
        for y in (0.342, 0.315, 0.288):
            checkmark(ax, cx - 0.019, y, 0.55, color, lw=1.5)
            ax.plot([cx - 0.008, cx + 0.010], [y - 0.003, y - 0.003],
                    color=color, lw=1.4)
        ax.scatter([cx + 0.026], [0.280], s=580, facecolors="white",
                   edgecolors=color, linewidths=1.7, zorder=3)
        ax.text(cx + 0.026, 0.280, "#", ha="center", va="center",
                fontsize=16, color=color, weight="bold", zorder=4)
    else:  # Database-ready report
        ax.add_patch(Ellipse((cx - 0.006, 0.350), 0.066, 0.034,
                             fc="white", ec=color, lw=1.8))
        ax.plot([cx - 0.039, cx - 0.039], [0.275, 0.350], color=color, lw=1.8)
        ax.plot([cx + 0.027, cx + 0.027], [0.275, 0.350], color=color, lw=1.8)
        for y in (0.312, 0.275):
            ax.add_patch(Arc((cx - 0.006, y), 0.066, 0.034, theta1=180,
                             theta2=360, color=color, lw=1.8))
        ax.scatter([cx + 0.034], [0.278], s=620, facecolors="white",
                   edgecolors=color, linewidths=1.8, zorder=3)
        checkmark(ax, cx + 0.034, 0.282, 0.60, color, lw=1.9)


def draw_workflow(active):
    fig = plt.figure(figsize=(16, 5.2), facecolor="white")
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.axis("off")

    ax.text(0.025, 0.935, "How HallCheck works", fontsize=25, weight="bold",
            color=C["ink"], va="top")
    ax.text(0.025, 0.845, "From a Hall record to an auditable Q1D estimate",
            fontsize=15, color=C["ink"], va="top")

    for index, (cx, heading, lines) in enumerate(zip(CENTRES, HEADINGS, LINES)):
        selected = index == active
        color = C["q1d"] if selected else C["conventional"]
        fill = C["pale_blue"] if selected else "white"
        ax.add_patch(FancyBboxPatch(
            (cx - CARD_WIDTH / 2, 0.205), CARD_WIDTH, 0.535,
            boxstyle="round,pad=0.006,rounding_size=0.010",
            fc=fill, ec=color, lw=2.2 if selected else 1.4))
        ax.scatter([cx], [0.685], s=760, color=color, edgecolors="white",
                   linewidths=0.8, zorder=3)
        ax.text(cx, 0.685, str(index + 1), ha="center", va="center",
                fontsize=15, weight="bold", color="white", zorder=4)
        ax.text(cx, 0.585, heading, ha="center", va="center", fontsize=14.2,
                weight="bold", color=C["ink"])
        ax.text(cx, 0.500, lines[0], ha="center", va="center", fontsize=12.2,
                color=C["ink"])
        ax.text(cx, 0.445, lines[1], ha="center", va="center", fontsize=12.2,
                color=C["ink"])
        draw_icon(ax, index, cx, color)

    for left, right in zip(CENTRES[:-1], CENTRES[1:]):
        ax.add_patch(FancyArrowPatch(
            (left + CARD_WIDTH / 2 + 0.006, 0.475),
            (right - CARD_WIDTH / 2 - 0.006, 0.475),
            arrowstyle="-|>", mutation_scale=19, lw=1.5, color=C["conventional"]))

    ax.plot([CENTRES[0], CENTRES[-1]], [0.105, 0.105],
            color=C["conventional"], lw=1.4, zorder=1)
    for index, cx in enumerate(CENTRES):
        color = C["q1d"] if index == active else C["conventional"]
        ax.scatter([cx], [0.105], s=190, color=color, edgecolors="white",
                   linewidths=0.7, zorder=2)
    return fig


def render_frame(active):
    fig = draw_workflow(active)
    buffer = BytesIO()
    fig.savefig(buffer, format="png", dpi=1600 / fig.get_size_inches()[0])
    plt.close(fig)
    buffer.seek(0)
    return Image.open(buffer).convert("RGB")


def main():
    # Static final-stage poster with editable vector companions.
    fig = draw_workflow(4)
    fig.savefig(OUT / "workflow_flow.svg")
    normalise_svg(OUT / "workflow_flow.svg")
    fig.savefig(OUT / "workflow_flow.pdf")
    fig.savefig(OUT / "workflow_flow.png", dpi=300)
    fig.savefig(OUT / "workflow_flow.tiff", dpi=600,
                pil_kwargs={"compression": "tiff_lzw"})
    plt.close(fig)

    frames = [render_frame(index) for index in range(5)]
    palette = frames[0].quantize(colors=128)
    indexed = [frame.quantize(palette=palette, dither=Image.Dither.NONE)
               for frame in frames]
    indexed[0].save(
        OUT / "workflow_flow.gif", save_all=True, append_images=indexed[1:],
        duration=[1000, 1000, 1200, 1000, 1600], loop=0, disposal=2,
        optimize=True)
    print("saved", OUT / "workflow_flow.gif")
    print("saved", OUT / "workflow_flow.png")


if __name__ == "__main__":
    main()
