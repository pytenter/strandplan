# Section parameter detail

The left panel reads the five perm operations stored in each of the two controlled transfer JSON records. The axial interval in millimetres for a fully wound 100 mm segment is 100 p / hypot(pi d, p), with diameter d and pitch p in mm. This measure excludes the unwound base, amplitude transition and head projection. The right panel is an illustrative one-strand calculation from the published objective. It draws no measurements from the recorded cases. Costs in the figure use mm squared. The final trim removes up to 30 mm.

When the script is placed at repro/figures/section_parameters/section_parameters.py, the default records directory is repro/transfer. From the paper root, run

    python repro/figures/section_parameters/section_parameters.py --output figures/section_parameters

Use --records to choose an alternative records directory. Rendering uses Matplotlib and the included DejaVu Sans font.
