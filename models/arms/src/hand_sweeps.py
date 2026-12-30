"""The hand's own motion checks on the finished meshes instead of the design's plain solids, and all its digits closing at once.

    blender -b --python models/arms/src/hand_sweeps.py -- models/arms/arms_finger_armour.blend [more .blend files] [quick]

Omit the paths for all ten models. A finished mesh takes the place of its part's solids; every part without one stays as drawn. finger.more(), thumb.on_palm() and palm.travel() are the design's own; quick leaves them out.
"""
import os, sys
from mathutils import Vector
from mathutils.bvhtree import BVHTree
sys.dont_write_bytecode = True; HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(HERE, '../../..'))
sys.path[:0] = [HERE, os.environ.get('DESIGN') or os.path.join(ROOT, 'design/arms/parts')]          # DESIGN: another copy of the parts, to try a change
args = sys.argv[sys.argv.index('--')+1:]; files = [a for a in args if a != 'quick']; sys.argv = sys.argv[:1]
from hand_meshes import HandMeshes, models, finger_offset
import kit, finger as fg, thumb as th, palm as pm
RAYS = [Vector(v).normalized() for v in ((.2873, .6151, .7341), (-.7717, .3339, .5413), (.5119, -.8037, .3033))]

meshes = HandMeshes(files or models())
used, worst = {}, {}


def shape(o, q, shift):
    """The mesh as a solid of the kit, in the axes q's piece is written in."""
    back = lambda v: Vector(kit._mv(q.back, tuple(v[i]+shift[i]-q.off[i] for i in range(3))))
    V = [back(o.matrix_world@v.co) for v in o.data.vertices]; tree = BVHTree.FromPolygons(V, [tuple(p.vertices) for p in o.data.polygons])
    # The kit checks that every edge has two faces, and uses the vertices
    # for bounds after each rotation. Keep the true topology for both.
    skin = [[tuple(V[i]) for i in face.vertices] for face in o.data.polygons]
    def depth(p):
        p = Vector(p); d = tree.find_nearest(p)[3]; votes = 0
        for ray in RAYS:                                         # one ray in a few hundred grazes an edge and miscounts: two of three decide
            n, at, last = 0, p, None
            while (hit := tree.ray_cast(at, ray))[0] is not None: n += hit[2] != last; last = hit[2]; at = hit[0]+ray*1e-5
            votes += n % 2
        return d if votes > 1 else -d
    return kit.Shape([min(v[i] for v in V) for i in range(3)], [max(v[i] for v in V) for i in range(3)], depth, skin)


def swap(pieces, shift=(0, 0, 0)):
    for p in pieces:
        pn = kit.short(p.pn)
        if pn not in meshes.parts: continue
        q = p.placed[0]
        o, delta = meshes.nearest(pn, q, shift)
        worst[pn] = max(worst.get(pn, 0), delta)
        s = shape(o, q, shift); p.add[:] = [s]; p.cut[:] = []; used.setdefault(pn, set()).add(o.name)
        p.placed[:] = [kit.Placed(p, x.off, x.rot, x.key) for x in p.placed]
    return pieces


plain = fg.sub
def sub(short=False, F0=.14, name='finger'): s = plain(short, F0, name); swap(s.pieces, finger_offset(F0, short)); return s
fg.sub = sub
for s in (fg.SUB, th.SUB, pm.SUB): swap(s.pieces)
short_sample = fg.sub(True, .42)
print('MESH', len(used), 'numbers; farthest box from its drawing', ', '.join(f'{k} {v*1000:.1f}' for k, v in sorted(worst.items(), key=lambda i: -i[1])[:4]), 'mm')
print('DRAWN', ' '.join(sorted({kit.short(p.pn) for s in (fg.SUB, short_sample, th.SUB, pm.SUB) for p in s.pieces if kit.short(p.pn).startswith('AR-')}-set(used))), flush=True)


def fist(simultaneous=False):
    """All five digits and the whole palm, plates on, from open to the fist: the middle and tip joints first, the roots next, the thumb last."""
    bad = {}; F = [fg.sub(abs(y) > .3, y) for y in fg.ROW]; P = [q for p in pm.SUB.pieces for q in p.placed]; O = (0, 0, 0)
    stops = [(O, O), ((0, *fg.FIST[1:]), O), (fg.FIST, O), (fg.FIST, (0, 0, 70)), (fg.FIST, (49, 0, 70)), (fg.FIST, th.FIST)]
    steps = 64 if simultaneous else 16
    if simultaneous:
        stops = [stops[0], stops[-1]]
    for a, b in zip(stops, stops[1:]):
        for k in range(steps + 1):
            f, t = (tuple(x+(y-x)*k/steps for x, y in zip(u, v)) for u, v in zip(a, b)); D = [[q for g, q in fg.body(s, f) if g] for s in F]+[[q for g, q in th.body(t) if g]]
            for i, A in enumerate(D):
                for q in A:
                    for r in [r for B in D[i+1:] for r in B]+P:
                        pair = (i, q.key, r.key)
                        if pair not in bad and (v := kit.meet(q, r, budget=400)): bad[pair] = f'{v*1000:.1f} mm at fingers {f}, thumb {t}'
    front = min(v[0] for A in D for q in A for v in fg.corners(q)); print(f'  The closed fist reaches e {front:.4f}.'); return [f'{k}: {v}' for k, v in bad.items()]+([f'fist reaches e {front:.4f}'] if front < -.7015 else [])


def glove():
    """RM1 mast_glove.each/bends/swing. Sample independent thumb timing too."""
    palm = [q for p in pm.SUB.pieces for q in p.placed]
    fingers = [fg.sub(abs(y)>.3,y) for y in fg.ROW]
    bad = set()
    def clear(a,b):
        for q in a:
            for p in b:
                if kit.meet(q,p,budget=400):
                    bad.add((q.key,p.key))
    def mix(a,b,t):
        return tuple(x+(y-x)*t for x,y in zip(a,b))
    def moving(pairs):
        return [q for g,q in pairs if g]
    ready = (41,0,30)
    stop = fg.FIST
    thumbs = []
    for j in range(21):
        angles = mix((0,0,0),ready,j/12) if j<=12 else mix(ready,th.FIST,(j-12)/8)
        hand = moving(th.body(angles))
        clear(hand,palm)
        thumbs.append(hand)
    for bar in (False,True):
        for k in range(21):
            m = k/20
            current = []
            for i,s in enumerate(fingers):
                t = max(0,min(1,m*1.36-i*.12))
                angles = mix((0,0,0),stop,t)
                if bar:
                    angles = (7*min(1,t/.2), (80 if i in (0,3) else 90)*t,
                              (74 if i in (0,3) else 62)*t)
                digit = moving(fg.body(s,angles))
                clear(digit,palm+current)
                current.extend(digit)
            if bar:
                thumb = moving(th.body(mix(ready,th.GRIP,max(0,10*m-9))))
                clear(thumb,current+palm)
                # Rubber interference is measured by the separate pad tests.
                clear([q for q in current+thumb if not q.key.startswith('AR-559')],[th.BAR])
            else:
                for thumb in thumbs:
                    clear(thumb,current)
    return sorted(bad)


def digit_drivers(sub):
    """M10 access before the digit leaves the bench, in page order."""
    built, errors, count = [], [], 0
    for page in sub.pages:
        for part in sub.on(page):
            for q in part.placed:
                if page.id in ('covers','backs') and part.pn.startswith('H-10'):
                    count += 1
                    back = kit._unit(q.turn(part.way[0]))
                    axis = next(i for i,v in enumerate(back) if v)
                    u = [i for i in range(3) if i != axis]
                    head = [(a+b)/2 for a,b in zip(q.lo,q.hi)]
                    head[axis] = q.hi[axis] if back[axis]>0 else q.lo[axis]
                    bit = kit._Wall(kit.rod(head,back,.30,.00475),'bit')
                    for host in built:
                        if kit.meet(bit,host):
                            errors.append((q.key,'driver',host.key))
                    length = q.hi[axis]-q.lo[axis]-.010
                    for i in u:
                        for sign in (-1,1):
                            def metal(depth,radius):
                                x = [a-d*depth for a,d in zip(head,back)]
                                x[i] += sign*radius
                                return {h.key for h in built if all(a<v<b for a,v,b in zip(h.lo,x,h.hi)) and h.depth(x)>1e-6}
                            base, thread = metal(.011,.0064), metal(length+.005,.0061)
                            if not base or not thread or base & thread:
                                errors.append((q.key,head,base,thread))
                built.append(q)
    print(sub.name,count,'cover drivers')
    if count != (10 if sub.name == 'thumb' else 6):
        errors.append(('driver count',count))
    return errors


def sweep_bench():
    parts = {p.pn: p for p in th.SUB.pieces}
    plate, bush, worm = [parts[k] for k in ('AR-541@1b', 'AR-542@1b', 'AR-545@1')]
    assert th.SUB.pieces.index(plate) < th.SUB.pieces.index(bush)
    assert plate.way == bush.way
    q = plate.placed[0]
    top = -th.T0 - fg.PLY[1]
    bench = kit.box(-.2, .3, .2, .6, top-.05, top)
    why = kit.unsupported(q, [bench], [(0, 0, -1)])
    errors = [why] if why else []
    for part in (plate, bush, worm):
        if part.placed[0].lo[2] < top - 1e-6:
            errors.append(part.pn + ' projects through the bench')
    return errors


checks = [('whole fist', fist), ('simultaneous closure', lambda: fist(True))]
if 'quick' not in args:
    # more() already calls kit.check on the short finger.
    import hand_bench
    checks.extend([
        ('digit drivers', lambda: sum((digit_drivers(s) for s in (fg.SUB,short_sample,th.SUB)),[])),
        ('glove', glove),
        ('post and clamp clearance', hand_bench.check),
        ('fingers', fg.more),
        ('long finger joints and assembly', lambda: kit.check(fg.SUB, quiet=True)),
        ('sweep drive bench support', sweep_bench),
        ('thumb joints and assembly', lambda: kit.check(th.SUB, quiet=True)),
        ('thumb on the palm', th.on_palm),
        ('palm', pm.travel),
    ])
failed = []
for name, check in checks:
    bad = check()
    print('SWEEP', name, 'PASS' if not bad else f'FAIL {len(bad)}: {str(bad)[:1800]}', flush=True)
    if bad:
        failed.append(name)
if failed:
    raise RuntimeError('Failed sweeps: ' + ', '.join(failed))
