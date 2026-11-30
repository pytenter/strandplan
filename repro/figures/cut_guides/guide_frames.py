"""Assemble the five cut-guide frames. Supply --video to restore the original crops."""
import argparse
import hashlib
import io
import json
from pathlib import Path
import subprocess

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parent
SPEC = json.loads((HERE / 'frames.json').read_text())
INK, MUTED, CUT = '#20363D', '#52666D', '#365E89'
TEAL, RUST = '#16736F', '#A44842'

def extract(video, ffmpeg):
    if hashlib.sha256(video.read_bytes()).hexdigest() != SPEC['video_sha256']:
        raise ValueError('Unexpected source film checksum')
    for row in SPEC['panels']:
        select = 'select=eq(n\\,' + str(row['frame']) + ')'
        cmd = [ffmpeg, '-v','error','-i', str(video),'-vf',select,'-frames:v','1',
               '-fps_mode','vfr','-f','image2pipe','-c:v','png','pipe:1']
        with Image.open(io.BytesIO(subprocess.check_output(cmd))) as source:
            assert list(source.size)==SPEC['dimensions']
            source.crop(tuple(row['crop'])).save(HERE/'crops'/row['file'])

def draw(output):
    plt.rcParams.update({'font.family':'DejaVu Sans','pdf.fonttype':42,'mathtext.fontset':'stix'})
    W,H=512,141
    fig=plt.figure(figsize=(W/72,H/72),facecolor='white')
    ax=fig.add_axes([0,0,1,1],xlim=(0,W),ylim=(H,0));ax.axis('off')
    def text(x,y,s,fs=8.0,col=INK,ha='left',bold=False):
        ax.text(x,y,s,ha=ha,va='center',fontsize=fs,color=col,weight='bold' if bold else 'normal')
    def rule(x,x2,y,color,width=.7):
        ax.plot([x,x2],[y,y],color=color,lw=width,solid_capstyle='butt')
    text(1,7,'Two guides on the same strand',9.2,INK,bold=True)
    text(397,7,'Fitting penalty',9.2,INK,bold=True)
    rule(1,385,15,CUT);rule(397,511,15,'#A8B8BA')
    xs=[1,98,195,292]
    colors=[MUTED,CUT,CUT,CUT]
    for j,(a,row,color) in enumerate(zip(xs,SPEC['panels'][:4],colors)):
        img=Image.open(HERE/'crops'/row['file']).convert('RGB')
        ax.imshow(np.array(img), extent=(a,a+92,108,19),aspect='auto',interpolation='lanczos')
        text(a+46,116,row['stage'],8,ha='center',bold=True)
        width=31
        bx=a+10;cy=132
        rule(bx,bx+width,cy,'#dbe1e1',2.2)
        rule(bx,bx+width*row['length_mm']/580,cy,color,2.8)
        text(bx+width+4,cy,str(row['length_mm'])+' mm',7.3,ha='left')
    g=SPEC['panels'][-1]
    img=Image.open(HERE/'crops'/g['file']).convert('RGB')
    ax.imshow(np.array(img),extent=(397,511,94,22),aspect='auto',interpolation='lanczos')
    text(403,103,'Too short',7.3,RUST)
    text(508,103,'Too long',7.3,TEAL,ha='right')
    text(454,119,'Equal error magnitudes',7.55,ha='center')
    text(454,131,'25 : 1 cost ratio',8,ha='center',bold=True)
    output.parent.mkdir(parents=True,exist_ok=True)
    fig.savefig(output.with_suffix('.pdf'),dpi=330,metadata={'Creator':'StrandPlan'})
    fig.savefig(output.with_suffix('.png'),dpi=220)
    plt.close(fig)

if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--video',type=Path)
    ap.add_argument('--ffmpeg',default='ffmpeg')
    ap.add_argument('--output',type=Path,required=True)
    args=ap.parse_args()
    if args.video:extract(args.video,args.ffmpeg)
    draw(args.output)
