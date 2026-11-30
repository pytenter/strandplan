# A fixed-pose, two-guide cut

The panels are five crops of the original 960 × 544, 26 fps team film. The four consecutive stages track one gold strand in the explanatory cutting example; the graph is extracted from a separate segment about fitting. The length values are transcribed from the animation's completed readout at frame 2719. The proportional bars have the same 580 mm reference width in all panels. The graph is an illustration of the loss, not a measured convergence curve. Native screenshot hues and curve geometry are preserved.

| Stage | Frame | Time (s) |
|---|---:|---:|
| Initial length | 2496 | 96.000 |
| First guide | 2561 | 98.500 |
| Second guide | 2644 | 101.692 |
| Retained length | 2719 | 104.577 |
| Signed length error | 4286 | 164.846 |

The verified video digest and crop rectangles are in `frames.json`. The common crop on the four left panels follows the image coordinates as their camera animates. The right panel reproduces the graph displayed with the planner's one-sided overcut penalty. It is separate from the two-guide example. The fixed-pose model takes the minimum of absolute guide lengths; the asymmetric fit uses the per-root signed error against its coarse length goal and weights the squared negative part by 25. The two-guide numeric illustration is not the recovered program of either evaluated wig.

Rebuild the vector-labelled PDF and PNG from the included crops:

```sh
python guide_frames.py --output cut_guides
```

To re-extract the original film frames (FFmpeg required), additionally pass `--video SOURCE.mp4 --ffmpeg /path/to/ffmpeg`.

Suggested caption: **How two guides shorten a strand.** The gold strand in the film starts at 580 mm. A first guide would retain 355 mm and a second would retain 263 mm. With absolute guides in a fixed pose, 263 mm survives both cuts. A separate frame at right illustrates the fitting loss: an overcut costs 25 times as much as an equal-magnitude excess.
