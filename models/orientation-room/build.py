"""Build the orientation room in workshop metres. Run with Blender 5.2."""
import json
import sys
from random import Random
from math import asin, atan2, cos, degrees, sin, pi, tau, radians
from pathlib import Path

import bpy
from mathutils import Vector, Matrix

HERE = Path(__file__).resolve().parent
ASSETS = HERE.parents[1] / "game/workshop/assets"
WRECK_ONLY = "--wreck-only" in sys.argv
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

    # H-12030__001 in the old foot-fa01.glb (retired 2026-12-22) was centred,
    # shank along -Y.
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
    path = ASSETS/"orientation-cog-sources.json"
    data = json.dumps(sources, indent=2)+"\n"
    if not path.exists() or path.read_text() != data:
        path.write_text(data)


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
steel = finish("Slate enamel", "5d6a78", .24)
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


def emergency_case():
    center = (-13.645,1.30,17.14)
    hinge = (-13.53,1.30,17.48)
    body,door,pane = Part(),Part(),Part()
    for p in (body,door,pane):
        p.transform = Matrix.Translation(center)
    # Shallow folded steel cabinet and a raised shelf for the closed volume.
    body.box(red,(-.113,0,0),(.024,.9,.7),.004,0,.008)
    body.box(iron,(-.099,0,0),(.005,.844,.644))
    body.box(trim,(-.002,-.238,0),(.198,.026,.59),.003)
    for s in SIGNS:
        body.box(red,(0,s*.435,0),(.21,.03,.70),.004,1)
        body.box(red,(0,0,s*.335),(.21,.84,.03),.004,2)
        body.box(steel,(-.005,-.325,s*.232),(.16,.15,.03),axis=2,cut=.024)
    body.emit("Case",center)
    # One red return around the glass. Hinge on the south jamb so swinging
    # the door toward +X (-90 about Y) leaves the approach open.
    door.loft(red,[section((x,0,0),0,outline(h,w,.006)) for x,h,w in [
        (.106,.896,.678),(.115,.896,.678),(.119,.888,.67),
        (.119,.813,.595),(.116,.807,.589),(.106,.807,.589)]],closed=True)
    for s in SIGNS:
        door.pin(silver,(.115,s*.26,.34),1,.01,.11,10)
        door.pin(iron,(.115,s*.26,.34),1,.009,.122,10)
        for t in SIGNS:
            door.pin(silver,(.121,s*.424,t*.316),0,.012,.006,6)
    door.box(iron,(.12,0,-.316),(.003,.109,.043),axis=0,cut=.005)
    door.box(silver,(.123,0,-.316),(.004,.076,.036),.001,0,.005)
    pivot = door.emit("CaseDoor",hinge)
    pane.bounds(glass,.119,.125,-.406,.406,-.298,.298)
    window = pane.emit("CaseGlass",(-13.52,1.30,17.14))
    window.parent = pivot
    window.location -= pivot.location

    origin = (-13.60,1.30,17.14)
    p = Part()
    # Rotate the old table book upright. Spine south, top edge up, stamp east.
    p.transform = Matrix(((0,1,0,origin[0]-.06),(0,0,-1,origin[1]),
                          (-1,0,0,origin[2]),(0,0,0,1)))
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
    p.emit("BackupManual",origin)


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


FLIGHTS = ((5.00,H),(10.78,2.52))
MID = 8.78
TURN = MID+1


def rail_x(x,head,i):
    if x < -12.75 and head == FLIGHTS[0][0]:
        return -13.78+.17*i/14
    return x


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
             direction=(.264,-.965,0), color="#fff7eb", energy=1.8, range=5.2,
             spot_angle=28, shadow=False, group="annex"),
        dict(id="work", type="omni", position=(-21.85,8.75,3.2),
             color="#f4fcff", energy=1.15, range=5.7, shadow=False, group="annex"),
        dict(id="portal", type="spot", position=(-17.45,9.28,3.2),
             direction=(.8,-.6,0), color="#e3f5ff", energy=1.8, range=5.9,
             spot_angle=48, shadow=False, group="annex"),
    ]
    def light(name, pos, energy, reach, angle, direction, color):
        spec = dict(id=name, type="spot", position=tuple(round(v,4) for v in pos),
                    direction=direction, spot_angle=angle,
                    color=color, energy=energy, range=reach, shadow=False, group="balcony")
        payload.append(spec)

    # orientation_room.gd keeps default spot attenuation (1, versus 2 for
    # hangar task lights). Aim across the treads to keep the wall in the
    # soft edge of each cone.
    for name,y,z,energy,reach,angle,aim in [
            ("deck",9.03,2.12,1.45,5.8,46,(.53,-.848,0)),
            ("upper",6.75,6.82,1.05,5.0,52,(.58,-.799,-.16)),
            ("turn",5.38,TURN,1.2,4.5,52,(.588,-.809,0)),
            ("lower",3.98,13.08,1.15,5.6,52,(.588,-.809,0))]:
        p.box(iron,(-13.816,y+.12,z),(.068,.36,.38),.01,0,.024)
        for dz in (-.122,.122):
            p.box(trim,(-13.624,y+.18,z+dz),(.34,.068,.045))
        p.box(housing,(-13.44,y+.122,z),(.37,.144,.91),.022,1,.065)
        p.box(dark,(-13.44,y+.046,z),(.33,.04,.86),axis=1,cut=.05)
        p.box(diffuser,(-13.44,y+.02,z),(.277,.038,.782),.008,1,.038)
        light(name,(-13.44,y-.05,z),energy,reach,angle,aim,"#e3eeff")
    p.box(housing,(-12.75,2.292,TURN),(1.16,.06,.186),.009)
    p.box(underside,(-12.75,2.248,TURN),(1.06,.03,.128),.006)
    light("under_landing",(-12.75,2.19,TURN),.35,3.1,45,(0,-1,0),"#e3eeff")
    # Keep the strips under each midrail, following the wall taper.
    for x in (-13.61,-11.89):
        for z,y in FLIGHTS:
            def point(i):
                return (rail_x(x,z,i),y+.515-i*.18,z+i*.27)
            for first,last in ((0,5),(5,10),(10,14)):
                p.span(strip,point(first+.33),point(last-.33),circle(.016,8))
        p.pin(strip,(x,3.035,TURN),2,.016,1.84,8)
    p.emit("StairLights")
    path = ASSETS/"orientation-lights.json"
    if not WRECK_ONLY:
        path.write_text(json.dumps({"lights":payload},indent=2)+"\n")


def balcony():
    lighting()
    emergency_case()
    nosing = finish("Anti-slip edge", "b9c2c6", rough=.78)
    p = Part()
    grate(p,-13.85,-10.95,H,1.45,5)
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
    grate(p,-13.65,-11.85,2.52,MID,MID+2)
    p.emit("Landing")
    p = Part()
    for x in (-13.56,-11.94):
        for z in (8.90,10.66):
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
            (-10.99,4.96)]
    for x,z in path:
        post(x,H,z)
    for h,r in ((.55,.019),(1.075,.025)):
        for (x,z),(u,w) in zip(path,path[1:]):
            line((x,H+h,z),(u,H+h,w),r)
        # Mitered bend with shared cross sections. A patch of paint has
        # rubbed off on the inside of the impact, leaving bright bare steel.
        rings = [[(x,H+h+dy,z-dz) for dy,dz in circle(r,12)]
                 for x,z in [(-10.99,4.96),(-11.35,5.12744),(-11.42,5.16),
                             (-11.52,5.12596),(-11.89,5)]]
        first = len(rails.faces)+2
        rails.loft(yellow,rings)
        if silver not in rails.mats:
            rails.mats.append(silver)
        for index in (14,15,16,17,27,28,29):
            rails.slots[first+index] = rails.mats.index(silver)
        rails.box(steel,(-13.839,H+h,5),(.022,.05,.092),.004,0)
        line((-13.83,H+h,5),(-13.78,H+h,5),r)
        for x in (-13.61,-11.89):
            line((x,2.52+h,MID),(x,2.52+h,MID+2),r)

    for index,(head,top) in enumerate(FLIGHTS,1):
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
                rx = rail_x(x,head,i)
                if index == 1 and x < -12.75 and i < 14:
                    if i:  # wall bracket instead of a foot hanging outside the web
                        y,z = top-i*.18,head+i*.27
                        rails.box(steel,(-13.839,y+.55,z),(.022,.12,.09))
                        line((-13.83,y+.55,z),(rx,y+.55,z),.019)
                        line((rx,y+.55,z),(rx,y+1.075,z))
                    continue
                inset = .039 if i==14 and index==2 else 0
                post(x,top-i*.18,head+i*.27-inset)
            for h,r in ((.55,.019),(1.075,.025)):
                inset = .039 if index == 2 else 0
                line((rail_x(x,head,0),top+h,head),(x,bottom+h,head+3.78-inset),r)
        p.emit("Flight"+str(index))
    rails.emit("Rails")


# Approved rest volumes including the debris at each station. Preserve empty
# space between them, particularly the route from the cross aisle to the fork.
#                    west    north   east    south  height
WRECK_BOXES = {
    "Torso":       (-12.43, 16.86, -11.45, 17.97, 1.20),
    "Head":        (-11.42, 16.66, -11.07, 17.13, .57),
    "Base":        (-13.32, 17.81, -12.52, 18.36, .66),
    "Arm A":       (-11.65, 16.21, -11.21, 16.58, .35),
    "Tool A":      (-9.83, 16.20,  -9.50, 16.43, .25),
    "Arm B":       (-12.17, 18.04, -11.47, 18.36, .39),
    "Tool B":      (-11.90, 18.45, -11.53, 18.91, .24),
    "Panel A":     (-11.37, 17.19, -11.08, 17.30, .09),
    "Panel B":     (-13.60, 18.63, -13.16, 19.20, .10),
    "Panel C":     (-13.13, 16.96, -12.67, 17.58, .11),
}
ivory = finish("Ivory shell","e7d8be",.08)
ash = finish("Burnt enamel","453f40",.05,.93)
soot = finish("Carbon","211d23",rough=.94)
raw = finish("Scored alloy","dce4e6",.37,.42)
copper = finish("Severed copper","da8055",.47)
oil = finish("Coolant","103036",.22,.12)
film = finish("Oil sheen","29535a",.36,.19)
glint = finish("Fluid meniscus","80b4b7",.38,.18)
rubber = finish("Tyre","302e30",rough=.84)
eye = finish("WreckEye","b91931",.12,.18)


def pose(at=ZERO, tilt=0, yaw=0):
    return (Matrix.Translation(at) @ Matrix.Rotation(radians(yaw),4,'Y')
            @ Matrix.Rotation(radians(tilt),4,'X'))


def pipe(p,mat,path,r,n=8):
    # Transport a frame along the tube so the elbows share vertices.
    path = list(map(Vector,path))
    axes = [(b-a).normalized() for a,b in zip(path,path[1:])]
    u = axes[0].orthogonal().normalized()
    loops = []
    for i,v in enumerate(path):
        axis = (axes[max(0,i-1)]+axes[min(i,len(axes)-1)]).normalized()
        u = (u-axis*u.dot(axis)).normalized()
        w = axis.cross(u)
        loops.append([v+r*(u*cos(tau*j/n)+w*sin(tau*j/n)) for j in range(n)])
    p.loft(mat,loops)


def socket(p,at,r,axis,side):
    # Broken bearing with an open bore, a torn outer lip and exposed fasteners.
    c = Vector(at)
    normal,u,v = (Vector(a) for a in ((1,0,0),(0,1,0),(0,0,1)))
    normal,u,v = (normal,u,v)[axis:]+(normal,u,v)[:axis]
    p.pin(dark,at,axis,r,.16*r,16)
    rings = []
    for depth,rad in [(0,1),(.27,1),(.34,.91),(.34,.66),(0,.66)]:
        ring = []
        for i in range(24):
            a = tau*i/24
            tear = [0,.03,-.08,.04,.19,-.10,.08,-.02][i%8] if depth else 0
            ring.append(c+r*(normal*side*(depth+tear)+rad*(cos(a)*u+sin(a)*v)))
        rings.append(ring[::side])
    p.loft(steel,rings,closed=True)
    sleeve = [(side*d*r,w*r) for d,w in ((.07,.63),(.25,.63),(.25,.50),(.07,.50))]
    p.turn(iron,at,axis,sleeve[::side],14,True)
    for i in (0,6,12,18):
        a = tau*i/24
        p.pin(silver,c+r*(side*.36*normal+.8*(cos(a)*u+sin(a)*v)),axis,.067*r,.22*r,6)


def fold(p,mat,rows,thickness=.018):
    """Fold sheet along successive cross sections, exposing cut edges."""
    loops = []
    for a,b in rows:
        if mat in (silver,raw):
            a,b = (Vector(v)+Vector((0,.002,0)) for v in (a,b))
        down = Vector((0,-thickness,0))
        loops.append([Vector(a)+down,Vector(b)+down,b,a])
    p.loft(mat,loops)


def sever(p,mat,path,r):
    pipe(p,mat,path,r,6)
    end = Vector(path[-1])
    direction = (end-Vector(path[-2])).normalized()
    tip = end+direction*r*1.7
    p.span(copper,end,tip,circle(r*.52,5))
    return tip


def chest(p):
    # Local +Y faces up the stair. The ripped neck points towards -Z.
    p.loft(iron,[section((0,-.065,z),2,outline(x,y,cut))
                 for z,x,y,cut in [(-.36,.47,.34,.08),(-.25,.62,.43,.10),
                                   (.10,.73,.45,.11),(.34,.52,.36,.09)]])
    p.box(soot,(0,.14,0),(.49,.075,.64),.02,1,.04)
    for s in SIGNS:
        socket(p,(s*.356,-.026,.111),.168,0,s)
        p.span(silver,(s*.118,.199,-.29),(s*.118,.195,.25),circle(.019,8))
        # A split running into the vent leaves one shoulder peeled back.
        # Each row is z, inner x/height, outer x/height and outer z offset.
        strips = [
            [(-.405,.18,.28,.24,.17,.08),(-.322,.093,.32,.31,.19,.048),
             (-.168,.163,.304,.365,.188,.022),(-.124,.174,.226,.29,.147,.044),
             (-.048,.22,.246,.396,.092,-.09)],
            [(-.034,.168,.25,.304,.194,-.036),(.014,.20,.205,.397,.101,-.084),
             (.073,.17,.324,.388,.184,.032),(.24,.16,.32,.354,.165,.014),
             (.333,.099,.29,.286,.143,.007)]]
        if s==1:
            strips[1] = [(-.123,.307,.424,.452,.349,.098),
                         (-.051,.176,.354,.416,.295,.092),
                         (.048,.202,.244,.362,.137,.091),
                         (.166,.147,.332,.397,.191,.026),
                         (.318,.137,.30,.298,.163,.021)]
        for strip in strips:
            rows = []
            for z,x,h,u,k,d in strip:
                a,b = (s*x,h,z),(s*u,k,z+d)
                rows.append((a,b)[::s])
            fold(p,ivory,rows,.031)
            fold(p,raw,[(a,Vector(a).lerp(Vector(b),.055)) for a,b in rows],.034)
            # Long abrasions on the exposed shoulder. Char the broken edge
            # beside the vent, feathering the black streaks over the paint.
            if s==-1 and strip is strips[1]:
                for mat,u,v,length in [(ash,.67,.99,4),(soot,.82,.98,3),
                                       (raw,.30,.33,4),(ash,.44,.49,3),(raw,.48,.51,3)]:
                    scratches = []
                    for i,(a,b) in enumerate(rows[:length]):
                        lift = Vector((0,.004 if mat==soot else .002,0))
                        start = u+(v-u)*i/length
                        scratches.append(tuple(Vector(a).lerp(Vector(b),t)+lift
                                               for t in (start,v)))
                    fold(p,mat,scratches,.008)
        # Broken flanges down the sides, torn away around the bearings.
        for z0,z1,x0,x1 in [(-.305,-.118,.304,.369),(.214,.32,.358,.292)]:
            fold(p,ivory,[((s*x,.161,z),(s*(x+.014),-.094,z))[::s]
                          for z,x in ((z0,x0),(z1,x1))],.044)
    fold(p,ivory,[((-.163,.31,.234),(.165,.307,.234)),
                  ((-.13,.335,.32),(.10,.302,.325)),
                  ((-.165,.19,.36),(.235,.157,.35))],.038)
    # Bent louvres collapse inwards. Two have sheared all the way through.
    for i,(bend,shift) in enumerate([(.045,.013),(.119,-.032),(.15,.055),
                                    (.029,-.023),(.058,.014),(.019,.003)]):
        z = -.236+i*.085
        rows = []
        for x,h,d in [(-.175,.339,0),(-.062,.35-bend*.69,shift*.53),
                      (.021,.354-bend,shift),(.17,.333 if i!=2 else .42,-shift*.51)]:
            rows.append(((x,h,z+d-.031),(x,h+.024,z+d+.03)))
        for rib in ([rows[:2],rows[2:]] if i in (1,2) else [rows]):
            # Cross sections run along Z, so sweep towards -X.
            fold(p,trim,rib[::-1],.026)
            fold(p,silver,[(a,Vector(a).lerp(Vector(b),.12)) for a,b in rib[::-1]],.028)
    pipe(p,red,[(-.157,.244,-.21),(-.085,.286,-.17),(-.04,.309,-.106),
                (.047,.247,-.065),(.056,.203,.032)],.013,6)
    socket(p,(0,-.004,.351),.139,2,1)
    socket(p,(0,.022,-.36),.18,2,-1)
    # Rip the front apron in unequal tongues. Hot, bare fracture edges.
    for x,z,h,dx in [(-.219,-.41,.09,-.02),(-.118,-.452,.34,-.063),
                     (-.048,-.396,.21,.044),(.056,-.374,.29,.022),
                     (.129,-.474,.15,.031),(.225,-.424,.315,.063)]:
        fold(p,ivory,[((x+dx-.008,h,z),(x+dx+.009,h,z)),
                      ((x-.038,.262,-.313),(x+.047,.268,-.321)),
                      ((x-.031,.304,-.249),(x+.04,.298,-.266))])
    for i,(x,r,mat) in enumerate([(-.105,.024,rubber),(-.061,.014,red),
                                   (-.021,.019,steel),(.023,.012,red),
                                   (.061,.025,dark),(.105,.017,silver)]):
        t = (i%3)-1
        end = (2.85*x+.026,.126+t*.066,-.559-abs(x)*.37)
        tip = sever(p,mat,[(x,.046,-.371),(x*1.28,.05,-.473),
                      (x*1.72,.074+t*.04,-.535),end],r)
        if i==1:
            spark = tip
    return {"sparks":spark,"smoke":(.047,.265,-.065)}


def torso(p):
    # Roll onto one shoulder. The crushed rear pan props up the far end.
    p.transform = pose(tilt=-39,yaw=6) @ Matrix.Rotation(radians(16),4,'Z')
    anchors = chest(p)
    lift = -min(v.y for v in p.verts)
    for v in p.verts:
        v.y += lift
    anchors = {k:p.transform @ Vector(v)+Vector((0,lift,0)) for k,v in anchors.items()}
    p.transform = pose()
    p.loft(iron,[section((0,h,z),1,outline(length,width,.051))
                 for h,z,length,width in [(0,.189,.246,.443),(.089,.223,.322,.518),
                                          (.278,.206,.328,.499),(.392,.171,.317,.385)]])
    for s in SIGNS:
        p.box(steel,(s*.228,.15,.222),(.057,.174,.202),.012,0,.032)
        p.pin(dark,(s*.249,.155,.223),0,.066,.025,12)
        p.pin(silver,(s*.265,.155,.223),0,.022,.014,6)
    return anchors


def head(p):
    # Bent handle and rear housing support the face at a steep angle.
    p.transform = pose(tilt=56,yaw=18) @ Matrix.Rotation(radians(-11),4,'Z')
    p.box(ivory,ZERO,(.298,.164,.176),.018,2,.034)
    p.box(dark,(0,0,-.087),(.26,.122,.017),.004,2,.024)
    p.turn(iron,(-.062,0,0),2,[(-.116,.055),(-.11,.06),(-.092,.06)],20)
    p.pin(silver,(-.062,0,-.116),2,.05,.003,20)
    p.turn(eye,(-.062,0,0),2,[(-.126,.029),(-.124,.038),(-.119,.045),(-.115,.045)],24)
    # Star fracture through the visor with splintered silver edges.
    for path in [[(-.022,.021),(.023,.012),(.043,-.007),(.078,-.015),(.105,-.064)],
                 [(.043,-.007),(.036,.026),(.065,.041),(.056,.078)],
                 [(.036,.026),(.015,.057)],[(.078,-.015),(.086,.009),(.122,.02)],
                 [(.043,-.007),(.008,-.028),(.011,-.054)]]:
        pipe(p,raw,[(x,y,-.096) for x,y in path],.0029,4)
    pipe(p,soot,[(-.094,.026,-.124),(-.082,.009,-.126),(-.059,.016,-.127),
                 (-.043,-.007,-.126),(-.023,-.011,-.123)],.0037,5)
    p.pin(iron,(0,-.095,0),1,.068,.04)
    p.pin(dark,(0,-.118,0),1,.045,.02)
    p.box(steel,(.005,-.081,.065),(.167,.033,.086),.008,1,.014)
    p.box(iron,(0,-.116,-.018),(.136,.058,.065),.005,0,.008)
    for s in SIGNS:
        p.box(iron,(s*.152,-.033,0),(.032,.05,.047),.004)
    pipe(p,yellow,[(-.154,-.027,0),(-.154,.087,0),(-.147,.11,0),(-.131,.126,0),
                   (-.106,.132,0),(.011,.127,.009),(.079,.094,-.054),
                   (.138,.106,-.026),(.154,.087,0),(.154,-.027,0)],.014,8)
    return {"flicker":p.transform @ Vector((-.062,0,-.126))}


def tyre(p):
    p.turn(rubber,ZERO,0,[(-.048,.103),(-.035,.123),(.035,.123),(.048,.103),
                          (.048,.071),(-.048,.071)],16,True)
    p.turn(steel,ZERO,0,[(-.051,.072),(.051,.072),(.051,.032),(-.051,.032)],14,True)
    p.turn(silver,ZERO,0,[(-.052,.043),(.052,.043),(.052,.028),(-.052,.028)],12,True)
    rest = p.transform
    for i in range(12):
        p.transform = rest @ pose(tilt=i*30)
        p.box(rubber,(0,.123,0),(.082,.018,.035))
    p.transform = rest


def loose_wheel(p):
    # Wheel lies hub-up beside the sliver of apron torn off under it.
    p.transform = pose((.025,.052,-.044),yaw=24) @ Matrix.Rotation(pi/2,4,'Z')
    tyre(p)
    p.transform = pose(yaw=-16)
    fold(p,ivory,[((-.174,.02,.086),(-.046,.023,.164)),
                  ((-.153,.059,.131),(.142,.04,.22)),
                  ((-.145,.032,.156),(.097,.021,.231))])
    bolt(p,.132,.115)


def broken_arm(p):
    # Elbow ripped open, chrome piston pulled out of its cylinder.
    p.transform = pose(yaw=-17)
    p.pin(iron,(-.121,.074,.019),1,.085,.148,12)
    socket(p,(-.121,.146,.019),.087,1,1)
    p.box(steel,(.104,.044,.008),(.172,.088,.14),.011,1,.028)
    p.pin(iron,(.096,.113,.004),0,.056,.136,12)
    p.pin(yellow,(.046,.113,.004),0,.057,.019,12)
    p.pin(dark,(.025,.113,.004),0,.045,.024,12)
    pipe(p,silver,[(.016,.113,.004),(-.055,.116,.004),
                   (-.076,.153,-.082),(-.129,.269,-.114)],.024,10)
    p.span(iron,(-.129,.269,-.114),(-.135,.283,-.12),circle(.026,7))
    fold(p,ivory,[((.021,.139,-.104),(.176,.092,-.055)),
                  ((.070,.193,-.042),(.156,.171,-.037)),
                  ((-.014,.221,-.024),(.189,.165,.037)),
                  ((.086,.143,.026),(.145,.124,.066))])
    for i,mat in enumerate((rubber,red,steel)):
        d = i*.023
        sever(p,mat,[(-.116+d,.15,.024),(-.148+d,.226,.039),(-.16+d,.241,.067),
                      (-.176+d,.184,.105),(-.176+d,.059+d,.136),
                      (-.138+d,.015+d,.152)],.011 if i else .016)
    for s in SIGNS:
        p.span(iron,(.15,.052,s*.042),(.193,.06,s*.102),outline(.052,.048,.008))
        p.span(dark,(.193,.06,s*.102),(.258,.032,s*.095),outline(.061,.043,.008))


def chassis(p):
    # Roll onto the surviving pair, with the undercarriage facing the stair.
    rest = p.transform = pose(tilt=-1,yaw=164)
    p.box(iron,(0,0,.081),(.59,.47,.146),.025,2,.071)
    p.box(ivory,ZERO,(.686,.517,.16),.031,2,.081)
    p.turn(iron,ZERO,2,[(-.148,.16),(-.109,.185),(-.078,.185)],20)
    socket(p,(0,0,-.151),.151,2,-1)
    # Exposed reduction case and a snapped half-shaft beneath the missing pod.
    p.box(steel,(.024,0,.158),(.30,.312,.062),.012,2,.04)
    for y in (-.193,.193):
        p.pin(iron,(0,y,.236),0,.042,.48,10)
        p.pin(silver,(0,y,.236),0,.024,.57,10)
        for x in (-.19,.19):
            p.pin(steel,(x,y,.236),0,.052,.05,10)
    for i in range(5):
        p.box(trim,(.022,.095-.045*i,.192),(.204,.019,.022))
    pipe(p,red,[(-.207,.176,.224),(-.174,.082,.204),(-.116,.022,.214),
                (-.092,-.122,.201),(.071,-.18,.216)],.011,6)
    for s in SIGNS:
        # The low pair of bent grab rails touch down beside the tyre treads.
        pipe(p,yellow,[(s*.194,-.224,-.06),(s*.194,-.301,-.069),
             (s*.186,-.312,-.091),(s*.17,-.312,-.12),(s*.157,-.255,-.134),
             (s*.157,-.225,-.072)],.013)
        pipe(p,yellow,[(s*.198,-.137,-.07),(s*.198,-.137,-.129),
             (s*.198,-.123,-.147),(s*.198,-.102,-.15),(s*.198,.104,-.15),
             (s*.198,.131,-.139),(s*.198,.14,-.074)],.014)
        for t in SIGNS:
            x,y = s*.297,t*.193
            p.box(steel,(x,y,.045),(.163,.153,.193),.017,2,.025)
            p.box(steel,(x+s*.069,y,.146),(.054,.124,.20),.01,0,.027)
            wheel = (x,y,.236)
            p.transform = rest @ pose(wheel)
            if (s,t)==(-1,1):
                p.pin(silver,ZERO,0,.024,.152,10)
                p.pin(iron,(.063,0,0),0,.046,.022,8)
                sever(p,red,[(0,0,-.062),(-.02,.028,-.026),(-.06,.07,.037)],.008)
            else:
                tyre(p)
                p.pin(iron,ZERO,0,.027,.126,10)
            p.transform = rest


def gripper(p):
    x,z = -.272,.07
    elbow = (.034,.084,-.076)
    wrist = (.174,.06,.012)
    for a,b in [((x,.085,z),elbow),(elbow,wrist)]:
        p.span(steel,a,b,outline(.098,.104,.015))
        p.span(ivory,Vector(a)+Vector((0,.034,0)),Vector(b)+Vector((0,.034,0)),
               outline(.091,.071,.013))
    socket(p,(x,.108,z),.079,1,1)
    for at,r in [((x,.071,z),.08),(elbow,.067),(wrist,.06)]:
        p.pin(iron,at,1,r,.116,14)
        p.pin(iron,(at[0],.013,at[2]),1,r*.8,.042,12)
        if at[0]!=x:
            p.pin(trim,at,1,r*.77,.128,14)
            p.pin(dark,at,1,r*.54,.136,12)
    for s in SIGNS:
        a,b = (.168,.06,.012+s*.022),(.212,.057,.012+s*.106)
        c = (.32,.057,b[2])
        p.span(iron,a,b,outline(.052,.06,.008))
        p.span(dark,b,c,outline(.06,.053,.009))
        p.box(iron,(.311,.057,.012+s*.079),(.04,.059,.061),.004)
        p.pin(trim,b,1,.024,.077,10)


def welder(p):
    p.transform = pose(yaw=-20)
    p.box(steel,(-.095,0,0),(.116,.092,.083),.008,0,.016)
    p.pin(dark,(-.024,0,0),0,.042,.053,10)
    p.pin(iron,(-.156,0,0),0,.039,.018,10)
    p.pin(dark,(-.169,0,0),0,.025,.022,8)
    p.pin(yellow,(.012,0,0),0,.038,.032,12)
    p.pin(iron,(.034,0,0),0,.031,.02,10)
    pipe(p,silver,[(.039,0,0),(.088,0,0),(.106,-.003,.008),(.142,-.026,.069)],.017,10)
    pipe(p,dark,[(.142,-.026,.069),(.146,-.028,.075)],.011,8)


def driver(p):
    p.transform = pose(yaw=32)
    p.box(steel,(0,0,.127),(.133,.150,.196),.014,2,.029)
    p.pin(iron,(0,0,.025),2,.068,.048,12)
    p.pin(dark,ZERO,2,.046,.166,16)
    p.turn(silver,ZERO,2,[(-.24,.066),(-.227,.074),(-.12,.074),(-.071,.054)],16)
    p.pin(iron,(0,0,-.113),2,.075,.009,16)
    p.turn(iron,ZERO,2,[(-.244,.062),(-.239,.062),(-.239,.042),(-.244,.042)],6,True)
    p.pin(dark,(0,0,-.241),2,.043,.003,6)


def bolt(p,x,z,y=0):
    # Loose hex-head bolts lying on their sides.
    p.pin(iron,(x,y+.017,z),2,.009,.046,8)
    p.pin(silver,(x,y+.017,z+.028),2,.01963,.014,6)


def panel(p,index):
    # Unequal torn outlines with folded flanges and stripped mounting holes.
    p.transform = pose(yaw=(6,-32)[index])
    poly = [(-.14,-.08),(-.068,-.136),(-.03,-.111),(.003,-.147),
            (.045,-.101),(.135,-.122),(.174,.084),(.124,.133),(-.14,.133)]
    if index==1:
        poly[1:5] = [(-.114,-.014),(-.013,-.069),(.011,-.143),(.078,-.086)]
    w,d = [(.27,.8),(1.11,1.13)][index]
    p.loft(ivory,[section((0,h,0),1,[(z*w,x*d) for z,x in poly]) for h in (0,.028)])
    p.box(ivory,(.12*d,.044,.005),(.041*d,.052,.23*w),.006,1,.008)
    p.pin(iron,(.12*d,.071,.071*w),1,.012,.004,8)
    if index:
        bolt(p,-.168*d,.101*w)
        bolt(p,-.145*d,.17*w)


def decal(p,mat,points,y):
    # Single surface with the normal towards +Y, no collision thickness.
    if mat not in p.mats:
        p.mats.append(mat)
    start = len(p.verts)
    p.verts.extend(Vector((x,y,z)) for x,z in points)
    indices = list(range(start,len(p.verts)))
    if sum(x*w-z*u for (x,z),(u,w) in zip(points,points[1:]+points[:1]))>0:
        indices.reverse()
    p.faces.append(indices)
    p.slots.append(p.mats.index(mat))


def score(p,mat,path,width,y):
    # Taper at the point where the metal stopped digging in.
    edges = []
    for i,(x,z) in enumerate(path):
        dx,dz = Vector(path[min(i+1,len(path)-1)])-Vector(path[max(0,i-1)])
        a,b = Vector((-dz,dx)).normalized()*width*(1-i/(len(path)-.93))
        edges.append(((x-a,z-b),(x+a,z+b)))
    for (a,b),(c,d) in zip(edges,edges[1:]):
        decal(p,mat,[a,b,d,c],y)


def impact(p):
    rng = Random(816)
    def pool(x,z,w,d,y,mat,n):
        shape = []
        for i in range(n):
            a = tau*i/n
            r = 1+.12*sin(5*a)+.06*sin(8*a)+rng.uniform(-.055,.055)
            shape.append((x+w*r*cos(a),z+d*r*sin(a)))
        decal(p,mat,shape,y)

    # Radiating cracks, with chips out of the light-facing concrete lip.
    for path in [
        [(-11.83,17.18),(-11.66,16.99),(-11.71,16.82),(-11.49,16.65),
         (-11.52,16.47),(-11.35,16.34),(-11.39,16.14),(-11.29,16.03)],
        [(-11.49,16.65),(-11.29,16.61),(-11.18,16.47),(-11.0,16.44),(-10.87,16.29)],
        [(-11.91,17.34),(-11.38,17.13),(-11.18,17.16),(-11.08,17.04),
         (-10.98,17.045),(-10.82,16.81)],
        [(-12.12,17.39),(-12.46,17.46),(-12.61,17.7),(-12.81,17.64),
         (-12.98,17.77),(-13.25,17.76),(-13.52,17.92)],
        [(-12.81,17.64),(-12.94,17.38),(-13.24,17.32),(-13.32,17.16),
         (-13.58,17.12),(-13.67,16.95)],
        [(-12.03,17.4),(-12.37,17.05),(-12.57,17.04),(-12.76,16.82),
         (-13.06,16.8),(-13.17,16.61)],
        [(-12.57,17.04),(-12.57,16.92),(-12.47,16.83),(-12.52,16.64)],
        [(-11.89,17.24),(-11.64,17.58),(-11.39,17.59),(-11.26,17.88)]]:
        score(p,joint,[(x+.009,z-.006) for x,z in path],.032,.0014)
        score(p,soot,path,.026,.0022)
    # Parallel gouges aligned with the last tread, interrupted by the runout.
    for x,z,drift in [(-12.37,16.59,.38),(-12.22,16.64,.29),(-11.82,16.19,.22),
                      (-11.73,16.32,.22),(-12.98,16.67,.17)]:
        path = [(x+drift*t,z+t*(17.39-z)) for t in (1,.72,.61,.31,.08,0)]
        score(p,ash,path,.061,.003)
        score(p,raw,[(a-.014,b) for a,b in path],.019,.0038)
        score(p,soot,[(a+.019,b) for a,b in path],.013,.0041)
    # Glossy dark fluid spreads from the broken neck into a secondary puddle.
    for i,(x,z,w,d) in enumerate([(-11.97,17.27,.68,.44),(-12.41,17.04,.39,.237),
                                  (-11.74,16.93,.285,.26),(-12.61,16.96,.17,.134)]):
        y = .005+i*.0006
        pool(x,z,w,d,y,film,42)
        pool(x,z,w*.94,d*.93,y+.0004,oil,42)
    for x,z in [(-12.62,16.87),(-11.72,16.733),(-12.45,16.874),(-12.26,16.977)]:
        score(p,glint,[(x-.05,z+.023),(x,z),(x+.109,z-.007)],.007,.008)
    for i in range(23):
        x,z = rng.uniform(-12.98,-11.37),rng.uniform(16.61,17.26)
        r = rng.uniform(.009,.051)
        pool(x,z,r,r*.78,.0082,oil,9)

    # Clusters of spalled concrete, ivory fragments and M12 bolts on their sides.
    for i in range(96):
        x,z = rng.choice([(-11.32,16.49),(-11.22,16.93),(-12.94,17.27),(-12.11,16.99)])
        x += rng.uniform(-.369,.345)
        z += rng.uniform(-.312,.331)
        if x < -11.74 and z < 16.67:
            continue
        p.transform = pose((x,0,z),yaw=rng.uniform(0,360))
        if i%8==0:
            p.pin(iron,(0,.012,0),2,.006,.051,6)
            p.pin(silver,(0,.012,.03),2,.013,.012,6)
        else:
            r = rng.uniform(.015,.078) if i%4==0 else rng.uniform(.007,.032)
            shape = [(-r,-.42*r),(.28*r,-.68*r),(.91*r,.23*r),(-.49*r,.71*r)]
            h = rng.uniform(.009,.026)
            p.loft(rng.choice((ivory,ash,iron,joint,ivory)),[
                section(ZERO,1,shape),section((0,h,0),1,[(a*.64,b*.67) for a,b in shape])])
    p.transform = pose()


def tread_scars(p):
    # Paint loss on the two edge strips and three bars of each step.
    # Never span open air or extend onto the runout.
    start,top = FLIGHTS[1]
    for i in range(9,14):
        y,z = top-i*.18+.001,start+i*.27
        x = -12.71+.059*(i-9)
        for dz,r in [(.016,.015),(.075,.010),(.135,.010),(.195,.010),(.254,.015)]:
            for dx,w in [(0,.105),(.148,.029),(.414,.064)]:
                a,b = x+dx+.24*dz,z+dz
                decal(p,ash,[(a-w,b-r),(a+w*.83,b-r),(a+w,b+r),(a-w*.6,b+r)],y)
                decal(p,raw,[(a-w*.7,b-r),(a-w*.26,b-r),(a+w*.21,b+r)],y+.0006)


def wreck():
    pieces, anchors = [], {}
    builders = {"Torso":torso,"Base":chassis,"Head":head,"Tool A":welder,
                "Tool B":driver,"Arm A":broken_arm,"Arm B":gripper,"Panel C":loose_wheel}
    for name,(x,z,u,v,height) in WRECK_BOXES.items():
        p = Part()
        if name in builders:
            points = builders[name](p) or {}
        else:
            panel(p,ord(name[-1])-ord("A"))
            points = {}
        size = [round(n,4) for n in (u-x,height,v-z)]
        center = [round(n,4) for n in ((u+x)/2,height/2,(v+z)/2)]
        # Keep the shape rigid, centre the footprint and settle the lowest point.
        lo = Vector(tuple(map(min,zip(*p.verts))))
        hi = Vector(tuple(map(max,zip(*p.verts))))
        scale = min((a-.002)/b for a,b in zip(size,hi-lo))
        offset = Vector((center[0],0,center[2]))
        origin = Vector(((lo.x+hi.x)/2,lo.y,(lo.z+hi.z)/2))
        p.verts = [offset+(pt-origin)*scale for pt in p.verts]
        for k,pt in points.items():
            anchors[k] = [round(n,5) for n in offset+(pt-origin)*scale]
        p.emit(name,center)
        pieces.append(dict(node=name,boxes=[dict(center=center,size=size,yaw_degrees=0)]))
    for name,detail in [("Impact",impact),("TreadScars",tread_scars)]:
        p = Part()
        detail(p)
        p.emit(name)
    effects = [
        dict(type="flicker",position=anchors["flicker"],material="WreckEye",
             color="#ff2036",rate_hz=1.6,duration_s=.085),
        dict(type="sparks",position=anchors["sparks"],colors=["#69edff","#ffffff"],
             rate_hz=.46,count=3,lifetime_s=.14,speed_m_s=1.45),
        dict(type="smoke",position=anchors["smoke"],color="#86939c",rate_hz=4,
             lifetime_s=1.7,speed_m_s=.34,opacity=.13,radius_m=.042)]
    (ASSETS/"orientation-wreck.json").write_text(json.dumps(dict(pieces=pieces,effects=effects),indent=2)+"\n")


if not WRECK_ONLY:
    cog_sources()
groups = {}
for build in (annex,door,lock,props,balcony,wreck):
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
    if WRECK_ONLY and name != "wreck":
        continue
    bpy.ops.object.select_all(action='DESELECT')
    for obj in group.objects:
        obj.select_set(True)
    bpy.ops.export_scene.gltf(filepath=str(ASSETS/f"orientation-{name}.glb"),
                              export_format='GLB', use_selection=True, export_yup=True,
                              export_animations=False, export_cameras=False, export_lights=False)
