"""Typeset StrandPlan film plates in points, preserving the paper's page geometry."""
import argparse
import json
from pathlib import Path
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle
import numpy as np

HERE = Path(__file__).resolve().parent
BASE = HERE.parent
sys.path.insert(0, str(BASE))
from architecture import draw as method
from operator_context import draw as context

INK, MUTE, LINE = "#20363D", "#52666D", "#c4d2d5"
TEAL, PURPLE, GOLD, BLUE = "#16736F", "#71508A", "#976027", "#365E89"
PHOTO = BASE / "visual_cases" / "crops"
plt.rcParams.update({"font.family": "DejaVu Sans", "pdf.fonttype": 42, "svg.fonttype": "none",
                     "mathtext.fontset": "dejavusans", "image.composite_image": False})


class Plate:
    def __init__(self, width, height):
        self.fig = plt.figure(figsize=(width/72, height/72), facecolor="white")
        self.ax = self.fig.add_axes([0, 0, 1, 1], xlim=(0, width), ylim=(height, 0))
        self.ax.axis("off")

    def text(self, x, y, label, size=8, color=INK, bold=False, align="center"):
        return self.ax.text(x, y, label, va="center", ha=align, color=color, fontsize=size,
                            weight="bold" if bold else "normal", zorder=10)

    def line(self, x, y, u, v, color=LINE, lw=.65):
        self.ax.plot([x, u], [y, v], color=color, lw=lw, zorder=6, solid_capstyle="butt")

    def box(self, x, y, w, h, color, outline="none", lw=.6):
        self.ax.add_patch(Rectangle((x, y), w, h, facecolor=color, edgecolor=outline,
                                    lw=lw, zorder=7))

    def tile(self, key, x, y, w, h, root=HERE/"crops", window=None, fit=False):
        a = plt.imread(root / (key + ".png"))
        if window:
            l, t, r, b = window
            a = a[t:b, l:r]
        ih, iw = a.shape[:2]
        scale = (min if fit else max)(w/iw, h/ih)
        dx, dy = iw*scale, ih*scale
        l, t = x+(w-dx)/2, y+(h-dy)/2
        im = self.ax.imshow(a, extent=(l, l+dx, t+dy, t), interpolation="lanczos", zorder=3)
        im.set_clip_path(Rectangle((x, y), w, h, transform=self.ax.transData))
        return l, t, scale

    def head(self, x, w, title, color, y=6, size=9):
        self.text(x, y, title, size, color, True, "left")
        self.line(x, y+7, x+w, y+7, color, 1)

    def paper(self, w, h):
        self.ax.add_patch(Rectangle((0,0),w,h,facecolor=NIGHT,lw=0,zorder=0))

    def wide(self, x, y, w, title, color):
        self.text(x, y, title, 8.8, color, True, "left")
        self.line(x, y+7, x+w, y+7, color, .85)

    def save(self, out, name, editable=False):
        for ext in (["pdf", "svg", "png"] if editable or name in ("teaser_film", "modular_method", "capture_head") else ["pdf"]):
            target = out / f"{name}.{ext}"
            self.fig.savefig(target, dpi=315, facecolor="white")
            if ext == "svg":
                clean_svg(target)
        plt.close(self.fig)



NIGHT, GRAY, WHITE = "#0d131e", "#cad5e1", "#ffffff"
AQUA, SUN, VIOLET, CORAL, SKY = "#75e4d7", "#ffda88", "#d4b9ff", "#ffad93", "#9fc8ff"


def clean_svg(path):
    path.write_text("\n".join(s.rstrip() for s in path.read_text().splitlines())+"\n")


def teaser(out):
    p = Plate(512,218)
    p.paper(512,218)
    # The opening comparison poses three questions. The last scene pairs each
    # camera separately so a reader can compare the predicted hair locally.
    for x,w,key,title,hue in [
            (6,77,"now","Current hair",SKY), (87,78,"wish","Desired style",SUN),
            (181,101,"snip","Where to cut?",AQUA),
            (286,114,"hot","How to curl?",VIOLET), (404,102,"ends","What to trim?",CORAL)]:
        p.text(x+w/2,10,title,8.65,hue,True)
        p.line(x,18,x+w,18,hue,1.25)
        p.tile(key,x,19,w,86,fit=key in ("now","hot","wish","snip"))
    p.text(173,62,"→",10,WHITE,True)
    p.line(6,110,506,110,"#435367",.55)
    for i,view in enumerate(("front","profile","rear","crown")):
        x=6+126*i
        p.text(x+61,119,view.capitalize(),8.75,WHITE,True)
        for j,(key,label,hue) in enumerate([("pred","Ours",AQUA),("target","Target",SUN)]):
            a=x+j*62
            p.tile(key+"_"+view,a,127,60,66)
            p.line(a,194,a+60,194,hue,1)
            p.text(a+30,205,label,8.25,hue,True)
    p.save(out,"teaser_film")


def inputs(out):
    """Separate the personal head scan from the wig reconstruction in Fig. 2."""
    p=Plate(510,192)
    p.paper(510,192)
    for y,title,detail,hue in [
            (10,"(a)   Recipient head","142 selected frames   /   102 recovered camera poses",SKY),
            (105,"(b)   Donor hair","MonoHair   /   173,205 reconstructed strands",AQUA)]:
        p.text(6,y,title,9.4,hue,True,"left")
        p.text(504,y,detail,7.85,GRAY,False,"right")
        p.line(6,y+7,504,y+7,hue,.75)
    for key,x,w,caption in [
            ("passes",6,133,"Three camera passes"),
            ("inputs",143,124,"High, eye-level and low views"),
            ("points",271,54,"Point cloud"),
            ("surf",329,54,"Mesh"),
            ("texture",387,54,"Texture"),
            ("scan",445,59,"Head scan")]:
        p.tile(key,x,21,w,59,fit=key in ("texture","scan","inputs"))
        p.text(x+w*.5,88,caption,7.6,WHITE)
    for j,(key,lab) in enumerate([("pix","Local orientation"),("fiber","Wig surface"),
                                  ("rays","View constraints"),("interior","Interior field"),
                                  ("strand","Strand path"),("curve","Local curvature")]):
        x=6+j*84
        p.tile(key,x,116,78,59,fit=key in ("fiber","strand","curve"),
               window=(0,0,473,421) if key=="rays" else None)
        p.text(x+39,183,lab,7.55,WHITE)
    p.save(out,"head_and_strands",editable=True)


def evidence(out):
    p=Plate(510,112)
    for j,(heading,hue,items) in enumerate([
            ("Image orientation",BLUE,[("pix","Local direction"),("fiber","Across the wig")]),
            ("Multi-view inference",TEAL,[("rays","View rays"),("interior","3D field")]),
            ("Strand geometry",PURPLE,[("strand","Arc length"),("curve","Curvature")])]):
        x=1+j*172
        p.wide(x,6,164,heading,hue)
        for k,(name,lab) in enumerate(items):
            a=x+83*k
            p.tile(name,a,17,81,80)
            p.text(a+40.5,105,lab,7.9)
        if j<2:
            p.text(x+168,56,"›",13,MUTE,True)
    p.save(out,"strand_input")


def build_strands(out):
    p=Plate(506.16,161.28)
    p.paper(506.16,161.28)
    groups=[
        ("01   Image measurements",SKY,"angle","Local filter","slant","View constraint"),
        ("02   Estimate the field",AQUA,"observed","Visible surface","inferred","Interior"),
        ("03   Grow the strands",SUN,"growth","Follow flow","donor_full","173,205 curves")]
    for i,(title,hue,a,first,b,second) in enumerate(groups):
        x=6+166.7*i
        p.wide(x,11,160,title,hue)
        for j,(key,lab) in enumerate([(a,first),(b,second)]):
            p.tile(key,x+81*j,23,79,93,fit=key=="slant")
            p.text(x+39.5+81*j,125,lab,7.85,WHITE)
        p.text(x+80,146,["Projected direction","Multi-view fit and completion",
                          "Long wavy donor"][i],7.55,hue)
    p.save(out,"reconstruction_frames")


def capture(out):
    # A separate recipient pass. These camera images never serve as wig inputs.
    p=Plate(510,156)
    p.paper(510,156)
    for x,w,title,hue in [(5,160,"01   Three camera passes",SKY),
                           (172,150,"02   Recover the head",AQUA),
                           (329,176,"03   Reconstruct the surface",SUN)]:
        p.wide(x,10,w,title,hue)
    p.tile("passes",5,22,160,65)
    p.tile("inputs",5,90,160,52,fit=True)
    p.tile("selection",172,22,150,65)
    for i,k in enumerate(["level","combined"]):
        p.tile(k,172+76*i,90,74,52,fit=True)
    for i,k in enumerate(["points","surf","texture","scan"]):
        x,y=329+(i%2)*89,22+(i//2)*68
        p.tile(k,x,y,87,65 if i<2 else 52,fit=i>=2)
    p.text(85,149,"High, eye-level and low views",7.55,GRAY)
    p.text(247,149,"One pass   →   Three passes",7.55,GRAY)
    p.text(417,149,"Point cloud to textured head",7.55,GRAY)
    p.save(out,"capture_head")


def registration(out):
    p=Plate(246,75)
    for i,(key,lab) in enumerate([("offset","Offset"),("fit","ICP fit"),("fragments","Fragments"),
                                  ("projection","Projection"),("attached","Attached")]):
        x=1+i*49.2
        p.tile(key,x,0,47,56)
        p.text(x+23.5,65,lab,7.1,INK)
    p.save(out,"registration_frames")



def curls(out):
    p = Plate(246, 152)
    patch = (94, 103, 285, 200)
    for i, (key, title, color) in enumerate([("planner_side", "StrandPlan (Ours)", TEAL),
                                            ("target_side", "Short curly target", MUTE)]):
        x = 1+i*124
        p.text(x+60, 6, title, 8.45, color, True)
        a, b, r = p.tile(key, x, 13, 120, 72, PHOTO, fit=True)
        l, t, u, v = patch
        p.box(a+l*r, b+t*r, (u-l)*r, (v-t)*r, "none", "white", .75)
        for mid, end in [(a+l*r, x), (a+u*r, x+120)]:
            p.line(mid, b+v*r, end, 90, "#b9ccca", .65)
        p.tile(key, x, 90, 120, 61, PHOTO, patch)
    p.save(out, "curl_detail")



def cuts(out):
    p = Plate(512, 141)
    p.paper(379,141)
    p.head(6, 367, "Two guide planes on the same strand", SUN)
    p.head(386, 125, "Fitting penalty", GOLD)
    for i, (name, title, length) in enumerate([
            ("original", "Original strand", 580), ("horizontal", "First guide", 355),
            ("oblique", "Second guide", 263), ("retained", "Retained length", 263)]):
        x = 5+i*93
        p.tile(name, x, 17, 91, 90)
        if i:
            # Translate the film's embedded strand identifier at the leader line.
            p.box(x+58, 5.6+17, 31, 9, "#1a0f12")
            p.text(x+73.5, 27, r"Strand $i$", 6.7, "#ffe2a8")
        p.text(x+45.5, 115, title, 7.9, WHITE, True)
        p.box(x+2, 128, 45, 3.6, "#354051")
        p.box(x+2, 128, 45*length/580, 3.6, [SUN, CORAL, SKY, AQUA][i])
        p.text(x+87, 129, f"{length} mm", 7.7, GRAY, False, "right")
    p.text(386, 23, r"Loss (mm$^2$)", 7.3, MUTE, False, "left")
    for val in [0, 1250, 2500]:
        y = 105-val*68/2500
        p.line(408, y, 506, y, LINE, .5)
        p.text(405, y, str(val), 6.7, MUTE, False, "right")
    p.line(457, 37, 457, 105)
    for sign, color, a in [(-1, GOLD, 25), (1, TEAL, 1)]:
        t = np.linspace(0, 10, 100)
        p.ax.plot(457+sign*t*4.9, 105-t**2*a*68/2500, lw=1.5, color=color, zorder=7)
        p.ax.scatter([457+sign*49], [105-100*a*68/2500], s=11, c=color, zorder=7)
    for e in [-10, 0, 10]:
        p.text(457+e*4.9, 114, str(e).replace("-", "−"), 7.1, MUTE)
    p.text(450, 130, "Length error (mm)", 7.9)
    p.text(434, 47, r"$25e^2$", 9.2, GOLD)
    p.text(439, 59, "Overcut", 7.1, GOLD)
    p.text(482, 79, r"$e^2$", 9.2, TEAL)
    p.text(482, 91, "Excess", 7.1, TEAL)
    p.save(out, "cut_guides")



def ladder(out):
    p=Plate(510,169)
    p.paper(510,169)
    specs=json.loads((BASE/"scan_ladder"/"frames.json").read_text())["conditions"]
    for i,(key,c,s) in enumerate(zip(["source","length","rod","plan"],[SKY,SUN,VIOLET,AQUA],specs)):
        x=6+i*126
        p.wide(x,10,119,s["title"],c)
        p.tile(key+"_groom",x,21,65,72)
        p.text(x+92,37,"Mean IoU",7.3,GRAY)
        p.text(x+92,53,f'{s["iou"]:.3f}',12.25,c,True)
        p.box(x+70,66,44,3.4,"#33455b")
        p.box(x+70,66,44*s["iou"],3.4,c)
        if i:
            p.text(x+92,81,f'+{s["iou"]-specs[i-1]["iou"]:.3f}',7.6,c)
        for j,view in enumerate(("front","side","top")):
            a=x+40*j
            p.tile(key+"_"+view,a,96,39,39)
            p.text(a+19.5,142,view.capitalize(),7.05,GRAY)
    p.line(6,149,504,149,"#40536a",.5)
    for x,label,color in [(13,"Prediction only","#f4da77"),(117,"Target only","#83c9ff"),
                          (204,"Overlap",WHITE)]:
        p.box(x,155,8,6,color)
        p.text(x+12,158,label,7.45,GRAY,False,"left")
    p.text(503,158,"+   Change from the preceding column",7.35,GRAY,False,"right")
    p.save(out,"scanhead_comparison")


def gallery(out):
    p=Plate(502,328)
    p.paper(502,131)
    p.wide(6,10,184,"Agent and editing tools",VIOLET)
    p.tile("tool",6,22,184,103,fit=True)
    p.wide(198,10,298,"Tool calls in the film",VIOLET)
    for j,(key,label) in enumerate([("preview","Preview"),("commit","Commit"),("applyRod","Set rods"),
                                    ("score","Evaluate"),("finalize","Finish")]):
        x=198+60*j
        if j in (0,1,3):
            # Keep the highlighted bust centered for the narrow action sequence.
            u=0 if j==3 else 181
            p.tile(key,x,26,57,76,window=(u,0,u+273,327))
        else:
            p.tile(key,x,26,57,76)
        p.text(x+28.5,114,label,7.3,WHITE,True)
    p.head(2,498,"Scanned-head comparison",INK,143,8.7)
    for j,label in enumerate(["Front","Side","Rear","Crown"]):
        p.text(206+84*j,143,label,7.9,MUTE,True)
    for i,(title,detail,color) in enumerate([
            ("Target","Short curly groom",MUTE),
            ("StrandPlan (Ours)","Uncapped trim   ·   IoU 0.846",TEAL),
            ("Opus","30 mm cap   ·   IoU 0.810",PURPLE)]):
        y=154+58*i
        x=165
        p.text(4,y+18,title,9.05,color,True,"left")
        p.text(4,y+35,detail,7.65,MUTE,False,"left")
        if i:p.line(2,y-2,500,y-2,LINE,.5)
        for j,view in enumerate(["front","profile","rear","crown"]):
            if i<2:
                p.tile(("target" if i==0 else "pred")+"_"+view,x+84*j,y,82,54,fit=True)
            else:
                p.tile("agent_result",x+84*j,y,82,54,window=(j*208,0,j*208+208,212),fit=True)
    p.save(out,"agent_views")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--output-dir", type=Path, required=True)
    ap.add_argument("--example", type=Path, default=BASE/"architecture"/"strand_example.json")
    ap.add_argument("--curves", type=Path, default=BASE/"architecture"/"strand_curves.json")
    ap.add_argument("--data", type=Path, default=BASE/"operator_context"/"scored_roots.npz")
    ap.add_argument("--records", type=Path, default=BASE.parent/"transfer")
    ap.add_argument("--winding",type=Path,help="Directory of matched portraits and measurements for Figs. 4 and 9")
    ap.add_argument("--trim",type=Path,help="Directory of masks and measurements for Fig. 10")
    args=ap.parse_args()
    out=args.output_dir
    out.mkdir(exist_ok=True,parents=True)
    for render in [teaser,inputs,evidence,build_strands,registration,capture,curls,cuts,ladder,gallery]:
        render(out)
    method.build(out/"modular_method",args.example,args.curves,args.data,
                 args.records/"big_wavy1_to_short_curly1.json",args.winding or method.SCANS)
    context.draw(out/"operator_context",args.data,args.records)
    clean_svg(out/"operator_context.svg")
    if args.winding is not None:
        from winding_film.draw import draw as render_winding
        render_winding(args.winding,out/"winding_film")
    if args.trim is not None:
        from trim_diagnostic.draw import draw as render_trim
        render_trim(args.trim,out/"trim_diagnostic")
