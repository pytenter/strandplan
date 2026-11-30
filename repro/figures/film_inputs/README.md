# Reconstructed strand inputs

The six panels use unaltered crops of the authors’ 26-fps project film. Original presentation-frame indices, times in seconds, source hash and crop rectangles are recorded in frames.json. The film illustrates the upstream MonoHair reconstruction and the geometric quantities used by the editor. The colored fields and arrows are explanatory overlays, and the cut-ins are independently framed. No physical curvature measurements or quantitative reconstruction claims are derived from these frames.

Suggested caption: **From video evidence to a strand that can be edited.** The project film illustrates how a local image orientation admits a plane of 3D tangents. Additional views constrain the exterior direction. MonoHair infers directions inside the hair volume and grows strands through the field. For planning, the highlighted curve supplies arc length along the strand and local curvature along its path. The ring depicts the local radius of curvature.

From this directory, run `python render_input.py --output strand_input` to assemble the PDF and PNG. Use `--video FILE.mp4` to restore the crops from the original film, optionally with `--ffmpeg /absolute/path/to/ffmpeg`. Rendering requires Pillow and Matplotlib.
