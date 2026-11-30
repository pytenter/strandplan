"""Measure section-cut shortfalls and capped finishing error on the scored source strands."""
import argparse
import json
from pathlib import Path

import numpy as np


def summarize(cache_path, cap_mm):
    with np.load(cache_path, allow_pickle=False) as cache:
        kept = cache["keep"].astype(float)
        goal = cache["goal"].astype(float)
        if kept.shape != goal.shape or kept.shape != cache["ids"].shape:
            raise ValueError(f"Inconsistent strand counts in {cache_path}")
    if not np.all(np.isfinite(kept) & np.isfinite(goal)):
        raise ValueError(f"Non-finite material length in {cache_path}")
    delta_mm = (kept - goal) * 1000
    short = delta_mm < 0
    above_cap = delta_mm > cap_mm
    shortfall = np.maximum(-delta_mm, 0)
    excess = np.maximum(delta_mm - cap_mm, 0)
    return {
        "n_strands": int(kept.size),
        "below_goal": int(short.sum()),
        "within_budget": int((~short & ~above_cap).sum()),
        "above_budget": int(above_cap.sum()),
        "uncapped_mae_mm": float(shortfall.mean()),
        "capped_mae_mm": float((shortfall + excess).mean()),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--work", required=True, type=Path, help="transfer geometry cache")
    parser.add_argument("--output", required=True, type=Path, help="output JSON file")
    args = parser.parse_args()
    cap_mm = 30
    directions = ("big_wavy1_to_short_curly1", "short_curly1_to_big_wavy1")
    result = {tag: summarize(args.work / (tag + ".npz"), cap_mm) for tag in directions}
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps({"cap_mm": cap_mm, "directions": result}, indent=2) + "\n")


if __name__ == "__main__":
    main()
