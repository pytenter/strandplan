"""Draw the paper teaser from the film's donor portrait and paired turntable plate."""
import argparse
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
from matplotlib import pyplot as plt
from PIL import Image

HERE = Path(__file__).resolve().parent
W, H = 512, 218
INK, MUTED, TARGET = "#20363D", "#52666D", "#607682"
plt.rcParams.update({"font.family": "DejaVu Sans", "pdf.fonttype": 42,
                     "svg.fonttype": "none", "image.composite_image": False})


def draw(output):
    fig = plt.figure(figsize=(W / 72, H / 72), facecolor="white")
    ax = fig.add_axes([0, 0, 1, 1], xlim=(0, W), ylim=(H, 0), aspect="equal")
    ax.set_axis_off()

    def label(x, y, text, size=9, color=INK, weight="normal", align="left"):
        ax.text(x, y, text, ha=align, va="center", fontsize=size,
                fontweight=weight, color=color)

    def panel(key, x, y, w):
        with Image.open(HERE / "crops" / (key + ".png")) as img:
            h = w * img.height / img.width
            ax.imshow(img, extent=(x, x + w, y + h, y), interpolation="lanczos")

    label(0, 6, "Long wavy donor", size=10, weight="bold")
    panel("donor", 0, 16, 138)
    label(0, 212, "Reconstructed wig", 8, color=MUTED)

    # Both rows use identical crop windows in the matched-view film plate.
    views = [("front", "Front"), ("profile", "Profile"), ("rear", "Rear"), ("crown", "Crown")]
    x0, stride, photo_w = 149, 91.6, 83
    for key, line, top, text, color in (
        ("pred", 6, 16, "StrandPlan prediction", INK),
        ("target", 111, 119, "Short curly target", TARGET),
    ):
        label(x0, line, text, 10, color, "bold")
        for i, (view, _) in enumerate(views):
            panel(key + "_" + view, x0 + stride*i, top, photo_w)
    label(506.8, 6, "8 section cuts   ·   5 rod zones", 8.4, MUTED, align="right")
    for i, (_, view) in enumerate(views):
        label(x0 + stride*i + photo_w/2, 212, view, 8, align="center")

    output.parent.mkdir(parents=True, exist_ok=True)
    for ext in ("pdf", "svg", "png"):
        fig.savefig(output.with_suffix("." + ext), dpi=285)
    plt.close(fig)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", required=True, type=Path, help="Output file stem")
    draw(parser.parse_args().output)
