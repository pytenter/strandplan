"""Reproduce full-source transfer and a held-out-curve test on one archived head fit.

See README.md for inputs. Run from any working directory.
"""
import argparse
import json
from pathlib import Path
import sys

import numpy as np


def point_mask(curves, offsets):
    return np.repeat(curves, np.diff(offsets))


# Include both zero-distance matches and the far tail.
THRESHOLDS_MM = np.r_[0.0, np.geomspace(0.001, 200.0, 600)]


def cdf(values):
    ordered = np.sort(values)
    counts = np.searchsorted(ordered, THRESHOLDS_MM, side='right')
    return {'vertices': len(values), 'cumulative_counts': counts.tolist(),
            'max_mm': float(ordered[-1])}


def support_distances(points, mapping):
    # cKDTree k-nearest results are already in increasing Euclidean distance.
    # Recompute nearest distance in small blocks to match correspondence().
    missing = mapping['missing']
    result = np.empty(len(missing), dtype=np.float32)
    for start in range(0, len(missing), 50000):
        block = slice(start, start + 50000)
        source = points[missing[block]].astype(float)
        anchor = mapping['kept'][mapping['neighbors'][block, 0]]
        result[block] = 1000 * np.linalg.norm(source - anchor, axis=1)
    return result


def holdout(source, offsets, ids, fitted, fit_offsets, seed, correspondence, transfer, distributions):
    # The fitted file stores only the complete, accepted source curves, in ID order.
    has_fit = np.isin(np.arange(len(offsets) - 1), ids)
    src = source[point_mask(has_fit, offsets)]
    rng = np.random.default_rng(seed)
    test = np.zeros(len(ids), dtype=bool)
    test[rng.choice(len(ids), len(ids) // 10, replace=False)] = True
    training = np.flatnonzero(~test)
    test_points = point_mask(test, fit_offsets)
    train_offsets = np.r_[0, np.cumsum(np.diff(fit_offsets)[training])]
    mapping = correspondence(src, fit_offsets, training)
    out, info = transfer(src, fit_offsets, training, fitted[~test_points], train_offsets, mapping)
    affine = np.array(info['affine'])
    predicted_affine = src[test_points] @ affine[:3] + affine[3]
    nearest = mapping['neighbors'][:, 0]
    nearest_residual = fitted[~test_points][nearest] - (mapping['kept'][nearest] @ affine[:3] + affine[3])
    distributions['heldout_support'] = cdf(support_distances(src, mapping))
    summary = {}
    for name, prediction in [('affine_only', predicted_affine),
                             ('affine_plus_nearest_residual', predicted_affine + nearest_residual),
                             ('affine_plus_residual', out[test_points])]:
        error = np.linalg.norm(prediction - fitted[test_points], axis=1) * 1000
        distributions[name] = cdf(error)
        test_counts = np.diff(fit_offsets)[test]
        per_curve = np.add.reduceat(error, np.r_[0, np.cumsum(test_counts)[:-1]]) / test_counts
        summary[name] = {
            'vertex_median_mm': float(np.median(error)),
            'vertex_p95_mm': float(np.quantile(error, .95)),
            'vertex_mean_mm': float(np.mean(error)),
            'curve_balanced_mean_mm': float(np.mean(per_curve)),
        }
    return dict(seed=seed, training_curves=len(training), test_curves=int(sum(test)),
                test_points=int(test_points.sum()), source_support_mm=info['source_neighbor_gap_mm'],
                errors=summary)


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--input', required=True, type=Path, help='root of restored photo_head archive')
    ap.add_argument('--out', required=True, type=Path)
    ap.add_argument('--write-hair', action='store_true', help='also save the complete .hair for figure rendering')
    args = ap.parse_args()
    sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'source'))
    from hair_ops import io
    from hair_ops.complete_hairstyle import correspondence, transfer_complete
    args.out.mkdir(parents=True, exist_ok=True)
    inputs = {
        'source': 'assets/team_hair/big_wavy1/connected_strands.hair',
        'fitted': 'outputs/me_long_wavy/long_wavy_fitted.hair',
        'ids': 'outputs/me_long_wavy/registration.npz',
    }
    expected = io.read_json(Path(__file__).with_name('input_hashes.json'))
    for path in inputs.values():
        if io.digest(args.input/path) != expected[path]:
            raise ValueError('Unexpected input checksum for '+path)
    src, off = io.read_hair(args.input/inputs['source'])
    fit, fo = io.read_hair(args.input/inputs['fitted'])
    with np.load(args.input/inputs['ids']) as reg:
        ids = reg['source_strand_ids'].astype(int)
        assert np.array_equal(np.diff(off), reg['source_counts'])
    assert np.all(np.diff(ids) > 0)
    assert np.array_equal(np.diff(off)[ids], np.diff(fo))
    mapping = correspondence(src, off, ids)
    out, info = transfer_complete(src, off, ids, fit, fo, mapping)
    info.pop('affine')
    info['fitted_points'] = len(fit)
    info['added_points'] = len(out) - len(fit)
    if args.write_hair:
        dest = args.out / 'full_big_wavy1.hair'
        io.write_hair(dest, out, off)
        info['serialized_sha256'] = io.digest(dest)
    distributions = {'thresholds_mm': THRESHOLDS_MM.tolist(),
                     'omitted_support': cdf(support_distances(src, mapping))}
    del mapping, out
    io.save_json(args.out/'full.json', info)
    print('Full-source transfer complete', flush=True)
    controlled = holdout(src, off, ids, fit, fo, 20261129, correspondence, transfer_complete, distributions)
    io.save_json(args.out/'holdout.json', controlled)
    io.save_json(args.out/'distributions.json', distributions)
    print(json.dumps(controlled, indent=2))


if __name__ == '__main__':
    main()
