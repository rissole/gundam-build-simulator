"""Check proposed rows in memory with the workshop author and WB3 obstacles."""
import math
import sys
from pathlib import Path

sys.dont_write_bytecode = True
ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0,str(ROOT/'design/game/workshop-upper-body'))
import WB3 as w

z = w.zones
layout,hip = z.load()
original = z.units
plate = z.rect(-3.60,33.65,1.20,1.70)
hand = z.rect(-11.99,32.80,.68,4.98)


def proposed(layout,hip):
    out = original(layout,hip)
    for key,plan,h in [('plates',plate,.50),('beams',hand,1.72)]:
        out[key] = z.Unit(key,'assembly_stores')
        out[key].add(plan,h)
    return out


def site():
    z.audit(layout,hip)
    try:
        z.units = proposed
        z.audit(layout,hip)
    finally:
        z.units = original
    for plan in [plate,hand]:
        for key,u in original(layout,hip).items():
            if not key.startswith('chest_rack'):
                for r in u.rects:
                    assert z.gap(plan,r)>=1.2,(plan,key,r)
    # Preserve pickups at the adjacent racks. Deck centre derives from
    # magnets, not the load origin. Allow .8 m per side before yaw.
    crane = layout['crane']
    for name,ride in crane['ride']['routes'].items():
        task = crane['tasks'][name]
        pose = task.get('source_pose')
        if not pose or pose['position'][2]<26:
            continue
        basis = z.euler_basis(pose['rotation_degrees'])
        def world(p):
            return [a+sum(u*v for u,v in zip(row,p)) for a,row in zip(pose['position'],basis)]
        points = [world(p) for p in task['magnetic_points'].values()]
        x,_,q = world(task.get('rig_center_offset',[0,0,0]))
        x += sum(p[0] for p in points)/len(points)-pose['position'][0]
        q += sum(p[2] for p in points)/len(points)-pose['position'][2]
        dx,_,dz = ride['side']
        size = 1.6*(abs(dx)+abs(dz))
        deck = z.rect(x+dx*ride['offset'],q+dz*ride['offset'],size,size)
        beam = max(p[1] for p in points)+task['rig_clearance']
        underside = beam+ride['deck_y']-.1
        for r,top in [(plate,.50),(hand,1.72)]:
            assert max(z.gap(deck,r),underside-top)>.04,(name,r,deck,underside)
        if name.startswith(('cross_beam','spine_block')):
            assert max(p[1] for p in points)+task['rig_clearance']-.10>1.72+.04
            for p in points:
                assert p[0]-.10>hand[1]
    print('Neighbour deck pickups and chest magnet lines clear')


def flight():
    work = layout['workshop']
    blocks = [("shoe bench",(.06,4.79,1.49,2.61))]+[(k,r) for k,u in original(layout,hip).items() for r in u.rects]
    obs = w.overhead(layout,hip,work['parts_hall'],blocks)
    # At t4/t8 the 2.94 m finished engine is absent. check.py measures
    # the empty cart and stock through t7, including its north panel.
    obs = [(k,r,lo,1.37 if k=='cart' else hi) for k,r,lo,hi in obs]
    obs.extend([('plates',plate,0,.50),('beams',hand,0,1.72)])
    # Chuck centre, slew at height, then reach the cart from the west.
    path = [(-3.6,.123,33.65),(-3.6,10,33.65),(-3.60,10,18.50),
            (-.65,10,18.5),(-.65,.46,18.5)]
    for i,(a,b) in enumerate(zip(path,path[1:])):
        for what,rx,rz,offset,low,high in [
                ('plate',.53 if i==0 else .69 if i==3 else .88,
                 .69 if i==0 else .53 if i==3 else .88,0,-.043,1),
                ('hook',.50,.50,0,1,22.99),
                ('deck',.8,.8,-2.35,.33,2.65),
                ('arm',.25,1.175,-1.175,1.30,1.95)]:
            plan = (min(a[0],b[0])-rx,max(a[0],b[0])+rx,
                    min(a[2],b[2])+offset-rz,max(a[2],b[2])+offset+rz)
            for k,r,lo,hi in obs:
                if what=='plate' and ((i==0 and k=='plates') or (i==3 and k=='cart')):
                    continue
                ceiling = high if what=='hook' else max(a[1],b[1])+high
                assert max(z.gap(plan,r),min(a[1],b[1])+low-hi,lo-ceiling)>.04,(i,what,k,r,lo,hi)
    print('Plate, rider, hanger and hook envelopes clear to cart')


if __name__=='__main__':
    site()
    flight()
