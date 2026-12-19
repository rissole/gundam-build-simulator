"""Build the orientation room in workshop metres. Run with Blender 5.2."""
import json
from math import asin, atan2, cos, degrees, sin, pi, tau, radians
from pathlib import Path

import bpy
from mathutils import Vector, Matrix

HERE = Path(__file__).resolve().parent
ASSETS = HERE.parents[1] / "game/workshop/assets"
H = 5.04
PLACEMENTS = json.loads((HERE/"placement-changes.json").read_text())
SEAT = (-14.434, 6.52, 5.8)
PIVOT = (-14.5, 5.92, 5.65)
PIN = (-14.64, 6.14, 5.10)
MODULE = .026
DRIVE, IDLER = 12, 14
R, IR = MODULE*DRIVE/2, MODULE*IDLER/2
Z2 = SEAT[2] - R - IR
Z1 = Z2 - 2*IR
PITCH = pi*MODULE
ZERO = (0, 0, 0)
SIGNS = (-1, 1)


def cog_sources():
    # In LegSourceGeometry the cross section of an X tube is (-Y, Z).
    def tube(x0, x1, inner, outer, **extra):
        return dict(shape="ring_plate" if "holes" in extra else "tube",
                    center=[round((x0+x1)/2, 7), 0, 0], axis="x",
                    length=round(x1-x0, 7), inner=inner, outer=outer, **extra)

    def box(center, size):
        return dict(shape="box", center=[round(a, 8) for a in center], size=size)

    def source(family, primitives, at=ZERO, rot=ZERO):
        return dict(family=family, position=at, rotation_degrees=rot, primitives=primitives)

    holes = [[s*.096, 0, .007] for s in SIGNS]
    # Open the top of each bore for the appropriate key. Surround the cut
    # with a continuous sleeve. The rear socket stops short of the cell.
    hub = [
        tube(0, .014, .044, .119, holes=holes),
        tube(.014, .15, .044, .072),
        tube(0, .148, .035, .044, start_degrees=194, end_degrees=526),
        tube(.148, .150, 0, .044),
        tube(.150, .186, .049, .072),
        tube(.186, .19, .049, .068),
        box([.077, .075, 0], [.124, .016, .024]),
    ]
    root = .135
    ring = [
        tube(0, .018, .086, root, holes=holes),
        tube(.018, .052, .086, root),
        tube(0, .052, .074, .086, start_degrees=191, end_degrees=529),
    ]
    # Preserve the original 34 mm tooth chord at the pitch circle.
    half_angle = degrees(asin(.017 / R))
    for i in range(DRIVE):
        angle = 360 * i / DRIVE
        ring.append(tube(.001, .051, root, .173,
                         start_degrees=angle-half_angle, end_degrees=angle+half_angle))

    # H-12030__001 in foot-fa01.glb is centred, shank along -Y.
    # Supply a primitive fallback with the same local bounds and seat.
    bolt = [dict(tube(0, .012, 0, .009), axis="y", center=[0, .015, 0]),
            dict(tube(0, .03, 0, .006), axis="y", center=[0, -.006, 0])]
    sources = {
        "OR-100__001": source("OR-100", hub),
        "OR-110__001": source("OR-110", ring, (.014, 0, 0)),
        "H-12030__OR1": source("H-12030", bolt, (.009, .096, 0), (0, 0, 90)),
        "H-12030__OR2": source("H-12030", bolt, (.009, -.096, 0), (0, 0, 90)),
        "OR-120__001": source("OR-120", [tube(-.021, .019, 0, .047),
                                         tube(.019, .021, 0, .043)], (.171, 0, 0)),
    }
    (ASSETS/"orientation-cog-sources.json").write_text(json.dumps(sources, indent=2)+"\n")


def finish(name, rgb, metal=0, rough=.45, glow=0, alpha=1):
    mat = bpy.data.materials.new(name)
    rgba = tuple((int(rgb[i:i+2], 16)/255)**2.2 for i in (0, 2, 4)) + (alpha,)
    mat.diffuse_color = rgba
    mat.metallic, mat.roughness = metal, rough
    shader = mat.node_tree.nodes.get("Principled BSDF")
    for key, val in (("Base Color", rgba), ("Metallic", metal), ("Roughness", rough),
                     ("Emission Color", rgba), ("Emission Strength", glow), ("Alpha", alpha)):
        shader.inputs[key].default_value = val
    if alpha < 1:
        mat.surface_render_method = 'BLENDED'
    else:
        mat.use_backface_culling = True
    return mat


bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.unit_settings.system = 'METRIC'
scene.view_settings.view_transform = 'AgX'
steel = finish("Slate enamel", "586a80", .24)
trim = finish("Blue grey satin", "748698", .27, .38)
iron = finish("Gunmetal", "414f60", .35)
dark = finish("Graphite", "252c35", .14)
silver = finish("Turned steel", "c1cbd2", .65, .29)
yellow = finish("Safety yellow", "f6ad22", .06, .36)
red = finish("Vermilion grip", "cf332e", .05, .34)
wall = finish("Porcelain", "e5e3dc")
floor = finish("Polished composite", "cecfce", .09, .26)
joint = finish("Panel joint", "93979c")
white = finish("Cold white strip", "eefaff", glow=3)
dim = finish("Unstable strip", "deedff", glow=.65)
lens = finish("Door signal", "ff271c", rough=.23, glow=1.5)
glass = finish("Inspection glass", "bde5fb", .1, .14, alpha=.095)
paper = finish("Paper", "f4efdf", rough=.75)
edges = finish("Folios", "d8ccba", rough=.8)
cloth = finish("Cloth", "4b5e74", rough=.72)
ink = finish("Blind stamp", "232f3e", rough=.62)


def xyz(p):
    return (p[0], -p[2], p[1])


def outline(w, h, cut=0):
    x, y = w/2, h/2
    if not cut:
        return [(-x,-y), (x,-y), (x,y), (-x,y)]
    return [(-x+cut,-y), (x-cut,-y), (x,-y+cut), (x,y-cut),
            (x-cut,y), (-x+cut,y), (-x,y-cut), (-x,-y+cut)]


def circle(r, n):
    return [(r*cos(tau*i/n), r*sin(tau*i/n)) for i in range(n)]


def section(at, axis, points):
    # Cyclic coordinates keep outlines counterclockwise along the extrusion.
    return [Vector(at)+Vector((0,u,v)[-axis:]+(0,u,v)[:-axis]) for u,v in points]


class Part:
    """Accumulate islands in game space, then bake relative to the named pivot."""
    def __init__(self):
        self.verts, self.faces, self.slots, self.mats = [], [], [], []
        self.transform = Matrix.Identity(4)

    def loft(self, mat, loops, closed=False, caps=True):
        if mat not in self.mats:
            self.mats.append(mat)
        start = len(self.faces)
        rings = []
        for loop in loops:
            rings.append(list(range(len(self.verts), len(self.verts)+len(loop))))
            self.verts.extend(self.transform @ Vector(v) for v in loop)
        if closed:
            rings.append(rings[0])
        elif caps:
            self.faces.extend([rings[0][::-1], rings[-1]])
        for a,b in zip(rings, rings[1:]):
            for i in range(len(a)):
                self.faces.append((a[i-1], a[i], b[i], b[i-1]))
        self.slots.extend([self.mats.index(mat)]*(len(self.faces)-start))

    def box(self, mat, at, size, bevel=0, axis=1, cut=0):
        w,h,d = size[(axis+1)%3],size[(axis+2)%3],size[axis]/2
        layers = [(-d,0),(d,0)]
        if bevel:
            layers = [(-d,bevel),(-d+bevel,0),(d-bevel,0),(d,bevel)]
        loops = []
        for offset, shrink in layers:
            p = list(at)
            p[axis] += offset
            loops.append(section(p, axis, outline(w-2*shrink,h-2*shrink,cut)))
        self.loft(mat, loops)

    def bounds(self, mat, x0,x1,y0,y1,z0,z1):
        self.box(mat, ((x0+x1)/2,(y0+y1)/2,(z0+z1)/2), (x1-x0,y1-y0,z1-z0))

    def turn(self, mat, at, axis, profile, n=24, closed=False):
        loops = []
        for offset,r in profile:
            p = list(at)
            p[axis] += offset
            loops.append(section(p, axis, circle(r,n)))
        self.loft(mat, loops, closed)

    def pin(self, mat, at, axis, r, length, n=16):
        self.turn(mat, at, axis, [(-length/2,r),(length/2,r)], n)

    def span(self, mat, a, b, profile):
        direction = (Vector(b)-Vector(a)).normalized()
        u = direction.orthogonal().normalized()
        v = direction.cross(u)
        self.loft(mat, [[Vector(p)+u*x+v*y for x,y in profile] for p in (a,b)])

    def emit(self, name, at=ZERO, outward=False):
        mesh = None
        if self.verts:
            mesh = bpy.data.meshes.new(name)
            sign = -1 if outward else 1
            points = [((x-at[0])*sign, (at[2]-z)*sign, y-at[1]) for x,y,z in self.verts]
            mesh.from_pydata(points, [], self.faces)
            for mat in self.mats:
                mesh.materials.append(mat)
            mesh.polygons.foreach_set("material_index", self.slots)
            mesh.update()
            assert not mesh.validate(), name
        obj = bpy.data.objects.new(name, mesh)
        group.objects.link(obj)
        obj.location = xyz(at)
        if outward:
            obj.rotation_euler.z = pi
        if not mesh:
            obj.empty_display_size = .07
        return obj


def numeral(p, mat, at, axis, height):
    # Two stencil rings, no font or text object dependency.
    for s in SIGNS:
        center = list(at)
        center[(axis+1)%3] += s*.337*height
        loops = []
        for depth, w,h,c in [(-.002,.57,1,.13), (.002,.57,1,.13),
                             (.002,.275,.71,.055), (-.002,.275,.71,.055)]:
            loc = center.copy()
            loc[axis] += depth*height
            loops.append(section(loc,axis,outline(w*height,h*height,c*height)))
        p.loft(mat, loops, closed=True)


def services():
    p = Part()
    duct = finish("Galvanised trunk", "94a3aa", .22)
    band = finish("Petrol blue paint", "487e88", .08)
    cover = finish("Service enamel", "c0c9c7", .12)
    # A continuous supply duct and two smaller returns under each edge beam.
    for s in SIGNS:
        z = 3.2+s*2.70
        p.box(duct,(-25.15,9.178,z),(21.98,.254,.458),axis=0,cut=.048)
        for dz,r,mat in ((.093,.051,band),(-.082,.037,trim)):
            p.pin(mat,(-25.15,8.96,z+dz),0,r,21.98,12)
        for i in range(10):
            x = -35.05+2.2*i
            p.box(iron,(x,9.178,z),(.056,.28,.477),.004,0,.048)
            p.box(trim,(x,9.015,z+s*.202),(.084,.532,.04))
            p.box(trim,(x,8.882,z),(.084,.035,.428),.006)
            for dz,r in ((.093,.064),(-.082,.05)):
                p.pin(silver,(x,8.96,z+dz),0,r,.074,12)
        for x in (-30.65,-21.85,-17.45):
            p.box(iron,(x+1.1,9.178,z-s*.231),(1.12,.148,.016))
            for j in range(15):
                p.box(trim,(x+.596+j*.072,9.178,z-s*.244),(.024,.131,.014))
        # Painted lanes with short white witness marks at the work area.
        for a,b in [(-28.31,-24.45),(-24.25,-18.15),(-17.95,-14.25)]:
            p.box(band,((a+b)/2,H+.001,3.2+s*1.49),(b-a,.002,.073))
        p.box(band,(-28.35,H+.001,3.2+s*1.276),(.073,.002,.50))
        for x in (-24.35,-18.05):
            p.box(paper,(x,H+.001,3.2+s*1.49),(.14,.002,.073))
            p.box(band,(x,H+.001,3.2+s*1.80),(.073,.002,.49))
    # Flush filter doors. Keep the bench work spheres and stock fronts clear.
    for x,s in ((-30.15,-1),(-18.15,1),(-26.15,1)):
        z = 3.2+3*s
        p.box(trim,(x,6.18,z-s*.007),(1.46,1.29,.014),axis=2,cut=.048)
        p.box(cover,(x,6.18,z-s*.018),(1.438,1.268,.012),.004,2,.042)
        p.box(iron,(x,6.02,z-s*.026),(1.21,.55,.008),axis=2,cut=.02)
        for j in range(8):
            p.box(duct,(x,5.782+j*.068,z-s*.036),(1.19,.039,.02),.004,2)
        for a in SIGNS:
            p.box(steel,(x+a*.54,6.64,z-s*.027),(.136,.035,.012))
            for b in SIGNS:
                p.pin(iron,(x+a*.663,6.18+b*.57,z-s*.026),2,.014,.009,8)
        p.box(band,(x,6.645,z-s*.025),(.29,.076,.005))
    p.emit("Services")


def bulkhead_surround():
    p = Part()
    # Full-width end wall. A passive cooling grille balances the lock case.
    for t in SIGNS:
        z = 3.2+t*2.225
        p.box(iron,(-14.162,7.29,z),(.024,4.5,1.45))
        for y,h in ((5.364,.618),(8.255,2.49)):
            p.box(steel,(-14.188,y,z),(.045,h,1.39),.008,0,.055)
        p.box(dark,(-14.181,6.34,z),(.026,1.324,1.391),axis=0,cut=.044)
        p.box(trim,(-14.22,8.02,3.2+t*1.665),(.088,1.94,.28),.015,0,.06)
        p.box(dark,(-14.269,8.02,3.2+t*1.665),(.02,1.66,.142),axis=0,cut=.036)
        p.box(white,(-14.284,8.02,3.2+t*1.665),(.014,1.56,.079))
        for i in range(7):
            p.box(iron,(-14.219,7.4+.094*i,3.2+t*2.38),(.026,.049,.68))
        for y in (5.36,8.95):
            for a in SIGNS:
                p.pin(silver,(-14.216,y,z+a*.55),0,.031,.015,8)
    p.box(steel,(-14.239,6.34,.975),(.13,1.30,1.35),.016,0,.046)
    p.box(dark,(-14.31,6.34,.975),(.024,1.05,1.11),axis=0,cut=.039)
    for j in range(11):
        p.box(iron,(-14.33,5.89+.09*j,.975),(.036,.045,1.07),.005,0)
    p.box(iron,(-14.165,9.231,3.2),(.03,.615,3.1))
    p.emit("Portal")


def annex():
    services()
    bulkhead_surround()
    p, lights, flicker = Part(), Part(), Part()
    p.bounds(joint,-36.25,-14.15,4.89,5.015,.1,6.3)
    p.bounds(iron,-36.25,-14.15,9.54,9.69,.1,6.3)
    # Cold transverse lights between the two edge beams.
    for i in range(10):
        x = -35.05+2.2*i
        p.box(steel,(x,9.48,3.2),(.12,.12,6))
        p.box(dark,(x,9.398,3.2),(.245,.044,3.38),.007)
        strip = flicker if i == 3 else lights
        strip.box(dim if strip is flicker else white,(x,9.369,3.2),(.202,.014,3.22))
        for j in range(3):
            p.box(floor,(x,5.0275,1.2+2*j),(2.197,.025,1.997))
    rack_x = PLACEMENTS["rack"]["x"]
    for s in SIGNS:
        z = 3.2+s*3
        p.box(joint,(-25.15,7.29,z+s*.067),(22,4.5,.09))
        p.box(steel,(-25.15,9.433,z-s*.071),(22,.214,.142),.009)
        p.box(trim,(-25.15,9.326,z-s*.074),(22,.021,.18))
        for i in range(11):
            for y,h in [(6.645,3.21),(8.895,1.29)]:
                p.box(wall,(-35.15+2*i,y,z+s*.011),(1.994,h-.006,.022))
        for a,b in ([(-36.15,rack_x-.81),(rack_x+.81,-14.15)] if s>0 else [(-36.15,-14.15)]):
            p.box(trim,((a+b)/2,5.141,z-s*.016),(b-a,.202,.032),.004)
    p.bounds(joint,-36.27,-36.172,H,9.54,.2,6.2)
    for z in (1.2,3.2,5.2):
        for y,h in [(6.645,3.21),(8.895,1.29)]:
            p.box(wall,(-36.161,y,z),(.022,h-.006,1.994))
    p.box(trim,(-36.134,5.141,3.2),(.032,.202,6))
    # The lift pocket occupies the middle of the 300 mm wall.
    for a,b in [(.2,1.7),(4.7,6.2)]:
        p.bounds(wall,-14.15,-14.105,H,9.54,a,b)
    p.bounds(wall,-14.15,-14.105,8.54,9.54,1.7,4.7)
    p.emit("Shell")
    lights.emit("Lights")
    flicker.emit("FlickerStrip",(-28.45,9.369,3.2))
    p = Part()
    p.transform = Matrix.Translation((-31.15,7.14,6.197))
    numeral(p,steel,ZERO,2,1.27)
    p.emit("Numeral",(-31.15,7.14,6.197))


def door():
    frame, leaf, lamp = Part(), Part(), Part()
    leaf.box(steel,(-14,6.79,3.2),(.094,3.50,3))
    for s in SIGNS:
        # Faces either side share the same moving slab and signal circuit.
        x = -14+s*.15
        for t in SIGNS:
            width = .046 if t>0 and s<0 else .148
            frame.box(iron,(x+s*.008,6.79,3.2+t*(1.5+width/2)),(.052,3.5,width),.006,0)
            frame.box(dark,(-14+s*.095,6.79,3.2+t*1.514),(.095,3.5,.028))
        frame.box(steel,(x+s*.012,8.732,3.2),(.064,.384,3.30),.009,0)
        frame.box(dark,(-14+s*.104,8.565,3.2),(.044,.05,3))
        frame.pin(dark,(x+s*.06,8.73,3.2),0,.146,.06,32)
        frame.pin(trim,(x+s*.093,8.73,3.2),0,.125,.02,32)
        lamp.turn(lens,(x+s*.105,8.73,3.2),0,
                  sorted([(-s*.004,.111),(s*.019,.106),(s*.039,.084),(s*.049,.052)]),32)
        # One rigid pressure plate, a recessed circular boss and four radial dogs.
        # The outermost face stays at 80 mm from the lift centre plane.
        leaf.box(iron,(-14+s*.051,6.79,3.2),(.008,3.41,2.93),axis=0,cut=.45)
        leaf.box(trim,(-14+s*.06,6.79,3.2),(.012,3.25,2.77),.004,0,.45)
        leaf.box(steel,(-14+s*.068,6.79,3.2),(.008,3.02,2.54),axis=0,cut=.39)
        for mat,r,offset in [(dark,.685,.073),(silver,.598,.075),(iron,.536,.077),(trim,.29,.079)]:
            leaf.pin(mat,(-14+s*offset,6.79,3.2),0,r,.002,48)
        for t in SIGNS:
            for u in SIGNS:
                leaf.transform = (Matrix.Translation((-14+s*.072,6.79+t*.84,3.2+u*.715))
                                  @ Matrix.Rotation(atan2(u*.65,t*.76),4,'X'))
                leaf.box(iron,ZERO,(.012,1.085,.117),.003,0,.022)
                leaf.transform = Matrix.Identity(4)
                leaf.pin(silver,(-14+s*.078,6.79+t*1.22,3.2+u*1.04),0,.049,.004,8)
            leaf.box(iron,(-14+s*.06,6.79,3.2+t*1.46),(.022,2.5,.078))
    frame.bounds(iron,-14.15,-13.85,5.01,H,1.7,4.7)
    frame.emit("Frame")
    leaf.emit("Leaf",(-14,6.79,3.2))
    lamp.emit("Lamp",(-14,8.73,3.2))


def idler(name, z, phase):
    p = Part()
    center = (-14.438,6.52,z)
    # Outline in the YZ plane with short flats on the crest and root.
    profile = []
    for i in range(IDLER):
        for a,r in [(-.5,IR-.022),(-.215,IR-.022),(-.142,IR+.013),
                    (-.10,IR+.017),(.10,IR+.017),(.142,IR+.013),(.215,IR-.022)]:
            t = pi/2+tau*(i+phase+a)/IDLER
            profile.append((r*cos(t),r*sin(t)))
    p.loft(trim,[section((x,6.52,z),0,profile) for x in (-14.47,-14.406)])
    p.pin(iron,(-14.471,6.52,z),0,.116,.002,32)
    p.turn(steel,center,0,[(-.036,.072),(-.034,.078),(-.033,.078)],24)
    p.turn(silver,center,0,[(-.037,.048),(-.036,.054),(-.035,.054)],24)
    p.pin(iron,(-14.376,6.52,z),0,.063,.06)
    p.emit(name,center,True)


def lock():
    p = Part()
    p.box(iron,(-14.248,6.34,5.425),(.196,1.30,1.35),.012,0,.046)
    p.box(dark,(-14.35,6.55,5.425),(.008,.73,1.236),axis=0,cut=.046)
    # One continuous bevel around the case and its inset inspection window.
    loops = []
    for x,y,h,w,c in [(-14.342,6.34,1.3,1.35,.046),(-14.465,6.34,1.3,1.35,.046),
                      (-14.472,6.34,1.27,1.32,.046),(-14.48,6.55,.698,1.21,.06),
                      (-14.468,6.55,.674,1.186,.055),(-14.342,6.55,.674,1.186,.055)]:
        loops.append(section((x,y,5.425),0,outline(h,w,c)[::-1]))
    p.loft(steel,loops,closed=True)
    for y in (5.756,6.927):
        for z in (4.815,6.035):
            p.pin(dark,(-14.473,y,z),0,.037,.006)
            p.pin(silver,(-14.478,y,z),0,.031,.004,6)
    # Rear thrust pad, clear of both bolt heads during rotation.
    p.pin(iron,(-14.376,6.52,5.8),0,.159,.044,32)
    p.pin(dark,(-14.406,6.52,5.8),0,.136,.016,32)
    p.pin(trim,(-14.424,6.52,5.8),0,.072,.020,24)
    housing = p

    # A real circular port in one thin pane. Project rays from the port to
    # the four sides of the inspection opening, including each corner.
    corners = [(y-6.52,z-5.8) for y in (6.207,6.893) for z in (4.827,6.023)]
    angles = sorted([tau*i/48 for i in range(48)]+[atan2(z,y)%tau for y,z in corners])
    inner, outer = [], []
    for angle in angles:
        u,v = cos(angle),sin(angle)
        r = min((.373 if u>0 else -.313)/u if abs(u)>1e-6 else 10,
                (.223 if v>0 else -.973)/v if abs(v)>1e-6 else 10)
        inner.append((.19*u,.19*v))
        outer.append((r*u,r*v))
    p = Part()
    p.loft(glass,[section((-14.477,6.52,5.8),0,path) for path in (inner,outer)],caps=False)
    p.emit("Glass",(-14.477,6.52,5.8))

    p = Part()
    z = Z1-IR
    p.box(trim,(-14.438,6.526,z-.042),(.054,.912,.04))
    for i in range(-5,7):
        p.box(silver,(-14.438,6.52+(i-.5)*PITCH,z-.004),(.052,.031,.042))
    p.emit("Rack",(-14.438,6.52,z))
    idler("Idler1",Z1,0)
    idler("Idler2",Z2,.5)

    p = Part()
    p.turn(silver,SEAT,0,[(-.146,.028),(-.141,.033),(0,.033)],24)
    p.box(silver,(-14.506,6.555,5.8),(.117,.011,.013),.001)
    p.emit("Shaft",SEAT,True)
    Part().emit("CogSeat",SEAT,True)

    p = housing
    p.box(iron,(-14.475,6.14,5.1),(.006,.135,.198),.002,0,.018)
    for z in (5.031,5.169):
        p.pin(silver,(-14.479,6.14,z),0,.012,.002,6)
    for s in SIGNS:
        p.box(iron,(-14.476,5.92,5.65+s*.072),(.008,.116,.032),.003,2,.002)
        p.pin(silver,(-14.463,5.92,5.65+s*.072),2,.017,.04)
    p.emit("Housing",(-14.315,6.34,5.425))

    p = Part()
    p.pin(silver,(-14.534,6.14,5.1),0,.023,.134)
    p.turn(red,PIN,0,[(.0,.012),(.008,.024),(.02,.032),(.032,.034),
                      (.044,.032),(.056,.024),(.064,.012)],16)
    p.emit("Pin",PIN,True)
    Part().emit("PinAxis",PIN,True)

    p = Part()
    p.pin(steel,PIVOT,2,.046,.111)
    p.pin(silver,PIVOT,2,.024,.165)
    p.span(silver,PIVOT,(-14.78,5.88,5.65),outline(.046,.092,.006))
    p.turn(red,(-14.78,5.88,5.65),2,[(-.156,.039),(-.15,.045),(.15,.045),(.156,.039)],20)
    for s in SIGNS:
        p.pin(iron,(-14.78,5.88,5.65+s*.157),2,.028,.004)
    p.emit("Lever",PIVOT)
    Part().emit("LeverPivot",PIVOT)


def props():
    p = Part()
    x,z = PLACEMENTS["lectern"]["x"],PLACEMENTS["lectern"]["z"]
    p.box(steel,(x,H+.019,z),(.48,.038,.48),.004,1,.022)
    p.box(steel,(x,5.538,z),(.146,.94,.174),axis=1,cut=.015)
    p.box(trim,(x-.073,5.538,z),(.012,.78,.105),.003,0,.015)
    p.box(iron,(x,5.117,z),(.184,.08,.214),.005,1,.024)
    p.box(iron,(x,5.936,z),(.25,.089,.32),.008,1,.024)
    for a in SIGNS:
        for b in SIGNS:
            p.pin(silver,(x+a*.19,H+.043,z+b*.19),1,.015,.01,6)
    tilt = radians(18)
    rest = (x,6.14-.316*sin(tilt),z)
    slope = Matrix.Translation(rest) @ Matrix.Rotation(-pi/2,4,'Y') @ Matrix.Rotation(tilt,4,'X')
    p.transform = slope
    p.box(steel,(0,-.021,0),(.55,.042,.64),.004)
    for s in SIGNS:
        p.box(trim,(s*.269,.014,.092),(.012,.036,.438),.002)
    p.box(trim,(0,.014,.31),(.526,.028,.018),.002)
    p.box(trim,(0,-.016,.321),(.526,.036,.008))
    p.box(iron,(0,.003,-.028),(.455,.006,.465),axis=1,cut=.024)
    p.emit("Lectern",(x,H,z))
    p = Part()
    p.transform = slope @ Matrix.Translation((0,.006,0))
    p.box(edges,(0,.005,0),(.185,.009,.265))
    p.box(paper,(0,.0105,0),(.19,.002,.27))
    p.pin(paper,(-.093,.006,0),2,.0055,.27,10)
    for s in SIGNS:
        p.box(silver,(-.089,.0118,s*.082),(.002,.001,.029))
    p.transform = p.transform @ Matrix.Rotation(pi/2,4,'Y')
    numeral(p,steel,(0,.01175,0),1,.088)
    p.emit("OrientationManual",rest)

    x,z = -13.52,5.20
    p = Part()
    p.box(trim,(x,5.927,z),(.55,.026,.65),.003)
    for a in SIGNS:
        p.box(steel,(x+a*.252,5.896,z),(.046,.036,.644))
        p.box(steel,(x,5.896,z+a*.302),(.456,.036,.046))
        for b in SIGNS:
            foot = x+a*.238,z+b*.288
            p.box(steel,(foot[0],5.468,foot[1]),(.044,.84,.044),axis=1,cut=.003)
            p.box(dark,(foot[0],5.047,foot[1]),(.051,.014,.051))
    p.emit("RobotManualTable",(x,H,z))

    p = Part()
    origin = (x,5.94,z)
    p.transform = Matrix.Translation(origin) @ Matrix.Rotation(pi,4,'Y')
    # Covers and rolled cloth spine, separate signatures along the fore-edge.
    for y in (.005,.114):
        p.box(cloth,(0,y,0),(.33,.01,.45),.0015,1,.004)
    p.box(iron,(-.1575,.06,0),(.035,.116,.448),.003,2,.009)
    for i in range(9):
        p.box(edges if i%3==1 else paper,(.006,.0155+.011*i,0),
              (.292+(i%2)*.001,.011,.435+(i%2)*.001))
    for i,mat in enumerate((yellow,iron,paper,trim,yellow,dark)):
        p.box(mat,(.162,.102-.015*i,-.162+.066*i),(.026,.004,.045),axis=1,cut=.005)
    p.box(ink,(-.136,.119,0),(.002,.001,.445))
    # Shallow die stamp. Local -Z is the head, +X the tab side.
    def stamp(u,v,w,d,c=.003, shade=ink):
        p.box(shade,(u,.11955,v),(w,.0009,d),axis=1,cut=c)
    stamp(0,-.111,.036,.02)
    stamp(0,-.088,.064,.018)
    stamp(0,-.055,.088,.052,.011)
    stamp(0,-.02,.055,.017)
    stamp(0,.004,.074,.027)
    for s in SIGNS:
        stamp(.068*s,-.074,.047,.043,.008)
        stamp(.078*s,-.039,.019,.026)
        stamp(.084*s,.004,.036,.056,.005)
        stamp(.084*s,.042,.024,.018)
        stamp(.037*s,.027,.025,.044)
        stamp(.041*s,.073,.032,.055,.004)
        stamp(.047*s,.112,.052,.022,.005)
    p.emit("RobotManual",origin)


def grate(p,x0,x1,y,z0,z1):
    # Load bars and recessed cross rods between perimeter channels.
    for x in (x0+.04,x1-.04):
        p.bounds(steel,x-.04,x+.04,y-.20,y,z0,z1)
    for z in (z0+.04,z1-.04):
        p.bounds(steel,x0+.08,x1-.08,y-.20,y,z-.04,z+.04)
    nx = round((x1-x0-.16)/.073)
    nz = round((z1-z0-.16)/.125)
    for i in range(nx):
        x = x0+.08+(x1-x0-.16)*(i+.5)/nx
        p.bounds(trim,x-.011,x+.011,y-.044,y,z0+.08,z1-.08)
    for i in range(nz):
        z = z0+.08+(z1-z0-.16)*(i+.5)/nz
        p.bounds(iron,x0+.08,x1-.08,y-.032,y-.004,z-.009,z+.009)
    for i in range(1,round((z1-z0)/.85)):
        z = z0+(z1-z0)*i/round((z1-z0)/.85)
        p.bounds(iron,x0+.08,x1-.08,y-.16,y-.044,z-.035,z+.035)


def lighting():
    p = Part()
    # Hangar fixture enamel and LED tint. These lenses are at eye level,
    # much closer than the gantry strips (emission 3.0).
    housing = finish("Stair light housing", "2a2f31", .4, .5)
    diffuser = finish("Frosted stair lens", "bedbf2", glow=.42)
    strip = finish("Guard strip", "bedbf2", glow=.12)
    underside = finish("Landing lens", "bedbf2", glow=.26)
    # Additions to the three existing game omnis.
    payload = [
        dict(id="booklet", type="spot", position=(-32.85,9.30,2.29),
             direction=(.264,-.965,0), color="#fff7eb", energy=7.2, range=5.2,
             spot_angle=28, shadow=False, group="annex"),
        dict(id="work", type="omni", position=(-21.85,8.75,3.2),
             color="#f4fcff", energy=1.15, range=5.7, shadow=False, group="annex"),
        dict(id="portal", type="spot", position=(-17.45,9.28,3.2),
             direction=(.8,-.6,0), color="#e3f5ff", energy=7.0, range=5.9,
             spot_angle=48, shadow=False, group="annex"),
    ]
    def light(name, pos, energy, reach, angle, direction, color):
        spec = dict(id=name, type="spot", position=tuple(round(v,4) for v in pos),
                    direction=direction, spot_angle=angle,
                    color=color, energy=energy, range=reach, shadow=False, group="balcony")
        payload.append(spec)

    # orientation_room.gd keeps default spot attenuation (1, versus 2 for
    # hangar task lights). Aim across the treads to keep the wall in the
    # soft edge of each cone. The table takes the warm key colour.
    for name,y,z,energy,reach,angle,aim in [
            ("deck",9.03,2.12,1.45,5.8,46,(.53,-.848,0)),
            ("table",7.89,5.2,.7,4.2,42,(.423,-.906,0)),
            ("upper",6.75,8.12,1.05,5.0,52,(.588,-.809,0)),
            ("turn",5.38,11.08,1.2,4.5,52,(.588,-.809,0)),
            ("lower",3.98,14.38,1.15,5.6,52,(.588,-.809,0))]:
        p.box(iron,(-13.816,y+.12,z),(.068,.36,.38),.01,0,.024)
        for dz in (-.122,.122):
            p.box(trim,(-13.624,y+.18,z+dz),(.34,.068,.045))
        p.box(housing,(-13.44,y+.122,z),(.37,.144,.91),.022,1,.065)
        p.box(dark,(-13.44,y+.046,z),(.33,.04,.86),axis=1,cut=.05)
        p.box(diffuser,(-13.44,y+.02,z),(.277,.038,.782),.008,1,.038)
        light(name,(-13.44,y-.05,z),energy,reach,angle,aim,
              "#ffe9cf" if name=="table" else "#e3eeff")
    p.box(housing,(-12.75,2.292,11.08),(1.16,.06,.186),.009)
    p.box(underside,(-12.75,2.248,11.08),(1.06,.03,.128),.006)
    light("under_landing",(-12.75,2.19,11.08),.35,3.1,45,(0,-1,0),"#e3eeff")
    # Short lengths let the rail posts interrupt the light. All stay inside
    # the existing 80 mm guard profiles, including the flat landing.
    for x in (-13.61,-11.89):
        for z,y in ((6.30,H),(12.08,2.52)):
            def point(i):
                return (x,y+.515-i*.18,z+i*.27)
            for first,last in ((0,5),(5,10),(10,14)):
                p.span(strip,point(first+.33),point(last-.33),circle(.016,8))
        p.pin(strip,(x,3.035,11.08),2,.016,1.84,8)
    p.emit("StairLights")
    path = ASSETS/"orientation-lights.json"
    path.write_text(json.dumps({"lights":payload},indent=2)+"\n")


def balcony():
    lighting()
    nosing = finish("Anti-slip edge", "b9c2c6", rough=.78)
    p = Part()
    grate(p,-13.85,-10.95,H,1.45,5)
    grate(p,-13.85,-11.8,H,5,6.3)
    p.emit("Deck")
    p = Part()
    for z in (1.70,4.75):
        p.box(steel,(-13.819,4.44,z),(.062,.80,.16),.006,0)
        p.box(steel,(-12.65,4.764,z),(2.4,.152,.14))
        p.span(iron,(-13.81,4.14,z),(-11.58,4.758,z),outline(.105,.114))
        for y in (4.092,4.61):
            p.pin(silver,(-13.78,y,z),0,.023,.018,6)
    p.emit("Brackets")

    p = Part()
    grate(p,-13.65,-11.85,2.52,10.08,12.08)
    p.emit("Landing")
    p = Part()
    for x in (-13.56,-11.94):
        for z in (10.2,11.96):
            p.box(steel,(x,1.16,z),(.14,2.168,.14),axis=1,cut=.009)
            for y in (.038,2.282):
                p.box(iron,(x,y,z),(.14,.076,.14))
    p.emit("Posts")

    rails = Part()
    def line(a,b,r=.025):
        rails.span(yellow,a,b,circle(r,8))

    def post(x,y,z):
        line((x,y,z),(x,y+1.075,z))
        rails.turn(yellow,(x,y+1.075,z),1,[(0,.025),(.018,.018),(.025,.006)],8)
        rails.box(yellow,(x,y+.014,z),(.078,.028,.078))
        rails.pin(yellow,(x,y+.053,z),1,.034,.058,8)

    # Keep tube radii and newel feet on the deck side of the bay boundary.
    path = [(-13.81,1.49),(-12.4,1.49),(-10.99,1.49),(-10.99,3.225),
            (-10.99,4.96),(-11.84,4.96),(-11.84,6.26),(-11.89,6.30)]
    for x,z in path[:-1]:
        post(x,H,z)
    for h,r in ((.55,.019),(1.075,.025)):
        for (x,z),(u,w) in zip(path,path[1:]):
            line((x,H+h,z),(u,H+h,w),r)
        line((-13.85,H+h,6.30),(-13.61,H+h,6.30),r)
        for x in (-13.61,-11.89):
            line((x,2.52+h,10.08),(x,2.52+h,12.08),r)

    for index,(head,top) in enumerate(((6.3,H),(12.08,2.52)),1):
        p = Part()
        for i in range(14):
            z,y = head+i*.27,top-i*.18
            for dz in (.016,.254):
                p.box(nosing if dz==.254 else trim,(-12.75,y-.024,z+dz),(1.64,.048,.032))
            for j in range(3):
                p.box(steel,(-12.75,y-.018,z+.075+.06*j),(1.64,.036,.021))
            for j in range(12):
                p.box(iron,(-13.54+1.58*j/11,y-.021,z+.135),(.016,.035,.206))
        for x in (-13.61,-11.89):
            # Clip each web against its support plane at the foot.
            bottom = top-2.52
            web = [(top,head),(top,head+.24),(bottom+.16,head+3.78),
                   (bottom-.12,head+3.78),(top-.12,head)]
            if index == 2:
                web = web[:3]+[(0,head+3.78),(0,head+3.60),(top-.12,head)]
            p.loft(steel,[section((x+dx,0,0),0,web) for dx in (-.04,.04)])
            for i in (0, 5, 10, 14):
                inset = .039 if i==14 and index==2 else 0
                post(x,top-i*.18,head+i*.27-inset)
            for h,r in ((.55,.019),(1.075,.025)):
                inset = .039 if index == 2 else 0
                line((x,top+h,head),(x,bottom+h,head+3.78-inset),r)
        p.emit("Flight"+str(index))
    rails.emit("Rails")


cog_sources()
groups = {}
for build in (annex,door,lock,props,balcony):
    group = bpy.data.collections.new(build.__name__)
    scene.collection.children.link(group)
    build()
    groups[group.name] = group

bpy.context.view_layer.update()
for screen in bpy.data.screens:
    for area in screen.areas:
        if area.type == 'VIEW_3D':
            view = area.spaces.active
            view.shading.color_type = 'MATERIAL'
            view.region_3d.view_location = xyz((-21,5,7))
            view.region_3d.view_distance = 25
bpy.context.preferences.filepaths.save_version = 0
bpy.ops.wm.save_as_mainfile(filepath=str(HERE/"orientation-room.blend"), compress=True)
for name, group in groups.items():
    bpy.ops.object.select_all(action='DESELECT')
    for obj in group.objects:
        obj.select_set(True)
    bpy.ops.export_scene.gltf(filepath=str(ASSETS/f"orientation-{name}.glb"),
                              export_format='GLB', use_selection=True, export_yup=True,
                              export_animations=False, export_cameras=False, export_lights=False)
