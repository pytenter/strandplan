# Source-curve completion on the archived long-wavy recipient fit

These scripts use Snowflake-Pink/monohair-repro at commit d9be034468b7050477772d6ad2530c310c3205c8 and the long-wavy hair and registration files distributed with that revision. The attributed source wig is PincoLi/monohair-repro, big_wavy1, CC BY-NC 4.0. The package contains no head photographs or raw model assets.

## Reproduce

Supply a Python interpreter with NumPy and SciPy. From this folder, set REPO to the absolute checkout path for the commit above, then run the following commands. The archive uses zero-padded part numbers and contains both geometry inputs and their map.

```sh
mkdir -p inputs results
cat "$REPO"/integrations/photo_head/model_parts/models.tar.gz.part-* | tar -xz -C inputs assets/team_hair/big_wavy1/connected_strands.hair outputs/me_long_wavy/long_wavy_fitted.hair outputs/me_long_wavy/registration.npz
python evaluate.py --input inputs --out results --write-hair
```

The program verifies all three inputs against the three SHA-256 hashes copied from the repository manifest. It imports the pinned completion code included under `repro/source/`. The optional `--write-hair` writes the full transfer used in the qualitative figure. The operations allocate large point arrays and a SciPy k-d tree for approximately ten million fitted points.

## Measurements

- Full-source pass: the implementation fits a global affine map to at most 20,000 paired vertices and interpolates the affine residual of the four nearest fitted source vertices by inverse squared distance. It directly copies vertices already in the registered fit. Support distances are Euclidean distances in the *source* coordinate system, in millimetres. They are not recipient-head errors. Source-curve reinstatement does not create new confirmed scalp attachments.
- Held-out check: among the 145,304 paired curves, sample 14,530 whole curves without replacement using NumPy's default_rng(20261129). Exclude the associated target vertices from the affine fit, neighbor lookup, and correction. Apply the same global affine to both predictions. Compare affine alone, affine plus its nearest support vertex's residual, and affine plus the four-neighbor interpolated residual against the *archived fitted vertex coordinates*. Vertex quantiles pool all vertices in the withheld curves. Curve-balanced mean first averages vertices per curve. The missing curves in this check were originally accepted by registration. The naturally omitted 27,901 fragments have no paired recipient fit, so the measured holdout errors do not estimate their transfer error.
- This is one algorithmic long-wavy wig fit on one recipient. It does not measure geometric error against a physical hairstyle, accuracy on another subject, or the downstream effect on planner scores.

## Supplemental figure

`distributions.json` contains exact cumulative counts at 601 thresholds (zero and 600 logarithmically spaced distances from 0.001 to 200 mm). Each denominator is the number of vertices in its own population. The plot connects measured cumulative fractions at these thresholds; the horizontal axis is linear from 0 to 0.3 mm and logarithmic thereafter. The figure checks for monotonic counts and full terminal mass. To generate the vector PDF, install Matplotlib and run:

```sh
python plot.py --results results --out completion_diagnostics.pdf
```

The main paper also shows a common rear view of the retained fit, transferred
fragments and their union. Run from this directory after `--write-hair`:

```sh
python plot_fragments.py --complete results/full_big_wavy1.hair --registration inputs/outputs/me_long_wavy/registration.npz --output results/fragment_transfer --compact
```
