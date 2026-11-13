"""The trough width i, drawn on a Gaussian trough: the Conventions page's diagram.

Not a usage example, so no page shows its code; it draws the normal curve
garisenda's troughs follow, in units of i and S_max.
"""

import matplotlib.pyplot as plt
import numpy as np

from garisenda.plot._style import style

offset = np.linspace(-4.0, 4.0, 401)
settlement = np.exp(-(offset**2) / 2)
inflection = np.exp(-0.5)
edge = np.exp(-4.5)

with style():
    fig, ax = plt.subplots(figsize=(6.5, 3.2), layout="constrained")
    ax.plot(offset, settlement, color="C0", linewidth=1.5)
    ax.fill_between(
        offset, settlement, where=np.abs(offset) <= 3, color="C0", alpha=0.12
    )
    for side in (-1, 1):
        ax.axvline(side, color="0.3", linestyle=":", linewidth=0.8)
        ax.axvline(3 * side, color="0.3", linestyle="--", linewidth=0.8)
        ax.plot(side, inflection, "o", color="C0", markersize=4)
    label = {
        "fontsize": 8,
        "bbox": {"facecolor": "white", "edgecolor": "none", "pad": 1},
    }
    ax.annotate(
        "",
        xy=(1, 1.09),
        xytext=(0, 1.09),
        arrowprops={"arrowstyle": "<->", "linewidth": 0.8},
    )
    ax.text(0.5, 1.065, "i", ha="center", va="bottom", style="italic")
    ax.annotate(
        "inflection point, at ±i:\nS = 0.61 S$_{max}$",
        xy=(-1, inflection),
        xytext=(-3.9, 0.85),
        arrowprops={"arrowstyle": "-", "linewidth": 0.6},
        **label,
    )
    ax.annotate(
        "at ±3i: S = 1.1 % of S$_{max}$;\n"
        "99.7 % of the trough's\nvolume is between ±3i",
        xy=(3, edge),
        xytext=(2.0, 0.7),
        arrowprops={"arrowstyle": "-", "linewidth": 0.6},
        **label,
    )
    ax.text(0, 0.5, "S$_{max}$ over\nthe tunnel axis", ha="center", fontsize=8)
    minus = "\N{MINUS SIGN}"
    ticks = [f"{minus}{n}i" for n in (4, 3, 2)] + [
        f"{minus}i",
        "0",
        "i",
        "2i",
        "3i",
        "4i",
    ]
    ax.set_xticks(range(-4, 5), ticks)
    ax.set_xlim(-4, 4)
    ax.set_ylim(1.15, -0.02)
    ax.set_xlabel("Offset from the tunnel axis, o")
    ax.set_ylabel("Settlement, S / S$_{max}$")
    fig.savefig("trough-width.png")
