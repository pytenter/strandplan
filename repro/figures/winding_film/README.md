# Winding in the held-out wig transfers

Figure 9 shows the unedited source, the matched replays with winding off and on, and the independent target. The eight portraits are rendered directly from the same evaluation geometry that supplies the paper's metrics. All four portraits within each row use the same camera, zoom, lighting, and vertical origin. The forward insets select identical coordinates in the two edits and the reference. The curves visualize a single source root selected by the paired near-median rule in `repro/figures/qualitative.py`.

The reverse bars give the 90th percentile of tip depth across 4,096 strands for each displayed replay and the independent target. Depth is the scalp bounding-box center height minus the strand tip height. Each value is rounded to the nearest millimeter.

From the paper directory, render the figure with the bundled portraits and measured values.

    python repro/figures/winding_film/draw.py --output figures/winding_film

To regenerate every portrait and the diagnostic data after running the transfer evaluation, supply its geometry and records.

    PYTHONPATH=repro/source python repro/figures/winding_film/extract.py --work rerun/geometry --metrics rerun/transfer --output rerun/winding_scored
    python repro/figures/winding_film/draw.py --scored rerun/winding_scored --output rerun/winding_film
