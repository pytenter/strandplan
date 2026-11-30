Held-out cut recovery and finite-strand perm probes
=================================================

Implementation: project hair_ops, snapshot f176ccbb435a6845f9b78901d035aa7b8a0d278d.
The scripts use the modules in that revision. An older installed copy of hair_ops
may shadow these modules. Use a clean Python environment with NumPy, SciPy and
jsonschema, and put the snapshot root on PYTHONPATH. Python, NumPy and SciPy
versions used for the submitted numbers are recorded in the result files.

From this directory in a POSIX shell, with REPO set to the checked-out snapshot
and ASSETS set to a directory containing assets/{big_wavy1,short_curly1}/
(asset.json plus the hair, bust and scalp files named in that config), run:

    export PYTHONPATH="$REPO"
    export OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 OMP_NUM_THREADS=1
    python cut_recovery.py --assets-root "$ASSETS" --out cut_rerun.json
    python perm_probe.py --out perm_rerun.json

cut_results.json contains input SHA-256 hashes, eligible-pool and split ID hashes, fitted
programs, generator parameters and metrics. Seeds control the ID split and
hypothesis draws. The eligible pool requires at least two vertices and a first
vertex within 8 mm of the scalp surface, using the repository's nearest-point
query over the ten triangles with nearest centroids in the native asset frame.
The threshold retains 145304 wavy and 124227 curly strands. ID hashes use sorted
original strand IDs encoded as little-endian signed int64. Fit times vary by machine. Test cases share a wig, a split and
a software model; they are paired geometric diagnostics. The generating and fitted
programs are executed by hair_ops.operators.execute; the continuously varying
target is specified analytically. Unchanged short strands are kept in the
denominator. All distances use the source asset's declared metric scale.

perm_results.json contains 15 finite-strand/time settings for a single straight
fiber, including a zero-time control for the rest integrator. Both centered and
uncentered previews are sampled at 64 and 256 points at the 12 positive settings.
The centered mode winds about a target-derived axis and the uncentered mode
starts its circle at that axis. No SDF or clump perturbation is used. The test
calls hair_ops.perm_shape.settle and hair_ops.geometry.perm_batch directly.
There are no material measurements or estimated chemical parameters in these files.
