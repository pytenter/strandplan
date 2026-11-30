"""Render the matched edits, one paired strand, and the reverse-task tip-depth curves."""
import argparse
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.patches import Rectangle
import numpy as np

from teaser import Camera, RES, render
from hair_ops.model import load_asset
from hair_ops.target_style import curl_of


ROWS = (("big_wavy1", "short_curly1"), ("short_curly1", "big_wavy1"))
PANELS = ("src64", "style_trim64", "free64", "target64")
HEADINGS = ("Source", "Without rods", "Full program", "Target")
INK = "#26383e"
MUTED = "#52626a"
ROD = "#9b592e"
FLOW = "#1a7371"
REFERENCE = "#496477"


def matched_camera(curves, aspect):
    """Size the row from all four grooms, including every target tip."""
    camera = Camera(1, 0, bust_cut=-.193)
    projected = [camera.project(g) for g in curves]
    sides = np.concatenate([(p[..., 0].ravel()/RES-.5) for p in projected])
    heights = np.concatenate([(-p[..., 1].ravel()/RES) for p in projected])
    low, high = heights.min(), heights.max()
    width = 2 * np.max(np.abs(sides))
    camera.extent = max(high-low, width/aspect) + .023
    camera.top = (low+high+camera.extent)/2
    return camera


def paired_detail(axis, cache):
    """Select the paired strand nearest the componentwise median curvature."""
    no_rod, rod = cache["style_trim64"], cache["free64"]
    lengths = [np.linalg.norm(np.diff(g, axis=1),axis=2).sum(axis=1) for g in (no_rod,rod)]
    qualifying = np.flatnonzero((cache["zone"] >= 0) & (np.minimum(*lengths) >= .060))
    scores = np.array([[curl_of(g[i])[0] for g in (no_rod, rod)] for i in qualifying])
    scale = np.maximum(np.diff(np.percentile(scores, [25,75], axis=0),axis=0)[0], 1e-10)
    deviations = (scores - np.median(scores,axis=0)) / scale
    i = qualifying[np.argmin(np.linalg.norm(deviations,axis=1))]
    strands = np.stack([no_rod[i], rod[i]]) * 1000
    assert np.allclose(strands[0,0],strands[1,0])
    strands -= strands[0,0].copy()
    direction = -strands[:,-1].mean(axis=0)
    direction /= np.linalg.norm(direction)
    y = strands @ direction
    transverse = strands - y[...,None]*direction
    _,_,basis = np.linalg.svd(transverse.reshape(-1,3),full_matrices=False)
    x = transverse @ basis[0]
    if x[-1,-1] < 0:
        x = -x
    for j,(name,color,style) in enumerate([("Without rods", FLOW, (0,(2.2,1.4))),("Full", ROD, "-")]):
        axis.plot(x[j],y[j],color=color,linestyle=style,lw=1.4, label=name)
        axis.plot(x[j,-1],y[j,-1],".",ms=3.3,color=color)
    axis.plot(0,0,"o",ms=3.5,mec=INK,mfc="white",mew=1)
    axis.set_aspect("equal", adjustable="datalim")
    axis.margins(x=.14, y=.08)
    axis.axis("off")
    print("Illustrated source ID",int(cache["ids"][i]),"paired eligible strands",len(qualifying))


def depth_curves(axis, cache):
    for key,color,label in [("free64",ROD,"Full"),("target64",REFERENCE,"Target")]:
        depths = np.sort(1000*(cache["center"][2]-cache[key][:,-1,2]))
        x = np.linspace(0,max(565,depths.max()),400)
        fractions = 100 * (1.-np.searchsorted(depths,x,side="right")/len(depths))
        axis.plot(x,fractions,color=color,lw=1.4,label=label,
                  linestyle="-" if key=="free64" else (0,(3,1.5)))
        print(label,"p90 tip depth in mm:",np.percentile(depths,90))
    axis.set(xlim=(0,565),ylim=(0,70),xticks=[0,200,400],yticks=[0,30,60])
    axis.set_xlabel("Depth below scalp center (mm)",fontsize=6.8,labelpad=1)
    axis.tick_params(axis="both",labelsize=6.5,pad=1.3,length=2,color="#87949a")
    axis.spines[["top","right"]].set_visible(False)
    for side in ("left","bottom"):
        axis.spines[side].set_color("#87949a")
        axis.spines[side].set_linewidth(.6)
    axis.grid(axis="y",c="#dae2e3",lw=.49)


def main(work,output):
    plt.rcParams.update({"font.family":"DejaVu Sans","pdf.fonttype":42})
    fig=plt.figure(figsize=(7.06,3.35),facecolor="white")
    starts=(.073,.241,.409,.577)
    width=.159
    tall=.392
    physical_aspect=width*7.06/(tall*3.35)
    for x,label in zip(starts,HEADINGS):
        fig.text(x+width/2,.969,label,ha="center",va="center",
                 weight="bold",fontsize=9,color=INK)
    detail_x=.771
    fig.add_artist(Line2D([.746,.746],[.026,.988],transform=fig.transFigure,
                          lw=.55,color="#d2dadd"))
    fig.add_artist(Line2D([.008,.993],[.492,.492],transform=fig.transFigure,
                          lw=.55,color="#d2dadd"))
    for row,(source,target) in enumerate(ROWS):
        y0=(.528,.033)[row]
        tag=source+"_to_"+target
        state=load_asset(work/source/"design.json",work)
        with np.load(work/(tag+".npz")) as cache:
            grooms = [cache[k]-cache["center"] for k in PANELS]
            mesh = state.bust_v - cache["center"]
            assert all(g.shape==(4096,64,3) for g in grooms)
            camera=matched_camera(grooms,physical_aspect)
            for column,(x,g) in enumerate(zip(starts,grooms)):
                image=render(g,mesh,state.bust_f,camera)
                size=image.width
                pad=round(size*(1-physical_aspect)/2)
                image=image.crop((pad,0,size-pad,size))
                axis=fig.add_axes([x,y0,width,tall])
                axis.imshow(image,interpolation="lanczos")
                axis.axis("off")
                if row==0 and column>0:
                    # Identical crop in registered image coordinates for all three edits/references.
                    iw,ih=image.size
                    box=(int(.320*iw),int(.200*ih),int(.500*iw),int(.290*ih))
                    u,v,r,b=box
                    color="#42676b"
                    axis.add_patch(Rectangle((u,v),r-u,b-v,facecolor="none",edgecolor=color,lw=.7))
                    detail=fig.add_axes([x+.029,y0+.019,width-.058,.120])
                    detail.imshow(image.crop(box),interpolation="lanczos")
                    detail.set(xticks=[],yticks=[])
                    for border in detail.spines.values():
                        border.set_color(color)
                        border.set_linewidth(.65)
            metrics = json.loads((Path(__file__).resolve().parents[1] / "transfer" / (tag + ".json")).read_text())["metrics"]
            for x, key in zip(starts[1:3], ("style_trim", "full")):
                score = metrics[key]
                label = f"IoU {score['standard']['mean']:.3f}   |   Hem {score['hem_mm']:.1f} mm"
                fig.text(x+width/2, (.508, .025)[row], label, ha="center", va="center",
                         color=INK, fontsize=6.4)
            fig.text(.021,y0+tall*.52,("Long to short","Short to long")[row],
                     ha="center",va="center",rotation=90,fontsize=8.5,
                     weight="bold",color=INK)
            xbar=starts[0]+.003
            ybar=y0+.011
            length=tall*3.35/7.06*.100/camera.extent
            fig.add_artist(Line2D([xbar,xbar+length],[ybar,ybar],
                           transform=fig.transFigure,color=INK,lw=1.15))
            fig.text(xbar+length/2,ybar+.013,"100 mm",ha="center",va="bottom",
                     fontsize=6.2,color=MUTED)
            if row==0:
                fig.text(detail_x,.968,"One source strand",weight="bold",fontsize=8.8,color=INK)
                axis=fig.add_axes([detail_x+.013,.623,.184,.27])
                paired_detail(axis,cache)
                axis.legend(loc="upper left",bbox_to_anchor=(-.125,-.015),
                            fontsize=6.4,frameon=False,handlelength=1.8,
                            borderaxespad=0,ncol=2,columnspacing=.7,handletextpad=.4)
            else:
                fig.text(detail_x,.45,"Reach of the tips",weight="bold",fontsize=8.8,color=INK)
                fig.text(detail_x,.396,"Tips below each depth (%)",fontsize=6.8,color=MUTED)
                axis=fig.add_axes([detail_x+.032,.124,.177,.243])
                depth_curves(axis,cache)
                axis.legend(loc="upper right",frameon=False,borderpad=0,handlelength=1.5,
                            handletextpad=.4,fontsize=6.5,labelspacing=.25)
    output.parent.mkdir(parents=True,exist_ok=True)
    fig.savefig(output,dpi=340,metadata={"Creator":"Hair restyling study"})
    plt.close(fig)


if __name__ == "__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--work",required=True,type=Path)
    parser.add_argument("--output",required=True,type=Path)
    args=parser.parse_args()
    main(args.work.resolve(),args.output)
