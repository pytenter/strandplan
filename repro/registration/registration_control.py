"""Measure transform recovery on a wig bust after perturbing its pose and vertices."""
import argparse
import hashlib
import json
from pathlib import Path

import numpy as np
import scipy
from hair_ops.compose import read_obj_uv, register, transform

SCALE = 1.07
TRANSLATION_M = np.array([0.012, -0.008, 0.020])
SEED = 2026


def run(mesh_path):
    fixed, triangles, _, _ = read_obj_uv(mesh_path)
    upper = fixed[:, 1] > fixed[:, 1].max() - 0.17
    pivot = fixed[upper].mean(axis=0)
    noise = np.random.default_rng(SEED).normal(size=fixed.shape)
    records = []
    for angle in (-25, 0, 25, 45):
        theta = np.deg2rad(angle)
        c, s = np.cos(theta), np.sin(theta)
        rotation = np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]])
        clean_moving = SCALE * ((fixed - pivot) @ rotation.T) + pivot + TRANSLATION_M
        for sigma_mm in (0.0, 1.0):
            moving = clean_moving + noise * (sigma_mm / 1000)
            estimated, residual = register(moving, triangles, fixed, triangles)
            errors = np.linalg.norm(transform(clean_moving[upper], estimated) - fixed[upper], axis=1)
            records.append({
                "yaw_deg": angle,
                "per_axis_noise_mm": sigma_mm,
                "before_rms_mm": float(1000 * np.sqrt(np.mean(np.sum((clean_moving[upper] - fixed[upper]) ** 2, axis=1)))),
                "transform_rms_mm": float(1000 * np.sqrt(np.mean(errors ** 2))),
                "transform_p95_mm": float(1000 * np.quantile(errors, 0.95)),
                "trimmed_surface_residual_mm": float(1000 * residual),
            })
    return {
        "planner_commit": "f176ccbb435a6845f9b78901d035aa7b8a0d278d",
        "mesh_sha256": hashlib.sha256(mesh_path.read_bytes()).hexdigest(),
        "vertices": len(fixed), "faces": len(triangles), "evaluation_vertices": int(upper.sum()),
        "scale": SCALE, "translation_mm": (1000 * TRANSLATION_M).tolist(),
        "seed": SEED, "numpy": np.__version__, "scipy": scipy.__version__, "trials": records,
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mesh", type=Path, help="big_wavy1/bust_long_tsfm.obj")
    parser.add_argument("--out", type=Path, default=Path(__file__).with_name("results.json"))
    args = parser.parse_args()
    args.out.write_text(json.dumps(run(args.mesh), indent=2) + "\n", encoding="utf-8")
