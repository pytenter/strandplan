"""Draw inverse planning and replay from a matched long-to-short wig experiment."""
import argparse
import json
from pathlib import Path
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.collections import LineCollection
from matplotlib.colors import LinearSegmentedColormap
from matplotlib.patches import FancyArrowPatch
import numpy as np
from scipy.ndimage import gaussian_filter

PROJECT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(PROJECT / "repro/source"))
from hair_ops import io, perm_shape, restyle, styling
from hair_ops.compose import transform
from hair_ops.model import load_asset
from hair_ops.operators import lifted_directions
from hair_ops.planner.forward import apply_operation, keep_lengths
from hair_ops.planner.sample import from_state

TASK = "big_wavy1_to_short_curly1"
INK, SLATE, TEAL, AMBER = "#20343D", "#435D6D", "#137971", "#AD6234"
PALE, MUTED = "#C4CED1", "#52626A"
WIDTH, HEIGHT = 514, 198
CENTERS = np.array([62, 190, 318, 448])


def project(curves):
    """Fixed, slightly oblique orthographic view, with z up."""
    x = .88 * curves[..., 0] + .475 * curves[..., 1]
    return np.stack((x, curves[..., 2]), axis=-1)


def lines(ax, points, color, *, width=.6, alpha=1., style="solid", raster=False):
    ax.add_collection(LineCollection(points, colors=color, linewidths=width,
                                     alpha=alpha, linestyles=style, rasterized=raster))


def fit(ax, points, margin=.05):
    xy = np.concatenate([p.reshape(-1, 2) for p in points])
    low, high = xy.min(0), xy.max(0)
    pad = np.max(high - low) * margin
    ax.set(xlim=(low[0]-pad, high[0]+pad), ylim=(low[1]-pad, high[1]+pad))


def curve_axes(fig, center, y, width=111, height=51):
    ax = fig.add_axes([(center-width/2)/WIDTH, y/HEIGHT, width/WIDTH, height/HEIGHT])
    ax.set_aspect("equal")
    ax.axis("off")
    return ax


def inputs(work, matrix, state):
    points, offsets = io.read_hair(work / "short_curly1/design.hair")
    return io.working(transform(points, matrix), state.shift), offsets


def diagram_of_plane(ax, full, op):
    # Rotate the view into the cutting plane's normal and a perpendicular tangent.
    # Every intersection then projects onto an exact straight line in the image.
    normal = np.array(op["guide"]["normal"], float)
    normal /= np.linalg.norm(normal)
    tangent = np.cross(normal, [0., 1., 0.])
    tangent /= np.linalg.norm(tangent)
    orientation = np.stack([tangent, normal])
    tilt = np.deg2rad(15)
    rotation = np.array([[np.cos(tilt), -np.sin(tilt)], [np.sin(tilt), np.cos(tilt)]])
    point = np.array(op["guide"]["point_mm"]) / 1000
    def view(xyz):
        return (xyz - point) @ orientation.T @ rotation.T

    retained, changed = apply_operation(full, op, full.length)
    ids = np.flatnonzero(changed)
    coords = (full.roots[ids]-point) @ tangent
    ordered = ids[np.argsort(coords)]
    shown = ordered[np.linspace(.22*len(ids),.78*len(ids),12).astype(int)]
    roots = full.roots[shown]
    direction = lifted_directions(full.normals[shown], op["elevation_deg"], op["overdirection_deg"])
    hits = roots + direction*retained[shown,None]
    tails = hits + direction*np.minimum(.026,full.length[shown]-retained[shown])[:,None]
    dots, starts = view(hits), view(roots)
    bounds = (hits-point) @ tangent
    baseline = view(point + np.array([bounds.min()-.014,bounds.max()+.014])[:,None]*tangent)
    lines(ax,view(np.stack([roots,hits],axis=1)),SLATE,width=.75)
    lines(ax,view(np.stack([hits,tails],axis=1)),PALE,style="dotted",width=.8)
    ax.plot(*baseline.T,color=AMBER,lw=1.65)
    ax.scatter(*dots.T,s=4,c=AMBER,lw=0,zorder=4)
    ax.scatter(*starts.T,s=4,c=SLATE,lw=0,zorder=3)
    fit(ax,[baseline,starts,view(tails)],margin=.07)


def replay_lock(cache, plan, state, full, local_ids):
    """Recover the pre-trim stage and select a lock with its true clump leaders."""
    cuts, rods, _ = restyle.split(plan)
    keep_all = keep_lengths(full, cuts)
    clumps = perm_shape.clumps(state.roots)
    groups = clumps[full.ids]
    order = np.lexsort((-keep_all, groups))
    first = np.r_[True, groups[order][1:] != groups[order][:-1]]
    leaders = full.ids[order[first]]
    group_has_leader = np.isin(groups[local_ids], groups[leaders[np.isin(leaders, local_ids)]])
    sample = from_state(state, ids=local_ids)
    keep, reach = cache["keep"], cache["reach"]
    axis = styling.resample_paths(cache["paths"], np.minimum(keep, reach))
    before_trim = restyle.permed(sample,keep,rods,clumps,restyle.head_field(state),paths=axis)
    final_keep = np.minimum(keep,cache["goal"])
    predicted = restyle.truncate(before_trim, keep, final_keep)
    np.testing.assert_allclose(predicted[group_has_leader],cache["free64"][group_has_leader],atol=4e-7,rtol=0)

    # A localized example that actually undergoes both cuts. No target score enters selection.
    roots = sample.roots
    keep_ids = np.flatnonzero(group_has_leader & (cache["zone"] >= 0)
                              & (cache["lengths"]-keep > .022) & (keep-final_keep > .018)
                              & (final_keep > .065) & (keep < .22))
    # Central patch of an edited left-side lock.
    side = keep_ids[roots[keep_ids,0] < np.median(roots[keep_ids,0])]
    anchor = np.median(roots[side], axis=0)
    shown = side[np.argsort(np.linalg.norm(roots[side]-anchor,axis=1))[:10]]
    stages = [project(q[shown]) for q in
              (cache["src64"], cache["regular64"], before_trim, cache["free64"])]
    measured = [np.median(v[shown])*1000 for v in (cache["lengths"], keep, keep-final_keep)]
    return stages, project(axis[shown]), measured


def draw(work, report, output):
    plan_info = json.loads(report.read_text())
    plan = plan_info["plan"]
    with np.load(work / (TASK+".npz"),allow_pickle=False) as z:
        cache = {k:z[k] for k in z.files}
    state = load_asset(work / "big_wavy1/design.json",work)
    full = from_state(state)
    matrix = np.asarray(plan_info["target_to_source"])
    target, offsets = inputs(work,matrix,state)
    raw_ids = np.load(work/"big_wavy1/design_ids.npy")
    sampled = np.searchsorted(raw_ids,cache["ids"])
    np.testing.assert_array_equal(raw_ids[sampled],cache["ids"])
    np.testing.assert_allclose(full.roots[sampled],cache["src64"][:,0],atol=1e-7)
    stages, axes, measured = replay_lock(cache,plan,state,full,sampled)
    rng = np.random.default_rng(718)
    plt.rcParams.update({"font.family":"DejaVu Sans","pdf.fonttype":42,
                         "mathtext.fontset":"dejavusans"})
    fig = plt.figure(figsize=(WIDTH/72, HEIGHT/72),facecolor="white")
    base = fig.add_axes([0,0,1,1])
    base.set(xlim=(0,WIDTH),ylim=(0,HEIGHT))
    base.axis("off")
    def label(x,y,txt,*,size=8.,color=INK,bold=False,ha="left"):
        base.text(x,y,txt,fontsize=size,color=color,ha=ha,va="center",
                  fontweight="bold" if bold else "normal")
    def band(y,title,side_note,split):
        label(2,y,title,size=10.2,bold=True)
        label(WIDTH-2,y,side_note,size=7.55,color=MUTED,ha="right")
        base.plot([2,WIDTH-2],[y-7,y-7],color="#C9D3D4",lw=.65)
        base.plot([2,split],[y-7,y-7],color=TEAL if y>100 else AMBER,lw=1.6)
    def arrow(x,y):
        base.add_patch(FancyArrowPatch((x-7,y),(x+6,y),arrowstyle="-|>",
                                       mutation_scale=9,linewidth=1,color="#677B82",shrinkA=0,shrinkB=0))
    band(191,"Inverse planning","Long wavy source and short curly target",97)
    band(91,"Forward replay","Ten source strands, followed through the edit",98)
    for x in (126,254,382):
        arrow(x,149)
        arrow(x,51)
    for x,title,sub in zip(CENTERS,
            ("Register the grooms","Trace target flow","Infer rods and lengths","Fit shared cut guides"),
            ("Source and target","Path endpoints at volume exits","Requested length at each root","Lifted rays meet a guide plane")):
        label(x,116,title,size=8.1,bold=True,ha="center")
        label(x,105,sub,size=7.1,color=MUTED,ha="center")
    for x,title,sub in zip(CENTERS,
            ("Original lock","Apply section cuts","Wind on styled paths","Finish with a dry trim"),
            (f"Material length {measured[0]:.0f} mm", f"Retained length {measured[1]:.0f} mm",
             "Curl detail and styling axes", f"Trim request {measured[2]:.0f} mm")):
        label(x,15,title,size=8.1,bold=True,ha="center")
        label(x,4.5,sub,size=7.1,color=MUTED,ha="center")

    src = cache["src64"]
    chosen = rng.choice(len(src),1000,replace=False)
    ref_ids = rng.choice(len(offsets)-1,1000,replace=False)
    target_examples = [target[offsets[i]:offsets[i+1]] for i in ref_ids]
    for pos, curves, color in ((26, src[chosen], SLATE),(85, target_examples,TEAL)):
        a = curve_axes(fig,pos,122,58,55)
        xy = [q[:,[0,2]] for q in curves]
        lines(a,xy,color,width=.38,alpha=.55,raster=True)
        fit(a,xy,margin=.015)

    # An actual orthographic projection of the planner's voxel occupancy.
    volume = styling.Volume(target)
    grid = volume.grid.any(axis=1).T
    x = volume.low[0] + (np.arange(grid.shape[1])+.5)*volume.cell
    z = volume.low[2] + (np.arange(grid.shape[0])+.5)*volume.cell
    a = curve_axes(fig,CENTERS[1],121,113,58)
    field = gaussian_filter(grid.astype(float),.70)
    a.contourf(x,z,field,levels=[.5,1.1],colors=["#DEEBE6"])
    a.contour(x,z,field,levels=[.5],colors=["#82AFA5"],linewidths=.58)
    paths, step = cache["paths"],float(cache["trace_step_m"])
    steps = np.arange(paths.shape[1])*step
    outside = (~volume.inside(paths)) & (steps>.015) & (steps[None,:] <= cache["reach"][:,None])
    sustained = outside[:,:-1] & outside[:,1:]
    last_inside = np.argmax(sustained,axis=1)-1
    eligible = np.flatnonzero(sustained.any(1) & (last_inside > 25))
    sorted_ids = eligible[np.argsort(paths[eligible,0,0])]
    ids = sorted_ids[np.linspace(0,len(sorted_ids)-1,18).astype(int)]
    tracks = [paths[i,:last_inside[i]+1][:,[0,2]] for i in ids]
    lines(a,tracks,TEAL,width=.75)
    tips = np.stack([q[-1] for q in tracks])
    a.scatter(*tips.T,s=6,c=AMBER,edgecolor="white",linewidths=.2,zorder=5)
    a.set(xlim=(x.min(),x.max()),ylim=(z.min(),z.max()))

    a = curve_axes(fig,CENTERS[2]-9,122,71,56)
    roots, goal = src[:,0],cache["goal"]
    order = np.argsort(roots[:,2])
    cmap=LinearSegmentedColormap.from_list("material",["#F4DFB2","#D7A167","#9F512E","#632F27"])
    a.scatter(roots[order,0],roots[order,1],s=2.2,c=1000*goal[order],cmap=cmap,
              vmin=0,vmax=200,edgecolors="none",rasterized=True)
    a.autoscale()
    key=fig.add_axes([349/WIDTH,132/HEIGHT,3.4/WIDTH,37/HEIGHT])
    key.imshow(np.linspace(0,1,128)[:,None],origin="lower",cmap=cmap,aspect="auto")
    key.axis("off")
    label(355,167,"200+",size=6.8)
    label(355,151,"mm",size=6.8,color=MUTED)
    label(355,133,"0",size=6.8)
    diagram_of_plane(curve_axes(fig,CENTERS[3],122,105,55),full,plan["operations"][0])

    # Each adjacent before/after pair shares a field of view and a physical scale.
    for j,(center,curves,color) in enumerate(zip(CENTERS,stages,(SLATE,SLATE,AMBER,AMBER))):
        a=curve_axes(fig,center,22,112,57)
        if j in (1,3):
            lines(a,stages[j-1],PALE,width=.52,style=(0,(2.,2.4)))
        if j==2:
            lines(a,axes[::3],TEAL,width=.67,style=(0,(3.2,2.)),alpha=.92)
        lines(a,curves,color,width=.84,alpha=.85)
        a.scatter(*curves[:,0].T,s=3,c=color,lw=0)
        bounds = np.concatenate(stages[:2] if j < 2 else stages[2:] + [axes]).reshape(-1,2)
        mid = (bounds.max(0) + bounds.min(0))/2
        scale = max(np.ptp(bounds,axis=0)/np.array([112.,57.]))*1.08
        a.set(xlim=mid[0]+np.array([-56.,56.])*scale,
              ylim=mid[1]+np.array([-28.5,28.5])*scale)
        if j in (0,2):
            # The first pair shares a field of view, and the detail pair shares a second.
            bar = .020
            xb = mid[0] - 51*scale
            yb = mid[1] - 23*scale
            a.plot([xb,xb+bar],[yb,yb],lw=.9,color=MUTED)
            a.text(xb,yb+2.5*scale,"20 mm",fontsize=6.4,color=MUTED,va="bottom")
    output.parent.mkdir(parents=True,exist_ok=True)
    fig.savefig(output,dpi=360,metadata={"Creator":"Matplotlib"})
    plt.close(fig)


if __name__ == "__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--work",type=Path,required=True,help="Geometry directory from the transfer experiment")
    parser.add_argument("--report",type=Path,default=PROJECT/"repro/transfer"/(TASK+".json"))
    parser.add_argument("--output",type=Path,default=PROJECT/"figures/method.pdf")
    args=parser.parse_args()
    draw(args.work.resolve(),args.report,args.output)
