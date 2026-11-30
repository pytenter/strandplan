## Numeric trace and architecture drawing

Run the following from the top of the extracted paper.

    python repro/figures/architecture/draw.py --output figures/modular_method

This writes a vector PDF, an editable SVG with embedded images and a PNG. Each film row reads from input through operator to output. The right column uses the same held-out source strand at every step, with local magnification. The bottom bar partitions the original material length of that strand. Its root ID (136351) is also used in the trim-cap experiment in Figure 10.

## Movie material

The 16 direct crops in `film/crops` come from 15 distinct movie frames (the two input grooms appear together in frame 164). `film/frames.json` gives the MP4 checksum and the precise frame index, timestamp and rectangle for each picture. Existing PNGs are sufficient to build the paper. To restore them from the original recording:

    python repro/figures/architecture/film/restore.py --video /path/to/project.mp4 --output ./restored_frames

The crown sequence follows the first lifted subsection in the crown-layering stage of the collarbone cut. The winding sequence follows a separate straight digital lock. Frame 3347 shows the turns partly exposed as the tool moves out. In the final-trim sequence all three screenshots show the same scanned-head program, with different camera framing. The archived source render records `docs/paper/fig/p_d.jpg`, `p_e.jpg`, and `p_f.jpg` identify those stages; `p_c.jpg` identifies the full head with its rods in place. Their generating script is `docs/paper/render_figs.py` at revision `d9be034468b7050477772d6ad2530c310c3205c8`. The plotted curves and material lengths come from the controlled wig evaluation.

The numeric record and curves can also be recovered from the geometry cache created by the ordinary paper reproduction pipeline. The extractor matches the already illustrated post-cut curve to exactly one of the 4,096 held-out source strands, checks the sample-ID hash, replays the section cuts, and tests the sampled path against the registered target volume.

    python repro/figures/architecture/extract_strand.py --paper . --work rerun/geometry --output rerun/example.json --curves-output rerun/curves.json
    python repro/figures/architecture/draw.py --example rerun/example.json --curves rerun/curves.json --output rerun/modular_method
