"""Typeset both headline tables directly from the scored geometries."""
import argparse
import json
from pathlib import Path

TAGS = ("big_wavy1_to_short_curly1", "short_curly1_to_big_wavy1")
SOURCES = ("big_wavy1", "short_curly1")


def render(transfer_dir, baseline_path, dest):
    transfer = [json.loads((transfer_dir / (tag + ".json")).read_text()) for tag in TAGS]
    baselines = json.loads(baseline_path.read_text())
    metrics = []
    for source, block in zip(SOURCES, transfer):
        assert baselines[source]["source_ids_sha256"] == block["source_id_sha256"]
        metrics.append(block["metrics"] | baselines[source]["metrics"])

    def values(key):
        row = []
        for block, subsets in zip(transfer,metrics):
            result = subsets[key]
            error = abs(result["curvature_p50_inv_m"] - block["target_metrics"]["curvature_p50_inv_m"])
            row += [result["standard"]["mean"],result["hem_mm"],result["width_mm"],error]
        return row

    methods = (
        ("source", "Unedited source", "--"),
        ("length_transfer", "Local target lengths", "--"),
        ("root_turn", "Local lengths + root rotation", "--"),
        ("regular_cut", "Fitted section cuts", "--"),
        ("style_trim", "Matched edit without rods", "Uncapped"),
        ("capped", r"\methodlabel", r"30\,mm"),
        ("full", r"\methodlabel", "Uncapped"),
    )
    raw = [values(key) for key, _, _ in methods]
    lines = [r"\newcommand{\mainresultrows}{%"]
    for (key, label, trim_cap), scores in zip(methods, raw):
        cells = []
        for j,v in enumerate(scores):
            digits = 3 if j % 4 == 0 else 1
            printed = f"{v:.{digits}f}"
            better = max if j % 4 == 0 else min
            best = better(row[j] for row in raw)
            if printed == f"{best:.{digits}f}":
                printed = r"\textbf{" + printed + "}"
            cells.append(printed)
        if key == "capped":
            lines.append(r"\midrule")
        elif key in ("length_transfer", "regular_cut"):
            lines.append(r"\addlinespace[2pt]")
        lines.append(" & ".join([label, trim_cap, *cells])+r" \\")
    lines.append("}")
    dest.mkdir(parents=True,exist_ok=True)
    (dest/"main_rows.tex").write_text("\n".join(lines)+"\n")

    # Each ablation inherits the fitted cuts. Component status in order: rods, target paths, dry trim.
    variants = (
        ("regular_cut", "Cuts only", (0, 0, 0)),
        ("cut_trim", "Cuts + trim", (0, 0, 1)),
        ("cut_perm_trim", "No flow", (1, 0, 1)),
        ("style_trim", "No winding", (0, 1, 1)),
        ("no_trim", "No trim", (1, 1, 0)),
        ("full", r"\methodlabel", (1, 1, 1)),
    )
    rows = [r"\newcommand{\ablationrows}{%"]
    for key, label, switches in variants:
        if key == "full":
            rows.append(r"\midrule")
        outcome = values(key)
        row = [label]
        row.extend(r"$\checkmark$" if s else r"--" for s in switches)
        row += [f"{outcome[0]:.3f}",f"{outcome[3]:.1f}",f"{outcome[4]:.3f}",f"{outcome[7]:.1f}"]
        rows.append(" & ".join(row)+r" \\")
    rows.append("}")
    (dest/"ablation_rows.tex").write_text("\n".join(rows)+"\n")


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    for flag in ("transfer","baselines","out"):
        parser.add_argument("--"+flag,type=Path,required=True)
    args=parser.parse_args()
    render(args.transfer,args.baselines,args.out)
