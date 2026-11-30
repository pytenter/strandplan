"""Render the complete-transfer figure from the official registration and fitted output.

Input coordinates are in metres, Y up, face along +Z. The only subsampling
here is for the figure. The counts in the figure describe full curve sets.
No bust or texture is drawn.
"""
import argparse
from pathlib import Path
import struct

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
import numpy as np
from PIL import Image, ImageDraw

INK = "#26383e"
MUTED = "#52626a"
RUST = "#985622"
PLOT_WIDTH, PLOT_HEIGHT = 734, 848  # logical pixels, doubled during rasterization
N_DISPLAY = 7000
SEED = 816

def hair(path):
    with path.open("rb") as stream:
        n, count = struct.unpack("<II", stream.read(8))
        sizes = np.fromfile(stream, "<u2", count=n)
        assert sizes.sum() == count
        offset = stream.tell()
    p = np.memmap(path, mode="r", dtype="<f4", offset=offset, shape=(count,3))
    return p, np.r_[0, np.cumsum(sizes, dtype=np.int64)]

def project(xyz):
    # Orthographic posterior three-quarter view. +depth points toward the camera.
    theta = np.deg2rad(155)
    u = xyz[:,0] * np.cos(theta) - xyz[:,2] * np.sin(theta)
    depth = xyz[:,0] * np.sin(theta) + xyz[:,2] * np.cos(theta)
    return np.column_stack((u, xyz[:,1], depth))

def shade(curve, sid, added, depths):
    # Assign consistent depth and curve-specific tones across the three panels.
    d = (np.mean(curve[:,2])-depths[0]) / (depths[1]-depths[0])
    v = np.clip(.24 + .42 * d + .27 * ((int(sid)*2654435761 % 997)/997),0,1)
    low, high = ((102,47,20),(233,158,91)) if added else ((26,44,52),(156,183,187))
    return tuple((np.asarray(low)*(1-v)+np.asarray(high)*v).astype(int))

def render(plots, counts, labels, output, compact):
    points, off, retained = plots
    ids = np.sort(np.random.default_rng(SEED).choice(len(off)-1, N_DISPLAY, replace=False))
    curve = {i:project(points[off[i]:off[i+1]]) for i in ids}
    shown = np.concatenate(list(curve.values()))
    xymin, xymax = shown[:,:2].min(0), shown[:,:2].max(0)
    depth_limits = np.quantile(shown[:,2], [.01,.99])
    scale = min(PLOT_WIDTH * .97/(xymax[0]-xymin[0]),
                PLOT_HEIGHT * .96/(xymax[1]-xymin[1]))
    center = (xymin+xymax)*.5
    raster_scale = 2
    width, height = PLOT_WIDTH*raster_scale,PLOT_HEIGHT*raster_scale
    order = sorted(ids, key=lambda i: curve[i][:,2].mean())
    images = [Image.new("RGB",(width,height),"white") for _ in range(3)]
    draw = [ImageDraw.Draw(im) for im in images]
    for sid in order:
        xyz=curve[sid]
        destination = 0 if retained[sid] else 1
        xy = (xyz[:,:2] - center) * [scale,-scale] + [PLOT_WIDTH/2,PLOT_HEIGHT/2]
        stroke = [tuple(x) for x in np.rint(xy*raster_scale).astype(int)]
        if len(stroke)<2:
            continue
        rgb=shade(xyz,sid,destination==1,depth_limits)
        for k in (destination,2):
            draw[k].line(stroke, fill=rgb, width=2*raster_scale)
    width_in = 3.41 if compact else 6.88
    height_in = 1.88 if compact else 2.97
    fig = plt.figure(figsize=(width_in,height_in),facecolor="white")
    plt.rcParams["pdf.fonttype"]=42
    lefts = (.014,.342,.669)
    col=.315
    upper = .80 if compact else .84
    for i in range(3):
        ax = fig.add_axes([lefts[i],.054,col,upper-.06])
        ax.imshow(images[i], interpolation="lanczos")
        ax.set_axis_off()
        fig.text(lefts[i]+col/2,.945,labels[i],ha="center",va="center",
                 fontsize=7.1 if compact else 10, fontfamily="DejaVu Sans",
                 weight="bold", color=(INK,RUST,INK)[i])
        fig.text(lefts[i]+col/2,.855 if compact else .865,
                 format(counts[i],",")+" curves",ha="center",va="center",
                 fontsize=6.3 if compact else 8.0,color=MUTED)
        if i==0:
            # Keep the scale bar within the image axes so its length is exact.
            xbar=width*.07
            ybar=height*.94
            ax.plot([xbar,xbar+.05*scale*raster_scale],[ybar,ybar],color=INK,lw=1.15)
            ax.text(xbar+.025*scale*raster_scale,ybar-height*.017,
                    "50 mm", fontsize=5.5 if compact else 7.1,color=INK,ha="center")
    for x in (.336,.664):
        fig.add_artist(Line2D([x,x],[.055,.82],color="#dae1e3",lw=.50,
                              transform=fig.transFigure))
    for ext in ("pdf","png"):
        fig.savefig(output.with_suffix("."+ext),dpi=370,facecolor="white",
                    metadata={"Creator":"StrandPlan"} if ext=="pdf" else None)
    plt.close(fig)

def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--complete", required=True, type=Path)
    ap.add_argument("--registration", required=True, type=Path)
    ap.add_argument("--output", type=Path, required=True, help="Output filename stem")
    ap.add_argument("--compact", action="store_true", help="Lay out at one-column print size")
    args=ap.parse_args()
    p,off = hair(args.complete)
    with np.load(args.registration) as reg:
        retained = np.isin(np.arange(len(off)-1),reg["source_strand_ids"])
        assert np.array_equal(np.diff(off),reg["source_counts"])
    counts = (retained.sum(),(~retained).sum(),len(retained))
    args.output.parent.mkdir(exist_ok=True,parents=True)
    render((p,off,retained),counts,("Retained fit","Added fragments","Combined"),args.output,args.compact)

if __name__=="__main__":
    main()
