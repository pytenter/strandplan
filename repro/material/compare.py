"""Compare two geometric curl generators with a common material axis and trim."""
import argparse
import hashlib
import json
import sys
from pathlib import Path

import numpy as np
from hair_ops import compose, geometry, operators, perm_shape, restyle, styling, target_style
from hair_ops.model import load_asset

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "transfer"))
from evaluate import masks, WIGS


def material_axes(cache):
    lengths = cache["keep"]
    trace = styling.resample_paths(cache["paths"], np.minimum(lengths, cache["reach"]))
    edges = np.diff(trace, axis=1).astype(float)
    norm = np.linalg.norm(edges, axis=2)
    # The trace can stop just short of the requested length or at the reach cap.
    # Use its sampled directions, carrying the last valid one across repeated positions.
    headings = np.empty_like(edges)
    previous = cache["normals"].astype(float)
    for j in range(edges.shape[1]):
        ok = norm[:, j] > 1e-10
        previous[ok] = edges[ok, j] / norm[ok, j, None]
        headings[:, j] = previous
    roots = trace[:, :1].astype(float)
    curves = np.concatenate((roots, roots + np.cumsum(headings * (lengths / 63)[:, None, None], axis=1)), axis=1)
    return curves, lengths


def build(axis, lengths, normals, zone, rods, time_s, method):
    result = axis.copy()
    amount = operators.setting_amount(time_s)
    if time_s == 0 and method == "centered":
        return result
    for j, op in enumerate(rods):
        protect = op["root_protect_mm"] / 1000
        transition = op["transition_mm"] / 1000
        indices = np.flatnonzero((zone == j) & (lengths > protect + .015))
        if not len(indices):
            continue
        # Same discrete start in both methods. Round protection outward to the next material vertex.
        start = np.ceil(63 * protect / lengths[indices]).astype(int)
        if method == "centered":
            radius, pitch, _ = perm_shape.settled_helix(op["rod_diameter_mm"], op["pitch_mm"], time_s)
            result[indices] = perm_shape.settle(axis[indices], lengths[indices], normals[indices],
                radius=radius, pitch=pitch, handedness=op["handedness"], phase=np.pi,
                start_m=start * lengths[indices] / 63, transition_m=transition, lift_deg=0, smooth_m=0., centred=True)
        elif method == "integrated":
            k, tau = geometry.helix_parameters(op["rod_diameter_mm"], op["pitch_mm"], op["handedness"])
            for first in np.unique(start):
                chosen = indices[start == first]
                suffixes = [a for a in axis[chosen, first:]]
                # At phase pi the centered helix initially points opposite its projected surface normal.
                # Use the same inward reference as the rest-shape editor.
                edited = geometry.perm_batch(suffixes, -normals[chosen], curvature=k, torsion=tau,
                                              amount=amount, transition_m=transition)
                result[chosen, first:] = np.stack(edited)
        else:
            raise ValueError(method)
    return result


def measurements(curves, material):
    arc = np.linalg.norm(np.diff(curves, axis=1), axis=2).sum(1)
    error = 1000 * (arc-material)
    return {"mean_abs_length_mm": float(np.mean(abs(error))), "p95_abs_length_mm": float(np.percentile(abs(error), 95)),
            "max_abs_length_mm": float(np.max(abs(error)))}


def scored(curves, goal, center, reference_masks, field):
    views = masks(curves, center)
    iou = {v: float(np.sum(m & reference_masks[v]) / np.sum(m | reference_masks[v])) for v, m in views.items()}
    pts = curves[:,1:].reshape(-1,3)
    upper = field["low"] + (np.array(field["values"].shape) - 1) * field["step"]
    inside_grid = ((pts >= field["low"]) & (pts <= upper)).all(axis=1)
    sdf = compose.sample_grid(field, pts[inside_grid])
    return {**measurements(curves, goal), "iou": iou, "mean_iou": float(np.mean(list(iou.values()))),
            "evaluated_vertices_in_sdf_grid": int(inside_grid.sum()),
            "total_nonroot_vertices": len(pts), "negative_sdf_vertices": int((sdf < 0).sum())}


def run(source, work, assets_root, transfer):
    tag = source + "_to_" + WIGS[1-WIGS.index(source)]
    with np.load(work / (tag + ".npz")) as stored:
        cache = {k:stored[k] for k in stored.files}
    spec = json.loads((transfer / (tag + ".json")).read_text())
    ids_hash = hashlib.sha256(cache["ids"].astype("<i8").tobytes()).hexdigest()
    assert ids_hash == spec["source_id_sha256"] and len(cache["ids"]) == 4096
    rods = [op for op in spec["plan"]["operations"] if op["type"] == "perm"]
    field = restyle.head_field(load_asset(work / source / "design.json", assets_root))
    axis, keep = material_axes(cache)
    final = np.minimum(keep, np.maximum(keep-.030, cache["goal"]))
    ref_masks = masks(cache["target64"], cache["center"])
    def assess(shape):
        return scored(shape, final, cache["center"], ref_masks, field)
    def trim(pre):
        return restyle.truncate(pre, keep, final)
    def projected(pre):
        return perm_shape.push_out(pre, field)
    results = {"source_ids_sha256": ids_hash, "target_ids_sha256": hashlib.sha256(cache["reference_ids"].astype("<i8").tobytes()).hexdigest(),
               "n_source": len(keep), "nominal_seconds": 1200, "trim_cap_mm": 30,
               "reference_cached_capped": assess(cache["capped64"]), "baseline_axis": measurements(axis, keep),
               "sensitivity": {}, "controlled": {}}
    for method in ("centered", "integrated"):
        curve = build(axis, keep, cache["normals"], cache["zone"], rods, 1200, method)
        after = trim(projected(curve))
        curvature = np.array([target_style.curl_of(q)[0] for q in after])
        results["controlled"][method] = {"curvature_p50_inv_m": float(np.nanmedian(curvature)),
                "curvature_eligible_n": int(np.isfinite(curvature).sum()), "pre": measurements(curve, keep),
                "post_trim_unprojected": assess(trim(curve)), "post_projection_pretrim": measurements(projected(curve), keep),
                "post_projection_and_trim": assess(after)}
    for t in (0, 1, 60):
        at_t = build(axis, keep, cache["normals"], cache["zone"], rods, t, "integrated")
        delta = np.linalg.norm(at_t - axis, axis=2)
        edited = (keep > .033) & (cache["zone"] >= 0)
        results["sensitivity"][str(t)] = {**measurements(at_t, keep),
                  "n_eligible": int(edited.sum()), "max_offset_mm": float(1000 * delta.max()),
                  "eligible_tip_shift_mm_p50": float(1000*np.median(delta[edited,-1]))}
    assert np.isclose(spec["metrics"]["capped"]["standard"]["mean"], results["reference_cached_capped"]["mean_iou"], atol=1e-9)
    return results


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--work", required=True, type=Path)
    ap.add_argument("--data", required=True, type=Path)
    ap.add_argument("--transfer", type=Path, default=Path(__file__).resolve().parents[1] / "transfer")
    ap.add_argument("--out", required=True, type=Path)
    args = ap.parse_args()
    report = {"commit": "f176ccbb435a6845f9b78901d035aa7b8a0d278d", "runs": {}}
    for name in WIGS:
        report["runs"][name] = run(name, args.work, args.data, args.transfer)
        args.out.write_text(json.dumps(report, indent=2, allow_nan=False) + "\n")
        print(name, {method: [v["post_projection_and_trim"]["mean_abs_length_mm"], v["post_projection_and_trim"]["mean_iou"]]
                     for method,v in report["runs"][name]["controlled"].items()}, flush=True)
