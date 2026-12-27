"""Do the briefs and the check agree? Rerun it whenever either changes.

  blender --background --factory-startup --python models/boosters/src/probe.py -- raw RUN       every untouched block-out, through the check as a run meets it: each must fail for want of form, and for nothing else
  blender --background --factory-startup --python models/boosters/src/probe.py -- shaped RUN    one to three parts roughly shaped by the words of their brief: they should pass
  blender --background --factory-startup --python models/boosters/src/probe.py -- export RUN    the same through finish(), with every copy, the finish and the export; its files are rough cuts: delete them
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from boosters import *
mm = lambda *v: [x/1000 for x in v]


def fields(r, o, *boxes): r.cut(o, *[r.solid('box', *mm(*b), on=o) for b in boxes])
def ribs(r, o, *boxes): r.join(o, *[r.solid('box', *mm(*b), on=o) for b in boxes])


def fore_beam(r):
    """01b: inside, fields 3 deep between the upright ribs; a groove 12 wide and 5 deep along the rails."""
    o = r['208']; r.body(o)
    for s in (1, -1): fields(r, o, *[(*sorted((s*a, s*b)), 345, 351, -298, 95) for a, b in ((66, 158), (194, 273), (309, 400))], *[(*sorted((s*90, s*455)), 387, 393, z-6, z+6) for z in (-318, 76)])
    r.holes(o); return '208'


def aft_beam(r):
    """01b: the fore beam's fields inside, clear of the socket's ring at X 0; a groove along the outer rails; one field in each slanting end."""
    o = r['209']; r.body(o)
    for s in (1, -1):
        fields(r, o, *[(*sorted((s*a, s*b)), -471, -465, -298, 95) for a, b in ((194, 273), (309, 400))], *[(*sorted((s*90, s*455)), -513, -507, z-6, z+6) for z in (-318, 76)])
        a, d, n = (.460, -.462), (.5465, .8376), (-.8376, .5465); at = lambda u, h: (s*(a[0]+u*d[0]+h*n[0]), a[1]+u*d[1]+h*n[1])      # the slanting end, 10 thick at the back, 44 at the slot: a field 3 deep at one end, 8 at the other
        r.cut(o, r.solid('prism', [at(.040, .004), at(.040, -.003), at(.205, -.008), at(.205, .004)], 'z', -.290, .080, on=o))
    r.holes(o); return '209'


def side_plate_forged(r):
    """01b: a groove 16 wide turned 6 deep in the ring's face, one down each post and along the lower rail; inside, fields 6 deep beside the lock plate's block."""
    from chamber import lathe
    o = r['202']; r.body(o); r.cut(o, build(D.solid(D.kit._put(lathe([(.668, .172, .188, .680, .172, .188)], 40, sec=(0, 112)), D.kit.turned((0, 0, 0), (0, 1, 0), 90))), r.parts['BP-202'].at))
    fields(r, o, (664, 675, -195, 195, -326, -312))
    for s in (1, -1): fields(r, o, (664, 675, *sorted((s*225, s*237)), -300, -150), (664, 675, *sorted((s*225, s*237)), -90, 80), (614, 626, *sorted((s*42, s*204)), -292, -206))
    r.holes(o); return '202'


def turn(r, o, deg, *shapes):
    """The kit's solids written at bearing 0 (radius, across, up), stood at a bearing."""
    from chamber import spin
    return [build(D.solid(s), r.parts[o.name].at) for s in spin(list(shapes), deg)]


def barrel(r):
    """02: a foot 10 high under both edges of the bands and beside the posts, a trough 5 deep round both bands."""
    from chamber import lathe
    from kit import chunk
    o = r['231']; r.body(o); at = lambda segs, a0, a1: build(D.solid(lathe(segs, max(2, round((a1-a0)/6)), sec=(60+(a0+a1)/2, (a1-a0)/2))), r.parts['BP-231'].at)
    r.join(o, at([(-.464, .435, .4385, -.447, .435, .4565)], -82, 82)); r.join(o, at([(-.417, .435, .4525, -.4045, .435, .4385)], -87.9, 87.9))
    for a0, a1 in ((-82, -31), (31, 82)): r.join(o, at([(-.867, .435, .4565, -.849, .435, .4385)], a0, a1))
    r.cut(o, at([(-.439, .459, .470, -.425, .459, .470)], -84, 84)); r.cut(o, *[at([(-.892, .459, .470, -.876, .459, .470)], *a) for a in ((-84, 20), (41, 84))])
    r.cut(o, *[at([(-.556, .395, .4095, -.544, .395, .4095)], *a) for a in ((-84, -21), (-9, 69))])      # the hoop inside, between the posts' bosses
    r.cut(o, at([(-.6170, .457, .470, -.6090, .457, .470)], -27, 27))
    for b, s in ((-84.6, 1), (-29.2, -1), (29.2, 1), (84.6, -1)):
        e = 1.55; r.join(o, chunk_(r, o, [(b+s*e, .4525), (b+s*(e-.3), .437), (b+s*(e+1.7), .437), (b+s*(e+1.7), .4402)], -.862, -.453))
    r.holes(o); return '231'
def chunk_(r, o, corners, z0, z1): from_ = D.kit.chunk([(g*math.cos(math.radians(60+b)), g*math.sin(math.radians(60+b)), z) for b, g in corners for z in (z0, z1)]); return build(D.solid(from_), r.parts[o.name].at)


def base_plate(r):
    """02: under the two bare wings a field 6 deep, smaller ones between the ribs, a trough 5 deep along the rails; on top fields 3 deep between the ribs."""
    o = r['212']; r.body(o); P = lambda pts, z0, z1: r.solid('prism', mm2(pts), 'z', z0/1000, z1/1000, on=o)
    r.cut(o, P([(478, 20), (585, 20), (585, 212), (468, 296), (400, 296), (375, 275)], -365, -354), P([(-478, -20), (-585, -20), (-585, -262), (-440, -430), (-400, -430), (-330, -330)], -365, -354))
    r.cut(o, *[r.solid('box', *mm(x-5, x+5, *y, -391, -385), on=o) for x, y in ((590, (-235, 70)), (-590, (-70, 205)))])
    r.cut(o, *[P([(s*x, y) for x, y in q], -343, -339) for s in (1, -1) for q in (((330, 50), (560, 50), (560, 205), (330, 120)), ((330, -10), (540, -10), (560, -200), (330, -140)))])
    r.holes(o); return '212'
def mm2(pts): return [(x/1000, y/1000) for x, y in pts]


def bracket(r):
    """02: a window through each leg, a bay 5 deep in the pad's inner end."""
    o = r['214']; r.body(o); fields(r, o, *[(317, 345, *sorted((s*40, s*68)), -545, -415) for s in (1, -1)], (299, 305, -40, 40, -592, -573)); r.holes(o); return '214'


def arc(r):
    """02: the bays between the stiffeners 4 deeper."""
    from chamber import lathe
    o = r['237']; r.body(o); r.cut(o, *[build(D.solid(lathe([(-.5565, .480, .4895, -.5435, .480, .4895)], max(1, round((b-a)/6)), sec=((a+b)/2, (b-a)/2))), r.parts['BP-237'].at) for a, b in ((7.5, 16), (19, 27), (30, 38.5), (51.5, 60), (63, 71), (74, 82.5))]); r.holes(o); return '237'


def cover(r):
    """02: a frame inside the four studs, two uprights in it and a grip across the middle, 7 to 8 proud."""
    from chamber import lathe
    o = r['238']; r.body(o); at = lambda z0, z1, a, w, up=.007: build(D.solid(lathe([(z0, .4385, .4395+up, z1, .4385, .4395+up)], max(1, round(w/3)), sec=(60+a, w))), r.parts['BP-238'].at)
    for z in (-.829, -.661): r.join(o, at(z-.007, z+.007, 0, 20.5))
    for a in (-19.5, -7, 7, 19.5): r.join(o, at(-.830, -.660, a, 1))
    r.join(o, at(-.756, -.734, 0, 13, .008)); r.holes(o); return '238'


def elbow(r):
    """02: collars 3 proud at both bends, the foot's corners cut."""
    o = r['220']; r.body(o); r.join(o, r.solid('rod', (0, .276, -.4115), (0, 1, 0), .018, .0220, on=o), r.solid('rod', (0, .228, -.4115), (0, 1, 0), .018, .0220, on=o))
    r.cut(o, *[r.solid('prism', [(s*.0455, .340+k*.012), (s*.0455, .340+k*.023), (s*.027, .340+k*.023)], 'z', -.393, -.384, on=o) for s in (1, -1) for k in (1, -1)]); r.holes(o); return '220'


def socket(r):
    """02: a field 1.5 deep in the outer face, its corners cut, a lead-in on the tongue."""
    o = r['233']; r.body(o); fields(r, o, (-20, 20, 435.7, 438, -912, -887)); r.cut(o, *[r.solid('prism', [(s*.0345, .4375), (s*.0345, .4315), (s*.0285, .4375)], 'z', -.931, -.881, on=o) for s in (1, -1)], *[r.solid('prism', [(s*.0255, .3725), (s*.0255, .379), (s*.019, .3725)], 'z', -.905, -.883, on=o) for s in (1, -1)]); r.holes(o); return '233'


def stud_(r):
    """02: a slot 2 deep and 3.2 wide across the head."""
    k = D.kit; o = r['240']; r.body(o); u = (1, 0, 0); c = (.4399, 0, 0); at = lambda a, b, w, h: build(D.solid(k.bar(tuple(x+a*y for x, y in zip(c, u)), tuple(x+b*y for x, y in zip(c, u)), w, h, up=(0, 0, 1))), r.parts['BP-240'].at)
    r.cut(o, at(-.0020, .001, .0032, .020)); r.holes(o); return '240'


def clip(r):
    """02: the strip waisted 2 on both edges, its lip's corners cut."""
    k = D.kit; o = r['226']; r.body(o); r.cut(o, *turn(r, o, 0, *[k.box(.3695, .3750, *sorted((s*.0050, s*.0080)), -.507, -.494) for s in (1, -1)], *[k.box(.3765, .3865, *sorted((s*.0050, s*.0080)), -.493, -.488) for s in (1, -1)])); r.holes(o); return '226'


def clip_nut(r):
    """02: the ear waisted 2 on both edges between nut and fold."""
    k = D.kit; o = r['241']; r.body(o); r.cut(o, *turn(r, o, 45, *[k.box(.1765, .1900, *sorted((s*.0034, s*.0062)), -.922, -.9180) for s in (1, -1)], *[k.box(.1700, .1760, *sorted((s*.0034, s*.0062)), -.9170, -.9040) for s in (1, -1)])); r.holes(o); return '241'


def bays(r, o, axis, a, b, *polys, both=True):
    """Fields between two depths a and b along an axis, in millimetres; each outline as drawn on the +X side and mirrored."""
    a, b = sorted((a, b)); r.cut(o, *[r.solid('prism', [(k*x/1000, v/1000) for x, v in q], axis, a/1000, b/1000, on=o) for q in polys for k in ((1, -1) if both else (1,))])
def rect(x0, x1, v0, v1): return [(x0, v0), (x1, v0), (x1, v1), (x0, v1)]
# 11a, front and rear plate alike: the bays between posts and slanting ribs, X and Z
OUTER = [[(1175, 12750), (1575, 12750), (1398, 12922), (1352, 12922)], [(1740, 12940), (2104, 12940), (2104, 12752)], rect(2194, 2246, 12750, 12940)]


def front_plate(r):
    """11a: in front fields 8 deep between the ribs beyond the pads, 4 between them; behind 4 and 3; none at the pads and the power tubes."""
    o = r['322']; r.body(o); own = [[(1135, 12768), (1135, 12940), (1312, 12940)], [(1436, 12940), (1622, 12940), (1622, 12765)], [(1678, 12750), (1678, 12926), (2030, 12750)]]
    bays(r, o, 'y', -1509, -1518, *OUTER, *own); bays(r, o, 'y', -1509, -1514, rect(498, 572, 12748, 12942), rect(628, 688, 12748, 12942))
    bays(r, o, 'y', -1531, -1526, rect(1145, 1605, 12745, 12945), rect(1695, 2085, 12745, 12945)); bays(r, o, 'y', -1531, -1527, rect(462, 568, 12745, 12945), rect(645, 800, 12745, 12945), rect(920, 1060, 12845, 12945), rect(2190, 2250, 12745, 12945)); bays(r, o, 'y', -1531, -1527, rect(-250, 250, 12745, 12945), both=False)
    r.holes(o); return '322'


def rear_plate(r):
    """11a: fields 3 deep on both faces of a plate 12 thick, behind between the ribs; none at the pads and the power tubes."""
    o = r['326']; r.body(o); own = [[(1119, 12768), (1119, 12940), (1312, 12940)], [(1436, 12940), (1631, 12940), (1631, 12765)], [(1669, 12750), (1669, 12930), (2030, 12750)]]
    bays(r, o, 'y', -1701, -1697, *OUTER, *own, rect(462, 568, 12745, 12945), rect(20, 145, 12745, 12940))
    bays(r, o, 'y', -1687, -1691, rect(1145, 1605, 12745, 12945), rect(1695, 2085, 12745, 12945), rect(462, 568, 12745, 12945), rect(645, 775, 12745, 12945), rect(800, 1060, 12855, 12945), rect(995, 1060, 12745, 12835), rect(2190, 2250, 12745, 12945)); bays(r, o, 'y', -1687, -1691, rect(-250, 250, 12745, 12945), both=False)
    r.holes(o); return '326'


def lid(r):
    """11a: on top fields 4.5 deep between the ribs, 3 between the pads; the same below, in long bays."""
    o = r['327']; r.body(o); bays(r, o, 'z', 12991, 12985.5, [(1130, -1655), (1148, -1655), (1305, -1562), (1130, -1562)], [(1195, -1656), (1362, -1656), (1362, -1578), (1335, -1578)], [(1388, -1656), (1555, -1656), (1425, -1578), (1388, -1578)], [(1612, -1656), (1620, -1656), (1620, -1562), (1450, -1562)], [(1680, -1656), (2005, -1656), (1690, -1565), (1680, -1565)], [(1768, -1562), (2086, -1656), (2091, -1656), (2091, -1562)])
    bays(r, o, 'z', 12991, 12987, rect(462, 568, -1675, -1540), rect(645, 1040, -1675, -1575)); bays(r, o, 'z', 12991, 12987, rect(-195, 195, -1675, -1562), both=False)
    bays(r, o, 'z', 12974, 12979.5, rect(1135, 1615, -1675, -1538), rect(1685, 2085, -1675, -1538)); bays(r, o, 'z', 12974, 12978, rect(462, 568, -1675, -1538), rect(645, 850, -1675, -1575), rect(880, 1060, -1675, -1575)); bays(r, o, 'z', 12974, 12978, rect(-250, 250, -1675, -1538), both=False)
    ribs(r, o, *[(*sorted((k*245, k*445)), -1617, -1593, z0, z1) for k in (1, -1) for z0, z1 in ((12989, 12996), (12969, 12976))]); r.holes(o); return '327'          # nothing cut round the tubes: a rib instead


def first_plate(r):
    """11a: fields 4.5 deep a face beyond the pads, long ones below, shorter ones above; 3 between the pads."""
    o = r['321']; r.body(o); bays(r, o, 'z', 12699, 12704.5, rect(1135, 1615, -1675, -1538), rect(1685, 2085, -1675, -1538), rect(2115, 2310, -1675, -1538)); bays(r, o, 'z', 12699, 12703, rect(30, 250, -1675, -1538), rect(462, 568, -1675, -1538), rect(645, 835, -1675, -1538), rect(925, 1005, -1675, -1538))
    bays(r, o, 'z', 12716, 12710.5, rect(1135, 1362, -1675, -1538), rect(1388, 1615, -1675, -1538), rect(1685, 1872, -1675, -1538), rect(1898, 2085, -1675, -1538), rect(2130, 2175, -1675, -1538), rect(2225, 2270, -1675, -1538)); bays(r, o, 'z', 12716, 12712, rect(30, 250, -1675, -1538), rect(462, 568, -1675, -1538), rect(645, 1060, -1675, -1538))
    ribs(r, o, *[(*sorted((k*245, k*445)), -1617, -1593, 12714, 12721) for k in (1, -1)]); r.plain(321, 'its sole lies on the rig and bears the brow', '-Z'); r.holes(o); return '321'


def cell(p, *lines):
    """The field round the point p, bounded by lines (from, to, how far its edge stays off): a rib's middle, or a land's edge. Millimetres."""
    q = [(p[0]-3000, p[1]-3000), (p[0]+3000, p[1]-3000), (p[0]+3000, p[1]+3000), (p[0]-3000, p[1]+3000)]
    for a, b, off in lines:
        l = math.dist(a, b); n = (-(b[1]-a[1])/l, (b[0]-a[0])/l); d = lambda v: (v[0]-a[0])*n[0]+(v[1]-a[1])*n[1]; k = 1 if d(p) > 0 else -1; h = [k*d(v)-off for v in q]; out = []
        for (u, hu), (v, hv) in zip(zip(q, h), zip(q[1:]+q[:1], h[1:]+h[:1])):
            if hu >= 0: out.append(u)
            if (hu < 0) != (hv < 0): t = hu/(hu-hv); out.append((u[0]+(v[0]-u[0])*t, u[1]+(v[1]-u[1])*t))
        q = out
    q = [(round(x), round(y)) for x, y in q]; return [v for v, w in zip(q, q[1:]+q[:1]) if v != w]
def up(x, off=26): return ((x, 0), (x, 1), off)                      # a line that stands: a rail's middle, or with off=0 the field's own edge
def flat(z, off=26): return ((0, z), (1, z), off)
def slant(x0, z0, x1, z1, off=26): return ((x0, z0), (x1, z1), off)
def at_z(r, o, z0, z1, *polys): r.cut(o, *[r.solid('prism', [(x/1000, y/1000) for x, y in q], 'z', z0/1000, z1/1000, on=o) for q in polys])
def at_x(r, o, x0, x1, *polys): x0, x1 = sorted((x0, x1)); r.cut(o, *[r.solid('prism', [(y/1000, z/1000) for y, z in q], 'x', x0/1000, x1/1000, on=o) for q in polys])


SLA, V1, V2, D1, D2, D3 = slant(-2030, 12790, -1600, 13150), slant(-2315, 13625, -1965, 13228), slant(-1935, 13228, -1600, 13622), slant(-2310, 13692, -1885, 14380), slant(-1600, 13692, -1722, 13990), slant(-1735, 14270, -1850, 14380); LEAN, INNER = slant(-2072, 12750, -2318, 13122), slant(-2315, 13980, -2020, 14290)
WEB_OUT = [cell((-1850, 12830), SLA, flat(12752), up(-1778, 0)), cell((-2050, 13000), LEAN, up(-2337), SLA, flat(13166, 0), up(-1600, 0)), cell((-2280, 13350), up(-2337), V1, flat(13310, 0)), cell((-1950, 13500), V1, V2, flat(13634, 0)), rect(-1755, -1594, 13190, 13328),
    cell((-2280, 13900), up(-2337), D1, flat(13775, 0), flat(14278, 0)), cell((-1850, 13900), D1, D2, D3, flat(13775, 0), up(-1778, 0)), cell((-1630, 13900), D2, up(-1568), flat(14004)), rect(-1964, -1896, 14540, 14815), rect(-1844, -1774, 14445, 14815), cell((-1650, 14340), D3, up(-1568), flat(14256), flat(14398, 0), up(-1735, 0))]
WEB_IN = [cell((-1950, 12900), (*LEAN[:2], 34), flat(12752), flat(13165, 0), up(-1808, 0)), rect(-2235, -1815, 13225, 13640), rect(-2235, -1815, 13690, 13930), rect(-1745, -1582, 13035, 13330), rect(-1745, -1582, 13510, 13930), cell((-2000, 14030), INNER, flat(13984, 0), up(-1810, 0), flat(14235, 0)), cell((-2290, 14200), INNER, up(-2337), flat(14300, 0)),
    rect(-1964, -1896, 14262, 14815), rect(-1844, -1774, 14230, 14815), rect(-1744, -1594, 14282, 14486)]
S1, S2, S3, S4 = slant(-1998, 13250, -1758, 13672), slant(-2136, 13722, -1758, 14030), slant(-1758, 14052, -2136, 14356), slant(-1758, 14404, -2136, 14750)
SIDE_OUT = [cell((-1960, 13550), up(-2012), S1, flat(13638, 0)), cell((-1800, 13350), S1, up(-1740), up(-2012), flat(13214, 0)), cell((-1800, 13800), S2, up(-1740), flat(13700)), cell((-2080, 14040), S2, S3, up(-2155)), cell((-1800, 14300), S3, up(-1740), flat(14380)), cell((-2080, 14500), S4, up(-2155), flat(14442, 0)), cell((-1800, 14700), S4, up(-1740), flat(14772))]
SIDE_IN = [rect(-2026, -1755, 13220, 13634), rect(-2145, -1755, 13690, 14030), rect(-2145, -1755, 14054, 14394), rect(-2145, -1755, 14448, 14785)]
LO, HI = slant(50, 13543, 350, 13040), slant(50, 13697, 155, 13985)
FRONT_OUT = [cell((60, 13200), up(0), LO, flat(13020), flat(13495, 0), up(192, 0)), cell((300, 13400), LO, flat(13620), up(365), up(125, 0)), rect(248, 339, 13646, 13974), cell((160, 13800), flat(13620), HI, up(192, 0), up(122, 0), flat(14000))]
FRONT_MID = [cell((0, 13850), HI, slant(-50, 13697, -155, 13985), flat(14000), flat(13742, 0))]
FRONT_IN = [rect(256, 346, 13022, 13330), rect(256, 346, 13356, 13664), rect(256, 346, 13690, 13998), rect(26, 192, 13022, 13318), rect(26, 192, 13342, 13498), rect(26, 192, 13812, 13998)]


def web_plate(r):
    """11b: outside fields 6 deep between rails and ribs, inside 7 deep, laid round gear case, cleats and tab slots."""
    o = r['329']; r.body(o); at_x(r, o, 224, 231, *WEB_OUT); at_x(r, o, 209, 217, *WEB_IN); r.holes(o); return '329'


def side_plate(r):
    """11b: outside fields 5 deep between the ribs, inside 4 deep between the tabs' slots."""
    o = r['339']; r.body(o); at_x(r, o, 563, 569, *SIDE_OUT); at_x(r, o, 552, 557, *SIDE_IN); r.holes(o); return '339'


def spine_front(r):
    """11b: outside fields 4.5 deep between the ribs, clear of the hub and the four screw heads; behind 4.5, clear of webs, corner plates and hub."""
    o = r['333']; r.body(o); bays(r, o, 'y', -1539.5, -1534, *FRONT_OUT); bays(r, o, 'y', -1539.5, -1534, *FRONT_MID, both=False); bays(r, o, 'y', -1551, -1545.5, *FRONT_IN); r.holes(o); return '333'


def stub(r):
    """01: the journal turned 4 smaller where no bearing rides, beside the cone."""
    o = r['203']; r.check('BP-203', o.data); p = r.parts['BP-203']; P = p.dots+p.at; x = np.sort(P[(abs(np.hypot(P[:, 1], P[:, 2])-.15) < .001) & (P[:, 0] > .64) & (P[:, 0] < .86), 0])
    i = int(np.diff(x).argmax()); a, b = x[i]+.002, x[i+1]-.002; print(f'    203: free between x {1000*a:.0f} and {1000*b:.0f}'); r.body(o)
    r.cut(o, r.solid('rod', (a, 0, 0), (1, 0, 0), b-a, .17, .146, on=o)); r.holes(o); return '203'


def eye(r):
    """11a: collars 8 proud at top and bottom, four upright ribs between them on the free half; on the tongue's two broad faces fields 5 deep round the dowels, one below."""
    o = r['324']; r.body(o); c = (2.450, -1.620); at = lambda a, q: (c[0]+q*math.cos(math.radians(a)), c[1]+q*math.sin(math.radians(a)))
    r.join(o, *[r.solid('rod', (*c, z), (0, 0, 1), h, .113, .096, m=36, on=o) for z, h in ((12.722, .026), (12.958, .026))])
    r.join(o, *[r.solid('prism', [(at(a, .098)[0]-w*math.sin(math.radians(a)), at(a, .098)[1]+w*math.cos(math.radians(a))) for w in (-.007, .007)]+[(at(a, .111)[0]-w*math.sin(math.radians(a)), at(a, .111)[1]+w*math.cos(math.radians(a))) for w in (.007, -.007)], 'z', 12.740, 12.965, on=o) for a in (-75, -32, 32, 75)])
    for y0, y1 in ((-1689, -1683), (-1535, -1529)): fields(r, o, (2114, 2242, y0, y1, 12822, 12957), (2202, 2326, y0, y1, 12733, 12866))
    fields(r, o, (2150, 2250, -1650, -1568, 12714, 12720)); r.holes(o); return '324'


def diaphragm(r):
    """11a: an X of ribs from the post to the corners: two windows right through, four corners sunk 4 a face."""
    o = r['323']; r.body(o); r.cut(o, r.solid('prism', [(-1.674, 12.750), (-1.674, 12.940), (-1.641, 12.880), (-1.641, 12.810)], 'x', .585, .615, on=o), r.solid('prism', [(-1.548, 12.750), (-1.548, 12.940), (-1.577, 12.880), (-1.577, 12.810)], 'x', .585, .615, on=o)); r.holes(o); return '323'


def cleat(r):
    """11a: a low gusset 7 thick at each end of the fold; outside, clear of both seats, a bay 5 deep between the two screws and the corners cut; both seats relieved 2.5 in the middle."""
    o = r['330']; r.body(o); r.join(o, *[r.solid('prism', [(.200, -1.710), (.179, -1.710), (.200, -1.731)], 'z', z, z+.007, on=o) for z in (12.800, 12.933)])
    r.cut(o, r.solid('prism', [(.129, 12.848), (.129, 12.892), (.146, 12.882), (.146, 12.858)], 'y', -1.72, -1.708, on=o), *[r.solid('prism', [(-1.791, z), (-1.791, z+k*.030), (-1.768, z)], 'x', .19, .205, on=o) for z, k in ((12.799, 1), (12.941, -1))]); fields(r, o, (152, 200, -1703, -1699, 12844, 12896), (207.5, 211, -1778, -1712, 12814, 12850), (207.5, 211, -1778, -1712, 12890, 12926)); r.holes(o); return '330'


def tube(r):
    """11a: only 6 thick, so nothing is sunk: over its upper half three bands 6 proud between ear and port cap, two ribs that brace the ear; the ear's corners cut."""
    o = r['331']; r.body(o); ring = lambda a, q0, q1, y0, y1: [(.350+q*math.cos(math.radians(a)), y, 12.820+q*math.sin(math.radians(a))) for q, y in ((q0, y0), (q1, y0), (q1, y1), (q0, y1))]
    r.join(o, *[r.solid('chain', [ring(a, .083, .092, y, y+.014) for a in range(-15, 196, 15)], on=o) for y in (-1.975, -1.895, -1.815)])
    for a in (45, 135): u = math.radians(a); w = (-math.sin(u)*.006, math.cos(u)*.006); r.join(o, r.solid('chunk', [(.350+q*math.cos(u)+k*w[0], y, 12.820+q*math.sin(u)+k*w[1]) for k in (1, -1) for q, y in ((.083, -1.890), (.083, -1.705), (.091, -1.890), (.0955, -1.705))], on=o))
    r.cut(o, *[r.solid('prism', [(.350+k*.096, 12.946), (.350+k*.080, 12.946), (.350+k*.096, 12.930)], 'y', -1.72, -1.69, on=o) for k in (1, -1)]); r.holes(o); return '331'


def floor(r):
    """11a: under it four fields 3 deep, on top ribs 7 proud, never more than 170 apart."""
    o = r['328']; r.body(o)
    for k in (1, -1): fields(r, o, *[(*sorted((k*u, k*v)), y0, -1715, 12719, 12723) for u, v, y0 in ((8, 196, -2050), (244, 420, -1970))])
    ribs(r, o, *[(x-7, x+7, y0, -1715, 12731, 12739) for x, y0 in ((0, -2055), (150, -2055), (-150, -2055), (300, -1970), (-300, -1970))]); r.holes(o); return '328'


def seat(r):
    """11a: its outer face turned back 2 between two lips, six scallops 3 deep in its rim."""
    o = r['332']; r.body(o); r.cut(o, r.solid('rod', (.243, -1.620, 13.420), (1, 0, 0), .01, .060, r0=.050, on=o)); r.cut(o, *[r.solid('rod', (.225, -1.620+.088*math.cos(a), 13.420+.088*math.sin(a)), (1, 0, 0), .03, .023, on=o) for a in (math.radians(60*i+30) for i in range(6))]); r.holes(o); return '332'


D2_ = math.sqrt(.5)
def leg_front(u, v, h): return (.430+D2_*(u+h)/1000, -1.550-D2_*(u-h)/1000, v/1000)          # the slanting legs of 335 and 340: along them from their front or rear edge, up, out of their outer face; millimetres in, metres out
def leg_rear(u, v, h): return (.463+D2_*(u+h)/1000, -2.322+D2_*(u-h)/1000, v/1000)
def on_leg(r, o, at, h0, h1, *polys): r.cut(o, *[r.solid('chunk', [at(u, v, h) for h in (h0, h1) for u, v in q], on=o) for q in polys])
def round_(c, r, deg): n = (math.cos(math.radians(deg)), math.sin(math.radians(deg))); m = (c[0]+r*n[0], c[1]+r*n[1]); return (m, (m[0]-n[1], m[1]+n[0]), 0)      # the line that touches a ring round c at that bearing
CORNER_OUT = [q for z0, z1, l in ((13030, 13345, slant(36, 13052, 138, 13323, 20)), (13675, 13990, slant(138, 13697, 36, 13968, 20))) for x in (45, 130) for q in [cell((x, (z0+z1)/2), l, up(20, 21), up(154, 21), flat(z0, 21), flat(z1, 21))]]
CORNER_IN = [rect(26, 146, 13030, 13350), rect(26, 146, 13670, 13990)]
REAR_OUT = [q for z0, z1, l in ((13112, 13700, slant(30, 13134, 98, 13680, 17)), (13700, 14380, slant(98, 13720, 30, 14360, 17)), (14380, 14788, slant(30, 14400, 98, 14768, 17))) for x in (36, 90) for q in [cell((x, (z0+z1)/2), l, up(14, 18), up(112, 18), flat(z0, 20), flat(z1, 20))]]
REAR_IN = [rect(30, 104, 13125, 13682), rect(30, 104, 13718, 14362), rect(30, 104, 14398, 14775)]
CUP, WINDOW = (350, -2040), (380, -1780)
RA, RB, RC, RE, RF = [(CUP, q, 20) for q in ((258, -2276), (250, -1985), (256, -1808), (440, -2276), (536, -1870))]
SHELF_UNDER = [cell((350, -2250), RA, RE, flat(-2291, 16), round_(CUP, 60, -90)), cell((425, -2120), RE, RF, up(453, 16), round_(CUP, 60, -20)), cell((400, -1830), RF, RC, flat(-1789, 16), round_(CUP, 60, 72), up(538, 0)), cell((265, -1900), RB, RC, up(242, 0), round_(CUP, 60, 135)), cell((265, -2100), RA, RB, up(242, 0), round_(CUP, 60, -150))]
SHELF_TOP = [rect(250, 440, -2282, -2115), rect(250, 525, -1960, -1800)]
QA, QB, QC, QD, QE, QF = [(WINDOW, q, 18) for q in ((254, -1910), (250, -1660), (300, -1584), (410, -1584), (505, -1690), (524, -1916))]
RIB_BOTH = [cell((380, -1905), QA, QF, flat(-1930, 10), round_(WINDOW, 95, -90)), cell((255, -1780), QA, QB, up(242, 0), round_(WINDOW, 95, 180)), cell((355, -1600), QC, QD, flat(-1570, 10), round_(WINDOW, 95, 97)), cell((455, -1640), QD, QE, slant(536, -1710, 420, -1570, 10), round_(WINDOW, 95, 55)), cell((520, -1800), QE, QF, up(526, 0), round_(WINDOW, 95, 0))]


def corner(r):
    """11b: fields 4.5 deep between the rails on the slanting leg, two behind it, broken off at the long hole."""
    o = r['335']; r.body(o); on_leg(r, o, leg_front, -4.5, 1, *CORNER_OUT); on_leg(r, o, leg_front, -16, -10.5, *CORNER_IN); r.holes(o); return '335'


def rear_corner(r):
    """11b: 12 thick: fields 3 deep between the ribs, three behind."""
    o = r['340']; r.body(o); on_leg(r, o, leg_rear, -3, 1, *REAR_OUT); on_leg(r, o, leg_rear, -13, -9, *REAR_IN); r.holes(o); return '340'


def shelf(r):
    """11b: under it bays 5 deep between ring, ribs and rails; on top two fields 3 deep clear of the spring's seat."""
    o = r['336']; r.body(o); at_z(r, o, 13179, 13185, *SHELF_UNDER); at_z(r, o, 13197, 13201, *SHELF_TOP); r.holes(o); return '336'


def rib_plate(r):
    """11b: fields 4 deep on both faces between the window's ring and the edge."""
    o = r['338']; r.body(o); at_z(r, o, 13663.5, 13668.5, *RIB_BOTH); at_z(r, o, 13651.5, 13656.5, *RIB_BOTH); r.holes(o); return '338'


def wheel_seat(r):
    """11b: in the closed face a ring sunk 4 round the blind bore, broken by a rib at each screw; six scallops in the rim, two between each pair of screws."""
    o = r['334']; r.body(o); at = lambda a, q, y: (q*math.sin(math.radians(a)), y, 13.620+q*math.cos(math.radians(a)))
    r.cut(o, *[r.solid('chain', [[at(a, .040, -1.526), at(a, .055, -1.526), at(a, .055, -1.521), at(a, .040, -1.521)] for a in range(k+12, k+109, 16)], on=o) for k in (0, 120, 240)])
    r.cut(o, *[r.solid('rod', at(k+d, .0895, -1.540), (0, 1, 0), .03, .014, m=12, on=o) for k in (0, 120, 240) for d in (40, 80)]); r.holes(o); return '334'


def cup(r):
    """11b: 12 flutes round the free lower body, its bottom hollowed 5 deep."""
    o = r['337']; r.body(o); r.cut(o, r.solid('rod', (.350, -2.040, 13.139), (0, 0, 1), .006, .024, on=o), *[r.solid('rod', (.350+.0365*math.cos(a), -2.040+.0365*math.sin(a), 13.139), (0, 0, 1), .021, .0050, m=8, on=o) for a in (math.radians(30*i) for i in range(12))]); r.holes(o); return '337'


# 12: the upper beam. Its rails follow the droop: middles 29 inside its edges
ZT, ZB = lambda x: 14240-190*max(0, x-1050)/1450, lambda x: 14020-170*max(0, x-1050)/1450
UT, UB, UT2, UB2 = flat(14211), flat(14049), slant(1050, 14211, 2326, ZT(2326)-29), slant(1050, 14049, 2326, ZB(2326)+29)
def lean_(a, xa, b, xb): return slant(xa, a(xa)+(-45 if a is ZT else 45), xb, b(xb)+(-45 if b is ZT else 45))      # a slanting rib from edge to edge
E1, E2, E3 = lean_(ZB, 1082, ZT, 1315), lean_(ZB, 1586, ZT, 1355), lean_(ZT, 1654, ZB, 2092)
UP_OUT = lambda bend: [*([cell((1090, 14150), E1, up(bend), UT2, up(1122, 0)), cell((1190, 14160), E1, UT2, up(1180, 0))] if bend == 1050 else [cell((bend+35, 14150), E1, up(bend), UT2)]), cell((1335, 14060), E1, E2, UB2), cell((1590, 14120), E2, up(1620), UT2), cell((1680, 14020), E3, up(1620), UB2), cell((2080, 14060), E3, up(2125), UT2), rect(2194, 2246, 13938, 14032)]
A2, A3, A4 = lean_(ZB, 300, ZT, 507), lean_(ZB, 646, ZT, 815), lean_(ZB, 1022, ZT, 852)
UREAR = [rect(26, 103, 14075, 14185), cell((310, 14170), A2, up(277), UT), cell((490, 14080), A2, up(530), UB), cell((660, 14180), A3, up(621), UT), cell((833, 14080), A3, A4, UB), cell((1010, 14180), A4, up(1050), UT), *UP_OUT(1050)]
B1, B2 = lean_(ZT, 26, ZB, 196), lean_(ZB, 452, ZT, 250)
UFRONT = [cell((40, 14080), up(0), B1, UB), cell((190, 14180), B1, up(222), UT), cell((255, 14080), B2, up(222), UB), cell((450, 14180), B2, up(480), UT), rect(506, 572, 14075, 14185), rect(628, 682, 14075, 14185), *UP_OUT(1052)]
def sloped(x0, x1, off=26): return [(x0, ZB(x0)+off), (x1, ZB(x1)+off), (x1, ZT(x1)-off), (x0, ZT(x0)-off)]


def upper_rear(r):
    """12: 12 thick: fields 3 deep on both faces, behind between the ribs and clear of the arm's rubber stop at X 1150, inside in long bays between diaphragms, cleats and eyes."""
    o = r['341']; r.body(o); bays(r, o, 'y', -1701, -1697, *UREAR); bays(r, o, 'y', -1687, -1691, rect(235, 565, 14050, 14210), rect(640, 1030, 14050, 14210), sloped(1075, 1590), sloped(1650, 2080)); bays(r, o, 'y', -1687, -1691, rect(-130, 130, 14050, 14210), both=False); r.holes(o); return '341'


def upper_front(r):
    """12: in front fields 5 deep between the ribs, none at the hooks; behind 4."""
    o = r['347']; r.body(o); bays(r, o, 'y', -1509, -1515, *UFRONT); bays(r, o, 'y', -1531, -1526, rect(235, 565, 14050, 14210), rect(640, 800, 14050, 14210), rect(960, 1030, 14050, 14210), sloped(1075, 1590), sloped(1650, 2080)); bays(r, o, 'y', -1531, -1526, rect(-195, 195, 14050, 14210), both=False); r.holes(o); return '347'


def middle_flange(r):
    """12: fields 3 deep on both faces, clear of webs, side plates, filler, gusset and the lead's clip."""
    o = r['342']; r.body(o)
    for z0, z1 in ((14033, 14029), (14019, 14023)): bays(r, o, 'z', z0, z1, rect(245, 535, -1675, -1568), rect(590, 672, -1675, -1580), rect(728, 818, -1675, -1580), rect(942, 1035, -1675, -1580)); bays(r, o, 'z', z0, z1, rect(-195, 195, -1675, -1568), both=False)
    r.holes(o); return '342'


def outer_flange(r):
    """12: fields 3 deep on both faces, three a side; on top only the front half, the clips of the lead sit on the rest."""
    o = r['343']; r.body(o); a = math.atan(190/1450); at = lambda t, y, h: ((1056+math.cos(a)*t+math.sin(a)*h)/1000, y/1000, (ZT(1056)-math.sin(a)*t+math.cos(a)*h)/1000)
    for h0, h1, y0, y1 in ((1, -3, -1632, -1546), (-13, -9, -1672, -1546)): r.cut(o, *[r.solid('chunk', [at(t, y, h) for t in e for y in (y0, y1) for h in (h0, h1)], on=o) for e in ((35, 335), (365, 675), (705, 1010))])
    r.holes(o); return '343'


def upper_diaphragm(r):
    """12: a window above and one below the post, all four corners left as gussets."""
    o = r['344']; r.body(o); r.cut(o, *[r.solid('prism', [(y/1000, (14130+k*z)/1000) for y, z in ((-1672, 32), (-1546, 32), (-1572, 62), (-1646, 62))], 'x', .585, .615, on=o) for k in (1, -1)]); r.holes(o); return '344'


def upper_eye(r):
    """12: the lower eye's look: collars 8 proud, four upright ribs between them on the free half; fields 5 deep round the dowels on both broad faces, one on the tongue's top and one below."""
    o = r['346']; r.body(o); c = (2.450, -1.620); at = lambda a, q: (c[0]+q*math.cos(math.radians(a)), c[1]+q*math.sin(math.radians(a)))
    r.join(o, *[r.solid('rod', (*c, z), (0, 0, 1), h, .113, .096, m=36, on=o) for z, h in ((13.872, .026), (14.002, .026))])
    r.join(o, *[r.solid('prism', [(at(a, .098)[0]-w*math.sin(math.radians(a)), at(a, .098)[1]+w*math.cos(math.radians(a))) for w in (-.007, .007)]+[(at(a, .111)[0]-w*math.sin(math.radians(a)), at(a, .111)[1]+w*math.cos(math.radians(a))) for w in (.007, -.007)], 'z', 13.890, 14.010, on=o) for a in (-75, -32, 32, 75)])
    for y0, y1 in ((-1689, -1683), (-1535, -1529)): bays(r, o, 'y', y0, y1, *EYE)
    for zz, h0, h1 in ((ZT, 1, -5), (ZB, -1, 5)): r.cut(o, r.solid('chunk', [(x/1000, y/1000, (zz(x)+h)/1000) for x in (2130, 2320) for y in (-1660, -1560) for h in (h0, h1)], on=o))
    r.holes(o); return '346'


def hook_form(r, o, z, back):
    """12: a forged hook, z its throat: nose and back edges cut, the finger led in from below, a field in its top and nose; the bearing face relieved 3."""
    e = lambda *p: r.solid('prism', [(y/1000, (z+v)/1000) for y, v in p], 'x', .75, 1.01, on=o)
    r.cut(o, e((-1511, 41), (-1511, 24), (-1494, 41)), e((-1365, 41), (-1365, 26), (-1380, 41)), e((-1365, -56), (-1365, -35), (-1379, -56)), e((-1417, -56), (-1417, -39), (-1405, -56)))
    fields(r, o, (786, 974, -1484, -1432, z+35, z+41), (786, 974, -1370, -1365, z-22, z+14)); r.cut(o, *[r.solid('prism', [(.880+k*.121, -1.511), (.880+k*.110, -1.511), (.880+k*.121, -1.500)], 'z', back/1000, (z+41)/1000, on=o) for k in (1, -1)])


def upper_hook(r):
    """12: behind, above the gusset's foot, a field 5 deep on either side of the gusset's seat, 3 deep beside the tenon; the bearing face relieved 3 in three places, never where the back is; its toe leans back below the chest's pad."""
    o = r['349']; r.body(o); hook_form(r, o, 14600, 14262)
    bays(r, o, 'y', -1511, -1505, [(908, 14392), (984, 14392), (984, 14570), (966, 14588), (908, 14588)], [(852, 14392), (776, 14392), (776, 14570), (794, 14588), (852, 14588)], both=False); bays(r, o, 'y', -1511, -1507, rect(776, 844, 14058, 14190), rect(916, 984, 14058, 14190), rect(776, 850, 14266, 14316), rect(910, 984, 14266, 14316), both=False); bays(r, o, 'y', -1459, -1463, rect(904, 984, 14392, 14582), rect(776, 856, 14392, 14582), rect(784, 976, 14196, 14236), both=False)
    r.cut(o, r.solid('prism', [(-1.459, 14.030), (-1.459, 14.128), (-1.476, 14.030)], 'x', .75, 1.01, on=o)); r.holes(o); return '349'


def lower_hook(r):
    """12: the same finger; the bearing face relieved above and below its two bolts."""
    o = r['348']; r.body(o); hook_form(r, o, 12980, 12992); bays(r, o, 'y', -1459, -1463, rect(784, 976, 12840, 12962), both=False); r.holes(o); return '348'


def gusset(r):
    """12: 24 thick: three fields 5 deep on both faces between the screws, so that ribs run to the hook at each; a slanting foot along the web, the sole's free corners cut."""
    o = r['351']; r.body(o); at_x(r, o, 867, 873, *GUS); at_x(r, o, 893, 887, *GUS)
    r.join(o, *[r.solid('prism', [(.880+k*.011, 14.254), (.880+k*.024, 14.254), (.880+k*.024, 14.256), (.880+k*.011, 14.269)], 'y', -1.598, -1.534, on=o) for k in (1, -1)])
    r.cut(o, *[r.solid('prism', [(.880+k*.049, -1.661), (.880+k*.036, -1.661), (.880+k*.049, -1.648)], 'z', 14.23, 14.26, on=o) for k in (1, -1)]); fields(r, o, (864, 896, -1648, -1572, 14239, 14243)); r.holes(o); return '351'


def back_plate(r):
    """12: armour 10 thick: behind three broad bays 3 deep with cut corners; in front two upright ribs 8 proud and two across."""
    o = r['352']; r.body(o); bays(r, o, 'y', -1546, -1542, *[[(x0+c*30, z) if c else (x0, z) for x0, z, c in ((655, z0+30, 0), (655, z0, 1))]+[(935, z0), (965, z0+30), (965, z1-30), (935, z1), (685, z1), (655, z1-30)] for z0, z1 in ((13040, 13330), (13370, 13650), (13690, 13960))], both=False)
    ribs(r, o, *[(x-7, x+7, -1537, -1527, 13030, 13975) for x in (740, 880)], *[(625, 995, -1537, -1529, z-7, z+7) for z in (13350, 13670)]); r.holes(o); return '352'


def filler(r):
    """12: the back plate's little sister: one bay behind, one rib in front, a gusset between its two screws."""
    o = r['354']; r.body(o); bays(r, o, 'y', -1546, -1542, [(608, 14318), (626, 14300), (674, 14300), (692, 14318), (692, 14584), (674, 14602), (626, 14602), (608, 14584)], both=False); ribs(r, o, (643, 657, -1537, -1527, 14262, 14602))
    r.join(o, r.solid('prism', [(-1.543, 14.248), (-1.560, 14.248), (-1.560, 14.251), (-1.543, 14.273)], 'x', .644, .656, on=o)); r.holes(o); return '354'


EYE = [[(2196, 13904), (2322, 13890), (2322, 13985), (2196, 14000)], [(2116, 14006), (2240, 13992), (2240, 14070), (2116, 14086)]]
LEANS = slant(-1660, 14300, -1560, 14600, 14)
GUS = [cell((-1600, 14290), up(-1660, 14), LEANS, flat(14270, 0), flat(14330, 0), up(-1556, 0)), cell((-1560, 14400), LEANS, flat(14346, 0), flat(14452, 0), up(-1524, 0)), cell((-1540, 14540), LEANS, flat(14508, 0), flat(14586, 0), up(-1524, 0))]
K1_, K2_ = math.hypot(.25, .38), math.hypot(.12, .38)
def chin_rear(u, v, h): h -= 9.5; return (u/1000, -2.10-(.25*v+.38*h)/K1_/1000, 12.72+(.38*v-.25*h)/K1_/1000)          # the chin's leaning rear: X, up along it, out of its outer face; millimetres in, metres out
def chin_side(u, v, h): h -= 9.5; return (.46+(.12*v+.38*h)/K2_/1000, u/1000, 12.72+(.38*v-.12*h)/K2_/1000)                # and its leaning side: Y, up along it, out
TOP1, TOP2 = slant(14, 14752, 374, 14508, 25), slant(374, 14476, 14, 14288, 25)
TOP_OUT = [cell((280, 14700), TOP1, flat(14778), up(392)), cell((100, 14520), TOP1, TOP2, up(0), up(200, 0)), cell((280, 14330), TOP2, flat(14262), up(392))]
TOP_IN = [rect(246, 412, 14258, 14506), rect(246, 412, 14532, 14782)]
FOLD_OUT = [q for z0, z1, l in ((14256, 14518, slant(36, 14278, 138, 14496, 20)), (14518, 14784, slant(138, 14540, 36, 14762, 20))) for x in (45, 130) for q in [cell((x, (z0+z1)/2), l, up(20, 21), up(154, 21), flat(z0, 21), flat(z1, 21))]]
FOLD_IN = [rect(26, 146, 14258, 14506), rect(26, 146, 14532, 14782)]
G1, G2 = slant(250, 215, 30, 398, 18), slant(234, 100, 30, 40, 18)
CHIN_REAR = [cell((300, 350), G1, flat(432, 19), flat(266, 0), up(241, 0), up(388, 0)), cell((100, 200), G1, G2, up(18, 19), up(222, 0)), cell((200, 50), G2, flat(24, 19), up(222, 0))]
G3 = slant(-1750, 48, -2152, 364, 18)
CHIN_SIDE = [cell((-1980, 120), G3, flat(36, 19), slant(-1990, 36, -2172, 376, 19), up(-1738, 19)), cell((-1850, 300), G3, flat(376, 19), up(-1738, 19), slant(-1738, 286, -1765, 376, 19))]


def top_front(r):
    """12: fields 4.5 deep between its ribs in front and on both folds, as deep behind them, clear of webs and screws."""
    o = r['356']; r.body(o); bays(r, o, 'y', -1534, -1539.5, *TOP_OUT); bays(r, o, 'y', -1551, -1545.5, *TOP_IN); bays(r, o, 'y', -1551, -1545.5, rect(-188, 188, 14258, 14506), rect(-188, 188, 14532, 14782), both=False)
    for k in (1, -1):
        at = lambda u, v, h: (k*leg_front(u, v, h)[0], *leg_front(u, v, h)[1:]); on_leg(r, o, at, -4.5, 1, *FOLD_OUT); on_leg(r, o, at, -16, -10.5, *FOLD_IN)
    r.holes(o); return '356'


def chin_half(r):
    """12: 10 thick: fields 3 deep between the ribs of both leaning plates, outside only."""
    o = r['355']; r.body(o); on_leg(r, o, chin_rear, -3, 1, *CHIN_REAR); on_leg(r, o, chin_side, -3, 1, *CHIN_SIDE); r.plain(355, 'its inside is shut for good by its own screws', '-X'); r.holes(o); return '355'


def roof(r):
    """12: below, between the webs' seats, fields 4.5 deep; on top the lid's seat relieved 3 at both ends; its front and rear edge cut."""
    o = r['357']; r.body(o); bays(r, o, 'z', 14859, 14864.5, rect(246, 440, -2004, -1684)); bays(r, o, 'z', 14859, 14864.5, rect(-196, 196, -1728, -1562), rect(-196, 196, -2142, -2022), both=False)
    bays(r, o, 'z', 14876, 14872, rect(204, 330, -2000, -1740)); r.cut(o, *[r.solid('prism', [(y/1000, z/1000) for y, z in q], 'x', -.330, .330, on=o) for q in ([(-1544, 14876), (-1544, 14867), (-1553, 14876)], [(-2159, 14876), (-2159, 14867), (-2150, 14876)])]); r.holes(o); return '357'


def service_lid(r):
    """12: armour 12 thick: a broad bay 3 deep with cut corners on top; below three 3 deep, over the roof's window and its own two reliefs."""
    o = r['358']; r.body(o); bays(r, o, 'z', 14888, 14884, [(-300, -1985), (-262, -2023), (262, -2023), (300, -1985), (300, -1763), (262, -1725), (-262, -1725), (-300, -1763)], both=False); bays(r, o, 'z', 14874, 14878, rect(-162, 162, -1986, -1754), both=False); bays(r, o, 'z', 14874, 14878, rect(206, 326, -1996, -1744)); r.holes(o); return '358'


def rear_cover(r):
    """12: only 8 thick, so nothing is sunk: outside a frame of low bands 5 proud and 22 wide along its outline, two across, broken where the screws and the wheel plate stand while it slides up."""
    o = r['361']; r.body(o); y0, y1 = -2363, -2357; k3 = lambda k, *q: r.solid('prism', [(k*x/1000, z/1000) for x, z in q], 'y', y0/1000, y1/1000, on=o)
    r.join(o, *[k3(1, *rect(*b)) for b in ((-292, 292, 13113, 13135), (-204, 204, 13404, 13426), (-204, 204, 14827, 14849))], *[k3(k, *q) for k in (1, -1) for q in (rect(430, 452, 13404, 14122), [(292, 13113), (296, 13113), (452, 13404), (427, 13404), (283, 13135)], rect(241, 263, 14100, 14849), rect(238, 436, 13404, 13426), rect(238, 436, 14100, 14122))]); r.plain(361, 'its inside, 8 thick, lies on the webs and is shut for good', '+Y'); r.holes(o); return '361'


def wheel_plate(r):
    """12: a bay 3 deep above the shaft's hole, outside only, its upper corners cut like the plate's."""
    o = r['362']; r.body(o); bays(r, o, 'y', -2369, -2365, [(-62, 13694), (62, 13694), (62, 13900), (40, 13922), (-40, 13922), (-62, 13900)], both=False); r.plain(362, 'it lies on the rear cover', '+Y'); r.holes(o); return '362'


SHAPED = {'boosters_thrust_forged': (fore_beam, aft_beam, side_plate_forged), 'boosters_thrust_frame': (stub,), 'boosters_barrel_a': (base_plate, bracket, arc, cover, elbow, socket), 'boosters_barrel_b': (barrel, stud_, clip, clip_nut), 'boosters_cross_a': (front_plate, rear_plate, lid, first_plate), 'boosters_cross_b': (eye, diaphragm, floor, cleat, tube, seat), 'boosters_spine_a': (web_plate, side_plate, spine_front), 'boosters_upper_a': (upper_rear, upper_front, middle_flange, outer_flange, upper_diaphragm), 'boosters_upper_b': (upper_eye, upper_hook, lower_hook, gusset, back_plate, filler), 'boosters_upper_c': (top_front, chin_half, roof, service_lid, rear_cover, wheel_plate), 'boosters_spine_b': (corner, rear_corner, shelf, rib_plate, wheel_seat, cup)}
AS_DRAWN = {'boosters_upper_b': {325: 'a pressed bush: seat inside, outside and at both ends'}, 'boosters_barrel_b': {236: 'a stock stud, all of it seat', 228: 'a stock screw', 240: 'a stud of three turned lengths, its slot cut'}}
if __name__ == '__main__':
    what, run = sys.argv[sys.argv.index('--')+1:][:2]          # shaped RUN barrel arc: those alone
    if what == 'raw':
        r = Run(run); easy, odd, own = [], [], ('a bare ', 'still the block-out')          # the faults a modeller answers; any other is the design's or the tool's
        for pn, p in r.parts.items():
            got = r.check(pn, r[pn].data); form = [g for g in got if any(w in g for w in own)]; rest = [g for g in got if g not in form]; easy += [] if form else [pn]; odd += [] if p.sound and not rest else [pn]
            print(f'    {pn} {p.piece.name}: block-out {triangles(p.solid)} triangles of {r.limit(pn)}, {len(form)} for want of form{"" if p.sound else "; not joined or drilled quite as drawn"}')
            for g in rest: print('NO ', g)
        print(f'{"PASS" if not easy+odd else "FAIL"} raw {run}: of {len(r.parts)} untouched parts pass: {" ".join(easy) or "none"}; with another fault: {" ".join(odd) or "none"}')
    else:
        r = Run(run); r.relieve(*[k for k in (321, 322, 326, 327, 346, 348, 349, 351, 356, 357, 358, 341, 347, 342, 343, 344, 324, 323, 330, 329, 333, 339, 340, 336, 338, 202, 208, 209, 335, 212, 214, 237) if 'BP-%d' % k in r.parts])
        if what == 'export':
            for make in SHAPED[run]: make(r)
            for pn, why in AS_DRAWN.get(run, {}).items(): r.as_drawn(pn, why)
            r.finish(); raise SystemExit
        only = [m for m in SHAPED[run] if m.__name__ in sys.argv]
        for pn, why in AS_DRAWN.get(run, {}).items(): r.as_drawn(pn, why)
        asis = [k for k in AS_DRAWN.get(run, {}) if str(k) in sys.argv]          # and these numbers, right as drawn: shaped RUN stud_ 228
        for make in (only or ([] if asis else list(SHAPED[run])))+asis:
            pn = make(r) if callable(make) else str(make); got = r.check('BP-'+pn, r[pn].data)
            for g in got: print('NO ', g)
            print(f'{"PASS" if not got else "FAIL"} {pn} shaped by its brief: {triangles(r[pn].data)} triangles, form on {100*form(r[pn].data, r.parts["BP-"+pn].solid, max(r.parts["BP-"+pn].piece.size), sorted(r.parts["BP-"+pn].piece.size)[0]):.0f}% of it')
