"""Decode the selected film frames once, then crop each panel at native resolution."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess
import tempfile

HERE = Path(__file__).resolve().parent


def extract(source, output, ffmpeg):
    manifest = json.loads((HERE / "frames.json").read_text())
    if hashlib.sha256(source.read_bytes()).hexdigest() != manifest["sha256"]:
        raise ValueError("The video differs from the 24 fps edit used for these plates.")
    panels = {key: bounds for group in manifest["panels"].values() for key, bounds in group.items()}
    frames = sorted({bounds[0] for bounds in panels.values()})
    expression = "+".join(f"eq(n,{frame})" for frame in frames)
    output.mkdir(exist_ok=True, parents=True)
    with tempfile.TemporaryDirectory() as tmp:
        raw = Path(tmp)
        subprocess.run([ffmpeg, "-v", "error", "-i", str(source), "-vf", f"select='{expression}'",
                        "-fps_mode", "passthrough", "-start_number", "0", str(raw / "%d.png")], check=True)
        for key, (frame, left, top, right, bottom) in panels.items():
            crop = f"crop={right-left}:{bottom-top}:{left}:{top}"
            subprocess.run([ffmpeg, "-v", "error", "-y", "-i", str(raw / f"{frames.index(frame)}.png"),
                            "-vf", crop, str(output / f"{key}.png")], check=True)
    print(f"{len(panels)} film crops from {len(frames)} frames")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--video", type=Path, required=True)
    parser.add_argument("--output", type=Path, default=HERE / "crops")
    parser.add_argument("--ffmpeg", default="ffmpeg")
    args = parser.parse_args()
    extract(args.video, args.output, args.ffmpeg)
