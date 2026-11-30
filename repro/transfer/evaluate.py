"""Run matched mannequin-to-mannequin tests on the two public reconstructions."""
import argparse
import hashlib
import json
import platform
from pathlib import Path

import numpy as np
import scipy
from scipy.ndimage import binary_closing, binary_dilation

from hair_ops import compose, io, perm_shape, restyle, styling, target_style
from hair_ops.model import load_asset
from hair_ops.planner.forward import keep_lengths, selection_mask
from hair_ops.planner.sample import from_state


WIGS = ("big_wavy1", "short_curly1")
DESIGN = 4608
FIT = 512
EVALUATION = DESIGN - FIT
SEED = 1359
VIEWS = {"front": (0, 2), "side": (1, 2), "top": (0, 1)}


def prepare(data, work, wig):
    folder = work / wig
    folder.mkdir(exist_ok=True)
    cfg_path = data / "assets" / wig / "asset.json"
    cfg = io.read_json(cfg_path)
    cfg["bust_path"] = str((data / cfg["bust_path"]).resolve())
    cfg["scalp_path"] = str((data / cfg["scalp_path"]).resolve())
    raw = (data / cfg["hair_path"]).resolve()
    points, offsets = io.read_hair(raw)
    scalp = compose.Surface(*io.read_obj(cfg["scalp_path"]))
    valid = np.flatnonzero(np.diff(offsets) >= 2)
    roots = points[offsets[valid]]
    near = scalp.nearest(roots, chunk=4000)[0]
    rooted = valid[np.linalg.norm(near - roots, axis=1) <= target_style.ROOTED_M]
    indices = np.random.default_rng(SEED).choice(rooted, DESIGN + EVALUATION, replace=False)
    for name, items in (("design", indices[:DESIGN]), ("test", indices[DESIGN:])):
        items = np.sort(items)
        np.save(folder / f"{name}_ids.npy", items)
        p, off = io.pack([points[offsets[i]:offsets[i + 1]] for i in items])
        path = folder / f"{name}.hair"
        io.write_hair(path, p, off)
        io.save_json(folder / f"{name}.json", dict(cfg, hair_path=str(path.resolve())))
    return {k: io.digest(path) for k, path in {"hair": raw, "bust": cfg["bust_path"],
            "scalp": cfg["scalp_path"], "config": cfg_path}.items()} | {"rooted_count": len(rooted)}


def curve64(points, offsets):
    """Sample an independently registered target at 64 equally spaced arc coordinates."""
    curves = []
    for a, b in zip(offsets[:-1], offsets[1:]):
        q = points[a:b]
        arc = np.r_[0, np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))]
        s = np.linspace(0, arc[-1], 64)
        curves.append(np.column_stack([np.interp(s, arc, q[:, j]) for j in range(3)]))
    return np.stack(curves)


def masks(shapes, center, pixel=.002, dilate=2, close=3):
    """Matched 1.2 m orthographic window about the source scalp box centre."""
    n = round(1.2 / pixel)
    points = shapes.reshape(-1, 3)
    pos = np.floor((points - center + .6) / pixel).astype(int)
    if np.any((pos < 0) | (pos >= n)):
        raise ValueError("Hair outside common field of view")
    out = {}
    for key, (u, v) in VIEWS.items():
        mask = np.zeros((n, n), bool)
        mask[pos[:, v], pos[:, u]] = True
        if dilate:
            mask = binary_dilation(mask, iterations=dilate)
        if close:
            mask = binary_closing(mask, iterations=close)
        out[key] = mask
    return out


def score(shapes, reference, center):
    row = {}
    for name, pixel, d, c in (("standard", .002, 2, 3), ("thin", .002, 1, 2), ("fine", .001, 4, 6)):
        pred, target = masks(shapes, center, pixel, d, c), masks(reference, center, pixel, d, c)
        values = {k: np.count_nonzero(pred[k] & target[k]) / np.count_nonzero(pred[k] | target[k]) for k in VIEWS}
        row[name] = {"mean": float(np.mean(list(values.values()))), **values}
    a = restyle.sector_profile(shapes.reshape(-1, 3), center)
    b = restyle.sector_profile(reference.reshape(-1, 3), center)
    row["hem_mm"], row["width_mm"] = [float(np.mean(np.abs(x-y))) for x, y in zip(a,b)]
    curvature = [target_style.curl_of(q)[0] for q in shapes]
    row["curvature_p50_inv_m"] = float(np.nanmedian(curvature))
    row["curvature_n"] = int(np.isfinite(curvature).sum())
    return row


def run(args):
    data, work, out = args.data.resolve(), args.work.resolve(), args.output.resolve()
    work.mkdir(parents=True, exist_ok=True)
    out.mkdir(parents=True, exist_ok=True)
    if args.task == "prepare":
        manifest = {wig: prepare(data, work, wig) for wig in WIGS}
        io.save_json(out / "inputs.json", manifest)
        return
    source_wig = args.task
    target_wig = WIGS[1 - WIGS.index(source_wig)]
    tag = source_wig + "_to_" + target_wig
    cfg = work / source_wig / "design.json"
    target_cfg = work / target_wig / "design.json"
    state = load_asset(cfg, data)
    style = target_style.build(state, target_cfg, data)
    target = restyle.Target(state, style, target_cfg, data)
    print("head grid", flush=True)
    field = restyle.head_field(state)
    clump = perm_shape.clumps(state.roots)
    plan, goal, full, record, (paths, reach) = restyle.plan(
        state, style, target, field=field, clump_of=clump, cut_strands=FIT, max_cuts=4)
    cuts, perms, _ = restyle.split(plan)
    keep = keep_lengths(full, cuts)
    final = np.minimum(keep, goal)
    fit_ids = from_state(state, max_strands=FIT, seed=7).ids
    test = ~np.isin(full.ids, fit_ids)
    assert test.sum() == EVALUATION
    zone_ids = np.full(len(test), -1, dtype=np.int16)
    for j, op in enumerate(perms):
        zone_ids[selection_mask(full, op["selection"])] = j
    replay = work / tag
    replay.mkdir(exist_ok=True)
    io.save_json(replay / "plan.json", plan)
    np.savez_compressed(replay / restyle.LENGTH_MAP, strand_ids=full.ids, keep_length_m=goal)
    raw, off, ids = target_style.target_strands(work / target_wig / "test.json", data, style.target_to_source)
    assert len(ids) == EVALUATION
    ref = curve64(io.working(raw, state.shift), off)
    center = state.region_center
    src = perm_shape.resample(full, full.length)
    regular = perm_shape.resample(full, keep)
    axis = styling.resample_paths(paths, np.minimum(keep, reach))
    full_path = restyle.permed(full, keep, perms, clump, field, paths=axis)
    free = restyle.truncate(full_path, keep, final)
    limited_keep = np.minimum(keep, np.maximum(final, keep-.030))
    cap = restyle.truncate(full_path, keep, limited_keep)
    eval_ids = np.load(work / source_wig / "design_ids.npy")[full.ids[test]]
    style_trim = restyle.truncate(restyle.permed(full, keep, [], clump, field, paths=axis), keep, final)
    np.savez(work / (tag + ".npz"), ids=eval_ids, src64=src[test], regular64=regular[test],
             paths=paths[test], reach=reach[test], lengths=full.length[test], keep=keep[test],
             goal=goal[test], zone=zone_ids[test], normals=full.normals[test], target64=ref, center=center,
             fit_ids=np.load(work / source_wig / "design_ids.npy")[fit_ids], reference_ids=np.load(work / target_wig / "test_ids.npy"),
             capped64=cap[test], free64=free[test], style_trim64=style_trim[test], trace_step_m=styling.STEP)
    print("handoff written", tag, flush=True)
    no_style = restyle.permed(full, keep, perms, clump, field)
    variants = {"source": src, "regular_cut": regular, "cut_trim": perm_shape.resample(full, final),
                "cut_perm_trim": restyle.truncate(no_style, keep, final), "style_trim": style_trim,
                "no_trim": full_path, "capped": cap, "full": free}
    rows = {key: score(value[test], ref, center) for key,value in variants.items()}
    target_stats = score(ref, ref, center)
    details = {"source":source_wig, "target":target_wig, "n_source_fit": FIT,
               "n_source_score": int(test.sum()), "n_target_design": DESIGN, "n_target_score": len(ref),
               "plan":plan, "registration":style.report["registration"], "target_to_source":style.target_to_source.tolist(),
               "remaining_trim": {"mean_mm":float((keep-final)[test].mean()*1000),
                                   "fraction_above_30mm":float(((keep-final)[test] > .030).mean())},
               "limits":{"max_cuts":4,"fitted_cuts":len(cuts),"perm_zones":len(perms)},
               "source_id_sha256":hashlib.sha256(eval_ids.astype("<i8").tobytes()).hexdigest(),
               "metrics":rows, "target_metrics":target_stats, "planning_lengths":record["lengths"],
               "runtime":{"python":platform.python_version(),"numpy":np.__version__,"scipy":scipy.__version__}}
    io.save_json(out / (tag + ".json"), details)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("task", choices=("prepare", *WIGS))
    for name in ("data", "work", "output"):
        p.add_argument("--" + name, type=Path, required=True)
    run(p.parse_args())
