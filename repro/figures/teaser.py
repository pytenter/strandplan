"""Render the visual abstract from the bidirectional transfer experiment's W-to-C run.

python repro/figures/teaser.py --work /path/to/rerun/geometry --data /path/to/data --output figures/teaser.pdf
"""
import argparse
import json
from pathlib import Path
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle
import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "source"))
from hair_ops.model import load_asset

DPI = 360
RES = 900
TAG = "big_wavy1_to_short_curly1"
BROWN = np.array([103, 71, 50])
SECTIONS = np.array([[167, 105, 85], [197, 157, 92], [70, 147, 141],
                     [102, 132, 164], [145, 116, 142]])


def unit(x):
    return x / np.maximum(np.linalg.norm(x, axis=-1, keepdims=True), 1e-12)


class Camera:
    def __init__(self, extent, top, bust_cut=-.226):
        azimuth, elevation = np.deg2rad([24, 3])
        self.side = np.array([np.cos(azimuth), np.sin(azimuth), 0])
        self.eye = np.array([np.sin(azimuth)*np.cos(elevation),
                             -np.cos(azimuth)*np.cos(elevation), np.sin(elevation)])
        self.up = np.cross(self.eye, self.side)
        self.extent, self.top = extent, top
        self.bust_cut = bust_cut

    def project(self, v):
        x, y = v @ self.side, v @ self.up
        return np.stack([(x-.008)/self.extent*RES + RES/2,
                         (self.top-y)/self.extent*RES, v @ self.eye], axis=-1)


def mesh_depth(v, faces, camera):
    """Barycentric smooth shading and a shared visibility buffer for mesh and hair."""
    depth = np.full((RES, RES), -np.inf)
    image = np.full((RES, RES, 3), 255, dtype=np.uint8)
    # Flat cut through the display bust below the neck. Hair is kept at full length.
    mesh = v[faces]
    normal = np.cross(mesh[:,1]-mesh[:,0], mesh[:,2]-mesh[:,0])
    normals = np.zeros_like(v)
    for j in range(3):
        np.add.at(normals, faces[:,j], normal)
    normals = unit(normals)
    xyz = camera.project(v)
    light = unit(-.52*camera.side + .77*camera.up + .81*camera.eye)
    white = np.array([224, 225, 221])
    for tri in faces:
        if v[tri,2].max() < camera.bust_cut:
            continue
        a, b, c = xyz[tri]
        x0,x1 = max(0,int(np.floor(min(a[0], b[0], c[0])))), min(RES,int(np.ceil(max(a[0], b[0], c[0])))+1)
        y0,y1 = max(0,int(np.floor(min(a[1], b[1], c[1])))), min(RES,int(np.ceil(max(a[1], b[1], c[1])))+1)
        if x0 >= x1 or y0 >= y1:
            continue
        dx1,dy1 = (b-a)[:2]
        dx2,dy2 = (c-a)[:2]
        det = dx1*dy2-dy1*dx2
        if abs(det)<1e-9:
            continue
        y,x = np.mgrid[y0:y1,x0:x1]
        x, y = x+.5-a[0], y+.5-a[1]
        u,w = (x*dy2-y*dx2)/det, (y*dx1-x*dy1)/det
        d = a[2] + u*(b[2]-a[2]) + w*(c[2]-a[2])
        height = v[tri[0],2] + u*(v[tri[1],2]-v[tri[0],2])+w*(v[tri[2],2]-v[tri[0],2])
        z = depth[y0:y1,x0:x1]
        valid = (u>=0) & (w>=0) & (u+w<=1) & (d>z) & (height >= camera.bust_cut)
        if not valid.any():
            continue
        n0,n1,n2 = normals[tri]
        n = unit(n0 + u[valid,None]*(n1-n0) + w[valid,None]*(n2-n0))
        n *= np.where((n @ camera.eye < 0)[:,None], -1., 1.)
        lambert = np.clip(n @ light, 0, 1)
        tone = .60+.39*lambert+.035*np.maximum(n @ camera.eye,0)
        image[y0:y1,x0:x1][valid] = np.clip(tone[:,None]*white,0,255).astype(np.uint8)
        z[valid]=d[valid]
    return depth,image


def shade_segments(g, camera, zone):
    tangent = unit(np.diff(g,axis=1))
    light = unit(-.48*camera.side + .80*camera.up + .76*camera.eye)
    halfway = unit(light + camera.eye)
    directional = np.sqrt(np.maximum(0, 1-(tangent @ light)**2))
    sheen = np.maximum(0,1-(tangent @ halfway)**2)**10
    xy = (g[:,:-1]+g[:,1:])*.5
    # A broad optical sheen, shared across models. No measured hair color is used.
    front = np.clip((xy @ camera.eye+.125)/.25,0,1)
    rnd = np.random.default_rng(19).uniform(.82,1.13,(len(g),1))
    brightness = (.34 + .44*directional + .36*sheen + .17*front)*rnd
    base = BROWN if zone is None else np.where(zone[:,None] < 0, BROWN, SECTIONS[np.maximum(zone,0)])[:,None,:]
    return np.clip(brightness[...,None]*base + (sheen*front)[...,None]*np.array([22,19,17]),0,250).astype(np.uint8)


def render(g, v, f, camera, zone=None):
    depth, image = mesh_depth(v,f,camera)
    p = camera.project(g)
    a = p[:,:-1].reshape(-1,3)
    delta = np.diff(p,axis=1).reshape(-1,3)
    colors = shade_segments(g,camera,zone).reshape(-1,3)
    steps = np.maximum(1,np.ceil(np.linalg.norm(delta[:,:2],axis=1)*1.35).astype(int))
    rad = max(.75,.00043*RES/camera.extent)
    offsets = np.arange(-int(np.ceil(rad)),int(np.ceil(rad))+1)
    for length in np.unique(steps):
        ids = np.flatnonzero(steps==length)
        for block in np.array_split(ids, max(1,int(np.ceil(len(ids)*length/120000)))):
            t = np.arange(length+1)/length
            pts = a[block,None,:] + t[None,:,None]*delta[block,None,:]
            pos = pts.reshape(-1,3)
            ix,iy = np.floor(pos[:,:2]).T.astype(int)
            lines = np.repeat(block,length+1)
            for dy in offsets:
                for dx in offsets:
                    px,py=ix+dx,iy+dy
                    valid = ((px>=0)&(py>=0)&(px<RES)&(py<RES)&
                             ((px+.5-pos[:,0])**2 + (py+.5-pos[:,1])**2 <= rad*rad))
                    q = np.flatnonzero(valid)
                    if len(q)==0:
                        continue
                    x,y,z = px[q],py[q],pos[q,2]
                    np.maximum.at(depth,(y,x),z)
                    top = z >= depth[y,x]
                    image[y[top],x[top]] = colors[lines[q[top]]]
    # Screen-space ambient shading accents recessed fibers and the forehead.
    visible = np.isfinite(depth)
    sigma = .005 * RES / camera.extent
    local_weight = gaussian_filter(visible.astype(float), sigma)
    local_depth = gaussian_filter(np.where(visible, depth, 0.), sigma) / np.maximum(local_weight, 1e-8)
    setback = np.maximum(local_depth[visible] - depth[visible], 0.)
    shade = 1 - .37 * (1 - np.exp(-setback / .0055))
    image[visible] = np.rint(image[visible] * shade[:, None]).astype(np.uint8)
    return Image.fromarray(image)


def main(work,data,output):
    config = work/"big_wavy1/design.json"
    state = load_asset(config,data)
    geometry = np.load(work/(TAG+".npz"))
    info = json.loads((Path(__file__).resolve().parents[1]/"transfer"/(TAG+".json")).read_text())
    center = geometry["center"]
    mesh = state.bust_v - center
    face = state.bust_f
    full = Camera(.575, .108, bust_cut=-.444)
    cropped = Camera(.346, .116)
    # Both target and result use the same orthographic camera and identical crop.
    # The left pair retains a common scale so shortening is visible directly.
    setup = [
        ("src64", full, None), ("regular64", full, geometry["zone"]),
        ("target64", cropped, None), ("free64", cropped, None)
    ]
    views = [render(geometry[name] - center, mesh, face, cam, zone) for name, cam, zone in setup]
    slots = [(.005, .165), (.176, .165), (.359, .210), (.569, .210)]
    # Fractions of the camera image, with a wider crop around the source waves.
    crops = [(.187, .000, .839, .995), (.187, .000, .839, .995),
             (.057, .005, .982, .995), (.057, .005, .982, .995)]
    fig = plt.figure(figsize=(7.1, 2.06), facecolor="white")
    ink, teal, ochre = "#23343a", "#267875", "#9a623b"
    labels = ["(a) Source wig", "(b) Four cuts", "(c) Target", "(d) Prediction"]
    descriptions = ["Long waves", "Five rod zones", "Short curls", "Styled and trimmed"]
    # A registered screen-space window at the temple, in both full-size views.
    region = (.601, .449, .902, .627)
    for j, (view, (x, width), crop) in enumerate(zip(views, slots, crops)):
        image_bounds = tuple(int(round(f * RES)) for f in crop)
        photo = view.crop(image_bounds)
        ax = fig.add_axes([x, .180, width, .807])
        ax.imshow(photo, interpolation="lanczos")
        ax.set_axis_off()
        if j >= 2:
            left, top, right, bottom = (f * RES for f in region)
            marker = Rectangle((left-image_bounds[0], top-image_bounds[1]), right-left, bottom-top,
                               linewidth=.72, edgecolor=teal if j == 2 else ochre,
                               facecolor="none", joinstyle="miter")
            ax.add_patch(marker)
        fig.text(x+width/2, .128, labels[j], fontsize=8.7, ha="center", va="center", weight="bold", color=ink)
        fig.text(x+width/2, .048, descriptions[j], fontsize=7.5, ha="center", va="center", color="#47585b")
    # Same physical window, pulled directly from the two renders (no strand matching).
    x, width = .807, .186
    region_pixels = tuple(int(round(f * RES)) for f in region)
    for index, (y, label, accent) in enumerate([(.568, "Target", teal), (.188, "Prediction", ochre)]):
        detail = views[2+index].crop(region_pixels)
        ax = fig.add_axes([x, y, width, .337])
        ax.imshow(detail, interpolation="lanczos")
        ax.tick_params(left=False, bottom=False, labelleft=False, labelbottom=False)
        for edge in ax.spines.values():
            edge.set_edgecolor(accent)
            edge.set_linewidth(.76)
        ax.text(.025, .93, label, size=6.5, va="top", ha="left", color=accent,
                transform=ax.transAxes, bbox=dict(facecolor="white", alpha=.93, edgecolor="none", pad=1.2))
    fig.text(x+width/2, .128, "(e) Temple detail", fontsize=8.7, ha="center", va="center", weight="bold", color=ink)
    fig.text(x+width/2, .048, "Matched crops", fontsize=7.5, ha="center", va="center", color="#47585b")
    limits=info["limits"]
    assert limits["fitted_cuts"]==4 and limits["perm_zones"]==5
    output.parent.mkdir(parents=True,exist_ok=True)
    fig.savefig(output,dpi=DPI,metadata={"Creator":"Hair restyling study"})
    plt.close(fig)


if __name__ == "__main__":
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--work",type=Path,required=True)
    ap.add_argument("--data",type=Path,required=True)
    ap.add_argument("--output",type=Path,required=True)
    args=ap.parse_args()
    main(args.work.resolve(),args.data.resolve(),args.output)
