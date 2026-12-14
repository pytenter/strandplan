# Winding in the held-out wig transfers

Panel A follows a single demonstration lock in the movie, using frames 4758, 4855, 4883, 4907 and 4914. The displayed 20 minutes refer to the nominal setting law in the model. The recording is an animation of that process.

Panel B uses the same image rectangle in three renders of the controlled long-to-short wig transfer. The half-open pixel window is (266, 146, 476, 268). The replay conditions share cuts, styling paths and trim requests. The paired curves use a common root and scale, selected by the near-median rule in `repro/figures/qualitative.py`. The dashed and solid traces use the plotted condition colors.

The reverse bars give the 90th percentile of tip depth across 4,096 strands for each displayed replay and the independent target. Depth is the scalp bounding-box center height minus the strand tip height. Each value is rounded to the nearest millimeter.

From the paper directory, render the figure with the bundled portraits and measured values.

    python repro/figures/winding_film/draw.py --output figures/winding_film

To regenerate every portrait and the diagnostic data after running the transfer evaluation, supply its geometry and records.

    PYTHONPATH=repro/source python repro/figures/winding_film/extract.py --work rerun/geometry --metrics rerun/transfer --output rerun/winding_scored
    python repro/figures/winding_film/draw.py --scored rerun/winding_scored --output rerun/winding_film
