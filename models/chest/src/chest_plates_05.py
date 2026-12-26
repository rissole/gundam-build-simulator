"""Cockpit cage and floor beams. Dimensions in robot millimetres."""
import sys
sys.path.insert(0, 'models/chest/src')
from chest import *
from curved import *
import math

r = Run('chest_plates_05')
r.plain(502, 'The four corner tubes take the foot and roof spigots in the same straight bore.', '-X +X')
r.plain(581, 'The wall plate and low side pad bed against opposite cheeks of the stick rail.', '-X +X')
r.as_drawn(510, 'The same roof bow beds both end panels, the roof skin and the lintel. Only the screw feet are free.')
# On the sill the back web is listed under, although no neighbour is named
# on it. Keep the two rails at its edges and the complete outer panel seat.
r.relieve(506)


def blank(o, edge, least=0):
    r.body(o)
    broken(o, edge/1000, least=least/1000)
    r.holes(o)


def finish(o, *seats):
    bm = bmesh.new()
    bm.from_mesh(o.data)
    bm.normal_update()
    for edge in bm.edges:
        if edge.calc_face_angle(0) > math.radians(17):
            edge.smooth = False
    bm.to_mesh(o.data)
    bm.free()
    o.data.update()

    def ground(p, n):
        for side, plane in seats:
            i = 'XYZ'.index(side[1])
            if n[i]*(1 if side[0] == '+' else -1) > .9999 and abs(p[i]*1000-plane) < .05:
                return True
        return False

    if seats:
        r.paint(o, 'K.Steel', ground)


def profile(line, radius, steps):
    """Tangent fillets with fixed centres, including the inside of a dogleg."""
    def bearing(a, b):
        return math.atan2(b[1]-a[1], b[0]-a[0])

    for i, (x, y) in enumerate(line):
        a = bearing(line[i-1], line[i])
        b = bearing(line[i], line[(i+1) % len(line)])
        sweep = (b-a+math.pi) % (2*math.pi)-math.pi
        if not radius:
            t = a+sweep/2
            k = 1/math.cos(sweep/2)
            yield x, y, k*math.sin(t), -k*math.cos(t)
            continue
        rad = math.copysign(radius, sweep)
        run = rad*math.tan(sweep/2)
        cx = x-run*math.cos(a)-rad*math.sin(a)
        cy = y-run*math.sin(a)+rad*math.cos(a)
        count = max(1, math.ceil(abs(sweep)*2*steps/math.pi-1e-8))
        for j in range(count+1):
            t = a+sweep*j/count
            nx, ny = math.sin(t), -math.cos(t)
            yield cx+rad*nx, cy+rad*ny, nx, ny


def field(o, side, plane, room, depth, radius, draft, steps=10, clip=0, raised=False):
    """One closed die. The given outline is its intersection with the skin."""
    axis = 'XYZ'.index(side[1])
    inward = -1 if side[0] == '+' else 1

    def xyz(u, v, d=0):
        p = [u, v]
        p.insert(axis, plane + inward*d)
        return tuple(a/1000 for a in p)

    if isinstance(room, tuple):
        u, U, v, V = room
        line = clipped([(u,v), (U,v), (U,V), (u,V)], clip)
    else:
        line = turned(room)
        u, U = min(x for x,y in line), max(x for x,y in line)
        v, V = min(y for x,y in line), max(y for x,y in line)
    f = Face(xyz(u,v), xyz(U,v), xyz(U,V), xyz(u,V), inside=xyz(u,v,1))
    stations = list(profile(line, radius, steps))
    rows = [(-depth, draft), (2, -2*draft/depth)] if raised else [(-10, -10*draft/depth), (depth, draft)]
    verts = []
    for d, shift in rows:
        for x,y,nx,ny in stations:
            p = f.at((x-u-nx*shift)/1000, (y-v-ny*shift)/1000, d/1000)
            verts.append(r.local(o, p))
    n = len(stations)
    faces = [list(reversed(range(n))), list(range(n,2*n))]
    for i in range(n):
        j = (i+1) % n
        faces.append([i, j, n+j, n+i])
    # Both rings are CCW. The natural normal of XZ is -Y.
    if inward != (-1 if axis == 1 else 1):
        faces = [face[::-1] for face in faces]
    die = bpy.data.meshes.new('cage die')
    die.from_pydata(verts, [], faces)
    die.update()
    if raised:
        r.join(o, die)
    else:
        r.cut(o, die)


def hooked_blank(o, y, Y, edge):
    # Close the 0.5 gap at each hook root only over the common section.
    # The post openings continue through X 600 to 614. Neither the tip
    # nor the part of the hook that drops behind the post wall changes.
    r.body(o)
    for hand in (-1,1):
        x, X = sorted((hand*.594, hand*.606))
        r.join(o, r.solid('box', x,X, y/1000,Y/1000, 12.790,12.840, on=o))
    broken(o, edge/1000)
    r.holes(o)


def door_sill(o):
    hooked_blank(o, 886,935, 2)
    # Solid jamb sockets and hook roots. The box section steps in between
    # two uninterrupted longitudinal flanges, well below the screw row.
    field(o, '-Y', 935, (-558,558,12762,12914), 12, 35, 5, 23, (56,56,0,0))
    field(o, '-Y', 947, (-468,468,12805,12862), 7, 24, 3, 18)
    # A shallow tread across the clear opening between the two jambs.
    field(o, '+Z', 13000, (-463,463,945,970), 4, 10, 3, 10)
    finish(o, ('+Y',980))


def top_rail(o):
    blank(o, 4)
    # The four roof bows bridge the full section. At the centre the
    # transverse panel stud ends 44 below the top of the rail.
    for y,Y in [(-453,-64),(31,419),(514,903)]:
        field(o, '+Z', 14650, (612,668,y,Y), 18, 23, 4, 12)
    # Carry the window catches on solid pads. Shorter pockets outboard
    # rise towards the spigots, with a second depth above the glass.
    field(o, '-Z', 14465, (611,669,-91,541), 19, 21, 4, 13)
    field(o, '-Z', 14484, (627,653,-48,498), 10, 11, 2.5, 11)
    for y,Y,clips in [(-392,-214,(21,21,0,0)), (664,842,(0,0,21,21))]:
        field(o, '-Z', 14465, (611,669,y,Y), 15, 16, 4, 13, clips)
    finish(o, ('-X',600), ('+X',680), ('-Z',14550), ('+Z',14650))


def split_returns(o):
    # A long return around a hole can tessellate back across its own
    # edge. Retriangulate just those polygons, keeping the rim intact.
    m = o.data
    m.update()
    m.calc_loop_triangles()
    bad = {t.polygon_index for t in m.loop_triangles
           if t.normal.dot(m.polygons[t.polygon_index].normal) < .99}
    if not bad:
        return
    bm = bmesh.new()
    bm.from_mesh(m)
    bm.faces.ensure_lookup_table()
    faces = [bm.faces[i] for i in sorted(bad) if len(bm.faces[i].verts) > 3]
    if faces:
        bmesh.ops.triangulate(bm, faces=faces, quad_method='BEAUTY', ngon_method='BEAUTY')
        bm.to_mesh(m)
        m.update()
    bm.free()


def lintel(o):
    blank(o, 2.5)
    # Keep a high arch over the socket, then duck below the exit of the
    # roof lead. Even at the blind hinge bores 10 - 3.5 stays intact.
    arch = [(-572,14439), (-89,14439), (-33,14495), (42,14495),
            (98,14439), (572,14439), (572,14608), (164,14608),
            (132,14576), (65,14576), (33,14608), (-572,14608)]
    field(o, '-Y', 935, arch, 3.5, 23, 2, 17)
    # The two shoulders stop above the hinge screws and short of the studs.
    for x,X in [(-482,-70), (174,482)]:
        field(o, '-Y', 938.5, (x,X,14519,14587), 8, 24, 3, 15)
    field(o, '-Z', 14400, (-455,455,943,971), 7, 12, 3, 11)
    # The entire panel seat is still at Y 980. Partition the uninterrupted
    # span between the hinge groups so the tiny edges of the drillings
    # don't fan out into long thin triangles across the middle.
    bm = bmesh.new()
    bm.from_mesh(o.data)
    front = r.local(o, (0,.980,14.400)).y
    for x in (-.165,.165):
        faces = [f for f in bm.faces if all(abs(v.co.y-front) < .00001 for v in f.verts)]
        edges = {e for f in faces for e in f.edges}
        verts = {v for e in edges for v in e.verts}
        bmesh.ops.bisect_plane(bm, geom=[*verts,*edges,*faces],
                               plane_co=r.local(o, (x,.980,14.400)), plane_no=(1,0,0))
    bm.to_mesh(o.data)
    bm.free()
    o.data.update()
    split_returns(o)
    finish(o, ('+Y',980), ('+Z',14649.5))


def corner_post(o):
    blank(o, 3.5)
    split_returns(o)
    # The front copy's jamb reaches Y -485. Keep a 10 mm land there
    # and neck the flute down past the window hook at Y -447.
    flute = [(-475,12906), (-443,12906), (-443,13165), (-457,13179),
             (-457,13299), (-443,13313), (-443,13560), (-475,13560)]
    field(o, '-X', 600, flute, 5.5, 8, 1.5, 9)
    field(o, '-X', 600, (-475,-443,13704,14536), 5.5, 14, 1.5, 12)
    # The lower web is exposed up to the window. Leave full thickness
    # behind the hook and all the way around the foot pin.
    field(o, '+Y', -420, (612,668,12693,12802), 5.5, 19, 2, 15)
    field(o, '+Y', -420, (612,668,12905,13177), 5.5, 19, 2, 17, (0,0,21,21))
    finish(o, ('+X',680), ('-Y',-530), ('+Y',-420), ('+Z',14550))
    split_returns(o)


def rear_beam(o):
    r.body(o)
    # CH-455 starts at X +/-285 above Z 12600. Keep both roots square
    # and the tongues at Z 12599.5 all the way out to X +/-325.
    # Break only the long free edges, well outside Y -510 to -290.
    for y,dy in [(-550,3), (-250,-3)]:
        for z,dz in [(12550,3), (12658,-3)]:
            corners = [(y-dy,z-dz), (y+2*dy,z-dz), (y-dy,z+2*dz)]
            r.cut(o, r.solid('prism', [(u/1000,v/1000) for u,v in turned(corners)],
                             'x', -.335,.335, on=o))
    r.holes(o)
    # Under the seat the web is only 15 thick. The two mills overlap
    # behind the rear lip, leaving 7 between the floors.
    field(o, '+Z', 12658, (-259,259,-529,-452), 3.5, 30, 3, 8)
    field(o, '-Z', 12643, (-257,257,-507,-331), 4.5, 38, 3, 8, (0,0,65,65))
    field(o, '-Y', -550, (-270,270,12564,12644), 7, 29, 4, 8, (31,31,0,0))
    field(o, '+Y', -530, (-257,257,12567,12632), 6, 25, 3, 7)
    # Two stout cheeks carry the seat bolts. Preserve the central bridge
    # with both wire passages and the full return below the tapped holes.
    for hand in (-1,1):
        x,X = sorted((hand*76,hand*268))
        field(o, '+Y', -250, (x,X,12564,12644), 14, 26, 4, 7)
        field(o, '-Y', -310, (x,X,12568,12630), 12, 0, 3, clip=16)
    finish(o, ('+Z',12658), ('-X',-325), ('+X',325))


def front_beam(o):
    blank(o, 3)
    # Continuous returns past the pedal bolts. The wide leg has a
    # deeper draw below the bolt ends, the narrow leg has a 7 mm web.
    field(o, '-Y', 800, (-442,442,12564,12644), 18, 29, 5, 11, (31,31,0,0))
    field(o, '-Y', 818, (-380,380,12579,12611), 8, 14, 3, 8)
    field(o, '+Y', 870, (-438,438,12565,12631), 14, 24, 4, 10)
    field(o, '+Y', 1000, (-442,442,12564,12644), 7, 29, 4, 11)
    field(o, '-Y', 980, (-438,438,12565,12631), 6, 25, 3, 9)
    # Stop the lower tool inside the quarter-turn studs. The upper one
    # passes them on the sill side, outside the floor plate.
    field(o, '-Z', 12643, (-395,395,885,966), 4.5, 30, 3, 10)
    field(o, '+Z', 12658, (-440,440,941,984), 3.5, 18, 3, 9)
    finish(o, ('+Z',12658), ('-X',-500), ('+X',500))


def side_rail(o):
    # The two square cable openings come within 5 of the edge.
    # Break only the longitudinal edges of the channel. Both 49 mm
    # tongues stay square where the pin bore breaks out through X 634.
    blank(o, 2, least=200)
    field(o, '+X', 700, (-234,784,12616,12643), 9, 12, 3, 8)
    # Interrupt the inside channel only at the corner foot screws.
    field(o, '-X', 675, (-143,693,12601,12628), 8, 12, 3, 8)
    for y,Y in [(-234,-180),(730,784)]:
        field(o, '-X', 675, (y,Y,12601,12628), 8, 0, 3, clip=8)
    # A continuous bottom flute outboard of all four vertical holes.
    field(o, '-Z', 12550, (650,685,-235,785), 7, 15, 3, 9)
    # On the underside of the top lip the flute runs outside both
    # square windows, then moves inboard between the foot screws.
    for y,Y in [(-234,-94),(644,784)]:
        field(o, '-Z', 12643, (629,650,y,Y), 5, 9, 2, 6)
    for y,Y in [(10,199),(351,540)]:
        field(o, '-Z', 12643, (654,664,y,Y), 5, 4, 1.5, 6)
    finish(o, ('+Z',12658), ('+Z',12570))


def cross_beam(o):
    # Narrow folded bottom cap. Keep the two screw tongues full thickness.
    blank(o, 1.2)
    split_returns(o)
    # Stay below the three stud drillings at either end. A single channel
    # rises over the wire eyes and the two larger access holes.
    channel = [(-582,12565), (-278,12565), (-263,12580), (-263,12603),
               (-248,12618), (248,12618), (263,12603), (263,12580),
               (278,12565), (582,12565), (582,12612), (343,12612),
               (312,12643), (-312,12643), (-343,12612), (-582,12612)]
    for side,y in [('-Y',200), ('+Y',300)]:
        field(o, side, y, channel, 8, 0, 2.5)
    # Opposed tools on the inner cheeks leave a 10 mm web. Under the
    # seat the groove follows the bottom edge of the row of wire holes.
    for side,y in [('+Y',225), ('-Y',275)]:
        for x,X in [(-580,-308),(308,580)]:
            field(o, side, y, (x,X,12565,12612), 7, 0, 2, clip=12)
        field(o, side, y, (-216,216,12561,12575), 6, 0, 2, clip=5)
        field(o, side, y, (-146,146,12614,12631), 6, 0, 2, clip=6)
    # A shallow stiffening bead projects into the free space below the
    # 3.5 mm cover. Its root stays inside the width of the cover.
    field(o, '-Z', 12550, (-280,280,228,272), 4, 16, 5, 8, raised=True)
    finish(o, ('+Z',12658), ('-Z',12570.5))
    split_returns(o)


def window_sill(o):
    blank(o, 3.5)
    # The screen channel remains square. The inboard rebate parallels
    # it and stops short of the post shoulders.
    field(o, '+Z', 13300, (610,635,-402,852), 9, 11, 3, 13)
    # Keep two full-width saddles over the struts. The central web
    # stops inside X 668 where both panel hooks enter the outer face.
    field(o, '-Z', 13220, (610,659,-188,638), 14, 21, 4, 20)
    field(o, '-Z', 13234, (624,645,-119,569), 7, 9, 2, 10)
    for y,Y,clips in [(-403,-252,(0,0,22,22)), (702,853,(22,22,0,0))]:
        field(o, '-Z', 13220, (611,669,y,Y), 13, 15, 4, 15, clips)
    finish(o, ('-X',600), ('+X',680), ('-Y',-419.5), ('+Y',869.5))


def rear_rail(o):
    hooked_blank(o, -490,-450, 4)
    # The flutes between the pin eyes leave both panel hook sockets
    # backed by a solid wall. Deepen the lower one at midspan.
    field(o, '+Z', 12870, (-544,544,-509,-470), 19, 17, 4, 18)
    field(o, '-Z', 12790, (-544,544,-509,-470), 17, 16, 4, 18, (15,15,0,0))
    field(o, '-Z', 12807, (-462,462,-499,-480), 11, 8, 2.5, 10)
    for hand in (-1,1):
        field(o, '+X' if hand > 0 else '-X', hand*599.5,
              (-484,-460,12848,12862), 7, 6, 2, 7)
    finish(o, ('-Y',-530), ('+Y',-450))


def jamb(o):
    blank(o, 3.5)
    # A recessed handhold down the free edge of the opening. The
    # screw at X 500 leaves 14.5 behind this edge before machining.
    field(o, '-X', 480, (945,970,13024,14376), 5, 11, 2.5, 13)
    field(o, '-X', 485, (952,963,13300,14100), 3, 5, 1.5, 8)
    finish(o, ('-Y',935), ('+Y',980))


def roof_bow(o):
    blank(o, 5.4)
    # Four copies, either cheek can carry a panel. Keep the screw
    # seats square, with short transverse reliefs beside the heads.
    for hand in (-1,1):
        x,X = sorted((hand*608,hand*625))
        field(o, '+Z', 14670, (x,X,-520,-480), 5, 7, 2, 9)
        x,X = sorted((hand*662,hand*671))
        field(o, '+Z', 14670, (x,X,-517,-483), 4, 4, 1, 6)
    finish(o, ('+Y',-470), ('-Y',-530), ('-Z',14650))


def strut(o):
    blank(o, 2)
    # Stop both ribs at the cable eye. Above it 18 - 5 - 6 leaves
    # 7 mm of metal from the horizontal screw to either floor.
    for side,y in [('-Y',-238), ('+Y',-202)]:
        field(o, side, y, (613,629,12679,12865), 6, 7, 2, 6)
        field(o, side, y, (613,629,12905,13205), 6, 7, 2, 6)
    field(o, '+X', 640, (-228,-212,12681,12999), 3.5, 0, 2, clip=6)
    field(o, '+Z', 12668, (647,672,-239,-201), 3.5, 0, 2, clip=7)
    finish(o)


def connector_bracket(o):
    blank(o, 1)
    # Two pressings stand towards the connector, in the clear approach
    # direction. Each back draw starts 9 mm or more inside its front
    # shoulder. The crowns are 6 high over draws only 4.2 deep.
    for y,Y,a,b in [(-201,142,-188,131),(258,650,269,637)]:
        field(o, '+X', 646, (y,Y,13056,13144), 6, 32, 11, 9, raised=True)
        field(o, '-X', 640.5, (a,b,13065,13135), 4.2, 23, 7, 9)
    finish(o)


def stick_rail(o):
    # Break the plate edges only. Keep the round standoffs and their
    # narrow screw seats as turned, and the sliding neck square.
    blank(o, 2, least=50)
    split_returns(o)
    field(o, '-X', 560, (-196,-101,12984,13056), 6, 21, 3, 7, (0,22,22,0))
    field(o, '-X', 560, (405,646,12984,13056), 6, 26, 3, 8, (26,0,0,26))
    finish(o)
    split_returns(o)


r.shape(506, door_sill)
r.shape(508, top_rail)
r.shape(509, lintel)
r.shape(502, corner_post)
r.shape(453, rear_beam)
r.shape(454, front_beam)
r.shape(457, side_rail)
r.shape(458, cross_beam)
r.shape(504, window_sill)
r.shape(505, rear_rail)
r.shape(507, jamb)
r.shape(510, roof_bow)
r.shape(503, strut)
r.shape(521, connector_bracket)
r.shape(581, stick_rail)
r.finish()
