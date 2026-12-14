"""Reproduce the CPU experiments in a specified output directory."""
import argparse
import os
from pathlib import Path
import subprocess
import sys

HERE = Path(__file__).resolve().parent


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data", type=Path, required=True, help="directory containing assets/")
    parser.add_argument("--out", type=Path, required=True, help="new output directory")
    args = parser.parse_args()
    data, out = args.data.resolve(), args.out.resolve()
    out.mkdir(parents=True, exist_ok=False)
    cache = out / "geometry"
    env = os.environ | {"PYTHONPATH": str(HERE / "source"), "PYTHONDONTWRITEBYTECODE":"1",
                        "OPENBLAS_NUM_THREADS":"1","VECLIB_MAXIMUM_THREADS":"1","OMP_NUM_THREADS":"1",
                        "MPLCONFIGDIR": str(out / "plot-cache")}

    def call(script, *argv):
        subprocess.run([sys.executable, str(HERE / script), *map(str, argv)],
                       env=env, cwd=out, check=True)

    call("fetch_data.py","--data",data)
    call("operators/cut_recovery.py","--assets-root",data,"--out",out/"cut.json")
    call("operators/perm_probe.py","--out",out/"perm.json")
    call("registration/registration_control.py",data/"assets/big_wavy1/bust_long_tsfm.obj","--out",out/"registration.json")
    for task in ("prepare","big_wavy1","short_curly1"):
        call("transfer/evaluate.py",task,"--data",data,"--work",cache,"--output",out/"transfer")
    call("transfer/trim_budget.py", "--work", cache, "--output", out/"transfer/trim_budget.json")
    call("transfer/figure.py","--work",cache,"--output",out/"projections.pdf")
    call("finishing/evaluate.py","--work",cache,"--output",out/"finishing.json")
    call("material/compare.py","--work",cache,"--data",data,"--transfer",out/"transfer","--out",out/"material.json")
    call("material/figure.py","--data",out/"material.json","--out",out/"material.pdf")
    call("agent/summarize_runs.py","--output",out/"agent")
    baselines = out / "baselines.json"
    call("comparison/root_transfer.py", "--work", cache, "--data", data, "--out", baselines)
    call("comparison/tables.py", "--transfer", out/"transfer", "--baselines", baselines, "--out", out/"tables")
    figures = out / "figures"
    figures.mkdir()
    call("figures/teaser.py", "--work", cache, "--data", data, "--output", figures/"matched_temple.pdf")
    calculated = out / "film_geometry"
    call("figures/film_art/masks.py", "--work", cache, "--output", calculated)
    call("figures/film_art/lock.py", "--work", cache, "--output", calculated/"lock.json")
    call("figures/film_art/draw.py", "--computed", calculated, "--output-dir", figures)
    call("figures/film_operations/operator_frames.py", "--output", figures/"operator_replay")
    report = out/"transfer/big_wavy1_to_short_curly1.json"
    example, curves = calculated/"strand_example.json", calculated/"strand_curves.json"
    call("figures/architecture/extract_strand.py", "--work", cache, "--paper", HERE.parent,
         "--output", example, "--curves-output", curves)
    requested = calculated / "scored_roots.npz"
    call("figures/operator_context/extract.py", "--work", cache, "--records", out / "transfer",
         "--output", requested)
    winding = out / "winding_comparison"
    call("figures/winding_film/extract.py", "--work", cache, "--metrics", out / "transfer",
         "--output", winding)
    call("figures/film_revision/draw.py", "--data", requested, "--records", out / "transfer",
         "--example", example, "--curves", curves, "--winding", winding, "--output-dir", figures)
    trim = out / "trim_diagnostic"
    call("figures/trim_diagnostic/extract.py", "--work", cache, "--metrics", out / "transfer",
         "--output", trim)
    call("figures/trim_diagnostic/draw.py", "--scored", trim, "--output", figures / "trim_diagnostic")
    call("figures/section_parameters/section_parameters.py", "--records", out/"transfer",
         "--output", figures/"section_parameters")
    call("figures/method.py", "--work", cache, "--report", report, "--output", figures/"method.pdf")
    call("figures/motivation.py", "--work", cache, "--output", figures/"motivation.pdf")
    call("figures/qualitative.py", "--work", cache, "--output", figures/"qualitative.pdf")
    call("figures/view_masks.py", "--work", cache, "--scores", out/"transfer", "--output", figures/"view_masks.pdf")
    print(f"Outputs written to {out}")


if __name__ == "__main__":
    main()
