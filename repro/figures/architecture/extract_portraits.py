"""Extract the three uncropped render layers of the W-to-C qualitative comparison."""
import argparse
from pathlib import Path
from PIL import Image, ImageChops
from pypdf import PdfReader

# The top row of qualitative.py draws source, ablation, full and target in that order.
# Zoom insets occupy their own image objects. Rectangle overlays and type are vectors.
PANELS = {"source": "I1.png", "full": "I4.png", "target": "I6.png"}

def extract(figure, out):
    out.mkdir(exist_ok=True, parents=True)
    layers = {i.name: i.image.convert("RGB") for i in PdfReader(figure).pages[0].images if i.name in PANELS.values()}
    portraits = {}
    for name, key in PANELS.items():
        rgb = layers[key]
        if rgb.size not in {(381, 446), (382, 446)}:
            raise ValueError(f"Unexpected image size for {key}: {rgb.size}")
        # White is the renderer canvas. Preserve all nonwhite RGB samples verbatim.
        alpha = ImageChops.difference(rgb, Image.new("RGB", rgb.size, "white"))
        r, g, b = alpha.split()
        alpha = ImageChops.lighter(r, ImageChops.lighter(g, b)).point(lambda x: 255 if x else 0)
        rgb.putalpha(alpha)
        canvas = Image.new("RGBA", (382,446))
        canvas.paste(rgb, (0,0))
        portraits[name] = canvas
    boxes = [im.getbbox() for im in portraits.values()]
    union = (max(0,min(b[0] for b in boxes)-2),max(0,min(b[1] for b in boxes)-2),
             min(382,max(b[2] for b in boxes)+2),min(446,max(b[3] for b in boxes)+2))
    for name, im in portraits.items():
        im.crop(union).save(out / f"{name}.png", optimize=True)
    return union

if __name__ == "__main__":
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("figure",type=Path)
    ap.add_argument("out",type=Path)
    args=ap.parse_args()
    print("Shared crop (left, top, right, bottom):",extract(args.figure,args.out))
