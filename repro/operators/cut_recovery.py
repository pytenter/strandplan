"""Fit known procedures on one strand sample; execute on a disjoint sample of the same wig."""
import argparse
import hashlib
import json
import platform
from dataclasses import asdict, replace
from pathlib import Path
import time

import numpy as np
import scipy

from hair_ops import io
from hair_ops.compose import Surface
from hair_ops.model import load_asset
from hair_ops.operators import execute
from hair_ops.planner import Options, fit_plan, from_state, keep_lengths
from hair_ops.planner.sample import valid_ids

FIT, TEST, SPLIT_SEED = 768, 3072, 20261121
PATCH = {"azimuth_deg": [37.0, 196.0]}


def reduced_state(state, ids):
    # These procedures use position/region selections; none use ID, jitter, or thinning.
    # Compact indices therefore leave execution invariant. Preserve the original fitted frame.
    return replace(state, current=[state.current[i] for i in ids], rest=[state.rest[i] for i in ids],
                   material_s=[state.material_s[i] for i in ids], roots=state.roots[ids],
                   root_normals=state.root_normals[ids], root_distance=state.root_distance[ids],
                   labels=state.labels[ids], colors_linear=state.colors_linear[ids])


def lengths_after(state, operations):
    # Operators replace curve entries, so copying lists is enough to isolate each program.
    clone = replace(state, current=list(state.current), rest=list(state.rest), material_s=list(state.material_s))
    for operation in operations:
        execute(clone, operation, Path("."))
    return clone.lengths()


def cases(sample):
    # Position the oblique guide near the hairstyle using only fit-sample points.
    guide_height = int(round(1000 * np.median(sample.point_at(.55 * sample.length)[:, 2])))
    plane = {"type": "cut_plane", "guide": {"type": "plane", "point_mm": [0, 0, guide_height],
                                             "normal": [.22, -.15, 1.0]}}
    return {
        "uniform": [{"id": "u1", "type": "cut_length", "length_mm": 75}],
        "sectional": [{"id": "s1", **plane},
                      {"id": "s2", "type": "cut_length", "length_mm": 52, "selection": PATCH}],
        "stationary": [{"id": "g1", "type": "cut_lifted",
                        "guide": {"type": "stationary", "point_mm": [0, -25, guide_height + 70]}},
                       {"id": "g2", "type": "cut_length", "length_mm": 64, "selection": {"regions": ["back"]}}],
        "smooth_map": None,
    }


def smooth_map(sample):
    angle = np.radians(sample.azimuth_deg)
    return np.minimum(sample.length, (78 + 25 * np.cos(2 * angle) + 10 * np.sin(3 * angle)) / 1000)


def metrics(result, target, source):
    err = 1000 * (result - target)
    return dict(mae_mm=float(np.mean(abs(err))), p95_abs_mm=float(np.percentile(abs(err), 95)),
                overcut_gt_2mm_percent=float(100 * np.mean(err < -2)),
                within_2mm_percent=float(100 * np.mean(abs(err) <= 2)),
                changed_fraction=float(np.mean(result < source - .000001)))


def fit_uniform(sample, target):
    # Includes doing nothing. All grid candidates have the same 20 mm root protection as the planner.
    grid = np.arange(20, int(np.ceil(1000 * sample.length.max())) + 1)
    keep = np.minimum(sample.length[None, :], grid[:, None] / 1000)
    err = keep - target[None, :]
    objective = np.mean(np.where(err < 0, 25.0, 1.0) * err * err, axis=1)
    best = int(np.argmin(objective))
    return [{"id": "baseline", "type": "cut_length", "length_mm": int(grid[best])}]


def run(root, wig):
    state = load_asset(root / "assets" / wig / "asset.json", root)
    usable = valid_ids(state)
    roots = np.stack([state.current[i][0] for i in usable])
    scalp = Surface(*io.read_obj(state.inputs["scalp"]["path"]))
    nearest = scalp.nearest(roots, chunk=4000)[0]
    rooted = usable[np.linalg.norm(nearest - roots, axis=1) <= .008]
    ids = np.random.default_rng(SPLIT_SEED).choice(rooted, FIT + TEST, replace=False)
    train_ids, test_ids = np.sort(ids[:FIT]), np.sort(ids[FIT:])
    assert np.intersect1d(train_ids, test_ids).size == 0
    fit_state, test_state = reduced_state(state, train_ids), reduced_state(state, test_ids)
    sample, test = from_state(fit_state), from_state(test_state)
    del state
    rows = []
    for name, truth in cases(sample).items():
        if truth is None:
            target, expected = smooth_map(sample), smooth_map(test)
        else:
            target = lengths_after(fit_state, truth)
            expected = lengths_after(test_state, truth)
        started = time.perf_counter()
        proposal = fit_plan(sample, target, Options(max_steps=5))
        elapsed = time.perf_counter() - started
        recovered = proposal.plan["operations"]
        baseline = fit_uniform(sample, target)
        predicted = lengths_after(test_state, recovered)
        error = np.abs(keep_lengths(test, recovered) - predicted)
        rows.append(dict(case=name, truth=truth, found=recovered, baseline=baseline, fit_seconds=elapsed,
                         target_changed_percent=float(100 * np.mean(expected < test.length - 1e-6)),
                         train=metrics(keep_lengths(sample, recovered), target, sample.length),
                         untouched=metrics(test.length, expected, test.length),
                         one_uniform=metrics(lengths_after(test_state, baseline), expected, test.length),
                         planned=metrics(predicted, expected, test.length),
                         execution_forward_max_diff_mm=float(1000 * error.max())))
        print(wig, name, [(k, round(rows[-1][k]["mae_mm"], 3)) for k in ("untouched", "one_uniform", "planned")], flush=True)
    return dict(fit=FIT, test=TEST, split_seed=SPLIT_SEED,
                valid_before_distance_filter=len(usable), eligible_after_filter=len(rooted),
                root_distance_max_mm=8, root_distance_method="native first vertex to closest point on 10-nearest-centroid scalp triangles",
                options=asdict(Options(max_steps=5)),
                original_ids_sha256={key: hashlib.sha256(x.astype("<i8").tobytes()).hexdigest()
                                     for key, x in [("eligible", rooted), ("train", train_ids), ("test", test_ids)]},
                inputs={k: v["sha256"] for k, v in fit_state.inputs.items()}, rows=rows)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(__doc__)
    parser.add_argument("--assets-root", type=Path, required=True, help="Repository containing assets/<wig>/asset.json and meshes/hair.")
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    report = dict(commit="f176ccbb435a6845f9b78901d035aa7b8a0d278d", numpy=np.__version__, scipy=scipy.__version__,
                  python=platform.python_version(), wigs={})
    for name in ("big_wavy1", "short_curly1"):
        report["wigs"][name] = run(args.assets_root.resolve(), name)
        args.out.write_text(json.dumps(report, indent=2) + "\n")
