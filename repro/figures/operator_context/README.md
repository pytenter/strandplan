# Material requests at source roots

Panel A uses two unmodified crops of the same scene in the team film. The gold wireframe and red excess tips belong to the inverse-planning animation. Frame 3841 (147.73 s) and frame 3865 (148.65 s) use an identical 329 × 426-pixel window. The SHA-256 of the movie and exact coordinates are in `frames.json`. The graphics in B and C describe a separate long-wavy to short-curly held-out experiment.

The center drawing unrolls a single turn of the recorded fringe rod (12 mm diameter, 65 mm pitch). Its circumference is πd; its hair length per turn is the hypotenuse. Their ratio of pitch to hair length is the implementation's axial reach fraction for the fully wound portion. The program leaves the first 18 mm unwound. The scalp view shows one dot per scored source root at the XY coordinates of its original 3D position, looking from above the head with the subject facing the top. The color encodes the bounded, root-specific material request before section-guide fitting. Points with higher Z are drawn last, and the final color bin contains all requests of 200 mm or more. The map includes all 4,096 held-out strands. The illustrated envelope in A has no role in computing these measured requests.

Redraw with the bundled root data and movie crops:

    python repro/figures/operator_context/draw.py --output figures/operator_context

Re-extract root coordinates in millimeters and material requests from a fresh transfer evaluation:

    python repro/figures/operator_context/extract.py --work rerun/geometry --records rerun/transfer --output rerun/scored_roots.npz
    python repro/figures/operator_context/draw.py --data rerun/scored_roots.npz --records rerun/transfer --output rerun/operator_context

Restore the movie crops:

    python repro/figures/architecture/film/restore.py --video /path/to/film.mp4 --manifest repro/figures/operator_context/frames.json --output restored_context
