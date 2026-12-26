"""Build the gantry control station in workshop metres (+Y up, +Z toward the apron).

One station per gantry level, saddle-clamped on the hinge apron's front guard
rail: a mushroom push button in a guarded collar with a pilot lamp ring, and a
mimic display whose two yellow leaves show the gantry front in plan view
(across = closed, raised = open). The game moves `Button`, `LeafLeft`,
`LeafRight` and tints `Lamp`; everything else is fixed.
"""
from math import asin, cos, pi, radians, sin, tau
from pathlib import Path

import bmesh
import bpy
from mathutils import Matrix, Vector

HERE = Path(__file__).resolve().parent
ASSET = HERE.parents[1] / "game/workshop/assets/gantry-button.glb"
SIGNS = (-1, 1)
ZERO = (0, 0, 0)

# The origin is on the deck under the rail, in the rail's apron-side face.
RAIL_Y, RAIL_Z, RAIL = 1.06, -.04, .08          # guard top rail centre and section
SADDLE_X, SADDLE_LENGTH, SADDLE_WALL, SADDLE_DROP = .10, .06, .008, .05
UBOLT_RADIUS = .006
BASE_THICKNESS = .015
BODY_X, BODY_TOP, BODY_BACK, BODY_FRONT, BODY_CUT = .16, 1.42, -.13, .05, .01
BEZEL_X, BEZEL_BOTTOM, BEZEL_TOP, BEZEL_DEPTH = .15, 1.14, 1.405, .006
PLATE_X, PLATE_BOTTOM, PLATE_TOP, PLATE_DEPTH = .135, 1.15, 1.185, .003
BUTTON_Y = 1.29                                   # mushroom axis height
COLLAR_OUTER, COLLAR_INNER, COLLAR_TOP = .074, .057, .080
LAMP_INNER, LAMP_OUTER, LAMP_TOP = .058, .066, .086
STEM_RADIUS, HEAD_RADIUS, SKIRT_BOTTOM, SKIRT_TOP, HEAD_TOP = .022, .05, .092, .104, .124
PRESS_TRAVEL = .012                               # the game's press stroke, for the README
BOSS_RADIUS, BOSS_HEIGHT = .035, .02
DISPLAY_YAW, DISPLAY_TILT = -25, -12              # face turned toward the lift, tipped up
HOUSING_X, HOUSING_HEIGHT, HOUSING_BACK, HOUSING_FRONT = .15, .17, -.045, .035
WINDOW_X, WINDOW_BOTTOM, WINDOW_TOP, WINDOW_RECESS = .13, .02, .15, .012
HINGE_X, HINGE_Y, LEAF_LENGTH, LEAF_WIDTH, LEAF_THICKNESS = .105, .045, .092, .026, .006

BASE_Y = RAIL_Y + RAIL/2 + SADDLE_WALL
BODY_BOTTOM = BASE_Y + BASE_THICKNESS
BODY_Z = (BODY_BACK + BODY_FRONT)/2               # over the rail's centre line
DISPLAY_AT = (0, BODY_TOP + BOSS_HEIGHT, BODY_Z)
assert abs(BODY_Z - RAIL_Z) < 1e-9
assert HEAD_TOP < .13, "the button must stay off the apron walkway"
assert HINGE_Y + LEAF_LENGTH < WINDOW_TOP and HINGE_X + LEAF_WIDTH/2 < WINDOW_X


def xyz(p):
    return (p[0], -p[2], p[1])


# Godot (x, y, z) to Blender (x, -z, y) and back, for node transforms.
AXES = Matrix(((1, 0, 0, 0), (0, 0, -1, 0), (0, 1, 0, 0), (0, 0, 0, 1)))


def finish(name, rgb, metal=0, rough=.45, glow=0):
    mat = bpy.data.materials.new(name)
    rgba = tuple((int(rgb[i:i+2], 16)/255)**2.2 for i in (0, 2, 4)) + (1,)
    mat.diffuse_color = rgba
    mat.metallic = metal
    mat.roughness = rough
    shader = mat.node_tree.nodes.get("Principled BSDF")
    shader.inputs["Base Color"].default_value = rgba
    shader.inputs["Metallic"].default_value = metal
    shader.inputs["Roughness"].default_value = rough
    shader.inputs["Emission Color"].default_value = rgba
    shader.inputs["Emission Strength"].default_value = glow
    return mat


def materials():
    """The rig palette (design/game/rig-redesign/language.md, B1)."""
    return {
        "slate": finish("Slate enamel", "5d6a78", .1, .5),
        "deep": finish("Deep slate", "39464b", .1, .55),
        "yellow": finish("Safety yellow", "f6ad22", .06, .36),
        "graphite": finish("Graphite", "31363e", .12, .5),
        "rubber": finish("Black rubber", "1c2025", 0, .7),
        "steel": finish("Machined steel", "b3b9bf", .7, .32),
        "lamp": finish("Pilot lamp", "7fd47a", 0, .25, 2.0),
    }


def place(name, mesh=None, matrix=None, parent=None):
    """`matrix` is the node's local transform in Godot axes."""
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.scene.collection.objects.link(obj)
    obj.parent = parent
    obj.matrix_basis = AXES @ (matrix or Matrix.Identity(4)) @ AXES.inverted()
    if mesh is None:
        obj.empty_display_size = .03
    return obj


def at(p):
    return Matrix.Translation(Vector(p))


class Part:
    """One mesh per named part, built from closed lofted islands."""
    def __init__(self):
        self.bm = bmesh.new()
        self.mats = []

    def _slot(self, mat):
        if mat not in self.mats:
            self.mats.append(mat)
        return self.mats.index(mat)

    def join(self, sections, mat, smooth=False):
        slot = self._slot(mat)
        rings = [[self.bm.verts.new(xyz(p)) for p in section] for section in sections]
        for ring in (rings[0][::-1], rings[-1]):
            self.bm.faces.new(ring).material_index = slot
        for a, b in zip(rings, rings[1:]):
            for i in range(len(a)):
                f = self.bm.faces.new([a[i-1], a[i], b[i], b[i-1]])
                f.smooth = smooth
                f.material_index = slot

    def box(self, mat, centre, size, cut=0, axis=2):
        # Clip the corners in the plane perpendicular to axis; cut both ends too.
        u, v = (axis+1) % 3, (axis+2) % 3
        w, h = size[u]/2, size[v]/2

        def outline(inset):
            c = cut
            if not c:
                return [(-w+inset, -h+inset), (w-inset, -h+inset), (w-inset, h-inset), (-w+inset, h-inset)]
            return [(-w+c, -h+inset), (w-c, -h+inset), (w-inset, -h+c), (w-inset, h-c),
                    (w-c, h-inset), (-w+c, h-inset), (-w+inset, h-c), (-w+inset, -h+c)]

        stations = [(-size[axis]/2, 0), (size[axis]/2, 0)]
        if cut:
            d = size[axis]/2
            stations = [(-d, cut*.6), (-d+cut*.6, 0), (d-cut*.6, 0), (d, cut*.6)]
        rings = []
        for offset, inset in stations:
            ring = []
            for x, y in outline(inset):
                p = Vector(centre)
                p[axis] += offset
                p[u] += x
                p[v] += y
                ring.append(p)
            rings.append(ring)
        self.join(rings, mat)

    def turned(self, mat, centre, axis, profile, n=24):
        """A solid of revolution: (axial offset, radius) pairs."""
        rings = []
        for offset, radius in profile:
            ring = []
            for i in range(n):
                p = Vector(centre)
                p[axis] += offset
                p[(axis+1) % 3] += radius*cos(tau*i/n)
                p[(axis+2) % 3] += radius*sin(tau*i/n)
                ring.append(p)
            rings.append(ring)
        self.join(rings, mat, smooth=n > 8)

    def annulus(self, mat, centre, axis, inner, outer, z0, z1, n=32, chamfer=0):
        """A ring with a through bore, as one closed island."""
        slot = self._slot(mat)
        profile = [(z0, inner), (z0, outer), (z1-chamfer, outer), (z1, outer-chamfer), (z1, inner)]
        if not chamfer:
            profile = [(z0, inner), (z0, outer), (z1, outer), (z1, inner)]
        rings = []
        for i in range(n):
            a = tau*i/n
            ring = []
            for offset, radius in profile:
                p = Vector(centre)
                p[axis] += offset
                p[(axis+1) % 3] += radius*cos(a)
                p[(axis+2) % 3] += radius*sin(a)
                ring.append(self.bm.verts.new(xyz(p)))
            rings.append(ring)
        m = len(profile)
        for i in range(n):
            a, b = rings[i-1], rings[i]
            for j in range(m):
                f = self.bm.faces.new([a[j-1], a[j], b[j], b[j-1]])
                f.material_index = slot
                f.smooth = False

    def tube(self, mat, path, radius, n=8):
        sections = []
        for i, p in enumerate(path):
            tangent = (Vector(path[min(i+1, len(path)-1)]) - Vector(path[max(i-1, 0)])).normalized()
            normal = Vector((1, 0, 0)) if abs(tangent.x) < .9 else Vector((0, 1, 0))
            side = tangent.cross(normal).normalized()
            normal = side.cross(tangent).normalized()
            sections.append([Vector(p)+radius*(normal*cos(tau*j/n)+side*sin(tau*j/n)) for j in range(n)])
        self.join(sections, mat, smooth=True)

    def emit(self, name, matrix=None, parent=None):
        bm = self.bm
        bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
        assert all(e.is_manifold for e in bm.edges), name
        for e in bm.edges:
            if len({f.smooth for f in e.link_faces}) > 1:
                e.smooth = False
        mesh = bpy.data.meshes.new(name)
        for mat in self.mats:
            mesh.materials.append(mat)
        bm.to_mesh(mesh)
        bm.free()
        mesh.update()
        assert not mesh.validate(), name
        return place(name, mesh, matrix, parent)


def mount(p, m):
    """Two saddle clamps over the rail, each held by a U-bolt under it, and the base plate."""
    top, bottom = RAIL_Y + RAIL/2, RAIL_Y - RAIL/2
    for s in SIGNS:
        x = s*SADDLE_X
        p.box(m["deep"], (x, top+SADDLE_WALL/2, RAIL_Z), (SADDLE_LENGTH, SADDLE_WALL, RAIL+2*SADDLE_WALL))
        for side in SIGNS:
            z = RAIL_Z + side*(RAIL/2+SADDLE_WALL/2)
            p.box(m["deep"], (x, top-SADDLE_DROP/2, z), (SADDLE_LENGTH, SADDLE_DROP, SADDLE_WALL))
        # U-bolt under the rail: legs up through the saddle cheeks' outer faces, nuts on the plate.
        leg = RAIL/2 + SADDLE_WALL + UBOLT_RADIUS
        under = bottom - UBOLT_RADIUS
        path = [(x, top-SADDLE_DROP+.004, RAIL_Z-leg), (x, under+.012, RAIL_Z-leg), (x, under+.003, RAIL_Z-leg+.006),
                (x, under, RAIL_Z-leg+.015), (x, under, RAIL_Z+leg-.015), (x, under+.003, RAIL_Z+leg-.006),
                (x, under+.012, RAIL_Z+leg), (x, top-SADDLE_DROP+.004, RAIL_Z+leg)]
        p.tube(m["steel"], path, UBOLT_RADIUS)
    p.box(m["deep"], (0, BASE_Y+BASE_THICKNESS/2, BODY_Z), (2*BODY_X+.02, BASE_THICKNESS, BODY_FRONT-BODY_BACK+.02), .004, axis=1)


def enclosure(p, m):
    height = BODY_TOP - BODY_BOTTOM
    p.box(m["slate"], (0, BODY_BOTTOM+height/2, BODY_Z), (2*BODY_X, height, BODY_FRONT-BODY_BACK), BODY_CUT)
    # Cover hinges on the west side and a latch on the east.
    for y in (BODY_BOTTOM+.05, BODY_TOP-.05):
        p.turned(m["steel"], (-BODY_X-.006, y, BODY_FRONT-.012), 1, [(-.025, .006), (.025, .006)], 8)
    p.box(m["graphite"], (BODY_X+.006, (BODY_BOTTOM+BODY_TOP)/2, BODY_FRONT-.02), (.012, .05, .02), .003)
    # Front bezel and the stamped name plate.
    p.box(m["deep"], (0, (BEZEL_BOTTOM+BEZEL_TOP)/2, BODY_FRONT+BEZEL_DEPTH/2),
          (2*BEZEL_X, BEZEL_TOP-BEZEL_BOTTOM, BEZEL_DEPTH), .004)
    face = BODY_FRONT + BEZEL_DEPTH
    p.box(m["graphite"], (0, (PLATE_BOTTOM+PLATE_TOP)/2, face+PLATE_DEPTH/2),
          (2*PLATE_X, PLATE_TOP-PLATE_BOTTOM, PLATE_DEPTH), .002)
    for s in SIGNS:
        p.turned(m["steel"], (s*(PLATE_X-.012), (PLATE_BOTTOM+PLATE_TOP)/2, face+PLATE_DEPTH), 2,
                 [(0, .005), (.002, .004)], 8)
        for y in (BEZEL_BOTTOM+.012, BEZEL_TOP-.012):
            p.turned(m["steel"], (s*(BEZEL_X-.012), y, face), 2, [(0, .006), (.003, .005)], 8)
    # Guarded collar around the mushroom; the lamp ring sits in its top.
    p.annulus(m["graphite"], (0, BUTTON_Y, 0), 2, COLLAR_INNER, COLLAR_OUTER, face, COLLAR_TOP, 32, .006)
    # Cable gland under the body.
    p.turned(m["graphite"], (BODY_X-.05, BODY_BOTTOM, BODY_Z-.03), 1, [(-.0, .012), (-.012, .012), (-.018, .008)], 12)
    # Swivel boss for the display head.
    p.turned(m["deep"], (0, BODY_TOP, BODY_Z), 1, [(0, BOSS_RADIUS+.008), (.006, BOSS_RADIUS+.008), (.006, BOSS_RADIUS), (BOSS_HEIGHT, BOSS_RADIUS)], 20)


def lamp(m):
    p = Part()
    p.annulus(m["lamp"], ZERO, 2, LAMP_INNER, LAMP_OUTER, COLLAR_TOP-.004, LAMP_TOP, 32)
    return p


def button(m):
    """Mushroom head and stem; local origin on the button axis in the bezel face plane."""
    p = Part()
    face = BODY_FRONT + BEZEL_DEPTH
    p.turned(m["steel"], ZERO, 2, [(face, STEM_RADIUS), (SKIRT_BOTTOM+.002, STEM_RADIUS)], 16)
    cap = HEAD_TOP - SKIRT_TOP
    sphere = (HEAD_RADIUS**2 + cap**2)/(2*cap)
    profile = [(SKIRT_BOTTOM, HEAD_RADIUS-.004), (SKIRT_BOTTOM+.003, HEAD_RADIUS), (SKIRT_TOP, HEAD_RADIUS)]
    start = asin(HEAD_RADIUS/sphere)
    for i in range(1, 6):
        a = start*(1-i/6)
        profile.append((HEAD_TOP-sphere*(1-cos(a)), sphere*sin(a)))
    profile.append((HEAD_TOP, 0.004))
    p.turned(m["rubber"], ZERO, 2, profile, 32)
    return p


def display_frame():
    yaw = Matrix.Rotation(radians(DISPLAY_YAW), 4, 'Y')
    tilt = Matrix.Rotation(radians(DISPLAY_TILT), 4, 'X')
    return at(DISPLAY_AT) @ yaw @ tilt


def housing(p, m):
    """Display housing in display-local axes: the face looks along +Z."""
    window_face = HOUSING_FRONT - WINDOW_RECESS
    p.box(m["slate"], (0, HOUSING_HEIGHT/2, (window_face+HOUSING_BACK)/2), (2*HOUSING_X, HOUSING_HEIGHT, window_face-HOUSING_BACK), .008)
    # Graphite face inside a black bezel frame that stands proud by the recess depth.
    p.box(m["graphite"], (0, (WINDOW_BOTTOM+WINDOW_TOP)/2, window_face+.0005), (2*WINDOW_X+.004, WINDOW_TOP-WINDOW_BOTTOM+.004, .001))
    z = window_face + WINDOW_RECESS/2
    side = HOUSING_X - WINDOW_X
    for s in SIGNS:
        p.box(m["graphite"], (s*(WINDOW_X+side/2), HOUSING_HEIGHT/2, z), (side, HOUSING_HEIGHT, WINDOW_RECESS), .002)
    p.box(m["graphite"], (0, WINDOW_BOTTOM/2, z), (2*WINDOW_X, WINDOW_BOTTOM, WINDOW_RECESS))
    p.box(m["graphite"], (0, (WINDOW_TOP+HOUSING_HEIGHT)/2, z), (2*WINDOW_X, HOUSING_HEIGHT-WINDOW_TOP, WINDOW_RECESS))
    # Rain hood over the window.
    p.box(m["slate"], (0, HOUSING_HEIGHT+.003, HOUSING_FRONT-.012), (2*HOUSING_X+.01, .006, .05), .002)


def leaf(m, side):
    """A leaf in its hinge frame, closed (pointing at the window's centre line)."""
    p = Part()
    face = HOUSING_FRONT - WINDOW_RECESS + .001
    assert face + LEAF_THICKNESS + .003 <= HOUSING_FRONT
    inward = -side
    p.box(m["yellow"], (inward*LEAF_LENGTH/2, 0, face+LEAF_THICKNESS/2), (LEAF_LENGTH, LEAF_WIDTH, LEAF_THICKNESS), .004)
    p.turned(m["steel"], (0, 0, face+LEAF_THICKNESS), 2, [(0, .011), (.002, .009)], 16)
    return p


def build_station(m, display="mimic", name=None):
    """The game asset has no root node: its parts sit at the scene root. `name`
    groups a copy under an empty, for design renders."""
    root = place(name) if name else None
    p = Part()
    mount(p, m)
    enclosure(p, m)
    p.emit("Station", parent=root)
    lamp(m).emit("Lamp", at((0, BUTTON_Y, 0)), root)
    button(m).emit("Button", at((0, BUTTON_Y, 0)), root)
    frame = place("Display", matrix=display_frame(), parent=root)
    p = Part()
    housing(p, m)
    p.emit("Housing", parent=frame)
    if display == "mimic":
        for side, label in ((-1, "LeafLeft"), (1, "LeafRight")):
            leaf(m, side).emit(label, at((side*HINGE_X, HINGE_Y, 0)), frame)
    return root


def save_and_export():
    bpy.context.view_layer.update()
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=str(HERE/"gantry-button.blend"), compress=True)
    bpy.ops.export_scene.gltf(filepath=str(ASSET), export_format='GLB', export_yup=True,
                             export_animations=False, export_cameras=False, export_lights=False)


def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.unit_settings.system = 'METRIC'
    scene.view_settings.view_transform = 'AgX'


if __name__ == "__main__":
    reset()
    build_station(materials())
    save_and_export()
