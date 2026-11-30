"""Assemble the reconstruction illustration from five timestamped demonstration crops.

python render_reconstruction.py --output reconstruction.pdf
python render_reconstruction.py --video demo.mp4 --output reconstruction.pdf

Supplying the original film refreshes the unaltered RGB crops and requires
FFmpeg on PATH (or imageio-ffmpeg). Times are seconds from the start.
"""
import argparse
import hashlib
import io
import json
from pathlib import Path
import shutil
import subprocess

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from PIL import Image

HERE = Path(__file__).resolve().parent
MANIFEST = json.loads((HERE / "reconstruction_frames.json").read_text())

def extract(video):
    if hashlib.sha256(video.read_bytes()).hexdigest() != MANIFEST["video_sha256"]:
        raise ValueError("The video differs from the documented source")
    ffmpeg = shutil.which("ffmpeg")
    if ffmpeg is None:
        from imageio_ffmpeg import get_ffmpeg_exe
        ffmpeg = get_ffmpeg_exe()
    for item in MANIFEST["frames"]:
        args = [ffmpeg, "-loglevel", "error", "-ss", str(item["time_sec"]), "-i",
                str(video), "-frames:v", "1", "-f", "image2pipe", "-vcodec", "png", "-"]
        raw = subprocess.check_output(args)
        with Image.open(io.BytesIO(raw)) as frame:
            if list(frame.size) != MANIFEST["video_wh"]:
                raise ValueError("Unexpected frame dimensions")
            frame.convert("RGB").crop(item["crop_ltrb"]).save(HERE / item["crop_file"])

def draw(output):
    plt.rcParams.update({"font.family": "DejaVu Sans", "pdf.fonttype": 42})
    fig=plt.figure(figsize=(7.03,2.24),facecolor="white")
    tile_w, space, left = .192, .0075, .005
    for index,item in enumerate(MANIFEST["frames"]):
        x=left+index*(tile_w+space)
        pos=[x,.210,tile_w,.779]
        ax=fig.add_axes(pos)
        with Image.open(HERE/item["crop_file"]) as im:
            ax.imshow(im,interpolation="lanczos",aspect="auto")
        ax.set_axis_off()
        fig.text(x+.002,.148,item["heading"],va="center",fontsize=8.8,weight="bold",color="#243641")
        fig.text(x+.002,.053,item["detail"],va="center",fontsize=7.45,color="#475762")
    fig.savefig(output,dpi=240,metadata={"Creator":"StrandPlan"})
    plt.close(fig)

if __name__=="__main__":
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--video",type=Path)
    ap.add_argument("--output",type=Path,required=True)
    args=ap.parse_args()
    if args.video:
        extract(args.video)
    draw(args.output)
