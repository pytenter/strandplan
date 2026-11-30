"""Measure the planning preview and the rest-curve integrator on the same straight axis."""
import argparse
import json
import platform
from pathlib import Path

import numpy as np
import scipy

from hair_ops.geometry import arclength, helix_parameters, perm_batch
from hair_ops.operators import setting_amount
from hair_ops.perm_shape import settle, settled_helix


def straight(length_m, count):
    z = -np.linspace(0, length_m, count)
    return np.column_stack((np.zeros_like(z), np.zeros_like(z), z))


def measure(curve, before):
    length = arclength(curve)[-1]
    length0 = arclength(before)[-1]
    return {"length_error_percent": float(100 * (length / length0 - 1)),
            "root_shift_mm": float(1000 * np.linalg.norm(curve[0] - before[0])),
            "tip_shift_mm": float(1000 * np.linalg.norm(curve[-1] - before[-1])),
            "tip_axial_reach_mm": float(-1000 * (curve[-1, 2] - curve[0, 2])),
            "root_tip_chord_mm": float(1000 * np.linalg.norm(curve[-1] - curve[0]))}


def sweep():
    rows = []
    rod_mm, pitch_mm, root_mm = 20., 30., 18
    normal = np.array([[1., 0., 0.]])
    curvature, torsion = helix_parameters(rod_mm, pitch_mm)
    for length_mm in (60, 120, 240):
        for t in (0, 1, 60, 300, 1200):
            amount = setting_amount(t)
            native = straight(length_mm / 1000, length_mm + 1)
            zone = native[root_mm:]
            transformed, = perm_batch([zone], normal, curvature=curvature, torsion=torsion,
                                      amount=amount, transition_m=.012)
            full = np.vstack((native[:root_mm], transformed))
            row = {"length_mm": length_mm, "time_s": t, "setting": amount,
                   "rest": measure(full, native), "preview": []}
            if t > 0:
                radius, pitch, _ = settled_helix(rod_mm, pitch_mm, t)
                row.update(radius_mm=1000 * radius, pitch_mm=1000 * pitch,
                           eta=float(pitch / np.hypot(pitch, 2 * np.pi * radius)))
                for count in (64, 256):
                    start = straight(length_mm / 1000, count)
                    for centered in (False, True):
                        out = settle(start[None], np.array([length_mm / 1000]), normal,
                                     radius=radius, pitch=pitch, start_m=root_mm / 1000,
                                     transition_m=.012, lift_deg=0., centred=centered)[0]
                        row["preview"].append(dict(centered=centered, samples=count, **measure(out, start)))
            rows.append(row)
    return rows


if __name__ == "__main__":
    parser = argparse.ArgumentParser(__doc__)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    result = dict(commit="f176ccbb435a6845f9b78901d035aa7b8a0d278d", python=platform.python_version(),
                  scipy=scipy.__version__, numpy=np.__version__, rod_diameter_mm=20.0, rod_pitch_mm=30.0,
                  root_protect_mm=18, transition_mm=12, core_step_mm=1, rows=sweep())
    args.out.write_text(json.dumps(result, indent=2, allow_nan=False) + "\n")
