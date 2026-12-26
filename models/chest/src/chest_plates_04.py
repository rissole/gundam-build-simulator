"""Cockpit sandwich panels, deck and control mounts. Robot millimetres."""
import sys
sys.path.insert(0, 'models/chest/src')
from chest import *
from curved import *
import math

r = Run('chest_plates_04')

# Keep the complete backing of the sill and both narrow post covers.
r.plain(553, 'The hooked back of the threshold beds against the door sill.', '-Y')
r.plain(554, 'The corner post and window frame bear on opposite copies.', '-X')
r.plain(555, 'Both the jamb and the corner post need the back of the strip.', '-Y')

# Relieve only the interiors marked "under". The peripheral lands locate
# the panels on the rails and the two plates on the cockpit floor.
r.relieve(473, 556, 558, 772, 781)


def blank(o, edge):
    r.body(o)
    broken(o, edge/1000)
    r.holes(o)


def finish(o):
    # Keep the tangent bends smooth, crease the mouth and foot of every die.
    bm = bmesh.new()
    bm.from_mesh(o.data)
    bm.normal_update()
    for e in bm.edges:
        if e.calc_face_angle(0) > math.radians(17):
            e.smooth = False
    bm.to_mesh(o.data)
    bm.free()
    o.data.update()


def path(line, radius, divisions):
    """Tangent points and their outward normals, including re-entrant bends."""
    def angle(a, b):
        return math.atan2(b[1]-a[1], b[0]-a[0])

    stations = []
    for i, (x, y) in enumerate(line):
        a = angle(line[i-1], line[i])
        b = angle(line[i], line[(i+1) % len(line)])
        sweep = (b-a+math.pi) % (2*math.pi)-math.pi
        if not radius:
            # Mitred corners. Move the vertex along the bisector on inset.
            t = a + sweep/2
            k = 1/math.cos(sweep/2)
            stations.append((x, y, k*math.sin(t), -k*math.cos(t)))
            continue
        rad = math.copysign(radius, sweep)
        run = rad * math.tan(sweep/2)
        cx = x-run*math.cos(a)-rad*math.sin(a)
        cy = y-run*math.sin(a)+rad*math.cos(a)
        n = max(1, math.ceil(abs(sweep)*2*divisions/math.pi-1e-8))
        for j in range(n+1):
            t = a + sweep*j/n
            nx, ny = math.sin(t), -math.cos(t)
            stations.append((cx+rad*nx, cy+rad*ny, nx, ny))
    return stations


def mill(o, side, plane, room, depth, radius, draft, divisions=12, clip=0,
         inlet=False):
    """One closed tool. The given perimeter is at the skin, between sections."""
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
    face = Face(xyz(u,v), xyz(U,v), xyz(U,V), xyz(u,V), inside=xyz(u,v,1))

    def loft(rows, stations):
        verts = []
        for d, offset in rows:
            for x,y,nx,ny in stations:
                point = face.at((x-u-nx*offset)/1000, (y-v-ny*offset)/1000, d/1000)
                verts.append(r.local(o, point))
        n = len(stations)
        faces = [list(reversed(range(n))), list(range(n,2*n))]
        for i in range(n):
            j = (i+1) % n
            faces.append([i, j, n+j, n+i])
        # CCW in YZ, XZ and XY points along +X, -Y and +Z respectively.
        if inward != (-1 if axis == 1 else 1):
            faces = [f[::-1] for f in faces]
        die = bpy.data.meshes.new('panel die')
        die.from_pydata(verts, [], faces)
        die.update()
        return die

    die = loft([(-10, -10*draft/depth), (depth, draft)],
               path(line, radius, divisions))
    if inlet:
        # Core the die before cutting. The full inlet collar survives, including
        # the corners of the 194 x 196 exclusion around the 149 bore.
        circle = []
        for i in range(64):
            a = math.tau*i/64
            x,y = math.cos(a), math.sin(a)
            circle.append((154*x, 14300+154*y, x, y))
        core = loft([(-14, 14), (depth+4, -depth-4)], circle)
        boolean(die, [core], 'DIFFERENCE')
    r.cut(o, die)


def inlet_panel(o):
    blank(o, 1.6)
    # Clipped shoulders run down from the two roof studs. On the cabin side
    # leave a continuous vertical spine carrying the inlet to the rear rail.
    mill(o, '-Y', -550, (-623,623,13697,14617), 7, 58, 9, 21,
         (76,76,182,182), inlet=True)
    for hand in (-1,1):
        cheek = [(64,13721), (460,13721), (541,13802), (541,14442),
                 (419,14564), (150,14564), (150,14195), (64,14095)]
        mill(o, '+Y', -530, [(hand*x,z) for x,z in cheek], 5, 45, 6, 16)
    finish(o)


def rear_panel(o):
    blank(o, 1.6)
    # A deep draw above the hook line and a much shallower kick below it.
    # The skirt narrows towards the bottom corners of the cabin.
    mill(o, '-Y', -550, (-623,623,12884,13549), 6.5, 66, 9, 22,
         (153,153,76,76))
    mill(o, '-Y', -550, (-486,486,12748,12816), 4, 30, 5, 18)
    # Bridge the hooks with the solid belt between these two inner returns.
    mill(o, '+Y', -530, (-534,534,12930,13517), 5.5, 62, 6, 22,
         (0,0,124,124))
    mill(o, '+Y', -530, (-422,422,12720,12754), 4, 15, 4, 14)
    finish(o)


def side_panel(o):
    blank(o, 1.5)
    # A single pressing dips under the opening. Its sill line continues past
    # the two hooks without reaching the fork in the top edge.
    lower = [(-416,12744), (-336,12704), (786,12704), (866,12744),
             (866,13095), (411,13095), (313,12997), (137,12997),
             (39,13095), (-416,13095)]
    mill(o, '+X', 700, lower, 6.5, 43, 8, 15)
    mill(o, '+X', 700, (-484,934,13177,13248), 4, 32, 5, 16)
    # A pair of haunches from the posts up to the ends of the window sill.
    for hand in (-1,1):
        wing = [(52,12742), (496,12742), (593,12839), (593,13169),
                (162,13169), (162,13014), (52,12904)]
        mill(o, '-X', 680, [(225+hand*y,z) for y,z in wing], 5, 42, 6, 15)
    finish(o)


def roof(o):
    blank(o, 1.8)
    # The crown reaches between the stud seats. The narrow return runs
    # parallel to the meeting edge of the two halves.
    crown = [(-395,-513), (395,-513), (461,-447), (532,-447),
             (619,-360), (619,32), (-619,32), (-619,-360),
             (-532,-447), (-461,-447)]
    mill(o, '+Z', 14750, crown, 6, 44, 8, 16)
    mill(o, '+Z', 14750, (-546,546,108,186), 4, 35, 5, 16)
    # Keep the whole transverse bow between the headliner recesses.
    mill(o, '-Z', 14730, (-617,617,-424,-92), 6, 53, 7, 20,
         (122,122,0,0))
    mill(o, '-Z', 14730, (-549,549,54,177), 5, 51, 6, 16)
    finish(o)


def window_header(o):
    blank(o, 1.7)
    # The centre stud stands on a broad saddle. Taper the ends of the two
    # flutes towards it, keeping the bottom edge straight over the glazing.
    for hand in (-1,1):
        wing = [(35,14492), (686,14492), (734,14540), (734,14707),
                (92,14707), (35,14650)]
        mill(o, '+X', 700, [(225+hand*y,z) for y,z in wing], 7, 42, 9, 26)
    # A single long return in the air gap between the bow and the roof.
    mill(o, '-X', 680, (-498,948,14682,14718), 5, 16, 5, 16)
    # Relieve the centre of the CH-508 bed to leave two stiff bearing ribs.
    # Start above both corner posts and bridge the stud with 80 of full web.
    for y,Y in [(-506,185), (265,956)]:
        mill(o, '-X', 680, (y,Y,14564,14614), 3.5, 21, 4, 11)
    finish(o)


def door_header(o):
    blank(o, 1.6)
    # The apron extends down between the two slots. Keep both upper studs
    # on the full-height pillars between the apron and the end swages.
    apron = [(-484,14544), (-266,14544), (-266,14454), (266,14454),
             (266,14544), (484,14544), (484,14697), (-484,14697)]
    mill(o, '+Y', 1000, apron, 7, 36, 9, 18)
    for hand in (-1,1):
        end = [(558,14434), (642,14434), (642,14694),
               (600,14694), (558,14652)]
        mill(o, '+Y', 1000, [(hand*x,z) for x,z in end], 5, 23, 6, 17)
    # Shallow transverse stiffener within the head of the apron.
    mill(o, '+Y', 993, (-405,405,14608,14657), 3, 22, 3, 15)
    # The lintel bears on continuous ribs above and below the relief.
    # Return it past each stud on the jamb side, clear of the roof bow.
    mill(o, '-Y', 980, (-481,481,14531,14619), 3, 23, 3, 8)
    for x in (-567,567):
        mill(o, '-Y', 980, (x-19,x+19,14526,14619), 3, 0, 3, clip=11)
    finish(o)


def threshold(o):
    blank(o, 1.5)
    # Follow both slot returns in the same draw as the centre step.
    skirt = [(-636,12730), (636,12730), (636,12947),
             (418,12947), (418,12864), (302,12864), (302,12947),
             (-302,12947), (-302,12864), (-418,12864), (-418,12947),
             (-636,12947)]
    mill(o, '+Y', 1000, skirt, 7, 32, 9, 19)
    # One deeper kick groove runs past both hook positions.
    mill(o, '+Y', 993, (-558,558,12771,12826), 3.5, 24, 4, 20)
    finish(o)


def corner_strip(o):
    blank(o, 1.4)
    # Both channels run out at the stud, leaving the tongue root solid.
    mill(o, '+X', 700, (-522,-428,13336,13874), 6, 23, 7, 18,
         (33,33,0,0))
    mill(o, '+X', 700, (-522,-428,13931,14414), 6, 23, 7, 18,
         (0,0,33,33))
    finish(o)


def jamb_strip(o):
    blank(o, 1.5)
    # Pull both edges in alongside the key and rails. The narrow section
    # stays between X 562 and 593 through the whole sweep of the rail.
    toe = [(511,13033), (649,13033), (649,13248), (593,13304),
           (593,13681), (562,13681), (562,13304), (511,13253)]
    head = [(562,13723), (593,13723), (593,13998), (649,14054),
            (649,14365), (511,14365), (511,14049), (562,13998)]
    for line in (toe,head):
        mill(o, '+Y', 1000, line, 6, 14, 6, 14)
    finish(o)


# Deck. Opposed cuts take at most 5.8 from the 12 mm stock. The upright
# treads land either side of the rails, outside the pedal base and its screws.
def rear_floor(o):
    blank(o, 1.4)
    mill(o, '+Z', 12670, (-528,528,-402,-344), 2.8, 26, 3, 12)
    mill(o, '+Z', 12670, (-62,62,-262,188), 2.8, 49, 3, 15)
    for hand in (-1,1):
        x = hand*353
        mill(o, '+Z', 12670, (x-48,x+48,-208,150), 2.8, 32, 3, 14,
             (28,28,0,0))
        # Keep a deep centre rib running from the rear beam to the cross beam.
        field = [(45,-217), (459,-217), (548,-128), (548,153),
                 (106,153), (45,92)]
        mill(o, '-Z', 12658, [(hand*u,v) for u,v in field], 3, 41, 3, 19)
    finish(o)


def middle_floor(o):
    # The pedal socket leaves just 2 mm at the hatch. Break only the four
    # outside arrises on each face, keeping the whole aperture square.
    r.body(o)
    bm = bmesh.new()
    bm.from_mesh(o.data)
    corners = [r.local(o, p) for p in [(-.580,.225,12.658), (.580,.600,12.670)]]
    perimeter = []
    for e in bm.edges:
        a,b = (v.co for v in e.verts)
        if abs(a.z-b.z) > 1e-6:
            continue
        if any(abs(a[i]-p[i]) < 1e-6 and abs(b[i]-p[i]) < 1e-6
               for i in (0,1) for p in corners):
            perimeter.append(e)
    bmesh.ops.bevel(bm, geom=perimeter, offset=.0013, segments=1, affect='EDGES')
    bm.to_mesh(o.data)
    bm.free()
    o.data.update()
    r.holes(o)
    for hand in (-1,1):
        # A single tread turns in towards the lid between the ends of the
        # floor rail and the pedal base. Keep both ends of the hatch framed.
        step = [(323,286), (542,286), (542,549), (323,549),
                (323,490), (234,490), (234,336), (323,336)]
        mill(o, '+Z', 12670, [(hand*x,y) for x,y in step], 2.8, 19, 3, 13)
        web = [(239,327), (485,327), (548,390), (548,507), (239,507)]
        mill(o, '-Z', 12658, [(hand*x,y) for x,y in web], 3, 34, 3, 17)
    finish(o)


def front_floor(o):
    blank(o, 1.5)
    for hand in (-1,1):
        # The outside tread starts back from the corner foot. Both pairs
        # leave the width of the pedal carrier between them.
        x = hand*354
        mill(o, '+Z', 12670, (x-40,x+40,663,864), 2.8, 34, 3, 14)
        x = hand*504
        mill(o, '+Z', 12670, (x-39,x+39,689,849), 2.8, 25, 3, 14,
             (0,0,24,24))
    mill(o, '+Z', 12670, (-370,370,882,902), 2.8, 9, 2, 10)
    # Keep a broad bearing rib under the pedal pivot screws at Y 725.
    # The forward relief stops inside both rows of buffer fixings.
    mill(o, '+Z', 12670, (-251,251,644,697), 2.8, 21, 3, 6)
    mill(o, '+Z', 12670, (-180,180,770,824), 2.8, 16, 3, 6)
    # One transverse channel between the two beam beds. 6.2 remains
    # wherever the reliefs above cross it.
    mill(o, '-Z', 12658, (-546,546,662,782), 3, 42, 3, 20,
         (45,45,0,0))
    finish(o)


def trim(o, axis, lo, hi, u, v, du, dv):
    # Run the diagonal well through both edges of the blank.
    line = [(u-du,v-dv), (u+2*du,v-dv), (u-du,v+2*dv)]
    r.cut(o, r.solid('prism', [(x/1000,y/1000) for x,y in turned(line)],
                     axis, (lo-10)/1000, (hi+10)/1000, on=o))


def hatch(o):
    r.body(o)
    for h in (-1,1):
        for y,run in [(317,6), (523,-6)]:
            trim(o, 'z', 12658.5,12670, h*198,y, -6*h,run)
    broken(o, .0013)
    r.holes(o)
    # A low central tread flanked by two full latch pads. The shorter
    # underside draw stays inside the seal and leaves 6.2 through the lid.
    mill(o, '+Z', 12670, (-137,137,357,483), 2.65, 33, 3, 16,
         (42,42,0,0))
    mill(o, '-Z', 12658.5, (-125,125,348,492), 2.65, 41, 3, 15)
    finish(o)


def stick_plate(o):
    r.body(o)
    for hand,y in [(1,-85), (-1,385)]:
        trim(o, 'x', 552,560, y,12979, hand*6,6)
        trim(o, 'x', 552,560, y,13045, hand*6,-6)
    r.holes(o)
    # Follow the neck in between the two high screws. The counterbores
    # remain on solid pads, with a minimum of 7 mm between opposing floors.
    neck = [(103,12994), (197,12994), (197,13085), (175,13107),
            (175,13137), (125,13137), (125,13107), (103,13085)]
    mill(o, '-X', 546, neck, 3.8, 12, 1.5, 6)
    mill(o, '+X', 560, (124,176,13087,13137), 3.2, 12, 1.5, 6)
    # Relieve the thick root between the two screw pairs so the plate
    # bears on the clamping pads and the keyhole wings of the stick rail.
    mill(o, '+X', 560, (105,185,13020,13057), 3, 0, 2, clip=10)
    # Only 8 thick behind the keyholes. A shallow skim on the free side
    # leaves the sliding rail face and both 3.5 mm returns untouched.
    for y in (12,288):
        mill(o, '-X', 552, (y-36,y+36,12991,13032), 1.75, 0, 1.2, clip=10)
    finish(o)


def pedal_plate(o):
    r.body(o)
    for h in (-1,1):
        for y,run in [(520,9), (865,-9)]:
            trim(o, 'z', 12670,12680, h*285,y, -9*h,run)
    r.holes(o)
    # Keep the seat on 472 and the four thin pin ears square. The ribs
    # run from their roots to the buffer seats.
    mill(o, '+Z', 12680, (-132,132,559,670), 3.2, 0, 2, 6,
         (34,34,0,0))
    for h in (-1,1):
        wing = [(181,609), (237,609), (261,633), (261,730),
                (206,730), (181,705)]
        mill(o, '+Z', 12680, [(h*x,y) for x,y in wing], 3.2, 0, 2)
    mill(o, '+Z', 12680, (-164,164,824,851), 3.2, 0, 2, clip=10)
    # Two transverse reliefs in the CH-473 bed leave a full-width rib
    # under the pivot screws. Stagger the cuts on the two faces of the
    # 10 mm stock so each recess has its own 6.8 mm or thicker backing.
    mill(o, '-Z', 12670, (-170,170,674,706), 2.8, 0, 2, clip=(0,0,10,10))
    mill(o, '-Z', 12670, (-154,154,771,801), 2.8, 0, 2, clip=(10,10,0,0))
    finish(o)


r.shape(557, inlet_panel)
r.shape(552, rear_panel)
r.shape(551, side_panel)
r.shape(559, roof)
r.shape(556, window_header)
r.shape(558, door_header)
r.shape(553, threshold)
r.shape(554, corner_strip)
r.shape(555, jamb_strip)
r.shape(471, rear_floor)
r.shape(472, middle_floor)
r.shape(473, front_floor)
r.shape(476, hatch)
r.shape(772, stick_plate)
r.shape(781, pedal_plate)
r.finish()
