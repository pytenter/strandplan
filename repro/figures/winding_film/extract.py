"""Regenerate the matched portraits and quantitative records from the scored wig replays."""
import argparse
import json
from pathlib import Path
import sys

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from qualitative import PANELS, ROWS, matched_camera, paired_detail
from teaser import render
from hair_ops.model import load_asset

ASPECT = .159*7.06/(.392*3.35)
KEYS = {'source': 'src64', 'off': 'style_trim64', 'on': 'free64', 'target': 'target64'}


def run(work, out, metrics):
    out.mkdir(exist_ok=True, parents=True)
    result = {}
    for group, (source, target) in zip(('forward','reverse'),ROWS):
        tag = source + '_to_' + target
        state = load_asset(work / source / 'design.json', work)
        scores = json.loads((metrics / (tag + '.json')).read_text())['metrics']
        with np.load(work / (tag + '.npz')) as cache:
            center = cache['center']
            assert all(cache[key].shape == (4096,64,3) for key in PANELS)
            # Both replays and the independent target use a shared projection.
            camera = matched_camera([cache[key] - center for key in PANELS], ASPECT)
            record = {}
            for short, key in KEYS.items():
                image = render(cache[key] - center, state.bust_v - center, state.bust_f, camera)
                image.save(out / f'{group}_{short}.png')
                depth = 1000*(center[2]-cache[key][:,-1,2])
                values = {'p90_depth_mm':float(np.percentile(depth,90))}
                if short in ('off', 'on'):
                    s = scores[{'on':'full','off':'style_trim'}[short]]
                    values.update(iou=s['standard']['mean'], hem_mm=s['hem_mm'])
                record[short] = values
            if group == 'forward':
                # Preserve the previous figure's near-median selection and projection.
                fig, ax = plt.subplots()
                paired_detail(ax,cache)
                record['paired_strands_mm'] = [
                    ax.lines[i].get_xydata().round(5).tolist() for i in (0,2)]
                plt.close(fig)
            result[group] = record
    (out / 'measurements.json').write_text(json.dumps(result,indent=2)+'\n')


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--work',type=Path,required=True)
    p.add_argument('--output',type=Path,default=HERE/'scored')
    p.add_argument('--metrics',type=Path,default=HERE.parents[1]/'transfer')
    a=p.parse_args()
    run(a.work,a.output,a.metrics)
