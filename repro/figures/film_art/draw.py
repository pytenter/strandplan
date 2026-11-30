"""Typeset the visual abstract and method overview. Panels use the crops in sources.json."""
import argparse
import json
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch, Rectangle
import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parent
INK = '#1d303a'
MUTED = '#42555e'
TEAL = '#146c6c'
COPPER = '#9d542d'
RULE = '#b2bfc1'
plt.rcParams.update({'font.family':'DejaVu Sans', 'pdf.fonttype':42,
                     'pdf.compression':9, 'mathtext.fontset':'stix'})

class Plate:
    def __init__(self, height, computed=None):
        self.width, self.height = 512, height
        self.computed = computed
        self.fig = plt.figure(figsize=(self.width/72, height/72), facecolor='white')
        self.ax = self.fig.add_axes([0,0,1,1], xlim=(0,self.width), ylim=(height,0))
        self.ax.set_aspect('equal')
        self.ax.axis('off')

    def text(self,x,y,s,size=8,color=INK,weight='normal',align='left'):
        self.ax.text(x,y,s,ha=align,va='center',fontsize=size,color=color,weight=weight)

    def line(self,x0,y0,x1,y1,color=RULE,lw=.65):
        self.ax.plot([x0,x1],[y0,y1],color=color,lw=lw,solid_capstyle='butt')

    def arrow(self,x0,y0,x1,y1,color=TEAL):
        self.ax.add_patch(FancyArrowPatch((x0,y0),(x1,y1),arrowstyle='-|>',mutation_scale=6.6,
                                          lw=.86,color=color,shrinkA=0,shrinkB=0))

    def tile(self, name, x, y, w, h):
        directory=self.computed if name.startswith('mask_') and self.computed is not None else HERE/'tiles'
        im=np.array(Image.open(directory/(name+'.png')).convert('RGB'))
        if name.startswith('mask_'):
            alpha=np.where(np.all(im==255,axis=2),0,255).astype(np.uint8)
            im=np.dstack((im,alpha))
        # Fixed image aspect, centered inside a prescribed panel.
        scale=min(w/im.shape[1],h/im.shape[0])
        dw,dh=im.shape[1]*scale,im.shape[0]*scale
        left,top=x+(w-dw)/2,y+(h-dh)/2
        self.ax.imshow(im,extent=[left,left+dw,top+dh,top],interpolation='lanczos',aspect='equal')

    def save(self,path):
        path.parent.mkdir(parents=True,exist_ok=True)
        self.fig.savefig(path,dpi=330,metadata={'Creator':'StrandPlan'})
        plt.close(self.fig)

def operator_strip(path):
    p=Plate(92)
    for start,color,title,names in [
        (2,TEAL,'Cutting a crown section',[('raise','Elevate'),('cut','Cut to guide'),('release','Release')]),
        (264,COPPER,'Winding and releasing a lock',[('wind','Wind'),('withdraw','Withdraw rod'),('curl','Relax')])]:
        p.text(start,6,title,9.5,INK,'bold')
        p.line(start,14,start+246,14,color,.9)
        for idx,(stem,caption) in enumerate(names):
            x=start+83*idx
            image=np.array(Image.open(HERE.parent/'film_operations'/'crops'/(stem+'.png')))
            y=20; scale=min(80/image.shape[1],55/image.shape[0])
            w,h=image.shape[1]*scale,image.shape[0]*scale
            p.ax.imshow(image,extent=(x+(80-w)/2,x+(80+w)/2,y+(55+h)/2,y+(55-h)/2),
                        interpolation='lanczos',aspect='equal')
            p.text(x+40,83,caption,7.4,MUTED,align='center')
    p.save(path)


def helix(p,x,y,w,h):
    # Unwound lead followed by a helix along a common axis (schematic).
    theta=np.linspace(0,5.3*np.pi,310); advance=12+2.74*theta+6.4*np.sin(theta)
    px=x+advance
    py=y+20-9*np.cos(theta)
    p.line(x+2,y+20,x+w-2,y+20,'#95b2ad',.8)
    p.line(x+1,y+20,x+12,y+11,TEAL,1.7)
    p.ax.plot(px,py,color=COPPER,linewidth=1.8)
    low=y+37
    p.line(x+12,low,px[-1],low,MUTED,.7)
    for xi in (x+12,px[-1]):p.line(xi,low-2.5,xi,low+2.5,MUTED,.7)
    p.text((x+12+px[-1])/2,low+7,'Axial reach',6.7,MUTED,align='center')

def overview(path,computed=None):
    p=Plate(215,computed)
    p.text(2,7,'Inverse planning',10,INK,'bold')
    p.text(510,7,'Source strands and a registered target',7.4,MUTED,align='right')
    p.line(2,16,510,16,TEAL,1)
    xs=[2,133,264,395]; widths=[114,114,114,115]
    names=['Trace target flow','Find the volume exit','Budget material','Fit section guides']
    notes=['Follow local directions','Read the path length','Account for winding','Penalize overcutting']
    for i,x in enumerate(xs):
        cx=x+widths[i]/2
        if i==2:
            helix(p,cx-31,32,65,48)
        else:
            p.tile(['flow','exit',None,'plane'][i],cx-33,22,66,64)
        p.text(cx,94,names[i],8.4,INK,'bold','center')
        p.text(cx,106,notes[i],7.0,MUTED,align='center')
        if i!=3:p.arrow(x+109,54,x+128,54)
    p.line(450,112,450,118)
    p.line(450,118,360,118)
    p.text(254,118,'Guides, rods, styling paths and trim requests',7.15,TEAL,align='center')
    p.line(150,118,48,118)
    p.arrow(48,118,48,125)
    p.line(2,142,275,142,TEAL,.8)
    p.line(292,142,510,142,TEAL,.8)
    p.text(2,133,'Forward replay',9.4,INK,'bold')
    p.text(292,133,'Evaluation on held-out strands',9.4,INK,'bold')
    example=json.loads(((computed or HERE)/'lock.json').read_text())
    curves=[np.asarray(example[key]) for key in ('cut','wind','trim')]
    all_points=np.concatenate(curves)
    span=np.ptp(all_points,axis=0)
    scale=min(69/max(span[0],1e-12),40/max(span[1],1e-12))
    center=(all_points.max(0)+all_points.min(0))/2
    for j,(x,points,label) in enumerate(zip([44,143,235],curves,['Section cut','Style and wind','Final trim'])):
        def view(data):return (data-center)*scale+np.array([x,170])
        if j==2:
            a=view(curves[1]);p.ax.plot(*a.T,c='#9eacac',linestyle=':',lw=.88)
        a=view(points);p.ax.plot(*a.T,c=TEAL if j==1 else COPPER,lw=1.35)
        p.ax.plot(*a[0],'o',ms=2.6,mfc='white',mec=INK,mew=.65)
        p.text(x,200,label,7.8,INK,'bold','center')
    p.arrow(80,169,99,169)
    p.arrow(176,169,195,169)
    scores=json.loads((HERE.parents[1]/'transfer/big_wavy1_to_short_curly1.json').read_text())['metrics']['full']['standard']
    for i,(v,label) in enumerate([('front','Front'),('side','Side'),('top','Top')]):
        x=296+72*i
        p.tile('mask_'+v,x+4,148,48,42)
        p.text(x+28,200,f'{label}  {scores[v]:.3f}',7.4,MUTED,align='center')
    p.save(path)

if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--output-dir',type=Path,required=True)
    ap.add_argument('--computed',type=Path,help='directory containing regenerated masks and lock.json')
    args=ap.parse_args()
    from opener import render as render_opener
    render_opener(HERE/'tiles', args.output_dir/'teaser.pdf')
    overview(args.output_dir/'overview.pdf',args.computed)
    operator_strip(args.output_dir/'operator_strip.pdf')
