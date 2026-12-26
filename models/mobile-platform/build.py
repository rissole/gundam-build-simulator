"""Build the workshop cart as a posed Blender assembly and a Godot GLB.

Coordinates below match the workshop (metres, +Y up, -Z forward). All pivots
are local to the moving assembly so Godot can drive them directly.
"""
from pathlib import Path
from math import asin, cos, pi, sin, tau
import bpy
import bmesh
from mathutils import Matrix, Vector

HERE = Path(__file__).resolve().parent
ASSET = HERE.parents[1] / "game/workshop/assets/mobile-platform.glb"
HEIGHT = 2.4
SIDES = (-1, 1)
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.unit_settings.system = 'METRIC'
scene.view_settings.view_transform = 'AgX'


def finish(name, rgb, metal=0, rough=.45, glow=0):
    mat = bpy.data.materials.new(name)
    rgba = tuple((int(rgb[i:i+2], 16)/255)**2.2 for i in (0, 2, 4)) + (1,)
    mat.diffuse_color = rgba
    mat.metallic = metal
    mat.roughness = rough
    mat.use_nodes = True
    shader = mat.node_tree.nodes.get("Principled BSDF")
    shader.inputs["Base Color"].default_value = rgba
    shader.inputs["Metallic"].default_value = metal
    shader.inputs["Roughness"].default_value = rough
    shader.inputs["Emission Color"].default_value = rgba
    shader.inputs["Emission Strength"].default_value = glow
    return mat


gold = finish("Safety yellow", "f6ad22", .06, .36)
steel = finish("Slate enamel", "5d6a78", .24)
black = finish("Graphite", "31363e", .12)
rubber = finish("Rubber", "1c2025", 0, .8)
alloy = finish("Machined steel", "b3b9bf", .7, .32)
lens = finish("Work lamp", "ffe9bd", 0, .25, .75)
red = finish("Operate", "db3729", .04, .3)
tread = finish("Grip plate", "41464e", .34, .68)


def xyz(p):
    return (p[0], -p[2], p[1])


def place(name, mesh, at=(0, 0, 0), tilt=0, parent=None):
    obj = bpy.data.objects.new(name, mesh)
    scene.collection.objects.link(obj)
    obj.parent = parent
    obj.location = xyz(at)
    obj.rotation_euler.x = tilt
    return obj


class Part:
    """Build each moving piece as a set of closed, independently editable islands."""
    def __init__(self):
        self.bm = bmesh.new()
        self.mats = []

    def join(self, sections, mat, bevel=0, smooth=False):
        if mat not in self.mats:
            self.mats.append(mat)
        slot = self.mats.index(mat)
        rings = [[self.bm.verts.new(xyz(p)) for p in section] for section in sections]
        faces = [self.bm.faces.new(rings[0][::-1]), self.bm.faces.new(rings[-1])]
        for a, b in zip(rings, rings[1:]):
            for i in range(len(a)):
                f = self.bm.faces.new([a[i-1], a[i], b[i], b[i-1]])
                f.smooth = smooth
                faces.append(f)
        for f in faces:
            f.material_index = slot
        if bevel:
            bmesh.ops.recalc_face_normals(self.bm, faces=faces)
            edges = {e for f in faces for e in f.edges}
            bmesh.ops.bevel(self.bm, geom=list(edges), offset=bevel, segments=1,
                            affect='EDGES', material=slot, clamp_overlap=True)

    def prism(self, mat, plane, outline, low, high, bevel=0):
        def point(u, v, depth):
            return {'xy': (u, v, depth), 'zy': (depth, v, u), 'xz': (u, depth, v)}[plane]
        self.join([[point(u, v, d) for u, v in outline] for d in (low, high)], mat, bevel)

    def box(self, mat, at, size, bevel=0, tilt=0):
        x, y, z = (v/2 for v in size)
        rot = Matrix.Rotation(tilt, 3, 'X')
        self.join([[Vector(at)+rot@Vector((u, v, d)) for u, v in
                    [(-x, -y), (x, -y), (x, y), (-x, y)]] for d in (-z, z)], mat, bevel)

    def round(self, mat, at, axis, profile, n=16):
        # Axial distance and radius pairs form a turned profile.
        rings = []
        for offset, radius in profile:
            ring = []
            for i in range(n):
                p = Vector(at)
                p[axis] += offset
                p[(axis+1) % 3] += radius*cos(tau*i/n)
                p[(axis+2) % 3] += radius*sin(tau*i/n)
                ring.append(p)
            rings.append(ring)
        self.join(rings, mat, smooth=n > 8)

    def pin(self, mat, at, axis, r, length, n=12):
        self.round(mat, at, axis, [(-length/2, r), (length/2, r)], n)

    def tube(self, path, normal, radius):
        # Sweep perpendicular to each tangent, including through the bends.
        sections = []
        for i, p in enumerate(path):
            tangent = Vector(path[min(i+1, len(path)-1)]) - Vector(path[max(i-1, 0)])
            side = tangent.normalized().cross(normal)
            sections.append([Vector(p)+radius*(normal*cos(tau*j/12)+side*sin(tau*j/12))
                             for j in range(12)])
        self.join(sections, gold, smooth=True)

    def mesh(self, name):
        bm = self.bm
        bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
        assert all(e.is_manifold for e in bm.edges), name
        mesh = bpy.data.meshes.new(name)
        for mat in self.mats:
            mesh.materials.append(mat)
        bm.to_mesh(mesh)
        bm.free()
        mesh.update()
        assert not mesh.validate(), name
        return mesh


def clipped(u, v, width, height, cut):
    x, y = width/2, height/2
    return [(u+a, v+b) for a, b in [
        (-x+cut, -y), (x-cut, -y), (x, -y+cut), (x, y-cut),
        (x-cut, y), (-x+cut, y), (-x, y-cut), (-x, -y+cut)]]


def chassis():
    p = Part()
    p.prism(black, 'xz', [(-.49, -1.79), (.49, -1.79), (.55, -1.29),
                          (.55, 1.09), (-.55, 1.09), (-.55, -1.29)], .07, .143, .012)
    p.box(steel, (0, .152, -.095), (.643, .028, 2.36), .006)
    # Bumper and grille sit below the deck's path.
    p.prism(black, 'xz', [(-.47, -1.793), (.47, -1.793), (.57, -1.66), (.53, -1.54),
                          (-.53, -1.54), (-.57, -1.66)], .055, .148, .013)
    p.box(steel, (0, .207, -1.422), (.96, .14, .614), .018)
    p.prism(black, 'xy', clipped(0, .214, .384, .157, .023), -1.779, -1.72, .006)
    p.prism(rubber, 'xy', clipped(0, .214, .343, .123, .018), -1.782, -1.775)
    for i in range(3):
        p.box(steel, (0, .18+.035*i, -1.786), (.313, .012, .016), .003)
    for s in SIDES:
        # Continuous tapered shoulders, inset lamp bezels and service covers.
        p.prism(gold, 'xz', [(s*x, z) for x, z in [
            (.191, -1.773), (.475, -1.773), (.789, -1.27), (.789, -1.005),
            (.49, -1.005), (.191, -1.18)]], .115, .299, .025)
        for mat, w, h, depth, cut in [(black, .255, .113, -1.781, .021),
                                      (rubber, .225, .085, -1.786, .015),
                                      (lens, .195, .057, -1.79, .012)]:
            p.prism(mat, 'xy', clipped(.329*s, .214, w, h, cut), depth, depth+.025, .004)
        p.pin(alloy, (.411*s, .104, -1.795), 2, .013, .009, 6)
        p.box(steel, (.655*s, .172, 0), (.264, .215, 1.385), .014)
        p.box(steel, (.43*s, .144, 0), (.163, .018, 1.58), .003)
        for end in SIDES:
            z = end*.311
            p.prism(gold, 'zy', clipped(z, .171, .59, .162, .028), .779*s, .797*s, .005)
            for k in SIDES:
                for j in SIDES:
                    p.pin(black, (.797*s, .171+j*.05, z+k*.241), 0, .009, .005, 6)
            # One continuous angular arch around each wheel, with a clear opening.
            z = end*.85
            p.pin(black, (s*.548, .13, z), 0, .062, .097)
            arch = [(-.211,.077),(-.211,.228),(-.126,.313),(.126,.313),(.211,.228),
                    (.211,.077),(.166,.077),(.166,.2),(.095,.271),(-.095,.271),
                    (-.166,.2),(-.166,.077)]
            p.prism(gold, 'zy', [(z+a, b) for a, b in arch], s*.524, s*.799, .009)
        p.box(black, (.695*s, .155, 1.046), (.18, .178, .109), .016)
        p.box(gold, (.697*s, .239, 1.049), (.167, .105, .097), .015)
        p.box(black, (.697*s, .24, 1.097), (.134, .068, .021), .009)
        p.box(lens, (.697*s, .24, 1.107), (.098, .038, .014), .005)
    p.box(steel, (0,.21,1.146), (1.121,.313,.08), .009)
    p.box(black, (0,.12,1.087), (1.16,.09,.138), .01)
    p.box(gold, (.69,.541,1.05), (.094,.696,.096), .012)
    p.box(black, (.69,.87,1.05), (.132,.213,.265), .018)
    place("Chassis", p.mesh("Chassis"))


def wheels():
    p = Part()
    p.round(rubber, (0,0,0), 0, [(-.101,.102),(-.094,.119),(-.079,.126),
                                (.079,.126),(.094,.119),(.101,.102)], 32)
    for i in range(24):
        t = tau*i/24
        p.box(rubber, (0,.126*cos(t),.126*sin(t)), (.158,.006,.023), tilt=t)
    for s in SIDES:
        p.pin(black, (s*.101,0,0), 0, .088, .009, 24)
        p.round(alloy, (0,0,0), 0, [(s*.104,.081),(s*.112,.078),(s*.112,.069),
                                    (s*.108,.064),(s*.108,.033),(s*.119,.03)], 24)
        for i in range(6):
            t = tau*i/6
            p.pin(black, (.111*s,.05*cos(t),.05*sin(t)), 0, .009, .01, 6)
        p.pin(steel, (.119*s,0,0), 0, .021, .005)
    mesh = p.mesh("DriveWheel")
    for s in SIDES:
        for end in SIDES:
            place(f"Wheel_{s}_{end}", mesh, (.67*s,.13,.85*end))


def grip_finish():
    # Tile two staggered rows of raised lozenges every 8 cm, including on the ramp.
    image = bpy.data.images.new("Tread", width=128, height=128)
    pixels = []
    for j in range(128):
        for i in range(128):
            x, y = (i-64)/64, (j-64)/64
            a, b = (x+y)/2, (x-y)/2
            d = min(abs(a)/.38+abs(b)/.10, (.5-abs(b))/.38+(.5-abs(a))/.10)
            v = .29 if d < .78 else (.34 if d < 1 else .245)
            pixels.extend((v, v+.015, v+.035, 1))
    image.pixels[:] = pixels
    image.pack()
    tex = tread.node_tree.nodes.new('ShaderNodeTexImage')
    tex.image = image
    shader = tread.node_tree.nodes.get('Principled BSDF')
    tread.node_tree.links.new(tex.outputs['Color'], shader.inputs['Base Color'])


def plate(p, name, slope=0):
    mesh = p.mesh(name)
    uv = mesh.uv_layers.new(name="Grip")
    for loop in mesh.loops:
        x, y, z = mesh.vertices[loop.vertex_index].co
        uv.data[loop.index].uv = (x/.08, (y*cos(slope)+z*sin(slope))/.08)
    return mesh


def ramp():
    p = Part()
    outline = [(1.06,.395),(1.06,.46),(1.8,.018),(1.8,.008)]
    p.prism(tread, 'zy', outline, -.595, .595)
    slope = asin(.442/(.442**2+.74**2)**.5)
    place("BoardingRamp", plate(p, "BoardingRamp", slope))
    p = Part()
    center = Vector((0,.239,1.43))
    rot = Matrix.Rotation(slope,3,'X')
    for s in SIDES:
        p.box(gold, center+rot@Vector((.565*s,.006,0)), (.035,.018,.816), .003, slope)
        p.box(steel, center+rot@Vector((.437*s,.01,-.369)), (.098,.021,.095), .004, slope)
        p.pin(alloy, (.437*s,.45,1.101), 0, .017, .126)
    for i in range(6):
        p.box(alloy, center+rot@Vector((0,.003,(i-2.5)*.112)), (1.017,.01,.022), .002, slope)
    place("RampTrim", p.mesh("RampTrim"))


def basket():
    deck = place("Basket", None, (0,HEIGHT,0))
    p = Part()
    p.box(steel, (0,-.069,0), (1.2,.102,2.2), .013)
    p.box(tread, (0,-.01,0), (1.166,.02,2.166), .004)
    for s in SIDES:
        x = .565*s
        p.box(gold, (x,.039,0), (.049,.103,2.05), .006)
        path = [(x,.036,-1.065)]
        for i in range(9):
            t = i*pi/16
            path.append((x,.93+.12*sin(t),-.945-.12*cos(t)))
        path += [(u,v,-w) for u,v,w in reversed(path)]
        p.tube(path, Vector((1,0,0)), .032)
        p.pin(gold, (x,.53,0), 2, .023, 2.13)
        for z in [-.348,.348]:
            p.box(gold, (x,.554,z), (.044,.946,.044), .005)
            for y in [.087,.53,1.035]:
                p.box(black, (x,y,z), (.069,.094,.08), .009)
                p.pin(alloy, (s*.6,y,z), 0, .01, .008, 6)
        for end in SIDES:
            z = end*1.065
            p.pin(black, (x,.53,z), 1, .036, .076)
            p.box(gold, (x,.058,end*1.014), (.07,.147,.17), .008)
            for shift in [-.036,.036]:
                p.box(black, (s*.6,.058,end*1.014+shift), (.003,.123,.033), tilt=.48)
            for offset in [.15,.51,.884]:
                p.pin(black, (s*.59,.042,end*offset), 0, .009, .006, 6)
            p.prism(black, 'xy', [(s*u, v) for u, v in [
                (.537,.009), (.557,.009), (.593,.107), (.573,.107)]],
                end*1.097, end*1.101)
    p.box(gold, (0,.039,-1.065), (1.065,.103,.052), .005)
    for y, z in [(.53,-1.065),(1.05,-.972)]:
        p.pin(gold, (0,y,z), 0, .026, 1.13)
    # Inward facing single operator station. The cap remains a distinct aim target.
    p.box(steel, (0,.408,-.987), (.132,.816,.088), .01)
    p.box(steel, (0,.045,-.987), (.201,.102,.132), .009)
    p.prism(steel, 'xy', clipped(0,.93,.464,.37,.054), -1.099, -.956, .012)
    p.prism(black, 'xy', clipped(0,.94,.425,.332,.04), -.963, -.935, .007)
    for s in SIDES:
        for end in SIDES:
            p.pin(alloy, (s*.17,.94+end*.118,-.934), 2, .012, .009, 8)
    p.pin(rubber, (0,.94,-.929), 2, .151, .025, 32)
    place("Deck", plate(p, "Deck"), parent=deck)
    p = Part()
    p.round(red, (0,0,0), 2, [(-.045,.124),(-.022,.124),(-.017,.143),
                                (.027,.143),(.04,.134),(.045,.115)], 32)
    place("Operate", p.mesh("Operate"), (0,.94,-.92), parent=deck)
    p = Part()
    path = []
    for x, y, start in [(.416,.898,0),(-.416,.898,1),(-.416,.241,2),(.416,.241,3)]:
        for i in range(7):
            t = pi/2*(start+i/6)
            path.append((x+.074*cos(t),y+.074*sin(t),0))
    # Terminate both ends inside the right latch.
    p.tube([(.49,.57,0)]+path+[(.49,.555,0)], Vector((0,0,1)), .027)
    p.pin(gold, (0,.564,0), 0, .024, .982)
    for s in SIDES:
        for y in [.304,.832]:
            p.box(black, (s*.529,y,0), (.116,.105,.069), .006)
            p.pin(alloy, (s*.527,y,.034), 2, .012, .01, 6)
    place("RearGate", p.mesh("RearGate"), (0,0,1.065), parent=deck)


def arms():
    rise = (HEIGHT-.12-.18)/2
    for side in SIDES:
        for tier in range(2):
            for direction in SIDES:
                p = Part()
                p.prism(steel, 'zy', clipped(0,0,1.457,.065,.022), -.0275,.0275,.004)
                # Outer member owns the centre pin and lower tier owns each knee.
                pivots = [0] if side == direction else []
                pivots += [end*.7 for end in SIDES if tier == 0 or end*direction > 0]
                for z in pivots:
                    x = -direction*.035
                    p.pin(black, (x,0,z), 0,.035,.138)
                    for s in SIDES:
                        p.round(alloy, (x,0,z), 0, [(s*.067,.028),(s*.076,.028),(s*.08,.024)])
                name = f"Arm_{side}_{tier}_{direction}"
                place(name, p.mesh(name), (.43*side+.035*direction,.18+rise*(tier+.5),0),
                      -direction*asin(rise/1.4))


grip_finish()
chassis()
wheels()
ramp()
basket()
arms()
bpy.context.view_layer.update()
for screen in bpy.data.screens:
    for area in screen.areas:
        if area.type == 'VIEW_3D':
            view = area.spaces.active
            view.shading.color_type = 'MATERIAL'
            view.region_3d.view_location = (0,0,1.5)
            view.region_3d.view_distance = 6
bpy.context.preferences.filepaths.save_version = 0
bpy.ops.wm.save_as_mainfile(filepath=str(HERE/"mobile-platform.blend"), compress=True)
bpy.ops.export_scene.gltf(filepath=str(ASSET), export_format='GLB', export_yup=True,
                         export_animations=False, export_cameras=False, export_lights=False)
