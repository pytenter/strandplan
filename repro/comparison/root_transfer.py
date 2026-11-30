"""Compare local target-length transfer and a root-only orientation cue on the matched wig splits."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path

import numpy as np

from hair_ops import perm_shape, target_style
from hair_ops.model import load_asset
from hair_ops.planner.sample import from_state


def load_helper(name, subdirectory):
    path = Path(__file__).resolve().parents[1] / subdirectory / "evaluate.py"
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


evaluation = load_helper("transfer_metrics", "transfer")
finishing = load_helper("root_orientation", "finishing")


def run(work, data, source, target):
    state = load_asset(work / source / "design.json", data)
    descriptors = target_style.build(state, work / target / "design.json", data, log=lambda _: None)
    with np.load(work / f"{source}_to_{target}.npz", allow_pickle=False) as cache:
        ids = cache["ids"]
        assert not np.intersect1d(ids, cache["fit_ids"]).size
        assert not np.intersect1d(cache["reference_ids"], np.load(work / target / "design_ids.npy")).size
        raw_ids = np.load(work / source / "design_ids.npy")
        assert np.all(np.diff(raw_ids) > 0)
        local_ids = np.searchsorted(raw_ids, ids)
        assert np.array_equal(raw_ids[local_ids], ids)
        sample = from_state(state, ids=local_ids)
        keep = np.minimum(sample.length, descriptors.length_m[local_ids])
        assert np.isfinite(keep).all() and (keep >= 0).all()
        clipped = perm_shape.resample(sample, keep)
        direction = descriptors.flow[local_ids]
        guide = np.stack((sample.roots, sample.roots + keep[:,None] * direction), axis=1)
        rotated = finishing.oriented(clipped, guide, keep)
        has_direction = np.linalg.norm(direction, axis=1) > 1e-8
        rotated[~has_direction] = clipped[~has_direction]
        assert np.allclose(np.linalg.norm(np.diff(rotated,axis=1),axis=2),
                           np.linalg.norm(np.diff(clipped,axis=1),axis=2))
        return {"n": len(ids), "estimated_direction_count": int(has_direction.sum()),
                "source_ids_sha256": hashlib.sha256(ids.astype("<i8").tobytes()).hexdigest(),
                "reference_ids_sha256": hashlib.sha256(cache["reference_ids"].astype("<i8").tobytes()).hexdigest(),
                "metrics": {name: evaluation.score(q, cache["target64"], cache["center"])
                            for name, q in (("length_transfer",clipped), ("root_turn",rotated))}}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for key in ("work","data","out"):
        parser.add_argument("--"+key, type=Path, required=True)
    args = parser.parse_args()
    results = {}
    for source,target in (("big_wavy1","short_curly1"),("short_curly1","big_wavy1")):
        results[source] = run(args.work.resolve(), args.data.resolve(),source,target)
    args.out.write_text(json.dumps(results,indent=2,allow_nan=False)+"\n")
