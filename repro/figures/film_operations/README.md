# Editing sequences in the team film

Rebuild the figure with `python operator_frames.py --output operator_replay` using Pillow and Matplotlib. The six included PNGs are lossless crops of decoded 960 × 544 frames. All labels and panel layout remain editable. Extraction from the original 26 fps demonstration can be repeated with `python operator_frames.py --video SOURCE.mp4 --ffmpeg /path/to/ffmpeg`. The script checks the input digest and stores the exact zero-based frame numbers and crop coordinates.

| Row | State | Frame | Time (min:sec) |
|---|---|---:|---:|
| A | Raise crown section | 2900 | 01:51.538 |
| A | Cut at guide | 2917 | 01:52.192 |
| A | After release | 2950 | 01:53.462 |
| B | Wound segment | 3341 | 02:08.500 |
| B | Rod withdrawn | 3352 | 02:08.923 |
| B | Released helix | 3388 | 02:10.308 |

Row A follows the crown-layering stage of a six-step, hand-authored collarbone-length cut on a wavy mannequin wig. Its source plan is `examples/film/layered_lob.plan.json` in the project. It illustrates one shared guide. Row B is an independent explanatory animation of winding and release. Neither row depicts physical salon measurements. Each crop selects the detail relevant to that stage. No curves or tool geometry were added. The two rows illustrate independent examples.

Possible caption: **Cutting at a shared guide and changing the rest shape of a lock.** In the six-step collarbone-length haircut demonstration (A), a crown section is raised, cut across a guide and released. The middle crop enlarges the tool contact. A separate schematic (B) shows a bundle around a rod, the rod withdrawing, and the predicted curl after release. These are frames of two digital demonstrations.
