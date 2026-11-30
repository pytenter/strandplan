"""Restore figure crops from the original team film using a frame manifest."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess
import tempfile
from PIL import Image

HERE=Path(__file__).resolve().parent

def restore(video, output, ffmpeg, manifest):
    spec=json.loads(manifest.read_text())
    if hashlib.sha256(video.read_bytes()).hexdigest()!=spec['video_sha256']:
        raise ValueError('The supplied film does not match the recorded SHA-256.')
    indices=sorted({row['frame'] for row in spec['panels']})
    filt='select='+'+'.join(f'eq(n\\,{i})' for i in indices)
    output.mkdir(exist_ok=True,parents=True)
    with tempfile.TemporaryDirectory() as temp:
        template=Path(temp)/'frame%03d.png'
        subprocess.run([ffmpeg,'-v','error','-i',str(video),'-vf',filt,
                        '-fps_mode','passthrough',str(template)],check=True)
        for panel in spec['panels']:
            path=Path(temp)/('frame%03d.png'%(indices.index(panel['frame'])+1))
            with Image.open(path) as im:
                im.crop(panel['crop_ltrb']).save(output/(panel['key']+'.png'))

if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--video',type=Path,required=True)
    ap.add_argument('--output',type=Path,default=HERE/'crops')
    ap.add_argument('--manifest',type=Path,default=HERE/'frames.json')
    ap.add_argument('--ffmpeg',default='ffmpeg')
    args=ap.parse_args()
    restore(args.video,args.output,args.ffmpeg,args.manifest)
