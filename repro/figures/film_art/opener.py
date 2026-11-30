"""Draw the opening figure from the archived render crops in film_art/tiles."""
import argparse
from pathlib import Path

from PIL import Image
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

WIDTH, HEIGHT = 512, 215
INK, FAINT, ACCENT = "#1e3036", "#435964", "#286e6b"
plt.rcParams.update({"font.family": "DejaVu Sans", "pdf.fonttype": 42, "pdf.compression": 9})


def render(tiles, output):
    fig = plt.figure(figsize=(WIDTH / 72, HEIGHT / 72), facecolor="white")
    ax = fig.add_axes((0, 0, 1, 1), xlim=(0, WIDTH), ylim=(HEIGHT, 0))
    ax.set_aspect("equal")
    ax.set_axis_off()

    def label(x, y, text, size=8, weight="normal", color=INK, align="left"):
        return ax.text(x, y, text, ha=align, va="center", fontsize=size,
                       fontweight=weight, color=color)

    def tile(name, x, y, width, height, rectangle=None):
        with Image.open(tiles / (name + ".png")) as image:
            crop = image.crop(rectangle) if rectangle else image
            scale = min(width / crop.width, height / crop.height)
            w, h = crop.width * scale, crop.height * scale
            left, top = x + (width - w) / 2, y + (height - h) / 2
            ax.imshow(crop, extent=(left, left + w, top + h, top),
                      interpolation="lanczos", aspect="equal")

    def rule(x1, x2, y):
        ax.plot((x1, x2), (y, y), color=ACCENT, lw=0.85, solid_capstyle="butt")

    # All rear panels show precisely (905,18,1315,458) on their 1760×480 source sheets.
    # Tiles in the archived input were cropped to different rectangles; reconcile these here.
    common_width, common_height = 100, 440 / 410 * 100
    for x, stop, heading in ((1, 102, "Long wavy donor"), (111, 303, "StrandPlan prediction"),
                             (316, 511, "Short curly target")):
        label(x, 6, heading, 9.4, "bold")
        rule(x, stop, 14)
    tile("donor", 1, 18, common_width, common_height, (0, 18, 410, 458))
    for left, name in ((111, "edit"), (316, "target")):
        tile(name + "_rear", left, 18, common_width, common_height, (25, 0, 435, 440))
        tile(name + "_top", left + 104, 35, 85, 85)
        label(left + 147, 27, "Top view", 7.8, color=FAINT, align="center")

    # The sequence follows the same fitted program, directly beneath the result.
    label(1, 140, "Program replay", 9.2, "bold")
    rule(84, 511, 140)
    for i, (name, title) in enumerate((("lift", "Lift section to guide"), ("wind", "Wind on rods"),
                                       ("release", "Release curls"), ("mark", "Mark final trim"))):
        x = 1 + i * 129
        tile(name, x, 149, 122, 53)
        label(x + 61, 209, title, 8.1, align="center")
    output.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(output.with_suffix(".pdf"), dpi=330, metadata={"Creator": "StrandPlan"})
    fig.savefig(output.with_suffix(".png"), dpi=196)
    plt.close(fig)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--tiles", type=Path, default=Path(__file__).resolve().parent/"tiles")
    parser.add_argument("--output", type=Path, required=True, help="Output filename or stem")
    args = parser.parse_args()
    render(args.tiles, args.output)
