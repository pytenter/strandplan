# Film plates for StrandPlan

The source is a 960 × 544, 24 fps project video. `frames.json` records its SHA-256 and the native crop for each panel. The first number is the zero-based frame index. Divide it by 24 to obtain time in seconds. The remaining numbers are left, top, right and bottom in pixels. The right and bottom bounds are exclusive.

From the repository root, with Matplotlib, NumPy and Pillow installed, run

    python repro/figures/film_revision/draw.py --output-dir figures --winding repro/figures/winding_film/scored --trim repro/figures/trim_diagnostic/scored

The bundled crops suffice for the paper. To recover them from the matching video before redrawing, use

    python repro/figures/film_revision/extract.py --video /path/to/movie.mp4 --ffmpeg ffmpeg

The archive includes 97 windows from 74 frames, including alternate crops. The opening comparison is repeated in S8 as a reference for the agent edit. All crops are scaled uniformly for print.

| Figure | Evidence |
| --- | --- |
| 1 | Current hair and desired style from the opening, three illustrative actions, then all eight matched views from frame 6049. |
| 2a | Frames 1106 and 1214 show three capture heights. The point cloud, mesh, texture and reconstructed head come from frames 801, 876, 944 and 1703. These illustrate the separate recipient scan. |
| 2b, S1 | Tangents, multi-view constraints, inferred field and strand tracing. |
| 4 | Inverse planning and forward replay. Eleven video crops illustrate the operations. The scalp map, marked root 136351 and three groom renders come from the controlled long-to-short transfer. See [the figure recipe](../architecture/README.md). |
| 5 | Matched high-resolution side renders in `../visual_cases/crops`. Both enlargements use the same pixel window. |
| 6 | Frames 5084, 5201, 5303, 5336 and 5356 illustrate the envelope. The rod triangle and root map use the held-out experiment. |
| 7 | Mesh, alignment and attachment above the unchanged fragment analysis. |
| 8 | Fixed camera, two guide intersections, the retained prefix and the asymmetric squared loss. |
| 9 | Five film frames follow the winding, withdrawal and release of a lock. Below them, the matched fringe crops, same-root curves and depth bars come from the wig experiments. |
| 10 | Four film frames illustrate excess tips falling away. The six masks, scores and material lengths at right are from the separate capped and uncapped wig replays. |
| 11 | Each frame supplies its groom and all three overlays. The IoUs are the archived values from `../scan_ladder/frames.json`, verified against the four score displays. |
| S8 | An agent tool diagram and five actions. The comparison uses four views per row, from frames 6049 and 6435. |

The film supplies illustrations. All published metric values and the geometry and masks used to compute them are unchanged. Figure 9 distinguishes its film inset from the controlled wig comparison.

The main paper uses `head_and_strands.pdf`. The separate `capture_head` and `strand_input` exports remain available as alternative layouts. The original frame-selection and coverage panels remain in the capture export.
