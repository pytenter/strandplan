"""Figure 9. Film sequence, then controlled wig measurements in a separate band."""
import argparse
import json
from pathlib import Path
import sys

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from film_revision.draw import Plate, WHITE, GRAY, VIOLET, AQUA, SUN

WIDTH, HEIGHT = 508, 247
FRINGE = (266, 146, 476, 268)
RULE = "#3d4f64"
CONDITIONS = (("off", "No rods", AQUA), ("on", "With rods", VIOLET),
              ("target", "Target", SUN))


def release(p):
    p.wide(7, 11, 494, "A    Winding and release", VIOLET)
    p.text(501, 11, "Film sequence   /   Nominal setting time 20 min", 8, GRAY, False, "right")
    frames = [("coiled", "Wind the tips"), ("heated", "Set the curl"),
              ("withdraw", "Withdraw the rod"), ("freeCoil", "Springback"),
              ("helix", "Released curl")]
    for i, (key, label) in enumerate(frames):
        x = 7 + 99.5*i
        p.tile(key, x, 22, 96, 91)
        if i < 4:
            p.line(x+48, 118, x+147.5, 118, "#736486", .8)
        p.ax.scatter(x+48, 118, c=VIOLET, s=11, linewidths=0, zorder=8)
        p.text(x+48, 128, label, 8.2, WHITE, True)


def forward(p, scored, metrics):
    p.wide(7, 149, 344, "B    Long waves to curls", AQUA)
    p.text(351, 149, "Matched fringe and strand", 7.55, GRAY, False, "right")
    for i, (key, name, color) in enumerate(CONDITIONS):
        x = 7 + 86*i
        p.text(x+40.5, 165, name, 8.2, color, True)
        p.tile("forward_"+key, x, 173, 81, 47.2, root=scored, window=FRINGE)
        p.line(x, 220.4, x+81, 220.4, color, 1)
        if key == "target":
            p.text(x+40.5, 232, "Reference fringe", 7.5, GRAY)
        else:
            rec = metrics[key]
            p.text(x+40.5, 228, f"IoU  {rec['iou']:.3f}", 7.65, color, True)
            p.text(x+40.5, 239, f"Hem  {rec['hem_mm']:.1f} mm", 7.3, GRAY)

    # Both traces start at the same root. The stored projection is y-up.
    curves = np.asarray(metrics["paired_strands_mm"])
    assert np.allclose(curves[:, 0], 0)
    p.text(310, 165, "Same root", 7.9, WHITE, True)
    for curve, (_, _, color), style in zip(curves, CONDITIONS, ("--", "-")):
        x, y = curve.T * .94
        p.ax.plot(305+x, 174-y, color=color, lw=1.55, ls=style, zorder=4)
        p.ax.scatter(305+x[-1], 174-y[-1], s=10, c=color, zorder=5)
    p.ax.scatter(305, 174, edgecolors=WHITE, c="#0d131e", s=12, zorder=5)


def reverse(p, metrics):
    p.wide(365, 149, 136, "C    Short curls to waves", SUN)
    p.text(365, 165, "90th-percentile tip depth", 7.7, GRAY, False, "left")
    for i, (key, label, color) in enumerate(CONDITIONS):
        v = metrics[key]["p90_depth_mm"]
        y = 179 + 23*i
        p.text(365, y, label, 7.8, color, False, "left")
        p.text(501, y, f"{v:.0f} mm", 8.0, WHITE, True, "right")
        p.box(365, y+6, 136, 4.4, RULE)
        p.box(365, y+6, 136*v/350, 4.4, color)


def draw(scored, output):
    metrics = json.loads((scored/"measurements.json").read_text())
    p = Plate(WIDTH, HEIGHT)
    p.paper(WIDTH, HEIGHT)
    release(p)
    p.line(7, 138, 501, 138, RULE, .7)
    forward(p, scored, metrics["forward"])
    p.line(358, 146, 358, 242, RULE)
    reverse(p, metrics["reverse"])
    output.parent.mkdir(exist_ok=True, parents=True)
    p.save(output.parent, output.stem, editable=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--scored", type=Path, default=HERE/"scored")
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    draw(args.scored, args.output)
