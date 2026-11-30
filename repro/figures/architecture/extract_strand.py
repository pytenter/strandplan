"""Recover the exact scored strand pictured in film_art/lock.json and replay its length budget."""
from pathlib import Path
import argparse
import hashlib
import json
import sys

import numpy as np

TASK = 'big_wavy1_to_short_curly1'

def projected(points):
    return np.stack((.88 * points[..., 0] + .475 * points[..., 1], -points[...,2]),axis=-1)

def extract(work,paper,curves_output=None):
    sys.path.insert(0,str(paper / 'repro/source'))
    from hair_ops import io, restyle, styling, target_style
    from hair_ops.model import load_asset
    from hair_ops.planner.forward import apply_operation
    from hair_ops.planner.sample import from_state

    report = json.loads((paper/'repro/transfer'/f'{TASK}.json').read_text())
    lock = json.loads((paper/'repro/figures/film_art/lock.json').read_text())
    with np.load(work/f'{TASK}.npz',allow_pickle=False) as cache:
        ids = cache['ids']
        assert hashlib.sha256(ids.astype('<i8').tobytes()).hexdigest() == report['source_id_sha256']
        cut = projected(cache['regular64'])
        matching = np.flatnonzero(np.max(np.abs(cut-cut[:,0:1]-np.asarray(lock['cut'])),axis=(1,2))<1e-8)
        assert len(matching)==1, 'Expected one and only one match to the drawn 64-point post-cut curve'
        i = int(matching[0]); idx = int(ids[i])
        assert idx not in cache['fit_ids']
        np.testing.assert_allclose(projected(cache['free64'][i])-cut[i,0],lock['trim'],atol=2e-7,rtol=0)
        zone = int(cache['zone'][i])
        cuts,rods,_ = restyle.split(report['plan'])
        rod = rods[zone]
        L, ell, goal, R = (float(cache[key][i]) for key in ('lengths','keep','goal','reach'))
        state=load_asset(work/'big_wavy1/design.json',work)
        source_ids = np.load(work/'big_wavy1/design_ids.npy')
        local=np.flatnonzero(source_ids==idx);assert len(local)==1
        sample=from_state(state,ids=local)
        current=sample.length.copy()
        cut_sequence=[]
        for operation in cuts:
            current,cut_mask=apply_operation(sample,operation,current)
            cut_sequence.append(dict(id=operation['id'],type=operation['type'],effective=bool(cut_mask[0]),retained_mm=float(current[0])*1000))
        np.testing.assert_allclose([sample.length[0],current[0]],[L,ell],atol=2e-8,rtol=0)
        # Evaluate occupancy at the saved path points using the exact fitted target and registration.
        raw,_,_ = target_style.target_strands(work/'short_curly1/design.json',work,np.asarray(report['target_to_source']))
        volume=styling.Volume(io.working(raw,state.shift))
        path=cache['paths'][i]
        step=float(cache['trace_step_m'])
        dist=np.arange(len(path))*step
        outside=~volume.inside(path) & (dist > .015) & (dist <= R)
        pairs=np.flatnonzero(outside[1:] & outside[:-1])
        s=float((pairs[0]-1)*step) if len(pairs) else R
        eta=float(restyle.curl_shrink(rod['rod_diameter_mm'],rod['pitch_mm'],rod['time_s']))
        base=rod['root_protect_mm']/1000
        want=min(s,base)+max(0,s-base)/eta
        check,_=restyle.volume_lengths(np.array([s]),np.array([R]),np.array([L]),np.array([eta]))
        np.testing.assert_allclose(check[0],goal,rtol=0,atol=2e-8)
        free=min(ell,goal); cap=max(free,ell-.030)
        out=dict(task=TASK,source_asset='big_wavy1',scored_wig_id_zero_based=idx,
                 scored_row_zero_based=i,test_sample_size=len(ids),outline_score_used_for_selection=False,
                 match='first illustrated strand in method.replay_lock / film_art/lock.json',
                 source_id_sha256=report['source_id_sha256'],rod_operation=rod['id'],
                 rod_diameter_mm=rod['rod_diameter_mm'],rod_pitch_mm=rod['pitch_mm'],
                 winding=rod['wrap'],handedness=rod['handedness'],exposure_s=rod['time_s'],
                 protected_base_mm=rod['root_protect_mm'],eta=eta,
                 source_length_mm=L*1000,trace_budget_mm=R*1000,
                 exit_mm=s*1000,detected_exit=bool(len(pairs)),
                 first_two_exterior_samples_mm=([float(dist[pairs[0]]*1000),float(dist[pairs[0]+1]*1000)] if len(pairs) else []),
                 uncapped_material_request_mm=want*1000,bounded_goal_mm=goal*1000,
                 section_target_including_margin_mm=min(L,goal+.030)*1000,
                 section_cut_sequence=cut_sequence,post_cut_material_mm=ell*1000,
                 section_removed_mm=(L-ell)*1000,section_target_excess_mm=(ell-min(L,goal+.030))*1000,
                 final_trim_removed_mm=(ell-free)*1000,final_material_mm=free*1000,
                 capped_trim_removed_mm=(ell-cap)*1000,capped_final_material_mm=cap*1000,
                 displayed_arc_mm={k:float(np.linalg.norm(np.diff(cache[k][i],axis=0),axis=1).sum()*1000)
                                   for k in ('src64','regular64','free64','capped64')})
        if curves_output:
            inside = volume.inside(path)
            last = int(np.floor(R / step)) + 1
            root = cut[i,0]
            display = lambda x: ((projected(x)-root)*1000).tolist()
            curves={
                'units':'mm; original plotting projection; positive y down',
                'source_id':idx,'path_step_mm':1000*step,'exit_sample':int(round(s/step)),
                'root':[0,0], 'source':display(cache['src64'][i]),
                'path':display(path[:last]),'path_inside':inside[:last].astype(int).tolist(),
                'post_cut':display(cache['regular64'][i]),'wound':(1000*np.asarray(lock['wind'])).tolist(),
                'uncapped':display(cache['free64'][i]),'capped':display(cache['capped64'][i])
            }
            curves_output.write_text(json.dumps(curves,separators=(',',':'))+'\n')
    return out

if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--work',required=True,type=Path)
    ap.add_argument('--paper',type=Path,default=Path.cwd())
    ap.add_argument('--output',required=True,type=Path)
    ap.add_argument('--curves-output',type=Path,help='Optional 2-D matched polylines for the illustrated asset strand')
    args=ap.parse_args(); args.output.write_text(json.dumps(extract(args.work.resolve(),args.paper.resolve(),args.curves_output),indent=2)+'\n')
