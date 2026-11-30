"""Export the matched trim-cap comparison from the long-to-short evaluation cache."""
import argparse
import hashlib
import json
from pathlib import Path
import sys

import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parent
FIGURES = HERE.parent
sys.path.insert(0, str(FIGURES))
from architecture.extract_strand import projected
from view_masks import evaluation

TASK = 'big_wavy1_to_short_curly1'
MODES = {'capped': ('capped64', 'capped'), 'uncapped': ('free64', 'full')}
VIEWS = ('front', 'side', 'top')


def extract(work, reports, output):
    report = json.loads((reports / (TASK + '.json')).read_text())
    example = json.loads((FIGURES / 'architecture/strand_example.json').read_text())
    source_id = example['scored_wig_id_zero_based']
    output.mkdir(parents=True, exist_ok=True)
    masks, common_crops = {}, {}
    record = {'transfer': TASK, 'strand_id': source_id, 'conditions': {}}
    with np.load(work / (TASK + '.npz')) as cache:
        source_ids = cache['ids']
        record['n_source'] = len(source_ids)
        record['n_target'] = len(cache['target64'])
        source_hash = hashlib.sha256(source_ids.astype('<i8').tobytes()).hexdigest()
        assert source_hash == report['source_id_sha256'] == example['source_id_sha256']
        record['source_ids_sha256'] = source_hash
        matches = np.flatnonzero(source_ids == source_id)
        assert len(matches) == 1 and source_id not in cache['fit_ids']
        i = int(matches[0])
        kept = float(cache['keep'][i]) * 1000
        goal = float(cache['goal'][i]) * 1000
        record['before_trim_mm'] = kept
        target_masks = evaluation.masks(cache['target64'], cache['center'])
        root = cache['regular64'][i, 0]
        for mode, (shape_key, metrics_key) in MODES.items():
            geometry = cache[shape_key]
            np.testing.assert_allclose(geometry[i, 0], root, atol=2e-7, rtol=0)
            retained = min(goal, kept)
            if mode == 'capped':
                retained = max(retained, kept - 30)
            curves = projected(geometry[i] - root) * 1000
            scores = report['metrics'][metrics_key]['standard']
            record['conditions'][mode] = {'retained_mm': retained, 'removed_mm': kept-retained,
                                          'root_to_tip_mm': curves.tolist(), 'iou': scores}
            pred = evaluation.masks(geometry, cache['center'])
            for view in VIEWS:
                joint = target_masks[view].astype('uint8') + 2 * pred[view].astype('uint8')
                actual = (joint == 3).sum() / (joint != 0).sum()
                np.testing.assert_allclose(actual, scores[view], atol=1e-12, rtol=0)
                masks[mode, view] = joint
    # Center each view on the union of both conditions. All six panels share
    # the same physical magnification and keep every occupied pixel.
    for view in VIEWS:
        union = np.maximum(masks['capped', view], masks['uncapped', view])
        y, x = np.nonzero(union)
        common_crops[view] = (x.min(), y.min(), x.max()+1, y.max()+1)
    h = int(np.ceil(1.09 * max(max(b-t, (r-l)/1.35) for l,t,r,b in common_crops.values())))
    w = int(np.ceil(1.35*h))
    record['pixels_per_mm'] = .5
    record['windows_ltrb_pre_flip'] = {}
    for view, (l,t,r,b) in common_crops.items():
        x0, y0 = (l+r-w)//2, (t+b-h)//2
        record['windows_ltrb_pre_flip'][view] = [int(n) for n in (x0,y0,x0+w,y0+h)]
        for mode in MODES:
            original = masks[mode, view]
            tile = original[y0:y0+h, x0:x0+w]
            assert tile.shape == (h,w) and np.count_nonzero(tile) == np.count_nonzero(original)
            Image.fromarray(tile[::-1]).save(output / f'{mode}_{view}.png')
    (output/'measurements.json').write_text(json.dumps(record, indent=2)+'\n')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--work', required=True, type=Path)
    parser.add_argument('--metrics', type=Path, default=FIGURES.parent/'transfer')
    parser.add_argument('--output', type=Path, default=HERE/'scored')
    args=parser.parse_args()
    extract(args.work, args.metrics, args.output)
