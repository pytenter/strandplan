Finite-length geometric alternative for the two directional transfer tests
========================================================================

Run the prepare + both direction commands in ../transfer/README.txt first.
The NPZ caches are generated locally, not distributed. They contain independent
reference strands, root IDs, paths, fitted lengths and the full transfer's capped
64-point preview. With the same PYTHONPATH and variables as the transfer setup,
run from the paper root:

    python repro/material/compare.py --work "$WORK" --data "$DATA" --transfer "$OUT" --out "$OUT/material.json"

Two controls share the same source roots, directions of the resampled planning
trace, before-trim lengths, nominal rod sizes, handedness, 18 mm protection,
12 mm smooth onset and 30 mm dry-trim cap. Each control constructs 63 edges
of equal length, from sampled trace directions. Zero-length trace edges inherit
the last valid direction (the initial fallback is the scalp normal). This
extends or compresses directions from traces limited by the 360 mm planning
budget to span the available post-cut material. The first eligible curl vertex
is the first material sample at or beyond the nominal 18 mm boundary.

The centered control calls perm_shape.settle on the equal-edge axes with a
fixed phase of pi, no extra axis smoothing, and no clump corrections, lift or
radius jitter. The integrated control calls geometry.perm_batch on the suffix
using the interior-facing scalp normal to initialize its local frame. This
treats neighboring tangent changes as intrinsic rotations and blends them
towards the rod; it does not explicitly steer the resulting curl center
back to the target's flow. This difference in geometry matters for appearance.
Both then use the same three-pass head-grid pushout and the original repo's
index-based capped trim back to 64 samples. These last steps can change the
polyline length even when the curl integrator preserves every edge.

controlled.json records metrics before and after projection/resampling, mean
three-view IoU against independent strands, median curvature on measurable
curves, source/target ID hashes and signed-distance counts. Negative signed
distance is measured for in-grid non-root vertices only. It is a point-sample
diagnostic. The original cached preview additionally has clumps, radius/phase
variation and native axis lengths; its measurements are a contextual reference.
The zero, 1 and 60 s tests vary only the setting fraction on the same controls
and report displacement before projection or trimming. No time-dependent
ground truth or physical hair measurements are used.
