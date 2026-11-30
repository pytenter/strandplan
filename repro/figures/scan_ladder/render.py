"""Compose archived scan-head configuration comparison from four film frames."""
import argparse
import hashlib
import io
import json
from pathlib import Path
import subprocess

import matplotlib
matplotlib.use("Agg")
from matplotlib import pyplot as plt
from matplotlib.patches import Rectangle
from matplotlib.lines import Line2D
from PIL import Image

HERE = Path(__file__).resolve().parent
MANIFEST = json.loads((HERE / "frames.json").read_text())

def extract(video, ffmpeg):
    if hashlib.sha256(video.read_bytes()).hexdigest() != MANIFEST["video_sha256"]:
        raise ValueError("Video does not match the project film.")
    folder = HERE / "crops"
    folder.mkdir(exist_ok=True)
    for stage in MANIFEST["conditions"]:
        command = [ffmpeg, "-v","error","-i",str(video),"-vf",f"select=eq(n\\,{stage['frame']})",
                   "-frames:v","1","-fps_mode","vfr","-f","image2pipe","-c:v","png","pipe:1"]
        with Image.open(io.BytesIO(subprocess.check_output(command))) as frame:
            assert frame.size==(960,544)
            for name,bounds in MANIFEST["crop_ltrb"].items():
                frame.crop(bounds).save(folder / f"{stage['id']}_{name}.png")

def render(out):
    plt.rcParams.update({"font.family":"DejaVu Sans","pdf.fonttype":42})
    # Dimensions are in typographic points so the lettering is sized for two columns.
    W,H=510,169
    fig=plt.figure(figsize=(W/72,H/72),facecolor="white")
    ax=fig.add_axes([0,0,1,1],xlim=(0,W),ylim=(H,0))
    ax.axis("off")
    def label(x,y,s,size=8.0,color="#20363D",weight="normal",align="left"):
        ax.text(x,y,s,fontsize=size,color=color,weight=weight,ha=align,va="center")
    def tile(name,x,y,w,h):
        with Image.open(HERE/"crops"/name) as im:
            scale=min(w/im.width,h/im.height); dw,dh=scale*im.width,scale*im.height
            ax.imshow(im,extent=(x+(w-dw)/2,x+(w+dw)/2,y+(h+dh)/2,y+(h-dh)/2),
                      interpolation="lanczos",aspect="equal")
    width=122; gap=6
    for i,stage in enumerate(MANIFEST["conditions"]):
        left=2+i*(width+gap); center=left+width/2
        label(center,7,stage["title"],size=8.6,weight="bold",align="center")
        ax.plot([left,left+width],[15,15],c={"source":"#A8B8BA", "length":"#976027", "length_rod":"#71508A", "full":"#20363D"}[stage["id"]],lw=.75)
        tile(stage["id"]+"_hair.png",left,19,width,70)
        for j,name in enumerate(("front","side","top")):
            tx=left+j*(width+1)/3
            tile(stage["id"]+"_"+name+".png",tx,96,40,36)
            label(tx+20,138,name.capitalize(),size=6.8,color="#52666D",align="center")
        label(center,153,f"Mean IoU  {stage['iou']:.3f}",size=8.6,
              color="#20363D",weight="bold",align="center")
    # The film uses a near-white overlap on near-black, so its white swatch needs a rim.
    for x,txt,color in [(121,"Prediction only","#f4cd70"),(220,"Target only","#6db3eb"),(306,"Overlap","#efeeeb")]:
        ax.add_patch(Rectangle((x,162),5,5,linewidth=.45,edgecolor="#829198",facecolor=color))
        label(x+8,164.5,txt,size=7,color="#52666D")
    out.parent.mkdir(exist_ok=True,parents=True)
    fig.savefig(out.with_suffix(".pdf"),dpi=300,metadata={"Creator":"StrandPlan"})
    fig.savefig(out.with_suffix(".png"),dpi=220)
    plt.close(fig)

if __name__=="__main__":
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--video",type=Path)
    ap.add_argument("--ffmpeg",default="ffmpeg")
    ap.add_argument("--output",type=Path,default=HERE/"scanhead_comparison")
    args=ap.parse_args()
    if args.video: extract(args.video,args.ffmpeg)
    render(args.output)
