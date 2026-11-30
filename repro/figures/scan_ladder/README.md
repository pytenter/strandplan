# Four conditions in the archived scanned-head comparison

The figure crops four stable score frames in the film. Each column uses the portrait and all three overlays from *one frame*. The upper bust rotates in the animation. The bottom panels depict front, side and top, with the three colors taken from the film's key. The full-program image in this animation illustrates the condition; use the matched rear/top result renders in the paper's teaser for the actual archived output. Mean IoU values come from the archived 145,304-curve scan-head experiment, as reported in the supplementary table on the scanned head. They are not recomputed from the pictured pixels. All four queries use the same source/target case.

| Condition | Frame (zero based) | Time | Archived mean three-view IoU |
|---|---:|---:|---:|
| Source | 4392 | 02:48.923 | 0.452 |
| Final retained lengths | 4446 | 02:51.000 | 0.588 |
| Final retained lengths with perm | 4494 | 02:52.846 | 0.632 |
| Full program | 4548 | 02:54.923 | 0.846 |

The middle comparisons reuse the full program's final retained lengths. They are alternate configurations, not sequential measurements on a single filmed head. Source file SHA-256, exact indices, dimensions and constant crop rectangles appear in frames.json. No resynthesis or recoloring is used. To typeset the layout from the included pixel crops, run `python render.py --output scanhead_comparison` (Pillow and Matplotlib). To extract them again from the matching original, pass `--video /path/to/project.mp4 --ffmpeg /path/to/ffmpeg`.

Suggested caption: **Four restyling configurations on the scanned recipient head.** Each column pairs an illustrative film frame with its front, side and top overlays. The bust rotates between frames. Gold marks prediction-only regions, blue target-only regions, and white their overlap. The scores below are archived three-view IoUs. The middle two configurations apply the full program's final retained lengths.
