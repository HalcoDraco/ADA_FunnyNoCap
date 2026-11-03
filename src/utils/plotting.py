"""Shared matplotlib style (validated palette: blue / orange / aqua + gray for context)."""

import os

import matplotlib as mpl
import matplotlib.pyplot as plt

BLUE, ORANGE, AQUA = "#2a78d6", "#eb6834", "#1baf7a"
GRAY = "#898781"
INK, INK_2 = "#0b0b0b", "#52514e"
FIGURES = os.path.join("reports", "figures")


def set_style():
    mpl.rcParams.update({
        "figure.facecolor": "#fcfcfb", "axes.facecolor": "#fcfcfb", "savefig.facecolor": "#fcfcfb",
        "axes.edgecolor": "#c3c2b7", "axes.linewidth": 1, "axes.grid": True, "axes.axisbelow": True,
        "grid.color": "#e1e0d9", "grid.linewidth": 1, "grid.linestyle": "-",
        "axes.spines.top": False, "axes.spines.right": False,
        "axes.labelcolor": INK_2, "axes.titlecolor": INK, "axes.titlesize": 11,
        "axes.titleweight": "bold", "axes.titlelocation": "left",
        "xtick.color": GRAY, "ytick.color": GRAY, "xtick.labelcolor": INK_2, "ytick.labelcolor": INK_2,
        "lines.linewidth": 2, "lines.solid_capstyle": "round", "lines.markersize": 6,
        "legend.frameon": False, "font.size": 9.5, "figure.dpi": 110,
    })


def save(fig, name, directory=FIGURES):
    """Save ``fig`` as PNG under ``reports/figures`` and return the path."""
    os.makedirs(directory, exist_ok=True)
    path = os.path.join(directory, f"{name}.png")
    fig.savefig(path, dpi=150, bbox_inches="tight")
    return path
