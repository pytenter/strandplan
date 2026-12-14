"""StrandPlan overview. Build with the bundled measured example and film crops."""
import argparse
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap, Normalize
from matplotlib.patches import Circle, FancyArrowPatch, FancyBboxPatch, Polygon, Ellipse
import numpy as np

HERE = Path(__file__).resolve().parent
BASE = HERE.parent
SCANS = BASE/"winding_film"/"scored"
FILM = BASE/"film_revision"/"crops"
ROOTS = BASE/"operator_context"/"scored_roots.npz"
REPORT = BASE.parent/"transfer"/"big_wavy1_to_short_curly1.json"
INK, GREY, WIRE = "#17293a", "#465b6b", "#516877"
TEAL, PURPLE, GOLD, BLUE = "#047774", "#754697", "#a25116", "#305f97"
LIGHT = "#bac8ce"
WIDTH, HEIGHT = 510,304


class Diagram:
    def __init__(self):
        self.fig=plt.figure(figsize=(WIDTH/72,HEIGHT/72),facecolor="white")
        self.ax=self.fig.add_axes((0,0,1,1),xlim=(0,WIDTH),ylim=(HEIGHT,0))
        self.ax.axis("off")

    def label(self,x,y,s,sz=8,color=INK,bold=False,align="center",**kw):
        return self.ax.text(x,y,s,ha=align,va="center",fontsize=sz,color=color,
                            weight="bold" if bold else "normal",zorder=15,**kw)

    def line(self,X,Y,c=WIRE,w=.9,ls="-",z=6):
        self.ax.plot(X,Y,color=c,lw=w,ls=ls,zorder=z,solid_capstyle="round",
                     solid_joinstyle="round")

    def panel(self,x,y,w,h,fc,ec="none",r=5,lw=.65,z=1):
        patch=FancyBboxPatch((x,y),w,h,boxstyle=f"round,pad=0,rounding_size={r}",
                             facecolor=fc,edgecolor=ec,lw=lw,zorder=z)
        self.ax.add_patch(patch)
        return patch

    def arrow(self,x,y,u,v,color=WIRE,size=8,lw=1):
        self.ax.add_patch(FancyArrowPatch((x,y),(u,v),arrowstyle="-|>",mutation_scale=size,
                          lw=lw,shrinkA=0,shrinkB=0,color=color,zorder=9))

    def dot(self,x,y,r,c,edge=None,lw=.7):
        self.ax.add_patch(Circle((x,y),r,fc=c,ec=edge or c,lw=lw,zorder=11))

    def image(self,name,x,y,w,h,folder=FILM,box=None,fit=False):
        img=plt.imread(folder/(name+".png"))
        if box:
            l,t,r,b=box
            img=img[t:b,l:r]
        ih,iw=img.shape[:2]
        scale=(min if fit else max)(w/iw,h/ih)
        dx,dy=iw*scale,ih*scale
        a,b=x+(w-dx)/2,y+(h-dy)/2
        art=self.ax.imshow(img,extent=(a,a+dx,b+dy,b),interpolation="lanczos",zorder=4)
        if not fit:
            art.set_clip_path(self.panel(x,y,w,h,"none",r=2.7))
        return art

    def save(self,out):
        out.parent.mkdir(parents=True,exist_ok=True)
        for ext in (".pdf",".svg",".png"):
            dest=out.with_suffix(ext)
            self.fig.savefig(dest,dpi=360,facecolor="white")
            if ext==".svg":
                dest.write_text("\n".join(t.rstrip() for t in dest.read_text().splitlines())+"\n")
        plt.close(self.fig)


def entry(d,portraits):
    d.label(1,7,"(a)  Inverse planning",10.6,INK,True,"left")
    d.line([132,361],[7,7],LIGHT,.65)
    d.label(509,7,"From aligned grooms to a program",7.7,GREY,False,"right")
    d.image("forward_source",3,19,52,50,portraits,(165,30,780,898),True)
    d.label(29,76,"Source",8.3,INK,True)
    d.image("forward_target",3,86,52,44,portraits,(207,7,700,493),True)
    d.label(29,137,"Target",8.3,INK,True)
    d.line([54,60,60,54],[45,45,111,111],WIRE,1.05)
    d.dot(60,78,1.55,WIRE)
    d.arrow(60,45,75,45)
    d.arrow(60,111,75,111)


def fields(d,ex,curves):
    # In the upper branch, project the measured path without changing its aspect.
    d.panel(76,17,153,59,"#eaf7f5","#93c9c2")
    d.label(83,26,"Trace target flow",8.75,TEAL,True,"left")
    d.image("flow",82,34,37,37)
    d.arrow(121,52,130,52,TEAL,6.5)
    d.image("exit",132,34,37,37)
    i=curves["exit_sample"]
    a=np.array(curves["path"][:i+3])
    pts=np.c_[a[:,1],-a[:,0]]
    pts=(pts-(pts.min(0)+pts.max(0))/2)*.77+[198,46]
    d.line(*pts[:i+1].T,TEAL,1.7)
    d.dot(*pts[0],1.75,"white",TEAL,1)
    d.dot(*pts[i],2.1,GOLD)
    d.label(198,65,rf"$s_i={ex['exit_mm']:.0f}$ mm",7.65,TEAL,True)
    d.label(221,26,"Path exit",7.4,TEAL,False,"right")
    d.panel(76,83,153,60,"#f5effa","#c8adda")
    d.label(83,92,"Select rods",8.55,PURPLE,True,"left")
    d.image("zones",82,100,37,37)
    d.arrow(121,118,130,118,PURPLE,6.5)
    d.image("trimRod",132,100,37,37)
    # Projected rod with alternating front and occluded turns.
    d.panel(176,110,45,10,"#e4d9ef","#9a7bb5",3,.65)
    d.ax.add_patch(Ellipse((219.5,115),3.1,9.4,fc="#b8a0d2",ec="#9370ac",lw=.6,zorder=3))
    t=np.linspace(0,6*np.pi,151)
    x=182+t/(6*np.pi)*31
    y=115-7.1*np.cos(t)
    for j in range(6):
        k=slice(j*25,j*25+26)
        d.line(x[k],y[k],PURPLE if j%2==0 else "#ad91c3",1.3 if j%2==0 else .9,
               "-" if j%2==0 else (0,(1.5,1.6)))
    d.label(198,132,rf"$\eta_i={ex['eta']:.3f}$",7.75,PURPLE)
    d.label(221,92,"Reach ratio",7.05,PURPLE,False,"right")
    d.arrow(230,46,248,64,TEAL,7.4,1.25)
    d.arrow(230,113,248,94,PURPLE,7.4,1.25)


def length_map(d,ex,roots):
    d.panel(249,17,103,126,"#fff6e6","#eac587")
    d.label(300.5,26,"Length per root",8.8,GOLD,True)
    with np.load(roots,allow_pickle=False) as arr:
        xyz,g=arr["roots_mm"],arr["goal_mm"]
    row=ex["scored_row_zero_based"]
    assert len(g)==ex["test_sample_size"]==4096
    assert np.isclose(g[row],ex["bounded_goal_mm"])
    # Positive y points towards the back in this top view.
    scale=min(60/np.ptp(xyz[:,0]),61/np.ptp(xyz[:,1]))
    xy=(xyz[:,:2]-(xyz[:,:2].min(0)+xyz[:,:2].max(0))/2)*scale+[292,66]
    order=np.argsort(xyz[:,2])
    cmap=LinearSegmentedColormap.from_list("request",["#fee5a4","#f2a447","#c45225","#702240"])
    d.ax.scatter(*xy[order].T,s=1.22,c=g[order],cmap=cmap,norm=Normalize(0,200),
                 linewidths=0,rasterized=True,zorder=4)
    d.ax.imshow(np.linspace(0,200,200)[:,None],extent=(326,330,93,39),
                cmap=cmap,origin="lower",interpolation="nearest",zorder=3)
    d.label(332,40,"200+",6.6,GREY,False,"left")
    d.label(332,92,"0",6.7,GREY,False,"left")
    d.label(338,66,"mm",6.65,GREY)
    d.dot(*xy[row],2.3,INK,"white",.75)
    d.line([xy[row,0],xy[row,0],300.5],[xy[row,1]+3,99,103],GOLD,.8)
    d.label(300.5,130,rf"$g_i={ex['bounded_goal_mm']:.1f}$ mm",8.5,GOLD,True)
    d.line([256,345],[119,119],"#dfbb7d",.6)
    base,reach=ex["protected_base_mm"],ex["exit_mm"]
    d.label(300.5,110,r"$%d+(%d-%d)/\eta_i$" % (base,reach,base),8.3,GOLD)
    d.arrow(353,79,369,79,GOLD,8.2,1.25)



def guides(d,ex,report):
    d.panel(370,17,139,126,"#eef4fc","#9eb9d7")
    d.label(439.5,26,"Fit shared guides",8.9,BLUE,True)
    d.image("guide",376,36,55,42)
    # A translated bank of lifted rays intersects the same guide plane.
    root_x=np.linspace(440,456,6)
    root_y=44+.021*(root_x-447)**2
    d.ax.add_patch(Polygon([(454,72),(489,49),(504,54),(469,77)],closed=True,
                           facecolor="#f8dbb2",edgecolor="#c77d37",lw=.7,zorder=2))
    for j,(x,y) in enumerate(zip(root_x,root_y)):
        a,b=461.5+7*j,74.5-4.6*j
        d.line([x,a],[y,b],BLUE,.9)
        d.line([a,a+.22*(a-x)],[b,b+.22*(b-y)],"#899aab",.75,"--")
        d.dot(x,y,1.1,"white",BLUE)
        d.dot(a,b,1.25,GOLD)
    d.label(439.5,88,"30 mm trim reserve",7.85,BLUE,True)
    d.label(439.5,101,"25× penalty for overcutting",7.55,INK)
    d.line([377,502],[111,111],"#b9cce2",.65)
    d.label(439.5,122,f"{report['n_source_fit']} fitting roots",7.4,GREY)
    d.label(439.5,134,f"{len(ex['section_cut_sequence'])} cuts  ·  5 rod zones",8.0,BLUE,True)


def trace(d,cx,cy,j,c,curves):
    """Matched 2D projections. Apply one isotropic scale to each before/after pair."""
    if j==0:
        a,b=curves['source'],curves['post_cut']
    elif j==1:
        a,b=curves['path'][:curves['exit_sample']+1],curves['wound']
    else:
        a,b=curves['wound'],curves['uncapped']
    pair=[np.column_stack((np.asarray(k)[:,1],-np.asarray(k)[:,0])) for k in (a,b)]
    both=np.concatenate(pair)
    scale=min(100/np.ptp(both[:,0]),25/np.ptp(both[:,1]))
    middle=(both.max(0)+both.min(0))/2
    u,v=[(k-middle)*scale+[cx,cy] for k in pair]
    d.line(*u.T,"#899aa5",1.1,(0,(2.5,2.2)))
    d.line(*v.T,c,1.55)
    d.dot(*v[0],1.7,"white",INK,.8)
    d.dot(*v[-1],1.6,c)


def replay(d,ex,curves,portraits):
    d.label(1,158,"(b)  Forward replay",10.6,INK,True,"left")
    d.arrow(440,144,440,150,BLUE,7.2,1.05)
    d.panel(370,151,139,15,BLUE,r=3)
    d.label(439.5,158.5,"Cut-and-perm program",8.2,"white",True)
    d.line([369,64],[170,170],WIRE,.85)
    d.line([369,369,370],[170,158.5,158.5],WIRE,.85)
    d.dot(135,157.5,1.7,"white",INK,.85)
    d.label(141,158,"Root",7.45,GREY,False,"left")
    d.line([174,188],[158,158],"#899aa5",1,(0,(2,1.8)))
    d.label(192,158,"Prior shape or path",7.4,GREY,False,"left")
    d.line([284,298],[158,158],TEAL,1.45)
    d.label(302,158,"Edited strand",7.4,GREY,False,"left")
    stages=[
        ("Section cut",TEAL,"#e2f4f1",["lift","cut"],
         f"{ex['source_length_mm']:.1f} → {ex['post_cut_material_mm']:.1f} mm"),
        ("Style and wind",PURPLE,"#f1e9fa",["lockSet","curl"],
         f"{ex['rod_diameter_mm']:g} mm rod  ·  {ex['rod_pitch_mm']:g} mm pitch"),
        ("Final trim",GOLD,"#fff0da",["mark","after"],
         f"{ex['post_cut_material_mm']:.1f} → {ex['final_material_mm']:.1f} mm")]
    for i,(name,c,fc,names,number) in enumerate(stages):
        x=1+138*i
        cx=x+63
        d.arrow(cx,170,cx,177,c,7.4,.95)
        if i:d.dot(cx,170,1.25,WIRE)
        d.panel(x,178,126,97,fc,r=4)
        d.label(cx,186,name,8.6,c,True)
        for j,k in enumerate(names):
            d.image(k,x+4+60*j,194,58,37)
        trace(d,cx,247,i,c,curves)
        d.label(cx,268,number,7.55,c,True)
        d.arrow(x+127,213,x+137,213,INK,7.5,1.0)
    d.label(463,186,"Edited groom",8.6,INK,True)
    d.image("forward_on",416,194,93,80,portraits,(199,0,700,500),True)
    d.line([1,509],[280,280],LIGHT,.6)
    d.label(2,292,"Material budget (mm)",8.4,INK,True,"left")
    start=117
    for label,key,c in [("Kept","final_material_mm",BLUE),("Trim","final_trim_removed_mm",GOLD),
                        ("Section cut","section_removed_mm",TEAL)]:
        value=ex[key]
        w=392*value/ex["source_length_mm"]
        d.panel(start,285,w-1,15,c,r=1.5)
        d.label(start+w/2,292.5,f"{label}  {value:.1f}",7.65,"white",True)
        start+=w
    assert np.isclose(start,509)


def build(out,example_path=HERE/"strand_example.json",curves_path=HERE/"strand_curves.json",
          roots=ROOTS,report_path=REPORT,portraits=SCANS):
    ex=json.loads(example_path.read_text())
    curves=json.loads(curves_path.read_text())
    report=json.loads(report_path.read_text())
    assert curves["source_id"]==ex["scored_wig_id_zero_based"]
    assert report["source_id_sha256"]==ex["source_id_sha256"]
    assert np.isclose(ex["exit_mm"],curves["exit_sample"]*curves["path_step_mm"])
    s0=ex["protected_base_mm"]
    assert np.isclose(s0+(ex["exit_mm"]-s0)/ex["eta"],ex["bounded_goal_mm"])
    plt.rcParams.update({"font.family":"DejaVu Sans","svg.fonttype":"none","pdf.fonttype":42,
                         "mathtext.fontset":"dejavusans","image.composite_image":False})
    d=Diagram()
    entry(d,portraits)
    fields(d,ex,curves)
    length_map(d,ex,roots)
    guides(d,ex,report)
    replay(d,ex,curves,portraits)
    d.save(out)


if __name__=="__main__":
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--output",type=Path,required=True)
    ap.add_argument("--example",type=Path,default=HERE/"strand_example.json")
    ap.add_argument("--curves",type=Path,default=HERE/"strand_curves.json")
    ap.add_argument("--data",type=Path,default=ROOTS)
    ap.add_argument("--report",type=Path,default=REPORT)
    ap.add_argument("--portraits",type=Path,default=SCANS)
    args=ap.parse_args()
    build(args.output,args.example,args.curves,args.data,args.report,args.portraits)
