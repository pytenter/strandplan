## Opening figure

The donor portrait and eight comparison tiles are rectangular, unretouched crops of the team's 960 × 544, 26 fps film. The uncapped scan-head program is the row labeled as the pipeline prediction. The last shot with a 30 mm cap is a different condition. The comparison plate shows the same four cameras for prediction and target. The large donor portrait shows the input wig on its original mannequin before scan-head registration and has its own camera and scale. The figure does not compare donor-to-result distances in image space.

The film frames and integer crop coordinates are listed in `frames.json`. To rebuild with the included PNGs, run this command from the paper root:

    python repro/figures/teaser_film/draw.py --output figures/teaser_film

To check the crops against the original film, use the same restorer as the method figure:

    python repro/figures/architecture/film/restore.py --video /path/to/project.mp4 --manifest repro/figures/teaser_film/frames.json --output restored_teaser

Rendering requires Matplotlib and Pillow. Optional frame recovery uses FFmpeg.
