## Numeric trace and architecture drawing

Run the following from the top of the extracted paper.

    python repro/figures/architecture/draw.py --output figures/modular_method

This writes a vector PDF, an editable SVG with embedded images and a PNG. The same renderer is called by the film plate script and the end-to-end reproduction script.

## Reading the overview

The source, target and edited portraits are the matched renders in `../winding_film/scored/forward_{source,target,on}.png`. The upper branches show the traced reach and the rod reach ratio. For this example, the first 18 mm stay unwound. The remaining 70 mm of reach consume 80.9 mm of material. No bound is active. The total request is 98.9 mm.

The planner fits guides on 512 roots. The top view illustrates the same length calculation on the 4,096 held-out roots in `../operator_context/scored_roots.npz`. The marked point is row 3319, source ID 136351 (zero-based), also shown in Figure 10. The rod and guide sketches are schematic. Each pair of curves below the film stills uses a common projection and scale within its panel. The dashed curve shows the previous geometry or the styling path. The solid curve shows the result. The bottom bar partitions the original strand from root to tip under uncapped replay.

## Film sources

The eleven crops are indexed in [the film manifest](../film_revision/frames.json). The film shows different demonstrations. The numerical transfer results come from the wig experiment.

| Panel | Crop names | Zero-based frames |
| --- | --- | --- |
| Flow and boundary | flow, exit | 5116, 5247 |
| Regional rods | zones, trimRod | 4044, 5405 |
| Shared guide | guide | 4200 |
| Crown cut | lift, cut | 4475, 4484 |
| Winding and release | lockSet, curl | 4793, 4915 |
| Scanned-head trim | mark, after | 5474, 5500 |

To recover the crops from the original video, run

    python repro/figures/film_revision/extract.py --video /path/to/project.mp4

## Regenerating the numeric example

The numeric record and curves can also be recovered from the geometry cache created by the ordinary paper reproduction pipeline. The extractor matches the already illustrated post-cut curve to exactly one of the 4,096 held-out source strands, checks the sample-ID hash, replays the section cuts, and tests the sampled path against the registered target volume.

    python repro/figures/architecture/extract_strand.py --paper . --work rerun/geometry --output rerun/example.json --curves-output rerun/curves.json
    python repro/figures/architecture/draw.py --example rerun/example.json --curves rerun/curves.json --output rerun/modular_method
