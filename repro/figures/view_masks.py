"""Show the three masks used by the primary IoU scorer, aligned in its scoring frame."""
import argparse
import importlib.util
import json
from pathlib import Path
import sys

import matplotlib
matplotlib.use("Agg")
from matplotlib import pyplot as plt
from matplotlib.colors import ListedColormap
from matplotlib.patches import Patch
import numpy as np

REPRO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPRO / "source"))
spec = importlib.util.spec_from_file_location("transfer_evaluation", REPRO / "transfer" / "evaluate.py")
evaluation = importlib.util.module_from_spec(spec)
spec.loader.exec_module(evaluation)

PALETTE = ["#ffffff", "#147e7c", "#dc8e43", "#526777"]
DIRECTIONS = (
    ("big_wavy1_to_short_curly1", "Long to short"),
    ("short_curly1_to_big_wavy1", "Short to long"),
)


def draw(work, scores, output):
    fig = plt.figure(figsize=(6.9, 3.9))
    cols = ("front", "side", "top")
    for col, view in enumerate(cols):
        fig.text(.225 + col * .297, .945, view.capitalize(), ha="center", fontsize=10, weight="bold")
    cmap = ListedColormap(PALETTE)
    for row, (tag, label) in enumerate(DIRECTIONS):
        with np.load(work / (tag + ".npz")) as cache:
            pred = evaluation.masks(cache["free64"], cache["center"])
            target = evaluation.masks(cache["target64"], cache["center"])
        reference = json.loads((scores / (tag + ".json")).read_text())["metrics"]["full"]["standard"]
        encoded = [target[view].astype(np.uint8) + 2 * pred[view].astype(np.uint8) for view in cols]
        boxes = []
        for mask in encoded:
            ys, xs = np.where(mask)
            boxes.append((xs.min(), xs.max(), ys.min(), ys.max()))
        # A separate translation fits each view, with one pixel-to-page scale per row.
        panel_ratio = (.279 * 6.9) / (.318 * 3.9)
        height = 1.06 * max(max(y1-y0+1, (x1-x0+1)/panel_ratio) for x0,x1,y0,y1 in boxes)
        width = height * panel_ratio
        lower = .535 - .413 * row
        fig.text(.027, lower+.155, label, rotation=90, ha="center", va="center", fontsize=9.5, weight="bold")
        for col,(view,mask,box) in enumerate(zip(cols,encoded,boxes)):
            x0,x1,y0,y1 = box
            xmid,ymid = (x0+x1)/2, (y0+y1)/2
            ax = fig.add_axes([.086 + col*.297, lower, .279, .318])
            ax.imshow(mask, origin="lower", cmap=cmap, vmin=0, vmax=3, interpolation="nearest", aspect="equal")
            ax.set(xlim=(xmid-width/2, xmid+width/2), ylim=(ymid-height/2, ymid+height/2))
            ax.set_axis_off()
            iou = np.count_nonzero(mask==3) / np.count_nonzero(mask)
            if not np.isclose(reference[view], iou, atol=1e-12, rtol=0):
                raise ValueError(f"Mask IoU differs from score for {tag}, {view}")
            fig.text(.225 + col*.297, lower-.012, f"IoU {iou:.3f}", ha="center", va="top", fontsize=8.2)
    labels = ["Target only", "Prediction only", "Overlap"]
    fig.legend([Patch(facecolor=c, edgecolor="none") for c in PALETTE[1:]], labels,
               loc="lower center", bbox_to_anchor=(.51,.002), frameon=False, ncol=3,
               handlelength=1.1, handleheight=.9, columnspacing=2.0, handletextpad=.4, fontsize=8.6)
    output.parent.mkdir(parents=True,exist_ok=True)
    fig.savefig(output, dpi=300, metadata={"Creator":"Matplotlib"})
    plt.close(fig)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for arg in ("work", "scores", "output"):
        parser.add_argument("--"+arg, type=Path, required=True)
    args=parser.parse_args()
    draw(args.work, args.scores, args.output)
