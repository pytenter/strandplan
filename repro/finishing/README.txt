Run from the paper directory after preparing the two transfer caches:
    python repro/finishing/evaluate.py --work WORK --output finishing_rerun.json

Sample split (seed 113): 1,024 of the transfer-evaluation roots fit the shared guides.
The remaining 3,072 score all four variants; seed 207 subsamples the already held-out
target pool to 3,072. All guide fitting is within-task. We keep the structural cut
program and perm-derived goal map fixed in both styling controls, then omit the curl.
Both variants use original sampled edge lengths and start at the same root. The table
is a control on bending freedom, not a simulation of a blow dryer. Both trims are
capped at 30 mm; each zone's absolute-length guide is fitted on a 2 mm grid, breaking
ties toward the longer length. The two variants are evaluated before any final head
collision projection. Curvature uses the same smoothed per-strand estimator as the
transfer protocol. The finite-strand counts in results.json provide its denominators.
