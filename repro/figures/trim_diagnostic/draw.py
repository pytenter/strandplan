"""Figure 10. Fixed-view film example and matched final-trim experiment."""
import argparse
import json
from pathlib import Path
import sys

import numpy as np
from PIL import Image
from matplotlib.colors import to_rgb

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from film_revision.draw import Plate, WHITE, GRAY, CORAL, AQUA

W, H = 510, 196
RULE = "#3d4f64"
PALETTE = ("#070a13", "#78bdf0", "#f4d778", "#efefed")
VIEWS = ("front", "side", "top")


def demonstration(p):
    p.wide(6, 10, 179, "A    Trimming to the envelope", CORAL)
    for i, (name, label) in enumerate([
            ("trim_start", "Original tips"), ("trim_selected", "Mark excess"),
            ("trim_fall", "Cut ends fall"), ("trim_end", "After trimming")]):
        x = 6 + 91*(i%2)
        y = 20 + 87*(i//2)
        p.tile(name, x, y, 88, 73, fit=True)
        p.text(x+44, y+79, label, 7.75, WHITE, True)


def masks(p, scored, data):
    p.wide(198, 10, 305, "B    Final-trim limit on the held-out wig", AQUA)
    palette = np.rint(255*np.array([to_rgb(c) for c in PALETTE])).astype("uint8")
    centers = (308, 384, 460)
    for x, view in zip(centers, VIEWS):
        p.text(x, 28, view.capitalize(), 8.15, WHITE, True)
    for i, (mode, title, hue) in enumerate([("capped", "30 mm cap", CORAL),
                                            ("uncapped", "Uncapped", AQUA)]):
        rec = data["conditions"][mode]
        y = 35 + 66*i
        p.text(198, y+10, title, 8.5, hue, True, "left")
        p.text(198, y+28, f"{rec['iou']['mean']:.3f}", 13.8, WHITE, True, "left")
        p.text(198, y+42, "Mean IoU", 7.45, GRAY, False, "left")
        for x, view in zip(centers, VIEWS):
            with Image.open(scored/f"{mode}_{view}.png") as im:
                mask = np.asarray(im)
            score = (mask == 3).sum() / (mask != 0).sum()
            assert np.isclose(score, rec["iou"][view])
            height = 68*mask.shape[0]/mask.shape[1]
            p.ax.imshow(palette[mask], extent=(x-34, x+34, y+height, y),
                        interpolation="nearest", zorder=3)
            p.text(x, y+56, f"{score:.3f}", 8, hue, True)
        if i == 0:
            p.line(198, y+62, 503, y+62, RULE)
    for x, color, label in [(198, PALETTE[2], "Prediction only"),
                            (309, PALETTE[1], "Target only"),
                            (415, PALETTE[3], "Overlap")]:
        p.box(x, 166, 9, 6.5, color)
        p.text(x+13, 169, label, 7.7, GRAY, False, "left")


def draw(scored, output):
    data = json.loads((scored/"measurements.json").read_text())
    p = Plate(W, H)
    p.paper(W, H)
    demonstration(p)
    p.line(191.5, 7, 191.5, 190, RULE, .6)
    masks(p, scored, data)
    p.line(198, 177, 503, 177, RULE)
    capped, free = (data["conditions"][key] for key in ("capped","uncapped"))
    for rec in (capped, free):
        assert np.isclose(rec["retained_mm"]+rec["removed_mm"], data["before_trim_mm"])
    p.text(198, 187, "One strand", 7.5, GRAY, True, "left")
    p.text(252, 187, f"{data['before_trim_mm']:.1f} mm pre-trim", 7.35, WHITE, False, "left")
    p.text(334, 187, f"{capped['retained_mm']:.1f} mm capped", 7.35, CORAL, True, "left")
    p.text(503, 187, f"{free['retained_mm']:.1f} mm uncapped", 7.35, AQUA, True, "right")
    output.parent.mkdir(exist_ok=True, parents=True)
    p.save(output.parent, output.stem, editable=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--scored", type=Path, default=HERE/"scored")
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    draw(args.scored, args.output)
