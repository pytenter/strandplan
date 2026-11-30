"""Save the registered positions and requested material lengths of all scored source roots."""
import argparse
import hashlib
import json
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
TASK = "big_wavy1_to_short_curly1"


def extract(work, records, output):
    score = json.loads((records / (TASK + ".json")).read_text())
    with np.load(work / (TASK + ".npz")) as data:
        ids = np.asarray(data["ids"], dtype="<i8")
        if len(ids) != score["n_source_score"] or hashlib.sha256(ids.tobytes()).hexdigest() != score["source_id_sha256"]:
            raise ValueError("The geometry cache and evaluation record use different scored roots.")
        xy = 1000 * (data["src64"][:, 0] - data["center"])
        goal = 1000 * data["goal"]
        output.parent.mkdir(exist_ok=True, parents=True)
        np.savez_compressed(output, roots_mm=xy.astype("float32"), goal_mm=goal.astype("float32"))


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--work", type=Path, required=True)
    ap.add_argument("--records", type=Path, default=HERE.parents[1] / "transfer")
    ap.add_argument("--output", type=Path, default=HERE / "scored_roots.npz")
    args = ap.parse_args()
    extract(args.work, args.records, args.output)
