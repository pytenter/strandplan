"""Draw the StrandPlan project overview from the matched W-to-C geometry.

python repro/figures/overview.py --work RERUN/geometry --data DATA --output figures/overview.pdf
"""
import argparse
import json
from pathlib import Path
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.collections import LineCollection
from matplotlib.patches import Ellipse, FancyArrowPatch, FancyBboxPatch
import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter

from teaser import Camera, TAG, render
from hair_ops import io, styling, target_style
from hair_ops.model import load_asset

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "transfer"))
from evaluate import masks, curve64

W, H = 508.32, 224.0
INK, GREY = "#233540", "#475962"
TEAL, AMBER, BLUE = "#176f6a", "#a5532b", "#395e75"
PAPER, MINT, SHELL = "#f1f5f7", "#f0f7f5", "#fbf5ef"


def panel(ax, x, y, w, h, edge, face):
    ax.add_patch(FancyBboxPatch((x,y),w,h,boxstyle="round,pad=0,rounding_size=4",
                                facecolor=face,edgecolor=edge,linewidth=.87))


def text(ax, x, y, content, size=7.5, color=INK, weight="normal", align="center"):
    ax.text(x,y,content,ha=align,va="center",fontsize=size,color=color,
            fontweight=weight,linespacing=1.04)


def arrow(ax, x, y, end, color="#66777d"):
    ax.add_patch(FancyArrowPatch((x,y),end,arrowstyle="-|>",color=color,
                                 mutation_scale=7.2,lw=.78,shrinkA=0,shrinkB=0))


def portrait(curves, state, center, camera):
    img=np.asarray(render(curves-center,state.bust_v-center,state.bust_f,camera))
    visible=np.any(img<251,axis=2)
    ys,xs=np.nonzero(visible)
    bounds=(xs.min(),ys.min(),xs.max()+1,ys.max()+1)
    return Image.fromarray(np.dstack([img,255*visible.astype("uint8")])).crop(bounds)


def put_image(ax, img, x, y, w, h):
    aspect=img.width/img.height
    w=min(w,h*aspect)
    h=w/aspect
    ax.imshow(img,extent=(x-w/2,x+w/2,y+h/2,y-h/2),interpolation="lanczos",zorder=3)


def projected_paths(ax, cache, volume, x, y):
    # Draw source streamlines up to the first sustained exit from the design volume.
    filled=volume.grid.any(axis=1).T
    xx=volume.low[0]+(np.arange(filled.shape[1])+.5)*volume.cell
    zz=volume.low[2]+(np.arange(filled.shape[0])+.5)*volume.cell
    iy,ix=np.nonzero(filled)
    cx=(xx[ix.min()]+xx[ix.max()])/2
    cz=(zz[iy.min()]+zz[iy.max()])/2
    scale=min(74/(xx[ix.max()]-xx[ix.min()]),39/(zz[iy.max()]-zz[iy.min()]))
    screen_x=x+(xx-cx)*scale
    screen_y=y-(zz-cz)*scale
    silhouette=gaussian_filter(filled.astype(float),.7)
    ax.contourf(screen_x,screen_y,silhouette,levels=[.5,1.1],colors=["#d5e8e2"])
    ax.contour(screen_x,screen_y,silhouette,levels=[.5],colors=["#84aba0"],linewidths=.55)
    paths=cache["paths"]
    steps=np.arange(paths.shape[1])*float(cache["trace_step_m"])
    outside=~volume.inside(paths) & (steps>.015) & (steps<=cache["reach"][:,None])
    persisted=outside[:,:-1] & outside[:,1:]
    end=np.argmax(persisted,axis=1)-1
    ids=np.flatnonzero(persisted.any(1) & (end>25))
    ids=ids[np.argsort(paths[ids,0,0])]
    ids=ids[np.linspace(0,len(ids)-1,10).astype(int)]
    tracks=[np.c_[x+(p[:,0]-cx)*scale,y-(p[:,2]-cz)*scale]
            for p in [paths[i,:end[i]+1] for i in ids]]
    ax.add_collection(LineCollection(tracks,colors=TEAL,linewidths=.68,zorder=3))
    tip=np.stack([q[-1] for q in tracks])
    ax.scatter(*tip.T,s=3.6,c=AMBER,linewidths=.18,edgecolor="white",zorder=4)


def material_budget(ax,x,y):
    # The same material winds around a rod while advancing a shorter axial distance.
    t=np.linspace(0,1,180)
    axis_y=y-2
    phase=2*np.pi*(.17+2.7*t)
    xx=x-24+48*t+2*np.cos(phase)
    yy=axis_y+7.1*np.sin(phase)
    ax.plot([x-26,x+26],[axis_y,axis_y],lw=.75,ls=(0,(2,2)),color="#82959b")
    ax.plot(xx,yy,color=TEAL,lw=1.55,solid_capstyle="round")
    left,right=xx[0],xx[-1]
    ax.plot([left,left,right,right],[y+9,y+12,y+12,y+9],color=AMBER,lw=.82)
    ax.plot(left,yy[0],"o",ms=2.5,color=TEAL)
    ax.plot(right,yy[-1],"o",ms=2.5,color=TEAL)


def rod(ax, x, y, n=2.8, accent=TEAL):
    # A rod is schematic. Solid and dashed sections distinguish the near/far turns.
    ax.add_patch(FancyBboxPatch((x-24,y-5.2),48,10.4,boxstyle="round,pad=0,rounding_size=3",
                                edgecolor="#82979b",facecolor="#dce4e3",lw=.7))
    ax.add_patch(Ellipse((x+21,y),5.5,10,edgecolor="#82979b",facecolor="#c9d5d6",lw=.65))
    t=np.linspace(0,2*np.pi*n,240)
    px=x-23+44*(t/t[-1])+2.0*np.cos(t)
    py=y+8.3*np.sin(t)
    pts=np.column_stack([px,py])
    colors=np.where(np.cos((t[:-1]+t[1:])/2)>0,accent,"#88a39e")
    ax.add_collection(LineCollection(np.stack((pts[:-1],pts[1:]),axis=1),
                                    colors=colors,linewidths=1.30,zorder=4))


def guides(ax, x, y):
    for i in range(6):
        root=np.array([x-17+5.1*i,y+9+.8*i])
        tip=np.array([x-10+6.2*i,y-6-1.1*i])
        end=tip+(tip-root)*.42
        ax.plot([root[0],tip[0]], [root[1],tip[1]], color=BLUE,lw=.95)
        ax.plot([tip[0],end[0]], [tip[1],end[1]],color="#8eacba",ls=(0,(1.5,1.5)),lw=.85)
        ax.plot(*root,"o",ms=2.1,color=BLUE)
    ax.plot([x-16,x+26],[y-5,y-12.5],color=AMBER,lw=1.8,solid_capstyle="round")


def scissors(ax,x,y,tilt):
    # Two open blades and their finger rings, in the plane of the page.
    pivot=np.array([x,y])
    c,s=np.cos(tilt),np.sin(tilt)
    rotation=np.array([[c,-s],[s,c]])
    def pos(p): return np.asarray(p)@rotation.T+pivot
    for sign in [-1,1]:
        a=pos([-7.1,sign*3.1])
        ax.add_patch(Ellipse(a,7.7,5.3,angle=np.rad2deg(tilt)+sign*15,
                             fill=False,edgecolor=INK,lw=1.15,zorder=6))
        pts=pos([[-3.8,sign*2.2],[0,0],[11.5,-sign*4.6]])
        ax.plot(*pts.T,color=INK,lw=1.2,zorder=6,solid_capstyle="round")
    ax.plot(x,y,"o",color=AMBER,ms=2.2,zorder=7)


def cut_bundle(ax,x,y,trim):
    for i in range(5):
        t=np.linspace(0,1,60)
        if trim:
            X=x-7+i*2.8 + 3.1*np.sin(3.5*t*np.pi+.11*i)
            Y=y-14+t*30
            boundary=.74
        else:
            X=x-9+i*3.8 + 2.0*np.sin(5*t+.11*i)
            Y=y-12+t*29
            boundary=.53+.016*i
        keep=t<=boundary
        ax.plot(X[keep],Y[keep],color=TEAL if trim else BLUE,lw=.92)
        ax.plot(X[~keep],Y[~keep],color="#a7aaa5",lw=.8,ls=(0,(1.3,1.3)))
    scissors(ax,x+13,y+(7 if trim else 4),np.pi-.14)


def scored_views(ax, cache, x, y):
    pred=masks(cache["free64"],cache["center"])
    ref=masks(cache["target64"],cache["center"])
    for i,key in enumerate(("front","side","top")):
        a,b=pred[key],ref[key]
        rgba=np.zeros((*a.shape,4),dtype=np.uint8)
        for selected, color in [(a & b,[73,95,103]),(a & ~b,[183,117,68]),(b & ~a,[53,134,126])]:
            rgba[selected]=[*color,255]
        yy,xx=np.nonzero(a|b)
        crop=Image.fromarray(rgba).crop((xx.min()-3,yy.min()-3,xx.max()+4,yy.max()+4))
        crop=crop.transpose(Image.Transpose.FLIP_TOP_BOTTOM)
        put_image(ax,crop,x+(i-1)*23,y,21.4,26)


def draw(work,data,output):
    plt.rcParams.update({"font.family":"DejaVu Sans","pdf.fonttype":42,"pdf.compression":9})
    state=load_asset(work/"big_wavy1/design.json",data)
    fig,ax=plt.subplots(figsize=(W/72,H/72))
    fig.subplots_adjust(0,0,1,1)
    ax.set(xlim=(0,W),ylim=(H,0),aspect="equal")
    ax.axis("off")
    with np.load(work/(TAG+".npz"),allow_pickle=False) as cache:
        center=cache["center"]
        src=portrait(cache["src64"],state,center,Camera(.575,.108,bust_cut=-.444))
        camera=Camera(.346,.116)
        report=json.loads((work.parent/"transfer"/(TAG+".json")).read_text())
        points,offsets,_=target_style.target_strands(work/"short_curly1/design.json",data,
                                                     np.asarray(report["target_to_source"]))
        design_target=io.working(points,state.shift)
        target=portrait(curve64(design_target,offsets),state,center,camera)
        result=portrait(cache["free64"],state,center,camera)
        panel(ax,1,1,138,96,"#9fb6c2",PAPER)
        panel(ax,156,1,351,96,"#83aca7",MINT)
        panel(ax,1,119,506,104,"#caa88c",SHELL)
        text(ax,10,12,"Reconstructed inputs",9.1,BLUE,"bold","left")
        text(ax,10,24,"MonoHair strand assets",7.15,GREY,align="left")
        for x,img,label in [(37,src,"Source"),(102,target,"Target")]:
            put_image(ax,img,x,54,54,45); text(ax,x,86,label,7.7,INK,"bold")
        arrow(ax,140.5,49,(154,49),BLUE)
        text(ax,166,12,"Inverse planning",9.1,TEAL,"bold","left")
        projected_paths(ax,cache,styling.Volume(design_target),211,46)
        material_budget(ax,332,47)
        guides(ax,449,49)
        for x,title,desc in [(211,"Trace target flow","Path to volume exit"),(332,"Infer rods and lengths","Account for rod winding"),(450,"Fit section cuts","Shared guides across roots")]:
            text(ax,x,73,title,7.8,INK,"bold")
            text(ax,x,86,desc,7.05,GREY)
        arrow(ax,255,47,(275,47),TEAL)
        arrow(ax,374,47,(392,47),TEAL)
        # Returning connector carries the fitted program into forward replay.
        ax.plot([452,452,368],[98,108,108],color=TEAL,lw=.85)
        ax.plot([143,61,61],[108,108,113],color=TEAL,lw=.85)
        arrow(ax,61,112.5,(61,119),TEAL)
        text(ax,255,108,"Section guides, rod settings, styling paths and trim lengths",7.3,TEAL)
        text(ax,11,131,"Forward replay",9.1,AMBER,"bold","left")
        text(ax,398,131,"Evaluation",9.1,BLUE,"bold","left")
        ax.plot([389,389],[125,197],color="#c9b5a4",lw=.65)
        cut_bundle(ax,51,161,False)
        rod(ax,153,161,n=2.5,accent=AMBER)
        cut_bundle(ax,245,161,True)
        put_image(ax,result,340,160,59,42)
        scored_views(ax,cache,448,161)
        for x,txt in [(52,"Section cuts"),(153,"Style and wind"),(247,"Final trim"),(340,"Edited strands")]:
            text(ax,x,191,txt,7.75,INK,"bold")
        for x,x1 in [(81,112),(187,211),(276,302),(371,384)]:
            arrow(ax,x,161,(x1,161),AMBER)
        text(ax,448,184,"Three-view overlap",7.7,INK,"bold")
        text(ax,448,195,"Held-out target strands",7.0,GREY)
        ax.plot([11,497],[203,203],color="#d7cabe",lw=.6)
        text(ax,11,213,"Optional tools",7.4,GREY,"bold","left")
        text(ax,129,213,"Scanned-head transfer",7.2,GREY)
        text(ax,250,213,"Agent-authored plans",7.2,GREY)
        text(ax,397,213,"User-specified strand color",7.2,GREY)
        for mark in (186,312):
            ax.plot(mark,213,"o",ms=1.7,color="#a99583")
    output.parent.mkdir(parents=True,exist_ok=True)
    fig.savefig(output,dpi=360,metadata={"Creator":"StrandPlan"})
    plt.close(fig)


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--work",required=True,type=Path)
    parser.add_argument("--data",required=True,type=Path)
    parser.add_argument("--output",required=True,type=Path)
    args=parser.parse_args()
    draw(args.work.resolve(),args.data.resolve(),args.output)
