"""Draw the boundary-to-material figure from original film crops and held-out source roots."""
import argparse
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap, Normalize
from matplotlib.patches import Ellipse, Polygon
import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parent
INK, MUTED = "#20363D", "#52666D"
FLOW, WIND, TARGET = "#16736F", "#71508A", "#607682"
LINE = "#CDD7D9"
W, H = 510, 187
CMAP = LinearSegmentedColormap.from_list("material", ["#dedce7", "#ab95bf", "#79608e", "#432a59"])


def draw(output, data, records):
    fig = plt.figure(figsize=(W/72, H/72), facecolor="white")
    ax = fig.add_axes([0,0,1,1], xlim=(0,W), ylim=(H,0), aspect="equal")
    ax.axis("off")

    def text(x, y, content, size=7.7, color=INK, bold=False, ha="left", **other):
        ax.text(x, y, content, fontsize=size, fontweight="bold" if bold else "normal",
                color=color, va="center", ha=ha, **other)

    def line(x1,y1,x2,y2,color,width=.8,**other):
        ax.plot([x1,x2],[y1,y2],color=color,lw=width,**other)

    for x in (207,365):
        line(x,.8,x,H-1,LINE,.6)
    groups=[(0, "A", "Target envelope", TARGET), (216, "B", "One turn unrolled", WIND),
            (374, "C", "Requests at the roots", WIND)]
    for x, letter, title, hue in groups:
        text(x,6,letter,9.0,hue,True)
        text(x+13,6,title,9.3,INK,True)

    text(0,20,"From the root to the first sustained exit",7.7,MUTED)
    for i,(key,lab) in enumerate([("trace","Flow"), ("envelope","Path"),
                                   ("boundary","Exit"), ("surplus","Excess"),
                                   ("detached","Trim")]):
        x=40*i
        with Image.open(HERE.parent/"film_revision"/"crops"/(key+".png")) as im:
            height=39*im.height/im.width
            ax.imshow(im,extent=(x,x+39,33+height,33),interpolation="lanczos")
        text(x+19.5,91,lab,7.55,ha="center")
    # Conceptual path lengths, independent of the held-out root plot.
    line(1,102,199,102,LINE,.7)
    text(1,113,"Path schematic",8.25,INK,True)
    text(1,129,"Root",7.35,MUTED)
    text(112,129,"Exit",7.35,MUTED,ha="center")
    text(198,129,"Original tip",7.35,MUTED,ha="right")
    line(4,139,112,139,FLOW,1.7)
    line(112,139,194,139,"#ca7167",1.7)
    ax.scatter([4,112,194],[139]*3,s=14,c=[FLOW,"#ad905e","#ca7167"],zorder=5)
    line(112,133,112,145,"#ad905e",1)
    text(55,151,"Axial reach",7.6,FLOW,ha="center")
    text(154,151,"Excess",7.6,"#a7493f",ha="center")
    text(1,174,"18 mm at the root remain unwound",7.65,MUTED)

    report=json.loads((records/"big_wavy1_to_short_curly1.json").read_text())
    rod=next(item for item in report["plan"]["operations"] if item.get("id")=="perm_fringe")
    diameter,pitch = rod["rod_diameter_mm"],rod["pitch_mm"]
    turn,around = np.hypot(pitch,np.pi*diameter),np.pi*diameter
    text(216,20,f"Fringe rod  ·  {diameter:g} mm diameter",7.7,MUTED)
    # Orthographic schematic of one pitch along a cylinder. Pale dashed parts
    # face away from the viewer. The triangle below unrolls this same turn.
    left,right,mid,radius=245,326,40,6
    body=Polygon([(left,mid-radius),(right,mid-radius),(right,mid+radius),(left,mid+radius)],
                 facecolor="#eeeef0",edgecolor="none")
    ax.add_patch(body)
    for y in (mid-radius,mid+radius): line(left,y,right,y,LINE,.8)
    for x in (left,right):
        ax.add_patch(Ellipse((x,mid),4,2*radius,facecolor="#e6e6e9",edgecolor=LINE,linewidth=.6))
    span=radius*pitch/(diameter/2)
    phases=np.linspace(0,2*np.pi,121)
    coilx=(left+right-span)/2 + span*phases/(2*np.pi)
    coily=mid-radius*np.cos(phases)
    ax.plot(coilx[:61],coily[:61],c=WIND,lw=1.6)
    ax.plot(coilx[60:],coily[60:],c=WIND,lw=1.1,ls=(0,(2,1.5)),alpha=.7)
    # Axial, circular and material distances are three sides of one triangle.
    scale=1.59
    x0,base=234,123; end=x0+pitch*scale; top=base-around*scale
    ax.add_patch(Polygon([(x0,base),(end,base),(x0,top)],facecolor="#F1EDF4",edgecolor="none"))
    line(x0,base,x0,top,TARGET,1.5)
    line(x0,base,end,base,FLOW,1.8)
    line(x0,top,end,base,WIND,2.4)
    step=5
    ax.plot([x0,x0+step,x0+step],[base-step,base-step,base],color=TARGET,lw=.6)
    text(x0-7,(base+top)/2,f"{around:.1f} mm around",7.3,TARGET,ha="center",rotation=90)
    angle=-np.degrees(np.arctan2(around,pitch))
    text((end+x0)/2+2,(top+base)/2-8,f"{turn:.1f} mm of hair",7.9,WIND,True,"center",rotation=angle)
    text((end+x0)/2,base+9,f"{pitch:g} mm pitch",7.9,FLOW,True,"center")
    text(216,161,f"{pitch/turn*100:.1f} mm axial reach",8.1,INK,True)
    text(216,175,"per 100 mm wound",7.7,MUTED)

    a=np.load(data,allow_pickle=False)
    xyz,goals=a["roots_mm"],a["goal_mm"]
    order=np.argsort(xyz[:,2])
    text(374,20,f"{len(goals):,} scored roots  ·  top view",7.7,MUTED)
    # Looking down the +z axis: -y (the mannequin front) lies at the top.
    u,v=xyz[:,0],xyz[:,1]
    scale=min(111 / np.ptp(u),106 / np.ptp(v))
    xx=442+(u-(u.min()+u.max())/2)*scale
    yy=94+(v-(v.min()+v.max())/2)*scale
    ax.scatter(xx[order],yy[order],s=2.6,c=goals[order],norm=Normalize(0,200),
               cmap=CMAP,linewidth=0,rasterized=True)
    text(442,34,"Front",7.1,MUTED,ha="center")
    text(442,154,"Requested material (mm)",7.7,INK,ha="center")
    ax.imshow(np.linspace(0,200,401)[None,:],extent=(389,495,169,163),cmap=CMAP,
              vmin=0,vmax=200,aspect="auto",interpolation="nearest")
    for x,t in [(389,"0"),(442,"100"),(495,"200+")]:
        line(x,169,x,171,MUTED,.6);text(x,179,t,7.3,MUTED,ha="center")
    output.parent.mkdir(parents=True, exist_ok=True)
    for ext in ("pdf","svg","png"): fig.savefig(output.with_suffix("."+ext),dpi=300)
    plt.close(fig)


if __name__=="__main__":
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--output",type=Path,required=True)
    ap.add_argument("--data",type=Path,default=HERE/"scored_roots.npz")
    ap.add_argument("--records",type=Path,default=HERE.parents[1]/"transfer")
    args=ap.parse_args()
    plt.rcParams.update({"font.family":"DejaVu Sans","svg.fonttype":"none","pdf.fonttype":42,
                         "image.composite_image":False})
    draw(args.output,args.data,args.records)
