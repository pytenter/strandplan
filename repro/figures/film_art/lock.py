"""Export one scored lock from the ten-strand example used in the detailed method plate."""
import argparse
import json
from pathlib import Path
import sys
import numpy as np

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent))
sys.path.insert(0,str(HERE.parents[1]/'source'))
from method import from_state, load_asset, replay_lock

def main(work,path):
    tag='big_wavy1_to_short_curly1'
    state=load_asset(work/'big_wavy1/design.json',work)
    original=np.load(work/'big_wavy1/design_ids.npy')
    plan=json.loads((HERE.parents[1]/'transfer'/(tag+'.json')).read_text())['plan']
    with np.load(work/(tag+'.npz'),allow_pickle=False) as cache:
        local=np.searchsorted(original,cache['ids'])
        np.testing.assert_array_equal(original[local],cache['ids'])
        stages,_,_=replay_lock(cache,plan,state,from_state(state),local)
    # Preserve identity and one scale; translate all stages to the same root.
    displayed=[np.asarray(s[0]) for s in stages[1:]]
    root=displayed[0][0].copy()
    data={k:((pts-root)*[1,-1]).tolist() for k,pts in zip(('cut','wind','trim'),displayed)}
    path.write_text(json.dumps(data,separators=(',',':'))+'\n')

if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--work',required=True,type=Path)
    ap.add_argument('--output',required=True,type=Path)
    args=ap.parse_args()
    main(args.work,args.output)
