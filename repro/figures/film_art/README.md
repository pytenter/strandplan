# Figures from the project film and the controlled strand evaluation

Run `python repro/figures/film_art/draw.py --output-dir figures` from the package root. The supplied panel crops, curve coordinates, masks and archived experiment records suffice. Labels are vector text. Original media are optional. Run `restore_tiles.py` with a checkout and the original film to recover these crops; source image hashes, frame indices and crop rectangles are in `sources.json`.

The opening figure follows the archived scan-head program, with eight cuts, five rod zones and an uncapped trim. The matching front, side, rear and top contact sheet appears at about 02:58 in the team film. The figure uses the higher-resolution archived rear and top tiles (36,000 sampled display curves). The replay details use the same program's 40,000-curve renderer. These display samples are drawn from the 145,304-curve registered donor. The donor was framed separately. Within each comparison view the target and prediction share a camera, scale and crop. The source filenames and stage definitions can be checked in the project's `docs/paper/render_figs.py` at the recorded commit.

The top of the method overview illustrates a target flow trace, a volume exit, a schematic of axial reach and an oblique guide. Its lower row is actual controlled long-to-short task output: the first of the ten displayed strands from the detailed method figure, plus the three scored masks. `masks.py` compares each mask overlap with the recorded score. `lock.py` runs the same clump-aware replay as the detailed method figure. To recompute both into a fresh directory, use the commands below with `$GEOMETRY` pointing to the geometry cache produced by `repro/run.py`.

```sh
python repro/figures/film_art/masks.py --work "$GEOMETRY" --output ./film_geometry
python repro/figures/film_art/lock.py --work "$GEOMETRY" --output ./film_geometry/lock.json
python repro/figures/film_art/draw.py --computed ./film_geometry --output-dir ./redrawn
```

The operator figure pairs a digital crown cut with a separate rod schematic. See `../film_operations/README.md` for the six original frame indices, and `../film_reconstruction/reconstruction_frames.json` for the five reconstruction frames used in the supplement. The original, larger two-row operator sheet is also available as `figures/operator_replay.pdf`. The controlled temple comparison appears in the supplement.
