"""Calf engine shell. All section dimensions are in mm, angles in degrees."""
import sys
sys.path.insert(0, 'models/leg-engine/src')
from accepted import *

r = Shell('engine_shell')
r.relieve(643, 644)
E = design.engine


def seats(o, *levels):
    r.paint(o, 'K.Steel', lambda p, n: abs(n[2]) > .99999 and
            any(abs(1000*p[2] - w) < .01 for w in levels))


# The seven clear areas between the crank, igniters, valves and post feet.
DECK = [(5, 58, -150, -56), (-58, -5, -150, -56), (68, 106, -120, -58),
        (92, 140, -46, 16), (92, 144, 28, 96), (6, 80, 57, 114), (-80, -6, 57, 114)]


def tray(o, s0, s1, t0, t1, corner=12):
    """Convex deck core with a 1.5 lip, 2.5 draft and 3.5 root facet."""
    def ring(e, w):
        for sx, sy in ((1, 1), (-1, 1), (-1, -1), (1, -1)):
            x = s1-corner if sx > 0 else s0+corner
            y = t1-corner if sy > 0 else t0+corner
            for c, d in ((1, 0), (.866, .5), (.5, .866), (0, 1)):
                yield ((x+(corner-e)*sx*c)/1000, (y+(corner-e)*sy*d)/1000, w/1000)
    pts = [p for inset, w in [(-2, -175), (1.5, -171.5), (4, -164.5), (7.5, -161)]
           for p in ring(inset, w)]
    return build(('hull', pts), r.parts[o.name].at)


def bulkhead(o):
    # 31 between floors, 12 above the valve screws, 10 to the igniter bores.
    # Leave the core split at r134 in the tool, clear of both machined lands.
    fields = []
    for a in range(0, 360, 30):
        tool = pocket(o, a, 22, 104, 164, -107, -130, face=-110, axial=True,
                      corner=12, draft=3, foot=4, lip=1.5)
        split = [(-133, 132.6), (-129, 133.2), (-129, 134.8), (-133, 135.4)]
        boolean(tool, [lathe(o, split)], 'DIFFERENCE')
        fields.append(tool)
    # 10 minimum web between fields, 19 from the nearest post centre (5 beyond the foot).
    r.cut(o, *fields, *(tray(o, *bounds) for bounds in DECK))
    r.holes(o)
    seats(o, -173, -110)


def chamber_core(o, a):
    """Split just the floor and its root facet. The lip and the intersection
    with the bore stay exactly as they were on the plain pocket.
    """
    m = pocket(o, a, 22, -28, 30, 282, 298, face=286, corner=10,
               draft=2, foot=3, lip=1.5, step=45)
    bm = bmesh.new()
    bm.from_mesh(m)
    origin = Vector(r.parts[o.name].at)

    def radius(v):
        p = v.co+origin
        return 1000*math.hypot(p.x, p.y)

    # Run the split only across the r298 floor. Reconnect the two ends
    # to the unsplit r295 edge of the foot after raising the crest.
    ridge = []
    for w in (0, 1, 2):
        verts = {v for v in bm.verts if radius(v) > 297}
        geom = [g for group in (bm.edges, bm.faces) for g in group
                if all(v in verts for v in g.verts)]
        cut = bmesh.ops.bisect_plane(bm, geom=geom, dist=1e-7,
                                     plane_co=(0, 0, w/1000-origin.z), plane_no=(0, 0, 1))
        if w == 1:
            ridge = [v for v in cut['geom_cut'] if isinstance(v, bmesh.types.BMVert)
                     and radius(v) > 297]
    assert len(ridge) >= 2, 'Missing parting line on chamber core'
    for v in ridge:
        p = v.co+origin
        v.co -= Vector((p.x, p.y, 0)).normalized()*.001
    bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if any(v in ridge for v in f.verts)])
    bm.to_mesh(m)
    bm.free()
    return m


def chamber(o):
    # Front wall 14, at least 20 axially from the pin bores. Rear flange
    # leaves 29 to the rim and 8 to the end face. Keep the full 26 mm hoop.
    front = [chamber_core(o, a) for a in range(0, 360, 30)]
    rear = [pocket(o, a, 22, 56, 88, 282, 320, face=286, corner=10, draft=3,
                   foot=4, lip=1.5, step=45) for a in range(0, 360, 30)]
    r.cut(o, *front, *rear)
    r.holes(o)
    seats(o, 96)


def cover(o):
    # End wall 8 under the star, 9.5 under the extensions. The latter
    # open into the star and stay over 40 from the post axes at r159.
    star = [pocket(o, a, 46, 62, 132, -303, -312, face=-306, axial=True,
                   corner=12, draft=2, foot=3, lip=1, step=45) for a in range(30, 360, 60)]
    ledge = [pocket(o, a, 26, 122, 165, -297, -310.5, face=-300, axial=True,
                    corner=11, draft=2, foot=3, lip=1, step=45) for a in range(30, 360, 60)]
    # Hub dish leaves 9 in the end wall and 20 to the star. Cast split at r26.
    dish = lathe(o, [(-303, 0), (-303, 45), (-311, 37), (-311, 27),
                     (-310, 26.6), (-310, 25.4), (-311, 25), (-311, 0)], 48)
    # 7 behind each flute, 8 to the ledge, 17 to the rim. Skip the valve flat.
    flutes = [pocket(o, a, 18, -292, -182, 184, 193, face=188, corner=12,
                     draft=2, foot=2, lip=1, step=45)
              for a in range(15, 360, 30) if a not in (75, 105)]
    r.cut(o, *star, *ledge, dish, *flutes)
    r.holes(o)
    seats(o, -300)


def line(pts):
    def radius(w):
        return next(x+(y-x)*(w-u)/(v-u) for (u, x), (v, y) in zip(pts, pts[1:])
                    if u <= w <= v and v > u)
    return radius


def bell(o):
    # Follow the bell profile. At least 5.4 left, 12 from the step and
    # over 13 from the butt seams. Both collar seats stay continuous.
    f = line(E.SIN)
    fields = []
    for lo, hi in ((212, 250), (262, 318), (330, 386)):
        bends = [w for w, _ in E.SIN if lo+9 < w < hi-9]
        for a in range(-75, 90, 30):
            fields.append(pocket(o, a, 22, lo, hi, lambda w: f(w)-4, lambda w: f(w)+5,
                                 face=f, draft=3, lip=1, step=45, knots=bends))
    r.cut(o, *fields)
    r.holes(o)


def blanket(o):
    # One swept quilt, 3.8 or more under the seams even at crossings,
    # with a plain 10 mm hem at both ends and uncut margins at the split.
    f, g = line(E.WRAP), line(E.WIN)
    across = (260, 340, 420, 480)
    along = [-78.75+22.5*i for i in range(8)]
    ws = sorted({200, 210, 510, 520, *(w for w, _ in E.WRAP if all(abs(w-c) > 6 for c in across)),
                 *(c+d for c in across for d in (-3, -1.5, 1.5, 3))})
    turns = sorted({-94, -87, -86, 86, 87, 94, *(c+d for c in along for d in (-.7, -.35, .35, .7)),
                    *(c+d for c in along[:-1] for d in (7.5, 15))})

    def seam(a, w):
        if abs(a) <= 86 and 210 < w < 510:
            if min(abs(w-c) for c in across) < 2 or min(abs(a-c) for c in along) < .5:
                return 1 if w > 300 else .6
        return 0

    r.swap(o, lathe(o, lambda a: [(w, f(w)-seam(a, w)) for w in ws] +
                    [(w, g(w)) for w, _ in E.WIN[::-1]], turns))
    r.cut(o, build(D.solid(E.B(-400, .3, -400, 400, 100, 700)), r.parts[o.name].at))


def liner(o):
    # The w360 station lies on the straight generator from w320 to w400.
    # Dissolve only redundant subdivisions, keeping both turned surfaces.
    bm = bmesh.new()
    bm.from_mesh(o.data)
    def redundant(v):
        if abs(v.co.z + r.parts[o.name].at[2] - .36) > 1e-6:
            return False
        ends = [e.other_vert(v).co for e in v.link_edges if abs(e.other_vert(v).co.z-v.co.z) > .001]
        return len(ends) == 2 and ((ends[0]+ends[1])*.5-v.co).length < 1e-7
    flat = {v for v in bm.verts if redundant(v)}
    edges = [e for e in bm.edges if all(v in flat for v in e.verts)]
    if edges:
        bmesh.ops.dissolve_edges(bm, edges=edges, use_verts=True)
        bm.to_mesh(o.data)
    bm.free()


only = sys.argv[sys.argv.index('only')+1:] if 'only' in sys.argv else []
for pn, shape in [('601', bulkhead), ('628', chamber), ('639', cover), ('644', bell),
                  ('643', blanket), ('642', liner), ('629', None), ('454', r.holes)]:
    if not only or pn in only:
        o = r[pn]
        r.body(o)
        if shape:
            shape(o)
        print(f'    {o.name} shaped: {triangles(o.data)} triangles', flush=True)

r.finish(budgets={'LG-601': 15800, 'LG-628': 15000, 'LG-639': 8600, 'LG-644': 9600,
                  'LG-643': 4300, 'LG-642': 9600, 'LG-629': 2200, 'LG-454': 2500})
