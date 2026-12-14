# Effect of the final-trim cap

The plate compares the long-wavy to short-curly replay with a 30 mm per-strand limit on the final trim and the same replay with uncapped trimming. The input, target, section cuts, styling paths, rods and evaluation samples are shared.

Panel A illustrates a final trim from a fixed viewpoint using movie frames 5313, 5328, 5350 and 5371. Panel B gives the quantitative comparison. The summary below the masks follows held-out strand 136351 from Figure 4. Its pre-trim length and both retained lengths use the planner's material coordinates.

The six mask tiles come from the evaluation's standard 2 mm raster. Per view, the two rows use a common crop that encloses both predictions and the target. All six panels share the same physical scale. The masks are indexed PNGs with background 0, target only 1, prediction only 2 and overlap 3. The drawing applies the same semantic color key as the scan-head movie plate. For each condition and camera, intersection over union is recomputed from the mask and checked against the full-precision evaluation record.

From the paper root, redraw the figure with the included data.

    python repro/figures/trim_diagnostic/draw.py --output figures/trim_diagnostic

To recover the curves, masks and numerical manifest from the ordinary geometry replay, run these commands.

    python repro/figures/trim_diagnostic/extract.py --work rerun/geometry --metrics rerun/transfer --output rerun/trim_diagnostic
    python repro/figures/trim_diagnostic/draw.py --scored rerun/trim_diagnostic --output rerun/figures/trim_diagnostic

The resulting `measurements.json` records the cohort size, source-ID checksum, strand ID, retained and removed material lengths, both matched curves, original scoring-frame crop coordinates and per-view IoUs.
