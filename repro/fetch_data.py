"""Prepare the six public wig files, with the hashes used for the experiments."""
import argparse
import hashlib
import json
from pathlib import Path
import shutil
import tempfile
from urllib.request import Request, urlopen

HERE = Path(__file__).resolve().parent
BASE = "https://huggingface.co/PincoLi/monohair-repro/resolve/a401e37bb58f1455635038426fa31e7b511bdd44/reconstructions/"


def digest(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def prepare(root, reference):
    for wig, values in reference.items():
        folder = root / "assets" / wig
        folder.mkdir(parents=True, exist_ok=True)
        cfg = folder / "asset.json"
        if not cfg.exists():
            shutil.copyfile(HERE / "source/assets" / wig / "asset.json", cfg)
        if digest(cfg) != values["config"]:
            raise ValueError(f"Different asset config: {cfg}")
        for field, name in (("hair","connected_strands.hair"),("bust","bust_long_tsfm.obj"),("scalp","scalp_tsfm.obj")):
            path = folder / name
            if path.exists():
                if digest(path) != values[field]:
                    raise ValueError(f"Existing file differs from reference: {path}")
                continue
            request = Request(f"{BASE}{wig}/{name}", headers={"User-Agent":"hair-restyling-reproduction/1"})
            with tempfile.NamedTemporaryFile(dir=folder, delete=False) as handle:
                temp = Path(handle.name)
            try:
                with urlopen(request, timeout=90) as response, temp.open("wb") as dest:
                    shutil.copyfileobj(response, dest)
                if digest(temp) != values[field]:
                    raise ValueError(f"Download differs from reference: {name}")
                temp.replace(path)
            finally:
                temp.unlink(missing_ok=True)
        print(f"Verified {wig}", flush=True)


if __name__ == "__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data",type=Path,required=True)
    args=parser.parse_args()
    prepare(args.data,json.loads((HERE / "transfer/inputs.json").read_text()))
