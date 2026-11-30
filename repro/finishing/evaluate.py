"""Factorial test of styling freedom and dry-trim control at fixed structural cuts."""
import argparse
import importlib.util
import json
from pathlib import Path

import numpy as np

from hair_ops import restyle, styling
from hair_ops.target_style import curl_of

# Both modules are named evaluate.py; import the scoring helper by file.
spec = importlib.util.spec_from_file_location("transfer_scoring", Path(__file__).resolve().parents[1] / "transfer/evaluate.py")
metrics = importlib.util.module_from_spec(spec)
spec.loader.exec_module(metrics)

CAP = .030
MIN_KEEP = .002
ANGLE = np.deg2rad(35)
N_FIT = 1024


def unit(v, fallback):
    norm = np.linalg.norm(v, axis=-1, keepdims=True)
    return np.divide(v, norm, out=np.broadcast_to(fallback, v.shape).astype(float).copy(), where=norm > 1e-10)


def lead(q, keep):
    x = np.minimum(.010 / np.maximum(keep, 1e-10), 1.) * (q.shape[1] - 1)
    i = np.minimum(x.astype(int), q.shape[1] - 2)
    rows = np.arange(len(q))
    end = q[rows, i] + (x - i)[:, None] * (q[rows, i + 1] - q[rows, i])
    return unit(end - q[:, 0], [0., 0., 1.])


def oriented(q, guide, keep):
    """Rotate each entire source polyline about its root; preserve its intrinsic shape."""
    a, b = lead(q, keep), lead(guide, keep)
    cross = np.cross(a, b)
    ref_axis = np.eye(3)[np.argmin(np.abs(a), axis=1)]
    axis = unit(cross, unit(np.cross(a, ref_axis), [1., 0., 0.]))[:, None]
    radians = np.minimum(ANGLE, np.arctan2(np.linalg.norm(cross, axis=1), np.sum(a*b, axis=1)))[:, None, None]
    v = q - q[:, :1]
    return q[:, :1] + v * np.cos(radians) + np.cross(axis, v) * np.sin(radians) + axis * (v*axis).sum(2, keepdims=True) * (1-np.cos(radians))


def flow_headings(q, guide):
    """Follow the guide headings with the source's discrete segment lengths."""
    edge = np.diff(q, axis=1)
    target_t = unit(np.diff(guide, axis=1), unit(edge, [0., 0., 1.]))
    wander = np.cumsum(target_t * np.linalg.norm(edge, axis=2, keepdims=True), axis=1)
    return np.concatenate([q[:, :1], q[:, :1] + wander], axis=1)


def cut_by_guides(keep, target, zone, train):
    """Fit one retained length per section on a 2 mm grid, with a cumulative 30 mm cap."""
    floor = np.minimum(keep, np.maximum(MIN_KEEP, keep - CAP))
    pred = keep.copy()
    guides = {}
    for z in np.unique(zone):
        selected = zone == z
        idx = selected & train
        if z < 0 or not idx.any():
            continue
        grid = np.arange(MIN_KEEP, max(float(keep[idx].max()), MIN_KEEP) + .0021, .002)
        possible = np.minimum(keep[idx, None], np.maximum(floor[idx, None], grid))
        loss = np.abs(possible-target[idx, None]).mean(0)
        guide = grid[np.flatnonzero(np.isclose(loss, loss.min(), rtol=0, atol=1e-12))[-1]]
        pred[selected] = np.minimum(keep[selected], np.maximum(floor[selected], guide))
        guides[int(z)] = round(float(guide)*1000, 5)
    return pred, guides


def measure(q, ref, center):
    a, b = metrics.masks(q, center), metrics.masks(ref, center)
    views = {k: np.count_nonzero(a[k] & b[k])/np.count_nonzero(a[k] | b[k]) for k in a}
    curvature = np.array([curl_of(x)[0] for x in q])
    return {"iou":float(np.mean(list(views.values()))), "views":views,
            "curvature_inv_m":float(np.nanmedian(curvature)), "eligible_curves":int(np.isfinite(curvature).sum())}


def run(path):
    with np.load(path, allow_pickle=False) as cache:
        lengths, reach, keep, goal, zone = [cache[k] for k in ("lengths","reach","keep","goal","zone")]
        src, ref, center = [cache[k] for k in ("regular64","target64","center")]
        assert set(cache["ids"]).isdisjoint(cache["fit_ids"])
        traced = styling.resample_paths(cache["paths"], np.minimum(reach,keep))
    order = np.random.default_rng(113).permutation(len(keep))
    train = np.zeros(len(keep), bool)
    train[order[:N_FIT]] = True
    test = ~train
    ref = ref[np.random.default_rng(207).choice(len(ref), int(test.sum()), replace=False)]
    wanted = np.minimum(keep, np.maximum(np.minimum(keep, MIN_KEEP), goal))
    individual = np.maximum(wanted, keep-CAP)
    section, guides = cut_by_guides(keep, individual, zone, train)
    output = {"fit":int(train.sum()),"evaluation":int(test.sum()),"guide_lengths_mm":guides,
              "target":measure(ref,ref,center),"rows":[]}
    orig = src[test]
    for name, curves in (("rigid", oriented(orig,traced[test],keep[test])),
                         ("flow", flow_headings(orig,traced[test]))):
        edge_diff = np.linalg.norm(np.diff(curves,axis=1),axis=-1)-np.linalg.norm(np.diff(orig,axis=1),axis=-1)
        assert np.max(np.abs(edge_diff)) < 1e-7 and np.max(abs(curves[:,0]-orig[:,0])) < 1e-8
        for trim, final in (("individual",individual),("section",section)):
            final = final[test]
            clipped = restyle.truncate(curves,keep[test],final)
            assert np.min(keep[test]-final)>-1e-8 and np.max(keep[test]-final)<=CAP+1e-8
            output["rows"].append(dict(styling=name,trim=trim,**measure(clipped,ref,center),
                mean_trim_mm=float(np.mean(keep[test]-final)*1000),
                mean_abs_error_to_individual_mm=float(np.mean(abs(individual[test]-final))*1000)))
    return output


if __name__ == "__main__":
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--work",type=Path,required=True,help="transfer/evaluate.py cache directory")
    ap.add_argument("--output",type=Path,required=True)
    args=ap.parse_args()
    results={}
    for name in ("big_wavy1_to_short_curly1","short_curly1_to_big_wavy1"):
        results[name]=run(args.work / (name+".npz"))
    args.output.write_text(json.dumps(results,indent=2,allow_nan=False)+"\n")
