"""Make a matched orthographic projection plate from evaluate.py's caches."""
import argparse
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.collections import LineCollection
import numpy as np


def main(work, output):
    directions = ("big_wavy1_to_short_curly1", "short_curly1_to_big_wavy1")
    titles = ("Source", "Regular cuts", "Styled, permed, trimmed", "Target")
    arrays = ("src64", "regular64", "free64", "target64")
    fig, axes = plt.subplots(2, 4, figsize=(6.6, 3.9), dpi=220)
    for row, tag in enumerate(directions):
        with np.load(work / (tag + ".npz")) as cache:
            center = cache["center"]
            # The same 3,072 source IDs appear in all editing columns.
            subset = np.sort(np.random.default_rng(21).choice(len(cache["ids"]), 3072, replace=False))
            for col, key in enumerate(arrays):
                ax = axes[row, col]
                curves = cache[key][subset] - center
                lines = curves[:, :, [0, 2]] * 1000
                ax.add_collection(LineCollection(lines, color="#18374b" if col < 3 else "#116963",
                                    linewidths=.31, alpha=.26, rasterized=True))
                ax.set(xlim=(-237, 237), ylim=(-580, 143), aspect="equal")
                ax.set_xticks([])
                ax.set_yticks([])
                for spine in ax.spines.values():
                    spine.set_visible(False)
                if row == 0:
                    ax.set_title(titles[col], fontsize=8.5, pad=1)
                if col == 0:
                    name = ("Long to short", "Short to long")[row]
                    ax.set_ylabel(name, fontsize=9, labelpad=6, weight="bold")
                if (row, col) == (1, 0):
                    ax.plot([-200, -100], [-540, -540], color="#18374b", lw=1.4)
                    ax.text(-150, -563, "100 mm", ha="center", va="top", fontsize=7)
    fig.subplots_adjust(left=.07,right=.99,top=.93,bottom=.04,hspace=.035,wspace=.06)
    fig.savefig(output, dpi=300, bbox_inches="tight", pad_inches=.02, metadata={"Creator": "Matplotlib"})
    plt.close(fig)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--work", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    main(args.work, args.output)
