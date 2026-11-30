"""Restore the figure crops and typeset the case illustrations."""
from pathlib import Path
import argparse
import hashlib
import json
import subprocess
import tempfile
from PIL import Image
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle

HERE = Path(__file__).resolve().parent
CROPS = HERE / 'crops'
INK = '#24353b'
TEAL = '#126d6d'
GOLD = '#d68c44'
GREY = '#50626c'
plt.rcParams.update({'font.family':'DejaVu Sans','pdf.fonttype':42})
def restore(repo,video,ffmpeg,out):
    spec=json.loads((HERE/'manifest.json').read_text())
    if hashlib.sha256(video.read_bytes()).hexdigest() != spec['video_sha256']:
        raise ValueError('Unexpected video checksum')
    rows=spec['panels']
    frames=sorted({row['frame'] for row in rows if 'frame' in row})
    with tempfile.TemporaryDirectory() as tmp:
        expression='select='+'+'.join('eq(n\\,'+str(i)+')' for i in frames)
        subprocess.run([ffmpeg,'-v','error','-i',str(video),'-vf',expression,'-fps_mode','passthrough',str(Path(tmp)/'%03d.png')],check=True)
        out.mkdir(parents=True,exist_ok=True)
        for row in rows:
            if 'frame' in row:
                f=Path(tmp)/('%03d.png'%(1+frames.index(row['frame'])))
            else:
                f=repo/row['original']
                if hashlib.sha256(f.read_bytes()).hexdigest()!=row['sha256']:
                    raise ValueError('Unexpected source image: '+str(f))
            with Image.open(f) as im:
                im.crop(row['ltrb']).save(out/(row['name']+'.png'))

class Plate:
    def __init__(self,w,h):
        self.w,self.h=w,h
        self.fig=plt.figure(figsize=(w/72,h/72),facecolor='white')
        self.ax=self.fig.add_axes([0,0,1,1],xlim=(0,w),ylim=(h,0))
        self.ax.set_aspect('equal'); self.ax.axis('off')
    def text(self,x,y,s,size=8,color=INK,bold=False,ha='left'):
        self.ax.text(x,y,s,fontsize=size,ha=ha,va='center',color=color,
                     weight='bold' if bold else 'normal')
    def line(self,x1,y1,x2,y2,color='#b8c4c4',lw=.6):
        self.ax.plot([x1,x2],[y1,y2],c=color,lw=lw)
    def tile(self,key,x,y,w,h,crop=None,box=None):
        image=Image.open(CROPS/(key+'.png'))
        if crop:
            image=image.crop(crop)
        iw,ih=image.size; scale=min(w/iw,h/ih)
        dw,dh=iw*scale,ih*scale; left=x+(w-dw)/2; top=y+(h-dh)/2
        self.ax.imshow(image,extent=(left,left+dw,top+dh,top),aspect='equal',interpolation='lanczos')
        if box:
            a,b,c,d=box
            self.ax.add_patch(Rectangle((left+a*scale,top+b*scale),(c-a)*scale,(d-b)*scale,
                               edgecolor='#F6F9F8',facecolor='none',linewidth=.85))
    def save(self,f):
        self.fig.savefig(f,dpi=330,metadata={'Creator':'StrandPlan'})
        plt.close(self.fig)

def failure(path):
    p=Plate(246,152)
    region=(115,105,268,230) # x,y in the matched 400 x 352 side portraits
    for x,name,title in [(2,'planner_side','Full program'),(126,'target_side','Target')]:
        p.text(x+59,6,title,8.6,color='#607682' if name=='target_side' else '#20363D',bold=True,ha='center')
        p.tile(name,x,14,117,77,box=region)
        p.tile(name,x,94,117,54,crop=region)
    p.save(path)

def registration(path):
    p=Plate(246,75)
    for j,(name,label) in enumerate([('offset','Initial offset'),('align','Align the busts'),('recipient','Fitted donor wig')]):
        x=2+82*j
        p.tile(name,x,1,77,57)
        p.text(x+38.5,66,label,7.1,color='#20363D',ha='center')
    p.save(path)

def gallery(path):
    p=Plate(502,328)
    p.text(2,7,'Editing tools in the project film',9.9,bold=True)
    p.line(2,16,500,16,TEAL,.8)
    for j,(name,label) in enumerate([('preview','Preview cut'),('add','Add cut'),('evaluate','Evaluate')]):
        x=2+j*108
        p.tile(name,x,22,101,58)
        p.text(x+50,87,label,7.7,ha='center')
    p.text(337,40,'Archived agent example',8.7,bold=True)
    p.text(337,56,'30 mm final-trim cap',7.8,color=GREY)
    p.text(337,70,'Final three-view IoU  0.810',7.8,color=GREY)
    p.text(2,105,'Matched views on the scanned recipient',9.9,bold=True)
    p.line(2,114,500,114,TEAL,.8)
    for j,label in enumerate(('Side','Rear','Top')):
        p.text(166+j*128,125,label,8.0,bold=True,ha='center')
    for i,(key,title,setting) in enumerate([('target','Target','Short curly wig'),('planner','Full program','Uncapped trim'),('agent','Agent edit','30 mm cap')]):
        y=133+i*65
        p.text(3,y+22,title,8.4,bold=True)
        p.text(3,y+36,setting,7.1,color=GREY)
        for j,view in enumerate(('side','rear','top')):
            p.tile(key+'_'+view,105+j*128,y,121,62)
    p.save(path)

if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--output-dir',type=Path,required=True)
    ap.add_argument('--repo',type=Path); ap.add_argument('--video',type=Path)
    ap.add_argument('--ffmpeg',default='ffmpeg')
    args=ap.parse_args()
    if bool(args.repo)!=bool(args.video):
        ap.error('--repo and --video must be supplied together')
    if args.video: restore(args.repo,args.video,args.ffmpeg,CROPS)
    args.output_dir.mkdir(parents=True,exist_ok=True)
    failure(args.output_dir/'curl_detail.pdf')
    registration(args.output_dir/'registration_frames.pdf')
    gallery(args.output_dir/'agent_views.pdf')
