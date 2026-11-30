"""Rebuild the descriptive table from archived final scores for one transfer task."""
import argparse
from collections import defaultdict
from decimal import Decimal, ROUND_HALF_UP
import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
# The automated planner's reference scores are reported in the archived planning report.
BASELINES = {True: Decimal("0.789"), False: Decimal("0.846")}
SOURCE_HASH = "2b674356a286855aa079f8ac495a9b7820da75ac7c332ad7ef2d23eadfbc670f"


def mean(values):
    return sum(values) / len(values)


def fixed(value, digits):
    step = Decimal(1).scaleb(-digits)
    return str(value.quantize(step, rounding=ROUND_HALF_UP))


def summarize(rows):
    groups = defaultdict(list)
    for row in rows:
        groups[(row["cap"], row["model"], row["judge"])].append(row)
    results = []
    for cap in (True, False):
        for model in ("haiku", "sonnet", "opus"):
            for judge in (False, True):
                block = groups.get((cap, model, judge))
                if block is None:
                    continue
                scores = [r["iou"] for r in block]
                baseline = BASELINES[cap]
                results.append({
                    "cap_mm": 30 if cap else None, "model": model, "tools": "view" if judge else "rod",
                    "runs": len(scores), "iou_mean": fixed(mean(scores), 3),
                    "iou_min": str(min(scores)), "iou_max": str(max(scores)),
                    "iou_values": [str(v) for v in scores],
                    "mean_hem_error_mm": fixed(mean([r["hem"] for r in block]), 1),
                    "mean_width_error_mm": fixed(mean([r["wid"] for r in block]), 1),
                    "reference_iou": str(baseline), "above_reference": sum(v > baseline for v in scores),
                })
    return results


def latex_table(groups):
    lines = []
    previous = -1
    for g in groups:
        cap = g["cap_mm"]
        if cap != previous:
            if previous != -1:
                lines.append(r"\addlinespace")
            condition = r"30\,mm cap" if cap else "Unlimited trim"
            lines.append(r"\multicolumn{6}{@{}l}{\emph{" + condition
                         + r"}\quad \methodlabel{}, IoU " + g["reference_iou"] + r"}\\")
            previous = cap
        lines.append(" & ".join([g["model"].capitalize(), g["tools"], str(g["runs"]), g["iou_mean"],
                                 g["mean_hem_error_mm"], g["mean_width_error_mm"]]) + r" \\")
    return r"\newcommand{\archivedagentrows}{%" + "\n" + "\n".join(lines) + "\n}\n"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, default=HERE / "archived_runs.json")
    parser.add_argument("--output", type=Path, default=HERE)
    args = parser.parse_args()
    content = args.input.read_bytes()
    if hashlib.sha256(content).hexdigest() != SOURCE_HASH:
        raise ValueError("The input differs from the archived score file for this study.")
    groups = summarize(json.loads(content, parse_float=Decimal))
    args.output.mkdir(parents=True, exist_ok=True)
    (args.output / "summary.json").write_text(json.dumps(groups, indent=2) + "\n", encoding="utf-8")
    (args.output / "table_rows.tex").write_text(latex_table(groups), encoding="utf-8")


if __name__ == "__main__":
    main()
