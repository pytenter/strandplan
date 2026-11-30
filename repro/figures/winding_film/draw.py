"""Draw matched source, edit and target grooms plus the two winding diagnostics."""
import argparse
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle
import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parent
WIDTH, HEIGHT = 508, 247
INK, MUTED = "#20363D", "#52666D"
TEAL, VIOLET, SLATE = "#16736F", "#71508A", "#607682"
RULE = "#D2DCDC"
FRONT_FRINGE = (311, 180, 450, 261)
COLUMNS = (
    ("source", "Source", INK, 44),
    ("off", "Without winding", TEAL, 138),
    ("on", "With winding", VIOLET, 233),
    ("target", "Target", SLATE, 326),
)
DIAGNOSTIC_X = 381


def draw(scored, output):
    measure = json.loads((scored / "measurements.json").read_text())
    plt.rcParams.update({"font.family": "DejaVu Sans", "svg.fonttype": "none",
                         "pdf.fonttype": 42, "image.composite_image": False})
    fig = plt.figure(figsize=(WIDTH / 72, HEIGHT / 72), facecolor="white")
    ax = fig.add_axes((0, 0, 1, 1), xlim=(0, WIDTH), ylim=(HEIGHT, 0), aspect="equal")
    ax.set_axis_off()

    def label(x, y, text, size=8, color=INK, bold=False, align="left"):
        ax.text(x, y, text, ha=align, va="center", fontsize=size, color=color,
                weight="bold" if bold else "normal", zorder=5)

    def tile(img, cx, y, scale):
        width, height = img.width * scale, img.height * scale
        left = cx - width / 2
        ax.imshow(img, extent=(left, left + width, y + height, y),
                  interpolation="lanczos", zorder=1)
        return left, width, height

    def rule(x1, y1, x2, y2):
        ax.plot((x1, x2), (y1, y2), color=RULE, lw=.6, zorder=4)

    for group, title, header, image_y in (
        ("forward", "Long wavy to short curly", 7, 28),
        ("reverse", "Short curly to long wavy", 145, 163),
    ):
        label(3, header, title, 10, bold=True)
        for key, name, color, cx in COLUMNS:
            label(cx, header + 13, name, 8.0, color, bold=True, align="center")
            with Image.open(scored / f"{group}_{key}.png") as img:
                # Crop empty canvas below the short forward portraits to make room for
                # the detail strip. All four portraits in a row share the same scale
                # and vertical origin, including the much longer forward source.
                base = (165, 0, 775, 900 if group == "reverse" or key == "source" else 510)
                scale = .117 if group == "forward" else .092
                left, _, _ = tile(img.crop(base), cx, image_y, scale)
                if group == "forward" and key != "source":
                    x1, y1, x2, y2 = FRONT_FRINGE
                    ax.add_patch(Rectangle(
                        (left + (x1 - base[0]) * scale, image_y + y1 * scale),
                        (x2 - x1) * scale, (y2 - y1) * scale, fill=False,
                        edgecolor=color, lw=.72, zorder=3))
                    zoom_left, w, h = tile(img.crop(FRONT_FRINGE), cx, 89, .343)
                    ax.add_patch(Rectangle((zoom_left, 89), w, h, fill=False,
                                           edgecolor=color, lw=.65, zorder=3))
                    if key in ("off", "on"):
                        values = measure[group][key]
                        label(cx, 125, f"IoU {values['iou']:.3f} · hem {values['hem_mm']:.1f} mm",
                              7.1, color, align="center")

    rule(0, 136, WIDTH, 136)
    rule(371, 17, 371, 130)
    rule(371, 154, 371, 245)
    label(DIAGNOSTIC_X, 20, "One source strand", 8.5, bold=True)
    paired = np.array(measure["forward"]["paired_strands_mm"])
    curves = fig.add_axes([403 / WIDTH, 1 - 99 / HEIGHT, 75 / WIDTH, 69 / HEIGHT])
    for strand, color, style in zip(paired, (TEAL, VIOLET), ("--", "-")):
        curves.plot(*strand.T, color=color, ls=style, lw=1.6)
        curves.plot(*strand[-1], marker="o", color=color, ms=2.6)
    curves.plot(0, 0, marker="o", mfc="white", mec=INK, mew=1, ms=3.5)
    curves.set_aspect("equal")
    curves.set_axis_off()
    for y, color, style, text in ((108, TEAL, "--", "Without winding"),
                                  (122, VIOLET, "-", "With winding")):
        ax.plot((DIAGNOSTIC_X, DIAGNOSTIC_X + 15), (y, y), ls=style, lw=1.6, color=color)
        label(DIAGNOSTIC_X + 19, y, text, 7.3, color)

    label(DIAGNOSTIC_X, 158, "90th-percentile tip depth", 8.3, bold=True)
    x, w = DIAGNOSTIC_X, 118
    for (key, name, color, _), y in zip(COLUMNS[1:], (177, 201, 225)):
        value = measure["reverse"][key]["p90_depth_mm"]
        label(x, y - 4, name, 7.4, color)
        label(x + w, y - 4, f"{value:.0f} mm", 7.6, color, bold=True, align="right")
        ax.add_patch(Rectangle((x, y + 2), w, 4.2, lw=0, facecolor="#E8ECEC"))
        ax.add_patch(Rectangle((x, y + 2), w * value / 350, 4.2, lw=0, facecolor=color))
    rule(x, 237, x + w, 237)
    for px, number in ((x, "0"), (x + w, "350")):
        rule(px, 236, px, 239)
        label(px, 243, number, 7, MUTED, align="center")

    output.parent.mkdir(exist_ok=True, parents=True)
    for extension in (".pdf", ".svg", ".png"):
        fig.savefig(output.with_suffix(extension), dpi=320, facecolor="white")
    plt.close(fig)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--scored", type=Path, default=HERE / "scored")
    args = parser.parse_args()
    draw(args.scored, args.output)
