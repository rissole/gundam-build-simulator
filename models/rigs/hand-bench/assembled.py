"""Shared export poses in mast space for the sheet and bench checks. Run inside Blender."""
import sys
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
OUT = HERE/'output'
sys.path[:0] = [str(HERE), str(HERE.parents[2]/'design/game/rig-redesign')]
import numpy as np
import check_palm as palm
import check_lift as lift
import check_posts as posts
import hand_cart as cart

C, B = palm.C, palm.B
# Standalone checkers select a single contract at import. Restore the shared
# lookup before evaluating descendants. Each pose class sees only its own mesh.
palm.NODES = {n:d for a in posts.PALM.values() for n,d in a['nodes'].items()}
palm.NODES.update(posts.NODES)
B.SPEC = palm.BENCH
groups = {}
parts = {}
for path in sorted(OUT.glob('*.glb')):
    if path.stem == 'hand_bench_covers':  # slots replace the blank covers
        continue
    g = C.Glb(path)
    groups[path.stem] = {}
    for n,q in g.nodes.items():
        if q.tris is None:
            continue
        assert n not in parts
        t = C.apply(q.world,q.tris) @ C.C3.T
        parts[n] = groups[path.stem][n] = dict(t=t, at=g.design(n)[:3,3])
        if n.startswith('Pilot') or n=='Coil':
            parts[n]['delta'] = lift.drawn(path,n)-t

def subset(names):
    return {n:q for name in names for n,q in groups[name].items()}

base = B.Moves(subset(['hand_bench']))
low = palm.Palm(subset(posts.PALM), [])
high = lift.Lift(groups[lift.NAME], [])
pair = posts.Posts(subset(posts.S), [])

def hold(pn,hand):
    v = palm.shoes_up(pn,hand)
    pad = palm.PADS.get(pn+' side')
    if pad:
        side = pad['arm'] if hand>0 else palm.other(pad['arm'])
        v.update(palm.head_state(pn,side,(0,0,0,0)))
        for n in palm.below('Arm_'+side):
            if n.startswith('Jaw_'+pn[3:]):
                v[n] = 1
    return v

def pose(hand=1, *, parked=False, aside=False, row=None, back=0, bridge=0,
         dz=lift.HIGH, opening=0, holders=None, front=None, held=0):
    f = cart.frame
    x = hand*(f.PARKED if parked else f.POST)
    y = hand*(f.ASIDE if aside or parked or row is not None else f.GATE)
    bar = posts.post(x,angle=90) if row is None else posts.post(
        x,cart.H+row,back,0 if hand>0 else 180,short=int(abs(row)>.30))
    m = pair.world({**bar, **posts.front(y), **(front or {})})
    m = {n:m[n] for n in pair.shown(m)}
    m.update(low.world(holders or {}))
    m.update(base.pose(held=held,bridge=bridge*lift.RUN,pins=0<bridge<1,trigger=0<bridge<1))
    top = high.world(dict(bridge=bridge,dz=dz,o=opening,q=0<opening<1))
    del top['draw']
    m.update(top, Rails=np.eye(4), Mat=C.move(*cart.MATS[0],0))
    return m, {'Coil':bridge, **{n:lift.late(opening) for n in top if n.startswith('Pilot')}}

def faces(state,n):
    m,draw = state
    q = parts[n]
    t = q['t']+draw[n]*q['delta'] if 'delta' in q else q['t']
    return C.apply(m[n],t)

def palm_stock(last):
    return [q for page in cart.palm.SUB.pages[:last] for p in cart.palm.SUB.on(page)
            for q in cart.seated(p.placed)]

def digits(angle=0):
    return [q for r in cart.ORDER for q in cart.for_hand(cart.knuckle(r,(angle,0,0)))+
            [s for p in cart.digit(r).pieces if p.page=='palm' for s in cart.seated(p.placed)]]

def thumb():
    return [q for p in cart.thumb.SUB.pieces for q in cart.seated(p.placed)]
