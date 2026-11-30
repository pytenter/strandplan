"""Draw the effect of a final-trim limit on one material strand and on silhouette IoU."""
import argparse
import json
from pathlib import Path

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.colors import to_rgb
from matplotlib.patches import Rectangle
import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parent
INK, MUTED, TRIM = '#20363D', '#52666D', '#976027'
RULE = '#C3D0D0'
BACKGROUND, TARGET, PREDICTED, OVERLAP = '#20282f', '#6db3eb', '#f4cd70', '#efeeeb'
W, H = 510, 186
VIEWS = ('front', 'side', 'top')


def draw(scored, output):
    d = json.loads((scored / 'measurements.json').read_text())
    palette = np.rint(255*np.array([to_rgb(c) for c in (BACKGROUND,TARGET,PREDICTED,OVERLAP)])).astype('uint8')
    plt.rcParams.update({'font.family':'DejaVu Sans','pdf.fonttype':42,'svg.fonttype':'none',
                         'image.composite_image':False})
    fig = plt.figure(figsize=(W/72,H/72),facecolor='white')
    ax = fig.add_axes([0,0,1,1],xlim=(0,W),ylim=(H,0),aspect='equal')
    ax.set_axis_off()

    def text(x,y,label,size=8.0,color=INK,bold=False,align='left'):
        ax.text(x,y,label,fontsize=size,fontweight='bold' if bold else 'normal',
                color=color,ha=align,va='center')

    def line(x1,y1,x2,y2,color=RULE,lw=.7):
        ax.plot([x1,x2],[y1,y2],color=color,lw=lw,solid_capstyle='butt')

    text(3,7,'Final trim on one strand',10.4,bold=True)
    text(190,7,'Silhouette overlap on the held-out wig',10.4,bold=True)
    line(3,18,179,18,TRIM,1.0)
    line(190,18,507,18,INK,1.0)
    text(3,29,f'{d["before_trim_mm"]:.1f} mm before the final trim',7.8,MUTED)
    x0,step,mask_w = 198,105,69
    positions = [x0+j*step for j in range(3)]
    for x,view in zip(positions,VIEWS):
        text(x+mask_w/2,29,view.capitalize(),8.6,bold=True,align='center')
    for i,(mode,setting,style) in enumerate((('capped','30 mm cap',(0,(2.4,1.4))),('uncapped','Uncapped','-'))):
        y = 36 + 64*i
        rec = d['conditions'][mode]
        text(3,y+12,setting,9.3,TRIM,bold=True)
        text(3,y+28,f'{rec["retained_mm"]:.1f} mm retained',8.1,INK,bold=True)
        text(3,y+41,f'{rec["removed_mm"]:.1f} mm removed',7.55,MUTED)
        # Identical origin, physical scale and oblique camera in both rows.
        points = np.asarray(rec['root_to_tip_mm'])
        x,ycurve = points.T * .64
        x += 135
        ycurve += y+8
        ax.plot(x,ycurve,ls=style,lw=1.55,color=TRIM)
        ax.plot(x[0],ycurve[0],'o',ms=3.2,mfc='white',mec=INK,mew=.8)
        ax.plot(x[-1],ycurve[-1],'o',ms=2.8,mfc=TRIM,mec=TRIM,mew=.5)
        for x,view in zip(positions,VIEWS):
            with Image.open(scored/f'{mode}_{view}.png') as im:
                encoded = np.array(im)
            h,w = encoded.shape
            mask_h = mask_w * h / w
            ax.imshow(palette[encoded],extent=(x,x+mask_w,y+mask_h,y),interpolation='nearest')
            text(x+mask_w/2,y+mask_h+5.8,f'IoU {rec["iou"][view]:.3f}',7.65,bold=True,align='center')
    line(3,98,507,98)
    line(184,24,184,159)
    line(3,164,507,164)
    # The two endpoints are the same data points as the open and filled symbols in each row.
    for x,fill,label in [(5,'white','Root'),(52,TRIM,'Trimmed tip')]:
        ax.plot(x+1,176,'o',ms=3.8,mfc=fill,mec=INK if fill=='white' else TRIM,mew=.85)
        text(x+9,176,label,7.5,MUTED)
    for x,col,label in [(190,TARGET,'Target only'),(288,PREDICTED,'Prediction only'),(410,OVERLAP,'Overlap')]:
        ax.add_patch(Rectangle((x,171.6),9,8.4,edgecolor=BACKGROUND,facecolor=col,linewidth=.6))
        text(x+14,176,label,7.6,MUTED)
    output.parent.mkdir(parents=True,exist_ok=True)
    for ext in ('pdf','svg','png'):
        fig.savefig(output.with_suffix('.'+ext),dpi=300)
    plt.close(fig)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--scored',type=Path,default=HERE/'scored')
    parser.add_argument('--output',required=True,type=Path)
    args=parser.parse_args()
    draw(args.scored,args.output)
