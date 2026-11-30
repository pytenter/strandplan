"""Typeset the modular StrandPlan diagram at the paper's double-column width."""
import argparse
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Circle, FancyArrowPatch, FancyBboxPatch
import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parent
W, H = 510, 304
INK, MUTED, WIRE = "#20363D", "#52666D", "#607682"
# Type colors recur at the producers, in the interface, and at the consumers.
PATH, ROD, LENGTH, GUIDE = "#16736F", "#71508A", "#976027", "#365E89"


class Diagram:
    def __init__(self):
        self.fig = plt.figure(figsize=(W/72, H/72), facecolor="white")
        self.ax = self.fig.add_axes([0, 0, 1, 1], xlim=(0, W), ylim=(H, 0))
        self.ax.set_aspect("equal")
        self.ax.set_axis_off()

    def text(self, x, y, words, size=7.8, color=INK, *, bold=False, ha="left"):
        self.ax.text(x, y, words, ha=ha, va="center", fontsize=size,
                     color=color, weight="bold" if bold else "normal", zorder=9)

    def box(self, x, y, w, h, face, edge, radius=3.7, lw=.7, z=1):
        box = FancyBboxPatch((x,y), w,h, boxstyle=f"round,pad=0,rounding_size={radius}",
                             linewidth=lw, edgecolor=edge, facecolor=face, zorder=z)
        self.ax.add_patch(box)

    def line(self, xs, ys, color=WIRE, lw=1, ls="-", z=5):
        self.ax.plot(xs,ys,color=color,lw=lw,ls=ls,solid_capstyle="round",zorder=z)

    def arrow(self, x1,y1,x2,y2, color=WIRE, size=6.3, lw=1.05):
        self.ax.add_patch(FancyArrowPatch((x1,y1),(x2,y2),arrowstyle="-|>",
                          shrinkA=0,shrinkB=0,mutation_scale=size,
                          linewidth=lw,facecolor=color,edgecolor=color,zorder=7))

    def dot(self,x,y,r,color,edge=None):
        self.ax.add_patch(Circle((x,y),r,facecolor=color,edgecolor=edge or color,lw=.65,zorder=7))

    def image(self,im,x,y,w,h,tight=False):
        if tight: im=im.crop(im.getbbox())
        r=min(w/im.width,h/im.height)
        dx,dy=r*im.width,r*im.height
        x+=(w-dx)/2; y+=(h-dy)/2
        self.ax.imshow(np.asarray(im),extent=(x,x+dx,y+dy,y),interpolation="lanczos",
                       aspect="equal",zorder=4)

    def render(self,out):
        out.parent.mkdir(exist_ok=True,parents=True)
        for ext in (".pdf",".svg",".png"):
            self.fig.savefig(out.with_suffix(ext),dpi=330,facecolor="white")
        plt.close(self.fig)


def draw_strand(d,x,y,stage,data):
    # Rotate the stored projection so the root-to-tip extent reads horizontally.
    # Preserve the aspect ratio, with separate magnification for each stage.
    if stage=="Section cut":
        pair=[(data["source"],"#a4aeb2","--"),(data["post_cut"],GUIDE,"-")]
    elif stage=="Style and wind":
        axis=data["path"][:data["exit_sample"]+1]
        pair=[(axis,PATH,"--"),(data["wound"],ROD,"-")]
    else:
        pair=[(data["wound"],"#a4aeb2","--"),(data["uncapped"],LENGTH,"-")]
    curves=[np.column_stack((np.asarray(a)[:,1],-np.asarray(a)[:,0])) for a,_,_ in pair]
    merged=np.concatenate(curves); lo=merged.min(0); hi=merged.max(0)
    scale=min(85/max(hi[0]-lo[0],.1),26/max(hi[1]-lo[1],.1))
    for points,(_,color,style) in zip(curves,pair):
        pts=(points-(hi+lo)/2)*scale+np.array([x,y])
        d.line(pts[:,0],pts[:,1],color,1.05 if style=="-" else .8,style)
    d.dot(*pts[0],.95,"white",INK)
    d.dot(*pts[-1],.8,pair[-1][1])


def film(d, key, x, y, w, h):
    with Image.open(HERE / "film" / "crops" / f"{key}.png") as im:
        d.image(im, x, y, w, h)


def picture_pair(d, x, width, images, labels):
    slot = (width - 10) / 2
    for j, (key, label) in enumerate(zip(images, labels)):
        left = x + 4 + j * (slot + 2)
        film(d, key, left, 17.5, slot, 37)
        d.text(left + slot/2, 60.1, label, 7.0, ha="center")


def planning(d):
    blocks = [
        (1, 96, "A", "Align grooms", WIRE, "#f3f6f7"),
        (106, 121, "B", "Trace target flow", PATH, "#edf7f3"),
        (237, 129, "C", "Infer rods and length", ROD, "#f5f0f9"),
        (376, 133, "D", "Fit section guides", GUIDE, "#eef4fa")
    ]
    for x,w,letter,title,color,bg in blocks:
        d.box(x,1,w,78,bg,color,3.2,.65)
        d.box(x+4,4.5,9.5,9,color,color,1.7,0)
        d.text(x+8.75,9,letter,7,"white",bold=True,ha="center")
        d.text(x+16,9,title,8.2,color,bold=True)
        d.line([x+4,x+w-4],[66.2,66.2],color,.45)
        if x+w < 508: d.arrow(x+w+.7,41,x+w+8.2,41,size=5.6)
    picture_pair(d,1,96,["source","target"],["Source","Target"])
    picture_pair(d,106,121,["flow","exit"],["Trace path","Find exit"])
    picture_pair(d,237,129,["zones","rods_in"],["Scalp zones","Rod settings"])
    film(d,"guide",382,17.5,48,37)
    d.text(406,60.1,"Guide plane",7.0,ha="center")
    d.text(463,26.5,"30 mm",8.6,LENGTH,bold=True,ha="center")
    d.text(463,36.4,"trim reserve",7.05,MUTED,ha="center")
    d.text(463,50.6,"25× overcut cost",7.25,LENGTH,bold=True,ha="center")
    for x, label, color in [(49,"Align to source frame",WIRE),(166.5,"Path + axial reach",PATH),
                            (301.5,"Rod + reach → length",ROD),(442.5,"Section cut program",GUIDE)]:
        d.text(x,72.7,label,7.15,color,bold=True,ha="center")


def replay(d, curves, example):
    # Each row is internally chronological. Separate film demonstrations illustrate
    # the three operators; the right column follows one controlled evaluation strand.
    left, split = 1, 380
    d.text(3,89,"Forward replay",10,bold=True)
    d.text(131,89,"Input",8.4,bold=True,ha="center")
    d.text(230,89,"Operation",8.4,bold=True,ha="center")
    d.text(329,89,"Output",8.4,bold=True,ha="center")
    d.text(445,89,"One scored strand",8.7,INK,bold=True,ha="center")

    rows = [
        ("Section cut","Crown demo", GUIDE,"#f2f6fb",
         ["cut_input","cut_action","cut_output"],["Lifted crown section","Cut at the guide","Released section"],
         "Section cut", f'{example["source_length_mm"]:.1f} → {example["post_cut_material_mm"]:.1f} mm'),
        ("Rod winding","Lock demo",ROD,"#f7f3fa",
         ["rod_input","rod_action","rod_output"],["Straight tips at rod","Wound turns on rod","Released curl"],
         "Style and wind",f'{example["rod_diameter_mm"]:.0f} mm rod · {example["rod_pitch_mm"]:.0f} mm pitch'),
        ("Final trim","Groom replay",LENGTH,"#fcf7ee",
         ["trim_input","trim_mark","trim_output"],["Curls before trim","Mark excess in red","After final trim"],
         "Final trim",f'{example["post_cut_material_mm"]:.1f} → {example["final_material_mm"]:.1f} mm'),
    ]
    for i,(title,kind,color,bg,keys,labels,stage,number) in enumerate(rows):
        y=96+i*54
        d.box(left,y,508,52,bg,"#c2cdce",3.0,.52)
        d.line([split,split],[y+4,y+48],"#adbfbe",.65)
        d.line([6,6],[y+9,y+43],color,1.9)
        d.text(11,y+13,title,8.85,color,bold=True)
        control = ("Shared guide", "Path + rod", "Target length")[i]
        d.text(11,y+27,control,7.5)
        d.text(11,y+41,kind,7.05,MUTED)
        for j,(key,label) in enumerate(zip(keys,labels)):
            cx=131+99*j
            film(d,key,cx-43,y+2,86,38.7)
            d.text(cx,y+46.2,label,7.6,ha="center")
            if j<2: d.arrow(cx+40,y+22,cx+53,y+22,color= "#78898e",size=5.7,lw=.9)
        draw_strand(d,444,y+21,stage,curves)
        d.text(444,y+45.5,number,7.8,color,bold=True,ha="center")


def material_budget(d, example):
    length = example["source_length_mm"]
    cut = example["section_removed_mm"]
    trim = example["final_trim_removed_mm"]
    kept = example["final_material_mm"]
    assert np.isclose(length, kept + cut + trim)
    d.line([1,509],[262,262], "#afbec3", .65)
    d.text(4,271, "Material budget", 8.8, bold=True)
    d.text(4,283, f'Original length {length:.1f} mm', 7.7)
    d.text(4,295, "Long wavy to short curly", 7.15, MUTED)
    x, width = 123, 253
    for value, color, label in ((kept, INK, "Kept"), (trim, LENGTH, "Trim"), (cut, GUIDE, "Cut")):
        dx = width * value / length
        d.box(x,272,dx,6.5,color,"white",0,.6)
        d.text(x+dx/2,289, f'{label} {value:.1f}', 7.55, color, bold=True, ha="center")
        x += dx
    d.line([385,385],[267,299],"#c2cccf",.55)
    for y, label, style in ((275, "Current shape","-"), (290, "Prior shape or axis","--")):
        d.line([394,408],[y,y], WIRE, 1.1, style)
        d.text(412,y,label,7.35,MUTED)


def build(out, example_path, curves_path):
    plt.rcParams.update({"font.family":"DejaVu Sans","pdf.fonttype":42,"svg.fonttype":"none",
                         "mathtext.fontset":"dejavusans","image.composite_image":False})
    d=Diagram()
    example=json.loads(example_path.read_text()); curves=json.loads(curves_path.read_text())
    assert curves["source_id"] == example["scored_wig_id_zero_based"]
    planning(d)
    replay(d,curves,example)
    material_budget(d, example)
    d.render(out)


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output",type=Path,required=True,help="File stem for PDF, SVG and PNG")
    parser.add_argument("--example",type=Path,default=HERE/"strand_example.json")
    parser.add_argument("--curves",type=Path,default=HERE/"strand_curves.json")
    args=parser.parse_args()
    build(args.output,args.example,args.curves)
