"""Recreate the workflow plate's three overlap masks from the held-out long-to-short sample."""
import argparse
from pathlib import Path
import json
import sys
import numpy as np
from PIL import Image

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent))
from view_masks import evaluation
from matplotlib.colors import to_rgb

# The archived workflow plate has its own matching white-background legend.
PALETTE = ["#ffffff", "#147e7c", "#dc8e43", "#526777"]

def main(work,output):
    tag='big_wavy1_to_short_curly1'
    with np.load(work/(tag+'.npz'),allow_pickle=False) as c:
        pred=evaluation.masks(c['free64'],c['center'])
        target=evaluation.masks(c['target64'],c['center'])
    scores=json.loads((HERE.parents[1]/'transfer'/(tag+'.json')).read_text())['metrics']['full']['standard']
    rgb=np.rint(255*np.array([to_rgb(color) for color in PALETTE])).astype('uint8')
    masks={name:target[name].astype('uint8')+2*pred[name].astype('uint8') for name in ('front','side','top')}
    size=0
    boxes={}
    for name,m in masks.items():
        assert np.isclose((m==3).sum()/(m!=0).sum(),scores[name],atol=1e-12,rtol=0)
        y,x=np.nonzero(m)
        boxes[name]=((x.min()+x.max())//2,(y.min()+y.max())//2)
        size=max(size,x.max()-x.min()+1,y.max()-y.min()+1)
    radius=int(np.ceil(size*.52))
    output.mkdir(parents=True,exist_ok=True)
    for name,m in masks.items():
        x,y=boxes[name]
        crop=m[y-radius:y+radius+1,x-radius:x+radius+1]
        Image.fromarray(rgb[crop[::-1]]).save(output/('mask_'+name+'.png'))

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--work',required=True,type=Path)
    parser.add_argument('--output',required=True,type=Path)
    args=parser.parse_args()
    main(args.work,args.output)
