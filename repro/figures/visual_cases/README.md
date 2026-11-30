# Matched curls, registration frames and agent views

The pictures can be typeset from the included crops with Pillow and Matplotlib.

    python build.py --output-dir ./rebuilt

The curl figure compares the same rectangle in two side views. The boxes and enlargements are taken from the identical pixels in each portrait. The full program and short-curly target use the archived multiview renders that appear together near 02:58 in the film. In the agent gallery, side, rear and top panels come from those same source renders and the archived capped Opus result. The crops use the original resolution of the render sheets. The three registration illustrations and the three tool illustrations are extracted directly from the 26 fps project film. The tool montage illustrates the tools, independently of the archived Opus output.

The manifest records the zero-based source frame indices, times and rectangles, or the repository paths, revision and SHA-256 of each source render. To extract the crops again, supply both the matching local repository checkout and original film.

    python build.py --repo /path/to/checkout --video /path/to/project.mp4 --ffmpeg ffmpeg --output-dir ./rebuilt
