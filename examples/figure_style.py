"""Shared visual language for the hallcheck README figures.

The palette is colour-blind-conscious and consistent across static figures and
animation: blue = Q1D, slate = conventional, coral = measured/warning,
teal/gold = supporting numerical evidence. No scientific calculations live here.
"""

from pathlib import Path

import matplotlib.pyplot as plt

PALETTE = {
    "ink": "#17233B",
    "q1d": "#245A9C",
    "conventional": "#6F7C91",
    "coral": "#D45757",
    "teal": "#24968B",
    "gold": "#C99532",
    "muted": "#667085",
    "grid": "#DCE3EC",
    "pale_blue": "#EDF3FA",
    "pale_teal": "#EAF5F2",
    "pale_coral": "#FBEDEE",
    "pale_gold": "#FBF4E5",
}


def apply_style(base=10.0):
    """Apply the shared publication/screen style with a scalable font base."""
    plt.rcParams.update({
        "font.family": "sans-serif",
        "font.sans-serif": ["Arial", "Helvetica", "Liberation Sans", "DejaVu Sans"],
        "font.size": base,
        "axes.titlesize": base + 1.2,
        "axes.titleweight": "bold",
        "axes.labelsize": base + 0.3,
        "axes.labelcolor": PALETTE["ink"],
        "axes.edgecolor": "#566175",
        "axes.linewidth": 0.9,
        "axes.spines.top": True,
        "axes.spines.right": True,
        "axes.grid": False,
        "xtick.labelsize": base - 0.3,
        "ytick.labelsize": base - 0.3,
        "xtick.color": "#465268",
        "ytick.color": "#465268",
        "xtick.major.width": 0.8,
        "ytick.major.width": 0.8,
        "xtick.major.size": 3.2,
        "ytick.major.size": 3.2,
        "legend.fontsize": base - 0.7,
        "legend.frameon": False,
        "lines.linewidth": 2.0,
        "text.color": PALETTE["ink"],
        "svg.fonttype": "none",
        "pdf.fonttype": 42,
        "savefig.dpi": 600,
        "savefig.bbox": "tight",
        "savefig.facecolor": "white",
        "mathtext.default": "regular",
    })


def normalise_svg(path):
    """Normalise an editable SVG to stable LF endings and no trailing spaces."""
    path = Path(path)
    cleaned = "\n".join(
        line.rstrip() for line in path.read_text(encoding="utf-8").splitlines()
    ) + "\n"
    with path.open("w", encoding="utf-8", newline="\n") as handle:
        handle.write(cleaned)
