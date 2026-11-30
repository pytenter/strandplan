"""Typeset the reconstruction-to-planning plate from lossless project-film crops."""
import argparse
import hashlib
import io
import json
from pathlib import Path
import shutil
import subprocess
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from PIL import Image

HERE = Path(__file__).resolve().parent
SPEC = json.loads((HERE / "frames.json").read_text())

def extract(source, prog):
    if hashlib.sha256(source.read_bytes()).hexdigest() != SPEC['video_sha256']:
        raise ValueError("The input does not match the recorded team film")
    if prog is None:
        prog = shutil.which("ffmpeg")
    if not prog:
        from imageio_ffmpeg import get_ffmpeg_exe
        prog = get_ffmpeg_exe()
    for entry in SPEC['panels']:
        frame = entry['frame']
        command = [prog, '-v','error','-i',str(source),'-vf',f'select=eq(n\\,{frame})',
                   '-frames:v','1','-fps_mode','vfr','-f','image2pipe','-c:v','png','pipe:1']
        with Image.open(io.BytesIO(subprocess.check_output(command))) as image:
            if list(image.size) != SPEC['video_size']:
                raise ValueError("Unexpected input dimensions")
            image.crop(entry['crop_ltrb']).save(HERE/'crops'/(entry['id']+'.png'))

def draw(output):
    plt.rcParams.update({'font.family':'DejaVu Sans','pdf.fonttype':42,'pdf.compression':9})
    width, height = 510, 112
    fig = plt.figure(figsize=(width/72,height/72),facecolor='white')
    for left,right,heading,color in [(2,251,'Surface orientation from image evidence','#A8B8BA'),
                                     (260,508,'From a direction field to a strand','#16736F')]:
        fig.text(left/width,1-5/height,heading,ha='left',va='center',size=8.65,
                 color='#20363D',weight='bold')
        fig.add_artist(Line2D([left/width,right/width],[1-13/height]*2,
                              color=color,lw=.8,transform=fig.transFigure))
    for start,panel in zip([2,86,170,260,344,428],SPEC['panels']):
        x,y,w,h = start,18,80,76
        ax=fig.add_axes([x/width,1-(y+h)/height,w/width,h/height])
        with Image.open(HERE/'crops'/(panel['id']+'.png')) as crop:
            ax.imshow(crop,interpolation='lanczos',aspect='equal')
        ax.set_axis_off()
        fig.text((x+w/2)/width,1-103/height,panel['label'],ha='center',va='center',size=7.35,color='#20363D')
    output.parent.mkdir(exist_ok=True,parents=True)
    fig.savefig(output.with_suffix('.pdf'),dpi=320,metadata={'Creator':'StrandPlan'})
    fig.savefig(output.with_suffix('.png'),dpi=232)
    plt.close(fig)

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output',type=Path,required=True,help='Output filename stem')
    parser.add_argument('--video',type=Path,help='Optional original MP4 for restoring the crops')
    parser.add_argument('--ffmpeg',default=None)
    args=parser.parse_args()
    if args.video:
        extract(args.video,args.ffmpeg)
    draw(args.output)
