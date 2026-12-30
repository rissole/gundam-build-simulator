"""The arm's plain, turned, bought and laid-in pieces, a set at a time and without a modeller: the boosters' batch (models/boosters/src/batch.py, whose first page explains the spec language) on the arm's design.

  blender --background --factory-startup --python models/arms/src/batch.py -- SET [162 ...]      with numbers: check only those, nothing saved

SETS in batch_sets.py; a whole set is refused when a number that groups.csv gives to a script is in none.
  ... batch.py -- faults                         shows that a wider bore, a shorter pin and a number left out are each refused; writes nothing
Writes models/arms/arms_SET.blend and output/arms_SET.glb and .jpg.
The boosters' runner is read with a few words replaced, as run.py does. One spec is new: ('do', NAME, ...) calls the function NAME below. All measures there are millimetres.
"""
import os, sys
_AT = os.path.abspath(__file__); _BOOSTERS = os.path.join(os.path.dirname(_AT), '../../boosters/src')


def ringed(r, o, rod, line, n=0):
    """A tool: a closed outline of (along, out) turned about the design's round solid `rod`, its corners in line with that solid's own."""
    at, way, own = r.rods(o)[rod]
    return r.put(o, S.lathe([(a/1000, b/1000) for a, b in line], n or sides(max(q for _, q in own), False)), at, way, D.kit._basis(tuple(way))[1])


def threaded(lo, hi, pitch, deep, R, out=-1):
    """The outline of a tool that cuts V grooves into a face of radius R from lo to hi; out = 1 in a bore."""
    k = round((hi-lo)/pitch); pitch = (hi-lo)/k; base, crest, root = R-out*1.5, R-out*.12, R+out*deep
    return [(lo, base), (lo, crest), *(q for j in range(k) for q in ((lo+(j+.5)*pitch, root), (lo+(j+1)*pitch, crest))), (hi, base)]


def chamfers(r, o, r0, rod=0, angle=30, n=48):
    """The turned chamfer of a real nut on both faces of a hexagon: all that stands above a cone rising from radius r0 on the face."""
    _, _, line = r.rods(o)[rod]; z = [1000*a for a, _ in line]; far = 1000*max(q for _, q in line)+1.5; k = math.tan(math.radians(angle))
    r.cut(o, *[ringed(r, o, rod, [(f-s, r0-1/k), (f+s*(far-r0)*k, far), (f-s, far)], n) for f, s in ((min(z), 1), (max(z), -1))])


def across(r, o, axis, line, lo, hi):
    """A tool: an outline in the two other robot axes, run along `axis` from lo to hi."""
    at = r.parts[o.name].at; i = 'XYZ'.index(axis); k = [j for j in range(3) if j != i]; n = len(line); V = []
    for w in (lo, hi):
        for q in line: p = [0, 0, 0]; p[i] = w; p[k[0]], p[k[1]] = q; V.append(tuple(p[j]/1000-at[j] for j in range(3)))
    return S.mesh(V, [list(range(n)), list(range(n, 2*n)), *[(j, (j+1) % n, n+(j+1) % n, n+j) for j in range(n)]])


def post(r, o, at, way, radius, a, b, n=16):
    """A round tool or boss: from `at`, a robot place, along `way`, from a to b."""
    return r.put(o, S.lathe([(a/1000, 0), (a/1000, radius/1000), (b/1000, radius/1000), (b/1000, 0)], n), tuple(v/1000 for v in at), way)


def socket(r, o):
    """A breakaway socket: a grip groove, a hexagon to hold it by and the small stem, with the design's plug left in the bore."""
    O.ALL['253'] = 'n18 23/0 23/8 0/8 0/24c1.5 g19:2.5,1.2 85/24c1.5 85/12 108/12c1 108/8 27/8 27/0 | f56..78:47.2,6'; M.formed(r, o)


def sleeve(r, o):
    """A threaded sleeve: its whole barrel is a seat, so only the collar is shaped, as a hexagon for the spanner."""
    O.ALL['173'] = '0/12c.8 0/22c1 8/22c1 8/18 46/18c1 46/12c.8 | f0..8:41.4,6'; M.formed(r, o)


def nut(r, o, r0): plain(r, o, ''); chamfers(r, o, r0)


def keyway(r, o):
    """A hand-fitted key: a lead on both ends of its outer face, so it finds the keyway."""
    plain(r, o, ''); b = r.parts[o.name].piece.add[0]; x = 1000*b.hi[0]
    r.cut(o, *[across(r, o, 'Y', [(x-2, z+s), (x+1, z+s), (x+1, z-3*s)], 1000*b.lo[1]-1, 1000*b.hi[1]+1) for z, s in ((1000*b.hi[2], 1), (1000*b.lo[2], -1))])


def lid(r, o):
    """The lid with a shallow sunk field inside its four screws."""
    plain(r, o, ''); x = 1000*r.parts[o.name].piece.add[0].hi[0]; y, z0, z1, c = 66, -1032, -928, 12
    r.cut(o, across(r, o, 'X', [(-y+c, z0), (y-c, z0), (y, z0+c), (y, z1-c), (y-c, z1), (-y+c, z1), (-y, z1-c), (-y, z0+c)], x-1.5, x+2))


def clamp(r, o):
    """A moulded clamp: its brass screw with a slot, sunk in the front, and a mouth where the wire leaves at the top."""
    plain(r, o, ''); b = r.parts[o.name].piece.add[0]; lo, hi = [1000*v for v in b.lo], [1000*v for v in b.hi]; x = hi[0]; cx, y, z = [(a+c)/2 for a, c in zip(lo, hi)]
    ring = r.put(o, S.lathe([(a/1000, q/1000) for a, q in ((-3, 3.4), (-3, 6), (1.5, 6), (1.5, 3.4))], 20), (x/1000, y/1000, z/1000), (1, 0, 0))
    r.cut(o, ring)
    r.cut(o, across(r, o, 'X', [(y-4.5, z-.8), (y+4.5, z-.8), (y+4.5, z+.8), (y-4.5, z+.8)], x-2, x+2))
    r.cut(o, post(r, o, (cx, y, hi[2]), (0, 0, 1), 3.2, -7, 2, 12))
    r.paint(o, 'K.Bronze', lambda c, n: 1000*c.x > x-3.1 and math.hypot(1000*c.y-y, 1000*c.z-z) < 3.5)


def gland(r, o):
    """A cable gland: its hexagon turned off at both faces (the stem's thread is under the nut)."""
    plain(r, o, ''); chamfers(r, o, 12.4, rod=1, n=24)


def plug(r, o):
    """A sealed plug: grip rings, a knurled screw collar, and in its mouth six brass contacts."""
    O.ALL['180'] = 'n16 0/0 0/19c1.5 g14:6,1.5 60/19 60/27c1 k61.5..68.5:8,1.6,2 70/27c1 70/18.5 90/18.5 90/14.5 83/14.5 83/0'
    M.formed(r, o); b = r.parts[o.name].piece.add[0]; x, y = [500*(b.lo[i]+b.hi[i]) for i in (0, 1)]; z = 1000*b.lo[2]
    pins = [(0, 0), *[(8.5*math.cos(math.tau*i/5), 8.5*math.sin(math.tau*i/5)) for i in range(5)]]
    r.join(o, *[post(r, o, (x+u, y+v, z), (0, 0, 1), 2.2, 82, 88, 6) for u, v in pins])
    r.paint(o, 'K.Bronze', lambda c, n: 1000*c.z > z+82.9 and math.hypot(1000*c.x-x, 1000*c.y-y) < 11)


def valve(r, o):
    """A sealed valve: a hexagon at its mouth and on top the slotted spindle that shuts it."""
    plain(r, o, '0: f4..26:42,6'); at = 50, -432, -1830
    r.join(o, post(r, o, at, (0, 0, 1), 8, 20, 30, 16))
    r.cut(o, across(r, o, 'Z', [(at[0]-10, at[1]-1.3), (at[0]+10, at[1]-1.3), (at[0]+10, at[1]+1.3), (at[0]-10, at[1]+1.3)], at[2]+26.5, at[2]+33))
    r.paint(o, 'K.Steel', lambda c, n: 1000*c.z > at[2]+24.2 and math.hypot(1000*c.x-at[0], 1000*c.y-at[1]) < 8.2)


def absent(name, mine):
    """Numbers of this set's unit that the arm's table gives to a script and no set holds: a whole set isn't saved without them."""
    import csv; from batch_sets import SETS
    with open(os.path.join(os.path.dirname(_AT), '../../../design/arms/model-briefs/groups.csv'), encoding='utf-8') as f: rows = list(csv.DictReader(f))
    held = {'AR-'+k for n, s in SETS.items() for k in (mine if n == name else s)}
    return [q['part_no'] for q in rows if q['unit'] == name.split('_')[0] and q['maker'].startswith('script') and not q['made_already'] and q['part_no'] not in held]


def proof():
    """Each fault must be refused for its own reason, and the part as made must pass."""
    missed = 0
    def tell(what, got, want):
        nonlocal missed; ok = any(want in g for g in got) if want else not got; missed += not ok; print('ok  ' if ok else 'NO  ', what, '->', (got or ['no fault'])[0][:160])
    def shorter(v, along, radial): v[along > along.max()-.004] -= .003*axis
    def wider(v, along, radial): rim = radial < .0206; v[rim] += .001*(v-np.outer(along, axis))[rim]/radial[rim, None]
    r = g['Batch']('arms_bone_simple', ['AR-162', 'AR-163']); r.lines = {}; g['NAME'] = 'bone_simple'
    for pn, what, fault, want in (('AR-162', 'its bore 1 mm wider', wider, 'kept points moved'), ('AR-163', '3 mm shorter', shorter, 'from where the design does')):
        r.shape(pn, lambda o: g['shape'](r, o)); tell(pn+' as made', r.check(pn, r[pn].data), '')
        m = r[pn].data.copy(); axis = np.array(r.rods(r[pn])[0][1]); v = points(m); v -= (v.max(0)+v.min(0))/2; middle = points(m)-v; along = v@axis
        fault(v, along, np.linalg.norm(v-np.outer(along, axis), axis=1)); m.vertices.foreach_set('co', (v+middle).astype(np.float32).ravel()); m.update(); tell(pn+' '+what, r.check(pn, m), want)
    from batch_sets import SETS
    tell('bone_simple with every number', absent('bone_simple', SETS['bone_simple']), '')
    tell('bone_simple without AR-163', absent('bone_simple', {k: v for k, v in SETS['bone_simple'].items() if k != '163'}), 'AR-163')
    print('PASS faults' if not missed else f'FAIL {missed}')


# The shared check watches only the faces other pieces bear on, so a pin cut short at a free end passes it: here every part must also reach as far as the design's solid does, each way.
SIZED = '''    def check(r, pn, m, *a, **k):
        bad = super().check(pn, m, *a, **k); A, B = points(m), points(r.parts[pn].solid); off = 1000*max(abs(A.min(0)-B.min(0)).max(), abs(A.max(0)-B.max(0)).max())
        if off > 1.5: bad.append(f'{pn}: ends {off:.1f} mm from where the design does, at most 1.5')
        return bad

'''
_w = open(os.path.join(_BOOSTERS, 'batch_shapes.py'), encoding='utf-8').read()
_s = open(os.path.join(_BOOSTERS, 'batch.py'), encoding='utf-8').read()
for a, b in (('from boosters import *', 'from arms import *'),
             ('from batch_shapes import prepare, wired, finish_exposed', "exec(_w[_w.index('def wired'):]); WIRES = {'179': [(0, 8)]}; prepare = lambda mine: None"),       # the arm's one cable: eight straight runs; no drawing needs recovering
             ("elif k in ('303', '304', '568', '587'): finish_exposed(r, o)", "elif how and how[0] == 'do': globals()[how[1]](r, o, *how[2:])"),
             ("    r = Batch(", "    assert some or not absent(NAME, mine), f'{NAME} leaves out {absent(NAME, mine)}'\n    r = Batch("),
             ("    def copies(r, pn):\n", SIZED+"    def copies(r, pn):\n"),
             ('BP-', 'AR-'), ("'boosters_'", "'arms_'")):
    assert a in _s, a; _s = _s.replace(a, b)
_faults = __name__ == '__main__' and sys.argv[-1] == 'faults'
if _faults: __name__ = 'faults'                                   # the boosters' own run is left out: its classes and shapes are all that is wanted
exec(compile(_s, _AT, 'exec'))
if _faults: import numpy as np; g = globals(); proof()
