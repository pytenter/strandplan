"""Rebuild the editing sequence from the supplied lossless PNG crops.

To extract the crops again, pass --video and an ffmpeg executable with --ffmpeg.
"""
import argparse
import hashlib
from pathlib import Path
import subprocess
import tempfile

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from PIL import Image

HERE = Path(__file__).resolve().parent
DIGEST = "71acd6213935006e5976f6bfe169f0ae754d5e58a276c285a955873cce42245a"
# Crops use original video pixels, x0/y0 included, x1/y1 excluded, origin upper left.
# Frame numbers are zero-based presentation order, 26 frames per second.
PANELS = [
    ("raise", 2900, (344, 134, 800, 449), "Elevate the crown section"),
    ("cut", 2917, (431, 73, 673, 240), "Cut across the guide"),
    ("release", 2950, (310, 60, 880, 454), "Release the section"),
    ("wind", 3341, (227, 102, 596, 357), "Wind the distal segment"),
    ("withdraw", 3352, (227, 102, 596, 357), "Withdraw the rod"),
    ("curl", 3388, (166, 77, 547, 340), "Relax toward a helix"),
]


def extract(video, ffmpeg):
    if hashlib.sha256(video.read_bytes()).hexdigest() != DIGEST:
        raise ValueError("Expected the 26-fps team demonstration video listed in README.md")
    selection = "+".join(f"eq(n\\,{idx})" for _, idx, _, _ in PANELS)
    with tempfile.TemporaryDirectory() as tmp:
        subprocess.run([ffmpeg, "-loglevel", "error", "-i", str(video), "-vf", "select="+selection,
                        "-fps_mode", "passthrough", "-frames:v", str(len(PANELS)), str(Path(tmp)/"%d.png")], check=True)
        (HERE / "crops").mkdir(exist_ok=True)
        for i, (name, _, crop, _) in enumerate(PANELS, start=1):
            with Image.open(Path(tmp) / f"{i}.png") as im:
                assert im.size == (960,544)
                im.crop(crop).save(HERE/"crops"/f"{name}.png")


def draw(output):
    plt.rcParams.update({"font.family": "DejaVu Sans", "pdf.fonttype": 42})
    width, height = 7.02, 4.58
    fig = plt.figure(figsize=(width, height), facecolor="white")
    padding, gap = .009, .013
    panel_width = (1-2*padding-2*gap)/3
    panel_height = panel_width*width/height/1.448
    ink = "#21343c"
    for row, (header, rule, top) in enumerate([
        ("A    Crown layering on a long wavy wig", "#1f7372", .962),
        ("B    Rest-shape model on a rod", "#ab5c31", .459)
    ]):
        fig.text(padding, top, header, fontsize=10, weight="bold", color=rule, va="center")
        fig.add_artist(Line2D([padding,.991], [top-.041]*2, transform=fig.transFigure,
                              color=rule, alpha=.55, lw=.55))
        caption_y = top-.080
        for col, (stem, _, _, stage) in enumerate(PANELS[row*3:row*3+3]):
            left=padding+col*(panel_width+gap)
            ax=fig.add_axes([left,caption_y-.034-panel_height,panel_width,panel_height])
            with Image.open(HERE/"crops"/f"{stem}.png") as im:
                ax.imshow(im,aspect="auto",interpolation="lanczos")
            ax.set_axis_off()
            fig.text(left+.001,caption_y,stage,va="center",ha="left",fontsize=8.15,color=ink)
    output.parent.mkdir(exist_ok=True,parents=True)
    fig.savefig(output.with_suffix(".pdf"), dpi=320, metadata={"Creator":"StrandPlan"})
    fig.savefig(output.with_suffix(".png"), dpi=220)
    plt.close(fig)


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--output",type=Path,default=HERE/"operator_replay")
    p.add_argument("--video",type=Path)
    p.add_argument("--ffmpeg",default="ffmpeg")
    args=p.parse_args()
    if args.video:
        extract(args.video,args.ffmpeg)
    draw(args.output)
