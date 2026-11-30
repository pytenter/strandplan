"""Draw three diagnostics from the cached, disjoint evaluation strands.

From the paper directory, after the transfer experiment:
  python repro/figures/motivation.py --work rerun/geometry --output figures/motivation.pdf
"""
import argparse
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.collections import LineCollection
from matplotlib.lines import Line2D
import numpy as np
from scipy.spatial.distance import cdist


W_TO_C = "big_wavy1_to_short_curly1"
C_TO_W = "short_curly1_to_big_wavy1"
INK, MID, GRAY = "#20363D", "#52666D", "#AAB8BB"
TEAL, OCHRE, SLATE = "#16736F", "#B45430", "#607682"


def common_prefixes(curves, length_mm=100.):
    """Clip observed polylines by 3-D arc length, inserting an interpolated end."""
    prefixes, reach = [], []
    for q in curves * 1000:
        arc = np.r_[0., np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))]
        if arc[-1] < length_mm:
            continue
        end = np.searchsorted(arc, length_mm)
        fraction = (length_mm - arc[end-1]) / (arc[end] - arc[end-1])
        tip = q[end-1] + fraction * (q[end] - q[end-1])
        p = np.vstack([q[:end], tip]) - q[0]
        prefixes.append(p)
        reach.append(np.linalg.norm(p[-1]))
    return prefixes, np.array(reach)


def chord_view(curve):
    """Place the root-tip chord vertically; show the principal transverse direction."""
    vertical = curve[-1] / np.linalg.norm(curve[-1])
    y = curve @ vertical
    transverse = curve - y[:, None] * vertical
    _, _, axes = np.linalg.svd(transverse, full_matrices=False)
    x = transverse @ axes[0]
    if x[np.argmax(abs(x))] < 0:
        x = -x
    return x, -y


def outside_budgets(roots, available, tips):
    # Chunked exact minimum of distance minus available material, in metres.
    return np.concatenate([
        (cdist(chunk, roots) - available[None, :]).min(axis=1)
        for chunk in np.array_split(tips, 16)
    ]) > 0


def panel_title(fig, x, panel, title):
    fig.text(x, .97, panel, ha="left", va="top", size=8.8, color=INK, weight="bold")
    fig.text(x+.036, .97, title, ha="left", va="top", size=9, color=INK, weight="bold")


def draw(work, output):
    data = {}
    for tag in W_TO_C, C_TO_W:
        with np.load(work / f"{tag}.npz", allow_pickle=False) as c:
            data[tag] = {k:c[k] for k in ("src64","target64","lengths","keep","goal")}
    fig = plt.figure(figsize=(7.06, 2.10), facecolor="white")
    plt.rcParams.update({"font.family":"DejaVu Sans", "axes.unicode_minus":False, "pdf.fonttype":42})
    lefts = (.002,.340,.670)
    for x, letter, title in zip(lefts, ("a","b","c"), ("Equal arc length","Material reach","Finishing budget")):
        panel_title(fig,x,letter,title)
    for x in (.329, .657):
        fig.add_artist(Line2D([x,x], [.05,.97], transform=fig.transFigure, color="#D2DCDC", lw=.62))

    a = fig.add_axes([.005, .242, .312, .52])
    prefixes, reach = common_prefixes(data[C_TO_W]["src64"])
    quantiles = np.quantile(reach, [.1,.5,.9])
    selected = [np.argmin(abs(reach-val)) for val in quantiles]
    print("100 mm prefixes:", len(prefixes), "selected reaches (mm):", reach[selected])
    positions = [0., 48., 96.]
    halfwidth = 24.
    for x0, i in zip(positions, selected):
        x, y = chord_view(prefixes[i])
        a.plot([x0,x0], [0,y[-1]], color=GRAY, lw=1.0, ls=(0,(2,2)), zorder=0)
        a.plot(x+x0,y,color=INK,lw=1.38)
        a.scatter(x0,0,s=12,facecolor="white",edgecolor=INK,lw=.9,zorder=3)
        a.scatter(x0,y[-1],s=9,color=TEAL,zorder=3)
        a.text(x0,y[-1]-5,f"{reach[i]:.0f} mm",ha="center",va="top",fontsize=7.4,color=TEAL)
    a.set(xlim=(positions[0]-halfwidth,positions[-1]+halfwidth),ylim=(-108,8),aspect="equal")
    a.axis("off")
    fig.text(.008,.825,"Three 100 mm prefixes from curly hair",color=MID,fontsize=7.1)
    # The points above are examples from this empirical distribution.
    hist = fig.add_axes([.039, .10, .252, .11])
    counts, edges = np.histogram(reach, bins=np.arange(0., 103., 2.5))
    hist.stairs(counts, edges, color=INK, fill=True, alpha=.42, linewidth=.55)
    for i in selected:
        hist.axvline(reach[i], color=TEAL, lw=.85, ymax=.88)
    hist.set(xlim=(0,100), ylim=(0,max(counts)*1.06))
    hist.plot([0, 100], [0, 0], color=GRAY, lw=.65, clip_on=False)
    hist.axis("off")
    fig.text(.016,.024,f"All {len(reach)} root-to-tip distances (0–100 mm)",color=MID,fontsize=6.8)

    b = fig.add_axes([.342, .119, .185, .655])
    positions = {}
    for tag,d in data.items():
        positions[tag] = outside_budgets(d["src64"][:,0],d["lengths"],d["target64"][:,-1])
    reverse = data[C_TO_W]
    ref = reverse["target64"][:,:,[0,2]] * 1000.
    tips = ref[positions[C_TO_W],-1]
    b.add_collection(LineCollection(ref,color="#6a7884",linewidth=.38,alpha=.11,rasterized=True))
    b.scatter(*tips.T,s=2.,color=OCHRE,linewidths=0,alpha=.60,rasterized=True)
    lo, hi = ref.min(axis=(0,1)), ref.max(axis=(0,1))
    b.set(xlim=(lo[0]-8,hi[0]+8),ylim=(lo[1]-10,hi[1]+8),aspect="equal")
    b.axis("off")
    fig.text(.347,.825,"Fixed roots, arbitrary strand orientation",color=MID,size=7.1)
    fig.text(.519,.66,"Outside all\nsource budgets",color=MID,fontsize=7.1,linespacing=1.15)
    for tag, y, label in [(C_TO_W,.48,"Short to long"),(W_TO_C,.26,"Long to short")]:
        value = np.mean(positions[tag])
        print(tag,"target tips outside all budgets",np.sum(positions[tag]),"/",len(positions[tag]))
        fig.text(.519,y,label,fontsize=7.1,color=MID)
        fig.text(.519,y-.107,f"{100*value:.1f}%",fontsize=11.0,color=OCHRE if value else INK,weight="bold")
    fig.text(.349,.052,"Orange = tips outside all sampled bounds",color=MID,size=7.)

    c = fig.add_axes([.716,.255,.265,.45])
    c.set(xlim=(0,130),ylim=(0,44), xticks=[0,30,60,90,120],yticks=[0,20,40])
    c.spines[["right","top"]].set_visible(False)
    c.spines[["bottom","left"]].set_color(GRAY)
    c.tick_params(labelsize=6.6,color=GRAY,labelcolor=MID,length=2,pad=2)
    c.grid(axis="y", color="#e0e6e7", linewidth=.55,zorder=0)
    c.axvline(30,color=MID,ls=(0,(3,2)),lw=.8)
    for tag, color, ls, label in [(W_TO_C,INK,"-","Long to short"),(C_TO_W,SLATE,"--","Short to long")]:
        residual = np.maximum(0,1000*(data[tag]["keep"] - data[tag]["goal"]))
        t = np.linspace(0,130,521)
        y = 100*(residual[:,None] > t).mean(axis=0)
        c.step(t,y,where="post",color=color,lw=1.45,ls=ls,label=label)
        val = 100*(residual>30).mean()
        c.scatter(30,val,color=color,s=12,zorder=5)
        c.annotate(f"{val:.1f}%",(30,val),xytext=(4,3.9),textcoords="offset points",size=7.1,color=color,weight="bold")
    c.set_xlabel("Trim cap (mm)",fontsize=7.1,color=MID,labelpad=2)
    fig.text(.677,.825,"Strands requesting more than the cap (%)",color=MID,size=7.1)
    handles, labels = c.get_legend_handles_labels()
    fig.legend(handles,labels,loc="lower left",bbox_to_anchor=(.668,.004),frameon=False,ncol=2,
               handlelength=1.4,handletextpad=.35,columnspacing=.8,fontsize=6.95,labelcolor=INK)
    output.parent.mkdir(exist_ok=True,parents=True)
    fig.savefig(output,dpi=360,metadata={"Creator":"Matplotlib"})
    plt.close(fig)


if __name__ == "__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--work",type=Path,required=True)
    p.add_argument("--output",type=Path,required=True)
    args=p.parse_args()
    draw(args.work,args.output)
