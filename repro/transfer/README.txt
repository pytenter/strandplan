Bidirectional transfer experiment

Requirements
  Pinned planner source tree: f176ccbb435a6845f9b78901d035aa7b8a0d278d
  (feat/planner-film-restyle-agent). The hair_ops directory at that revision
  must be importable. Python 3.12 was used with NumPy and SciPy. Exact runtime
  versions are in the direction-specific JSON. Matplotlib regenerates the plate.
  Data root must contain assets/big_wavy1 and assets/short_curly1, each with
  asset.json, connected_strands.hair, scalp_tsfm.obj and bust_long_tsfm.obj.
  Compare SHA-256 values with inputs.json. Source assets remain external.

Run from the unpacked paper root with the bundled planner source:
  export PYTHONPATH="$PWD/repro/source"
  DATA="/absolute/path/to/data-root"
  WORK="/absolute/path/to/empty-work-directory"
  OUT="/absolute/path/to/experiment-results"
  python repro/transfer/evaluate.py prepare --data "$DATA" --work "$WORK" --output "$OUT"
  python repro/transfer/evaluate.py big_wavy1 --data "$DATA" --work "$WORK" --output "$OUT"
  python repro/transfer/evaluate.py short_curly1 --data "$DATA" --work "$WORK" --output "$OUT"
  python repro/transfer/figure.py --work "$WORK" --output "$OUT/projections.pdf"
  python repro/transfer/trim_budget.py --work "$WORK" --output "$OUT/trim_budget.json"

The finishing-budget table uses the held-out cache fields keep and goal (metres).
Convert their difference to millimetres. A negative value counts a section cut
below the attainable request. Zero through 30 inclusive is correctable by the
capped trim. Values above 30 leave excess material. trim_budget.json reports
all three counts and the mean absolute retained-length errors over all 4096
source strands in each direction. The target request is already clipped to
the available material and trace limit before the section cut.

The input is the rooted subset of each native public mannequin reconstruction.
After filtering at 8 mm, sampling uses seed 1359 without replacement. For each
wig, the first 4608 selected IDs specify the design sample and another 4096
form the separate reference sample when that wig is the target. The source
design sample supplies 512 fit IDs (seed 7) and 4096 remaining test IDs.
The target fields and conditional per-strand trims are computed for the
sampled source, including its test roots. Only the regular cuts are estimated
on the 512 fit strands. The score target is unseen in field construction.
This holds out strands, not identities, and does not establish generalisation
to a third hairstyle.

Every metric in the paper table can be read from the two result JSON files.
Metrics.standard.mean is the arithmetic mean over front, side and top masks.
The same physical window is used in all variants (1.2 m around the scalp
box centre; the evaluator raises on out-of-frame points). Each mask uses
4-connected morphological operations in SciPy. The fine setting halves
the pixel width to 1 mm with doubled radii. The thin setting changes the
dilation/closing counts from 2/3 to 1/2 at 2 mm. Hem and width use the
repository eight-sector profile. Curvature uses the repository smoothed
finite-difference estimator on the 64-point outputs, including target;
'n' records how many curves meet its geometric length threshold.
IoU is a geometry score, not a physical salon outcome.

Working files include fit and evaluation strand IDs, sampled asset configs,
full predicted and target curves for projection/analysis, and a per-direction
plan.json/length_goal.npz for the sampled source asset. The archived results
omit large raw geometry. Replay uses the fitted cuts, target-flow paths and
geometric settle model in evaluate.py. Executing the JSON haircut plan alone
does not recreate the target-conditioned streamlines.

In the plan JSON the sampled strand IDs are reindexed locally; the NPZ cache
maps evaluation strands back to original source IDs and contains held-out
target IDs for the fixed views. The SHA in the result JSON fingerprints the
ordered evaluation source ID sequence as little-endian signed int64.
