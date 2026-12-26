"""Chest floors, ledge channels and track supports. Robot coordinates in mm."""
import sys
sys.path.insert(0, 'models/chest/src')
from chest import *
from curved import *
import math

r = Run('chest_plates_01')
r.plain(135, 'The two kerbs lap and bear against opposite frame plates.', '-Y +Y')
r.plain(136, 'The central crosspiece beds the cockpit mount and the arm on opposite copies.', '-Z +Z')
r.plain(125, 'One ground cheek registers the rail and both abutting beams.', '+X')


def blank(o, edge, notch=False):
    r.body(o)
    if notch:
        # Continue the leg clearance from 1114.9 to the tab at 1115. Remove
        # the 0.1 return before breaking the edges. The screw bores come last.
        r.cut(o, r.solid('box', 1.015, 1.21, .880, 1.115, 12.35, 12.41, on=o))
    broken(o, edge / 1000)
    r.holes(o)


def finish_edges(o, *seats, bore=False):
    # Keep the arcs smooth. Split both boundaries of every draft and chamfer.
    bm = bmesh.new()
    bm.from_mesh(o.data)
    bm.normal_update()
    for edge in bm.edges:
        if edge.calc_face_angle(0) > .32:
            edge.smooth = False
    bm.to_mesh(o.data)
    bm.free()
    o.data.update()

    def ground(p, n):
        for side, plane in seats:
            i = 'XYZ'.index(side[1])
            if n[i] * (1 if side[0] == '+' else -1) > .9999 and abs(p[i]*1000 - plane) < .05:
                return True
        if bore and abs(n[2]) < .01:
            x, y = p[0]*1000 - 840, p[1]*1000 + 900
            return 54 < math.hypot(x, y) < 57 and x*n[0] + y*n[1] < -53
        return False

    if seats or bore:
        r.paint(o, 'K.Steel', ground)


def section(line, radius, divisions, draft):
    """Tangent arcs on a CCW path. Offsetting changes radii, never arc centres."""
    result = []
    for i, (x, y) in enumerate(line):
        def heading(a, b):
            return math.atan2(b[1]-a[1], b[0]-a[0])
        a = heading(line[i-1], line[i])
        b = heading(line[i], line[(i+1) % len(line)])
        sweep = math.atan2(math.sin(b-a), math.cos(b-a))
        sign = 1 if sweep > 0 else -1
        run = radius * math.tan(abs(sweep)/2)
        cx = x - run*math.cos(a) - sign*radius*math.sin(a)
        cy = y - run*math.sin(a) + sign*radius*math.cos(a)
        reach = sign*radius - draft
        count = max(1, round(abs(sweep)*2/math.pi*divisions))
        for j in range(count+1):
            t = a + sweep*j/count
            result.append((cx + reach*math.sin(t), cy - reach*math.cos(t)))
    return result


def mill(o, side, plane, room, depth, radius, slope, divisions=14, mitres=0):
    """A room (u0,u1,v0,v1) or a traced perimeter in the two remaining axes.
    The mouth is the section at zero. The die continues 10 mm into free air.
    """
    axis = 'XYZ'.index(side[1])
    inward = -1 if side[0] == '+' else 1

    def xyz(u, v, d=0):
        p = [u, v]
        p.insert(axis, plane + inward*d)
        return tuple(q/1000 for q in p)

    if isinstance(room, tuple):
        u, U, v, V = room
        line = clipped([(u,v), (U,v), (U,V), (u,V)], mitres)
    else:
        line = turned(room)
        u, U = min(x for x,y in line), max(x for x,y in line)
        v, V = min(y for x,y in line), max(y for x,y in line)
    face = Face(xyz(u,v), xyz(U,v), xyz(U,V), xyz(u,V), inside=xyz(u,v,1))
    verts = []
    for d in (-10, depth):
        ring = section(line, radius, divisions, slope*d/depth)
        verts.extend(r.local(o, face.at((x-u)/1000, (y-v)/1000, d/1000)) for x,y in ring)
    n = len(ring)
    assert len(verts) == 2*n
    faces = [list(reversed(range(n))), list(range(n,2*n))]
    for i in range(n):
        j = (i+1) % n
        faces.append([i, j, n+j, n+i])
    # XZ has a negative Y normal. Reverse the entire shell together.
    if inward != (-1 if axis == 1 else 1):
        faces = [f[::-1] for f in faces]
    die = bpy.data.meshes.new('mill')
    die.from_pydata(verts, [], faces)
    die.update()
    r.cut(o, die)


def ledge_tread(o):
    blank(o, 2.6)
    # A continuous centre flute between the two screw lines. The shoulders
    # stop before the counterbores. The underside fits the gap between rails.
    mill(o, '+Z', 12520, (1116,1184,-577,867), 4, 29, 4, 26)
    mill(o, '+Z', 12520, (1036,1084,-473,763), 4, 18, 3, 20, (0,25,25,0))
    mill(o, '+Z', 12520, (1216,1264,-473,763), 4, 18, 3, 20, (25,0,0,25))
    mill(o, '-Z', 12500, (1137,1163,-570,860), 6, 11, 2, 11)
    # A narrow second depth runs along the centre of the broad top cut.
    mill(o, '+Z', 12516, (1136,1164,-541,831), 3, 11, 2, 11)
    finish_edges(o, ('-Z',12500))


def ledge_rail(o):
    blank(o, 2.2)
    # Web left between the two dies is 7 mm. Full depth at the pin eyes.
    mill(o, '-X', 1020, (-546,836,12410,12485), 6.5, 20, 3, 16, (31,31,0,0))
    mill(o, '+X', 1040, (-524,814,12402,12478), 6.5, 26, 3, 16)
    mill(o, '-Z', 12490, (1051,1107,-474,764), 3.5, 21, 2.5, 16)
    # Lands for the hanging arms interrupt the lower flange. Each recess
    # ends at the next arm on either handed channel.
    mill(o, '-Z', 12380, (1033,1107,1,289), 3.5, 20, 2.5, 14, (0,32,32,0))
    mill(o, '-Z', 12380, (1033,1107,-256,-80), 3.5, 18, 2.5, 12, (0,0,30,0))
    mill(o, '-Z', 12380, (1033,1107,370,546), 3.5, 18, 2.5, 12, (0,30,0,0))
    mill(o, '-Z', 12380, (1033,1107,-580,-461), 3.5, 24, 2.5, 12)
    finish_edges(o, ('+Z',12500), ('-Z',12380), ('+Z',12390), ('-Z',12490))


def grips(o, z, spans):
    # Opposed clipped ends on the outside grooves, round ends in the middle.
    for (half, y, width), cuts in zip(spans, [(0,0,27,27), 0, (27,27,0,0)]):
        mill(o, '+Z', z, (-half,half,y-width/2,y+width/2),
             4, 19 if cuts else 26, 3, 14 if cuts else 18, cuts)


def rear_plank(o):
    blank(o, 2.8)
    grips(o, 12470, [(657,-934,54), (681,-796,66), (619,-658,54)])
    # The ring end stops the centre field, leaving two swept ribs to the kerb.
    mill(o, '-Z', 12450, (-194,194,-918,-587), 7, 30, 3, 18, (65,65,0,0))
    for hand in (-1, 1):
        wing = [(268,-1071),(625,-1071),(625,-624),(582,-587),
                (274,-587),(231,-632),(231,-907),(268,-961)]
        mill(o, '-Z', 12450, [(hand*x,y) for x,y in wing], 7, 24, 3, 16)
    finish_edges(o)


def plank(o):
    blank(o, 1.8)
    grips(o, 12470, [(498,378,54), (526,507,66), (498,636,54)])
    # Leave the side runners and the bow seats of all three planks intact.
    mill(o, '-Z', 12450, (-503,503,536,695), 7, 34, 3, 20, (70,70,0,0))
    mill(o, '-Z', 12450, [(-503,318),(-272,318),(-272,389),(502,389),
                          (502,437),(-272,437),(-272,478),(-503,478)],
         7, 17, 2.5, 14)
    finish_edges(o, ('-Z',12458))


def front_floor(o):
    blank(o, 4)
    grips(o, 12400, [(497,848,54), (536,985,74), (497,1122,54)])
    # The remaining transverse rib runs from gauge bar to gauge bar.
    for hand in (-1, 1):
        outline = [(44,867),(120,798),(510,798),(542,830),
                   (542,1138),(510,1170),(96,1170),(44,1118)]
        mill(o, '-Z', 12360, [(hand*x,y) for x,y in outline], 14, 30, 5, 20)
    # The screw row reaches y1233.5. Leave 8.5 mm behind the nose groove.
    mill(o, '+Y', 1250, (-490,490,12369,12391), 8, 9, 1.5, 8)
    # Between the screws the flat top would fall into needles a metre long,
    # too slim for the check to measure on: divide it across its length.
    bm = bmesh.new()
    bm.from_mesh(o.data)
    for x in (-.19, .19):
        top = [f for f in bm.faces if f.normal.z > .9999 and f.calc_center_median().z > .015]
        near = {e for f in top for e in f.edges}
        bmesh.ops.bisect_plane(bm, geom=[*{v for e in near for v in e.verts}, *near, *top],
                               plane_co=(x,0,0), plane_no=(1,0,0))
    bm.to_mesh(o.data)
    bm.free()
    finish_edges(o, ('-Z',12360))


def flange_floor(o):
    blank(o, 3)
    # Drop-in lid. A shallow central step and two finger troughs leave
    # uninterrupted supporting lands on both faces of the reversible part.
    mill(o, '+Z', 11400, (120,630,-204,204), 4, 34, 5, 18, (68,42,42,68))
    for y in (-305,305):
        mill(o, '+Z', 11400, (190,560,y-37,y+37), 8, 32, 5, 18)
    mill(o, '-Z', 11370, (114,336,-361,361), 10, 24, 4, 16, (0,74,74,0))
    mill(o, '-Z', 11370, (414,636,-361,361), 10, 24, 4, 16, (74,0,0,74))
    mill(o, '-Z', 11380, (455,602,-286,286), 4, 22, 3, 14, (55,0,0,55))
    finish_edges(o, ('-X',60), ('+X',690), ('-Y',-420), ('+Y',420))


def rear_strip(o):
    blank(o, 2.4)
    # Both sides serve as treads. Leave a full crosspiece for the cockpit
    # mount and the arm, with the same longitudinal rib as the front strip.
    for side, z in [('+Z',12400), ('-Z',12360)]:
        end = -198 if side == '+Z' else -220
        mill(o, side, z, (730,830,end,278), 10, 24, 4, 18, (0,40,40,0))
        mill(o, side, z, (890,998,end,278), 10, 24, 4, 18, (43,0,0,43))
        mill(o, side, z, (730,998,-537,-405 if side == '+Z' else -381),
             10, 28, 4, 18, (0,0,48,48))
    finish_edges(o, ('+Y',330), ('+X',1020))


def front_strip(o):
    blank(o, 1.8, notch=True)
    # The long web aims at the fixing at x880. Both pairs of fields stop
    # well short of the two mount drillings at y645 and y755.
    for side, z in [('+Z',12400), ('-Z',12360)]:
        mill(o, side, z, (730,998,384,602), 10, 31, 4, 20, (52,52,0,0))
        mill(o, side, z, (730,830,800,1165), 10, 24, 4, 18, (0,40,40,0))
        mill(o, side, z, (890,998,800,1165), 10, 24, 4, 18, (43,0,0,43))
    finish_edges(o, ('-Y',330), ('+X',1020))


def rear_floor(o):
    blank(o, 3.5)
    # Offset fields run around the cable ring. The larger lower horseshoe
    # leaves a full annular seat and a bridge across to the plank ledge.
    mill(o, '+Z', 12450, (742,996,-820,-592), 12, 26, 4, 18, (58,58,0,0))
    mill(o, '+Z', 12450, (918,1083,-1012,-849), 12, 22, 4, 16, (0,0,0,45))
    mill(o, '-Z', 12400, (680,993,-806,-622), 16, 25, 5, 18, (0,60,0,0))
    mill(o, '-Z', 12400,
         [(680,-1035),(1082,-1035),(1082,-847),(941,-847),
          (941,-998),(744,-998),(744,-847),(680,-847)], 16, 16, 3, 14)
    # Edge pull opposite the slot. Its ends stay inside the two end mitres.
    mill(o, '-X', 655, (-1012,-646,12412,12438), 10, 11, 2, 10)
    finish_edges(o, ('+X',1020), ('-Y',-1100), bore=True)


def step_edge(o):
    blank(o, 4)
    # The front channel sweeps over both screw ends. At the back its
    # floor stays 9.5 mm clear of the two tapped holes.
    edge = [(-536,12415)]
    for x in (-300,300):
        edge.extend([(x-50,12415),(x-23,12439),(x+23,12439),(x+50,12415)])
    edge.extend([(536,12415),(536,12455),(-536,12455)])
    mill(o, '+Y', 772, edge, 11, 12, 2.5, 11)
    mill(o, '-Y', 722, (-536,536,12415,12455), 10, 16, 3, 14)
    mill(o, '+Z', 12470, (-542,542,732,762), 7, 13, 2, 12)
    for side, x in [('-X',-560), ('+X',560)]:
        mill(o, side, x, (731,763,12412,12458), 10, 12, 2, 10)
    finish_edges(o)


def kerb(o):
    blank(o, 3)
    # The top channel dies out before the notch for the horizontal screw.
    # Keep the lap and the two broad cheeks flat against the frame plates.
    mill(o, '+Z', 12600, (123,933,-1089,-1051), 13, 16, 3, 18)
    mill(o, '+Z', 12600, (-82,78,-1092,-1077), 6, 6, 1, 7)
    mill(o, '+Z', 12587, (165,895,-1080,-1060), 6, 8, 1.5, 10)
    mill(o, '-Y', -1100, (-73,249,12489,12509), 7, 8, 1.5, 10)
    mill(o, '+Y', -1040, (129,232,12491,12529), 11, 14, 3, 15, (0,16,0,0))
    mill(o, '+X', 1080, (-1088,-1052,12482,12522), 13, 15, 3, 16)
    finish_edges(o)


def plank_bearer(o):
    blank(o, 1.5)
    # A continuous swage below the lip. A second, deeper shelf either
    # side of the first bolt follows the thicker web below the rail.
    mill(o, '-X', 562, (-539,699,12307,12384), 6, 26, 3, 22, (31,31,0,0))
    mill(o, '-X', 562, (-536,-134,12254,12295), 6, 14, 2.5, 12, (0,17,0,0))
    mill(o, '-X', 562, (-66,516,12254,12295), 6, 14, 2.5, 12, (17,17,0,0))
    # In the 10 mm return there is only room for one 3.5 mm cut.
    mill(o, '+X', 572, (-530,690,12413,12445), 3.5, 14, 2, 12)
    finish_edges(o)


def track_beam(o):
    blank(o, 3.5)
    # The same ribs turn the corner from the arm face onto the underside.
    # Stop at x654 below and x668 on the cheek, 14 mm between the cuts.
    for start, end, cuts in [(-422,-343,(0,26,0,0)),
                             (-260,11,(32,32,0,0)),
                             (100,289,(32,0,0,0))]:
        mill(o, '+X', 690, (start,end,12236,12314), 22, 18, 4, 14, cuts)
        mill(o, '-Z', 12220, (594,654,start,end), 22, 16, 3, 13,
             (0,cuts[0],cuts[1],0))
    # The stop bears on the inner half of the tail. Keep 9 mm before the
    # rear vertical drilling and a continuous seat on the beam joint.
    mill(o, '-Y', -490, (643,677,12236,12314), 8, 14, 2, 12)
    finish_edges(o, ('-X',580), ('+Y',380), ('+Z',12330),
                 ('+X',690), ('-Z',12220))


r.shape(138, ledge_tread)
r.shape(116, ledge_rail)
r.shape(134, rear_plank)
r.shape(129, plank)
r.shape(127, front_floor)
r.shape(105, flange_floor)
r.shape(136, rear_strip)
r.shape(137, front_strip)
r.shape(133, rear_floor)
r.shape(128, step_edge)
r.shape(135, kerb)
r.shape(125, plank_bearer)
r.shape(120, track_beam)
r.finish(budgets={'CH-133':2000,'CH-135':1940,'CH-136':2240,'CH-137':2400})    # accepted when they were steel and came on the trolley
