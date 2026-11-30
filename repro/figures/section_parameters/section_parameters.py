"""Draw the supplementary rod / section-guide parameter plate from the transfer records."""
import argparse
import json
import math
from pathlib import Path

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, FancyBboxPatch

W,H=510,182
INK='#20343D'
MUTED='#485D67'
TEAL='#006D73'
VIOLET='#6A488F'
AMBER='#98500D'
BLUE='#2D5C8B'
ZONES=('fringe','top','left','right','back')

def load_rods(record):
    data=json.loads(record.read_text())
    return {op['id'].removeprefix('perm_'):(op['rod_diameter_mm'],op['pitch_mm'])
            for op in data['plan']['operations'] if op['type']=='perm'}

def reach(rod):
    diameter,pitch=rod
    return 100*pitch/math.hypot(math.pi*diameter,pitch)

def render(records,out):
    wc=load_rods(records/'big_wavy1_to_short_curly1.json')
    cw=load_rods(records/'short_curly1_to_big_wavy1.json')
    plt.rcParams.update({'pdf.fonttype':42,'font.family':'DejaVu Sans','svg.fonttype':'none'})
    fig=plt.figure(figsize=(W/72,H/72),facecolor='white')
    ax=fig.add_axes([0,0,1,1],xlim=(0,W),ylim=(H,0),aspect='equal')
    ax.axis('off')
    def rect(x,y,w,h,face,border='none',radius=0):
        if radius:
            patch=FancyBboxPatch((x,y),w,h,boxstyle=f'round,pad=0,rounding_size={radius}',
                                 facecolor=face,edgecolor=border,linewidth=.6)
        else: patch=Rectangle((x,y),w,h,facecolor=face,edgecolor=border,linewidth=.6)
        ax.add_patch(patch)
    def txt(x,y,value,size=7.6,color=INK,align='left',bold=False):
        ax.text(x,y,value,va='center',ha=align,fontsize=size,color=color,
                weight='bold' if bold else 'normal')
    def line(x0,y0,x1,y1,color,lw=.6,ls='-'):
        ax.plot([x0,x1],[y0,y1],color=color,lw=lw,ls=ls,solid_capstyle='round')
    def marker(x,y,shape,color,ms=4.3):
        ax.plot(x,y,shape,ms=ms,mfc=color,mec='white',mew=.35)
    rect(.5,.5,285,181,'#F4F9F9','#A9C9C9',6)
    rect(291.5,.5,218,181,'#FAF6F1','#DDC8B2',6)
    txt(8,12,'A',8.8,TEAL,bold=True)
    txt(22,12,'From rod geometry to axial reach',9.4,bold=True)
    line(8,22,278,22,'#9BBABB')
    txt(299,12,'B',8.8,AMBER,bold=True)
    txt(313,12,'How the finishing margin works',9.4,bold=True)
    line(299,22,502,22,'#CEBBA8')
    # Two columns of stock settings and an aligned numerical comparison.
    txt(9,34,'Scalp zone',7.6,bold=True)
    txt(106,34,'Diameter × pitch',7.6,align='center',bold=True)
    txt(217,34,'Axial reach',7.6,align='center',bold=True)
    txt(72,48,'W → C',7.3,TEAL,'center',True)
    txt(132,48,'C → W',7.3,VIOLET,'center',True)
    txt(218,48,'per 100 mm wound',7.1,MUTED,'center')
    line(8,57,277,57,'#BDD1D2')
    lo,hi=84,96
    def mapx(v):return 172+(v-lo)/(hi-lo)*99
    top=66;dy=16
    for tick in (84,88,92,96):
        xx=mapx(tick)
        line(xx,61,xx,138,'#D9E2E3',.55)
        txt(xx,146,str(tick),7.1,MUTED,'center')
    for i,zone in enumerate(ZONES):
        y=top+i*dy
        txt(9,y,zone.capitalize(),7.7)
        for x,settings in [(72,wc),(132,cw)]:
            d,p=settings[zone];txt(x,y,f'{d:g} × {p:g}',7.5,align='center')
        a,b=mapx(reach(wc[zone])),mapx(reach(cw[zone]))
        line(a,y,b,y,'#9AA8B1',1.5)
        marker(a,y,'o',TEAL,4.9);marker(b,y,'s',VIOLET,4.6)
    line(8,154,277,154,'#BDD1D2')
    marker(13,166,'o',TEAL,5);txt(20,166,'Wavy to curly',7.3,TEAL)
    marker(95,166,'s',VIOLET,4.8);txt(102,166,'Curly to wavy',7.3,VIOLET)
    txt(275,166,'All lengths in mm',7.1,MUTED,'right')
    # Schematic example anchored to a material goal, a guide target and source length.
    txt(300,34,'One strand, in material coordinates',7.6,bold=True)
    txt(300,47,'100 mm requested',7.1,MUTED)
    txt(501,47,'150 mm available',7.1,MUTED,'right')
    # Schematic axis 100..150, with reserve spanning 100..130.
    x0,xend=310,489
    def gx(mm):return x0+(mm-100)*(xend-x0)/50
    line(gx(100),65,gx(150),65,'#B3BFC1',2.3)
    line(gx(100),65,gx(130),65,BLUE,3.0)
    for val,c in [(100,BLUE),(130,AMBER),(150,MUTED)]:
        line(gx(val),60,gx(val),70,c,1.3)
    txt((gx(100)+gx(130))/2,56,'30 mm reserve',7.1,BLUE,'center',True)
    for val,label in [(100,'100'),(130,'130'),(150,'150')]:
        txt(gx(val),77,label,7.1,MUTED,'center')
    txt(300,92,'Guide target = 130 mm',7.7,AMBER,bold=True)
    line(300,101,501,101,'#DBCBBA')
    for x,s in [(302,'Cut keeps'),(377,'Fit cost (mm²)'),(458,'After trim')]:
        txt(x,111,s,7.2,bold=True)
    # Compare two opposite signed errors against the coarse target (130), with the
    # same 30 mm final-trim cap. All quantities here concern material length.
    for row,(guide,weight,tint) in enumerate([(120,25,'#F8EBDB'),(140,1,'#EDF1F6')]):
        y=126+row*17
        rect(300,y-7,201,14,tint,radius=2)
        penalty=weight*(guide-130)**2
        kept=max(100,guide-30)
        txt(304,y,f'{guide} mm',7.4)
        txt(378,y,f'{penalty:,}',7.4,AMBER if weight==25 else BLUE,bold=True)
        txt(461,y,f'{kept} mm',7.4)
    txt(300,166,'Final trim capped at 30 mm per strand.',7.0,MUTED)
    out.parent.mkdir(exist_ok=True,parents=True)
    fig.savefig(out.with_suffix('.pdf'),dpi=330,metadata={'Creator':'StrandPlan'})
    fig.savefig(out.with_suffix('.png'),dpi=238)
    plt.close(fig)
if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--records',type=Path,default=Path(__file__).resolve().parents[2]/'transfer',
                    help='Directory of the two bundled transfer JSON reports')
    ap.add_argument('--output',type=Path,required=True)
    opts=ap.parse_args();render(opts.records,opts.output)
