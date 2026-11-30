"""Restore the visual-abstract and workflow crops from the documented originals."""
import argparse
import hashlib
import io
import json
from pathlib import Path
import subprocess
from PIL import Image

HERE=Path(__file__).resolve().parent

def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def restore(repo,video,ffmpeg,out):
    spec=json.loads((HERE/'sources.json').read_text())
    if digest(video)!=spec['video_sha256']:
        raise ValueError('Unexpected project film checksum')
    out.mkdir(exist_ok=True,parents=True)
    for row in spec['tiles']:
        if 'repository_path' in row:
            source=repo/row['repository_path']
            if digest(source)!=row['original_sha256']:
                raise ValueError('Unexpected image checksum for '+str(source))
            original=Image.open(source)
        else:
            index=row['video_frame_index']
            expression='select=eq(n\\,'+str(index)+')'
            command=[ffmpeg,'-v','error','-i',str(video),'-vf',expression,'-frames:v','1',
                     '-fps_mode','vfr','-f','image2pipe','-c:v','png','pipe:1']
            original=Image.open(io.BytesIO(subprocess.check_output(command)))
        with original:
            if list(original.size)!=row['original_size']:
                raise ValueError('Different source dimensions for '+row['tile'])
            original.crop(row['pixel_crop_ltrb']).save(out/(row['tile']+'.png'))

if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--repo',type=Path,required=True)
    ap.add_argument('--video',type=Path,required=True)
    ap.add_argument('--ffmpeg',default='ffmpeg')
    ap.add_argument('--output',type=Path,required=True)
    args=ap.parse_args()
    restore(args.repo,args.video,args.ffmpeg,args.output)
