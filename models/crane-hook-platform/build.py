"""Build the hook ride in workshop metres (+Y up, -Z forward)."""
from math import cos, pi, radians, sin, tau
from pathlib import Path

import bmesh
import bpy
from mathutils import Vector

HERE = Path(__file__).resolve().parent
ASSET = HERE.parents[1] / "game/workshop/assets/crane-hook-platform.glb"
SIGNS = (-1, 1)
SIDE = 1                         # +1 or -1 along X
PLATFORM_OFFSET = 2.8            # cable to deck centre
PLATFORM_DROP = 1.2
DECK = 1.5
FRAME = .06
DEPTH = .10
BAR_COUNT, CROSS_COUNT = 19, 13
BAR_WIDTH, BAR_DEPTH = .018, .03
CROSS_WIDTH, CROSS_DEPTH = .014, .018
CROSS_RECESS = .003

# Hook, cable seat, sheave cheeks, axle and lower spreader plate.
BLOCK_WIDTH, BLOCK_HEIGHT, BLOCK_DEPTH = .60, .50, .60
SEAT_HEIGHT, SEAT_RADIUS = .06, .13
PLATE_HEIGHT, PLATE_DEPTH = .06, .48
CHEEK_THICKNESS, CHEEK_CUT = .055, .085
SHEAVE_RADIUS, HUB_RADIUS, PIN_RADIUS = .21, .115, .065
HUB_DEPTH, PIN_DEPTH = .025, .016
BOLT_RADIUS, BOLT_DEPTH = .014, .012
BOLT_SPACING = .205
SPOT_DROP, SPOT_RADIUS = .10, .12
SPOT_RIM, SPOT_LIP = .022, .012

# Hanger beams are unit extrusions, scaled only along their length.
ARM_START, ARM_DROP = .19, .24
ARM_HEIGHT, ARM_WIDTH = .12, .14
DROP_WIDTH, DROP_Z = .08, .72
DROP_INSET = DECK/2 + DROP_WIDTH/2

# Rail heights measured from deck surface. The outboard side is open: no gate.
RAIL_INSET, RAIL_HEIGHT, MID_HEIGHT = .05, 1.1, .55
TOE_HEIGHT, TOE_WIDTH = .1, .045
TUBE, MID_TUBE = .032, .023
BEND, BEND_STEPS = .09, 4
COLLAR_RADIUS, COLLAR_HEIGHT = .042, .09

# Rider's controls: a panel leaning back on the front (-Z) rail, toward the hook, so
# the rider watches the load past it. The magnet switch has its own box beside it,
# nearest the load. Positions are at the housings' faces, local to the deck.
PANEL_TILT = radians(35)
PANEL_X, PANEL_Y, PANEL_Z = -.14, 1.0, -.54
PANEL_WIDTH, PANEL_HEIGHT, PANEL_DEPTH = .52, .25, .07
PANEL_BORDER, PANEL_CUT, FASCIA = .018, .035, .015
BUTTON_X, SWITCH_X = -.14, .16
BUTTON_RADIUS, BUTTON_DEPTH, BUTTON_BEZEL = .095, .065, .014
BUTTON_CHAMFER = .012
SWITCH_WIDTH, SWITCH_HEIGHT, SWITCH_DEPTH = .13, .17, .038
SWITCH_BORDER, SWITCH_RISE = .016, .014
MAGNET_X, MAGNET_BOX = -.41, (.17, .22, .05)
# Raised signs on the switches: the gantry's two leaves, a horseshoe magnet.
SIGN_RISE, LEAF = .008, (.03, .1)
SHOE_RADIUS, SHOE_WIDTH, SHOE_LEG, SHOE_TIP = .026, .02, .04, .022
# Struts from the middle rail carry both housings.
STRUT_X, STRUT_WIDTH, STRUT_DEPTH, STRUT_Z = (-.55, -.32, .04), .045, .03, -.63

# Separate receiver unit, parked clear of the hook in the source scene.
LAMP_PARK = .60
LAMP_BASE, LAMP_HEIGHT, LAMP_RADIUS = .20, .20, .085
LAMP_FOOT, LAMP_CAP, LAMP_RIM = .05, .025, .012
COLLISION_WIDTH, COLLISION_EXTRA = .12, .02

HALF = DECK/2
EDGE = HALF - RAIL_INSET
CENTRE = (SIDE*PLATFORM_OFFSET, -PLATFORM_DROP, 0)
SPOT_Y = -BLOCK_HEIGHT - SPOT_DROP
ZERO = (0, 0, 0)
assert SIDE in SIGNS and PLATFORM_OFFSET > HALF + BLOCK_WIDTH/2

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
alloy = finish("Machined steel", "b3b9bf", .7, .32)
lens = finish("Work lamp", "ffe9bd", 0, .25, .75)
red = finish("Operate", "db3729", .04, .3)
blue = finish("Magnet release", "2f7fd6", .06, .36)
tread = finish("Grip plate", "41464e", .34, .68)


def xyz(p):
    return (p[0], -p[2], p[1])


def place(name, mesh=None, at=ZERO, parent=None):
    obj = bpy.data.objects.new(name, mesh)
    scene.collection.objects.link(obj)
    obj.parent = parent
    obj.location = xyz(at)
    if mesh is None:
        obj.empty_display_size = FRAME
    return obj


class Part:
    """One mesh per named part, with independently editable closed islands."""
    def __init__(self):
        self.bm = bmesh.new()
        self.mats = []

    def join(self, sections, mat, smooth=False):
        if mat not in self.mats:
            self.mats.append(mat)
        slot = self.mats.index(mat)
        rings = [[self.bm.verts.new(xyz(p)) for p in section] for section in sections]
        for ring in (rings[0][::-1], rings[-1]):
            self.bm.faces.new(ring).material_index = slot
        for a, b in zip(rings, rings[1:]):
            for i in range(len(a)):
                f = self.bm.faces.new([a[i-1], a[i], b[i], b[i-1]])
                f.smooth = smooth
                f.material_index = slot

    def box(self, mat, at, size, cut=0, axis=2):
        # Clip corners in the plane perpendicular to axis.
        u, v = (axis+1) % 3, (axis+2) % 3
        w, h = size[u]/2, size[v]/2
        outline = [(-w, -h), (w, -h), (w, h), (-w, h)]
        if cut:
            outline = [(-w+cut, -h), (w-cut, -h), (w, -h+cut), (w, h-cut),
                       (w-cut, h), (-w+cut, h), (-w, h-cut), (-w, -h+cut)]
        rings = []
        for sign in SIGNS:
            ring = []
            for x, y in outline:
                p = Vector(at)
                p[axis] += sign*size[axis]/2
                p[u] += x
                p[v] += y
                ring.append(p)
            rings.append(ring)
        self.join(rings, mat)

    def round(self, mat, at, axis, profile, n=12):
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
        sections = []
        for i, p in enumerate(path):
            tangent = Vector(path[min(i+1, len(path)-1)]) - Vector(path[max(i-1, 0)])
            side = tangent.normalized().cross(normal)
            sections.append([Vector(p)+radius*(normal*cos(tau*j/8)+side*sin(tau*j/8))
                             for j in range(8)])
        self.join(sections, gold, smooth=True)

    def emit(self, name, at=ZERO, parent=None):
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
        return place(name, mesh, at, parent)


def hook():
    p = Part()
    y = -(BLOCK_HEIGHT + SEAT_HEIGHT - PLATE_HEIGHT)/2
    height = BLOCK_HEIGHT - SEAT_HEIGHT - PLATE_HEIGHT
    face = BLOCK_DEPTH/2 - HUB_DEPTH - PIN_DEPTH
    p.pin(alloy, (0, -SEAT_HEIGHT/2, 0), 1, SEAT_RADIUS, SEAT_HEIGHT)
    p.pin(black, (0, y, 0), 2, SHEAVE_RADIUS, 2*face - CHEEK_THICKNESS, 16)
    for s in SIGNS:
        p.box(gold, (0, y, s*(face-CHEEK_THICKNESS/2)),
              (BLOCK_WIDTH, height, CHEEK_THICKNESS), CHEEK_CUT)
        p.pin(steel, (0, y, s*(face+HUB_DEPTH/2)), 2, HUB_RADIUS, HUB_DEPTH)
        p.pin(alloy, (0, y, s*(face+HUB_DEPTH+PIN_DEPTH/2)), 2, PIN_RADIUS, PIN_DEPTH, 8)
        for end in SIGNS:
            p.pin(black, (end*BOLT_SPACING, y, s*face), 2, BOLT_RADIUS, BOLT_DEPTH, 6)
    p.box(steel, (0, -BLOCK_HEIGHT+PLATE_HEIGHT/2, 0),
          (BLOCK_WIDTH, PLATE_HEIGHT, PLATE_DEPTH), CHEEK_CUT, axis=1)
    block = p.emit("HookBlock")

    p = Part()
    p.pin(black, (0, (SPOT_DROP+SPOT_LIP)/2, 0), 1, SPOT_RADIUS, SPOT_DROP-SPOT_LIP)
    p.pin(lens, (0, SPOT_LIP/2, 0), 1, SPOT_RADIUS-SPOT_RIM, SPOT_LIP)
    p.emit("FloorSpot", (0, SPOT_Y, 0), block)


def hanger():
    hanger = place("Hanger")
    end = PLATFORM_OFFSET - DROP_INSET
    p = Part()
    p.box(steel, (SIDE*.5, 0, 0), (1, ARM_HEIGHT, ARM_WIDTH))
    arm = p.emit("Arm", (SIDE*ARM_START, -ARM_DROP, 0), hanger)
    arm.scale.x = end - ARM_START

    p = Part()
    p.box(steel, ZERO, (DROP_WIDTH, ARM_HEIGHT, 2*DROP_Z+DROP_WIDTH))
    for s in SIGNS:
        p.box(gold, (0, 0, s*DROP_Z), (DROP_WIDTH+.02, ARM_HEIGHT+.02, DROP_WIDTH+.02))
    header = p.emit("Header", (SIDE*end, -ARM_DROP, 0), hanger)
    for s, name in zip(SIGNS, ("FrontDrop", "BackDrop")):
        p = Part()
        p.box(steel, (0, -.5, 0), (DROP_WIDTH, 1, DROP_WIDTH))
        drop = p.emit(name, (0, 0, s*DROP_Z), header)
        drop.scale.z = PLATFORM_DROP + DEPTH - ARM_DROP  # Blender Z becomes Godot Y


def floor(deck):
    p = Part()
    clear = DECK - 2*FRAME
    for s in SIGNS:
        edge = s*(HALF-FRAME/2)
        p.box(steel, (edge, -DEPTH/2, 0), (FRAME, DEPTH, DECK))
        p.box(steel, (0, -DEPTH/2, edge), (clear, DEPTH, FRAME))
    for i in range(1, BAR_COUNT+1):
        x = clear*(i/(BAR_COUNT+1)-.5)
        p.box(tread, (x, -BAR_DEPTH/2, 0), (BAR_WIDTH, BAR_DEPTH, clear))
    for i in range(1, CROSS_COUNT+1):
        z = clear*(i/(CROSS_COUNT+1)-.5)
        p.box(alloy, (0, -CROSS_RECESS-CROSS_DEPTH/2, z), (clear, CROSS_DEPTH, CROSS_WIDTH))
    p.emit("Floor", parent=deck)


def arc(u, v, start):
    for i in range(BEND_STEPS+1):
        t = pi/2*(start+i/BEND_STEPS)
        yield u+BEND*cos(t), v+BEND*sin(t)


def rails(deck):
    p = Part()
    top = RAIL_HEIGHT - TUBE
    # Collars bear on the deck. Sink the tubes and toe boards into them.
    seat = .002
    for s in SIGNS:
        z = s*EDGE
        p.box(gold, (0, (TOE_HEIGHT+seat)/2, z), (2*EDGE, TOE_HEIGHT-seat, TOE_WIDTH))
        path = [(EDGE, seat, z)]
        for end, quadrant in [(1, 0), (-1, 1)]:
            path.extend((x, y, z) for x, y in arc(end*(EDGE-BEND), top-BEND, quadrant))
        p.tube(path+[(-EDGE, seat, z)], Vector((0, 0, 1)), TUBE)
        p.pin(gold, (0, MID_HEIGHT, z), 0, MID_TUBE, 2*EDGE, 8)
        for end in SIGNS:
            x = end*EDGE
            p.pin(black, (x, MID_HEIGHT, z), 1, COLLAR_RADIUS, COLLAR_HEIGHT)
            p.pin(steel, (x, COLLAR_HEIGHT/2, z), 1, COLLAR_RADIUS, COLLAR_HEIGHT)
    x = -SIDE*EDGE
    p.box(gold, (x, (TOE_HEIGHT+seat)/2, 0), (TOE_WIDTH, TOE_HEIGHT-seat, 2*EDGE))
    # Narrow rails across the viewing side, with the lower rail below the lamp rays.
    for y in (.24, 1.07):
        p.pin(black, (x, y, 0), 2, .014, 2*EDGE, 8)
    p.emit("Rails", parent=deck)


def controls(deck):
    # Housings and caps lie in one tilted frame: +X along the rail, +Z out of the face.
    p = Part()
    p.box(steel, (0, 0, -FASCIA-(PANEL_DEPTH-FASCIA)/2),
          (PANEL_WIDTH, PANEL_HEIGHT, PANEL_DEPTH-FASCIA), PANEL_CUT)
    p.box(black, (0, 0, -FASCIA/2),
          (PANEL_WIDTH-2*PANEL_BORDER, PANEL_HEIGHT-2*PANEL_BORDER, FASCIA), PANEL_CUT)
    p.pin(alloy, (SIDE*BUTTON_X, 0, 0), 2, BUTTON_RADIUS+BUTTON_BEZEL, 2*BUTTON_BEZEL, 20)
    # Conduit joining the magnet box to the panel.
    near = -PANEL_WIDTH/2 + PANEL_CUT
    far = MAGNET_X + MAGNET_BOX[0]/2 - PANEL_CUT
    p.pin(black, (SIDE*(near+far)/2, -.05, -PANEL_DEPTH/2), 0, .014, near-far, 8)
    panel = p.emit("ControlPanel", (SIDE*PANEL_X, PANEL_Y, PANEL_Z), deck)
    panel.rotation_euler.x = -PANEL_TILT

    p = Part()
    r, d, c = BUTTON_RADIUS, BUTTON_DEPTH, BUTTON_CHAMFER
    p.round(red, ZERO, 2, [(-d, r-c), (-d/2, r-c), (-d/2, r), (-c, r), (0, r-c)], 20)
    p.emit("Operate", (SIDE*BUTTON_X, 0, d), panel)

    def switch(name, mat, x, face, sign):
        # The origin, the aim point, is the front of the raised sign.
        p = Part()
        front = -SIGN_RISE
        p.box(mat, (0, 0, front-(SWITCH_DEPTH+SWITCH_RISE)/2),
              (SWITCH_WIDTH, SWITCH_HEIGHT, SWITCH_DEPTH-SWITCH_RISE))
        p.box(black, (0, 0, front-SWITCH_RISE/2),
              (SWITCH_WIDTH-2*SWITCH_BORDER, SWITCH_HEIGHT-2*SWITCH_BORDER, SWITCH_RISE))
        sign(p)
        p.emit(name, (SIDE*x, 0, face+SWITCH_DEPTH+SIGN_RISE), panel)

    def leaves(p):
        for s in SIGNS:
            p.box(alloy, (s*(LEAF[0]/2+.006), 0, -SIGN_RISE/2), (*LEAF, SIGN_RISE))

    def horseshoe(p):
        # Open downwards, over the load it holds.
        inner, outer = SHOE_RADIUS-SHOE_WIDTH/2, SHOE_RADIUS+SHOE_WIDTH/2
        centre = (SHOE_LEG+SHOE_TIP-outer)/2
        path = [(SHOE_RADIUS, centre-SHOE_LEG, 0)]
        path += [(SHOE_RADIUS*cos(pi*i/8), centre+SHOE_RADIUS*sin(pi*i/8), pi*i/8) for i in range(9)]
        path += [(-SHOE_RADIUS, centre-SHOE_LEG, pi)]
        half = SHOE_WIDTH/2
        p.join([[Vector((x+o*cos(t), y+o*sin(t), z)) for o, z in
                 ((-half, -SIGN_RISE), (half, -SIGN_RISE), (half, 0), (-half, 0))]
                for x, y, t in path], blue)
        for s in SIGNS:
            p.box(alloy, (s*SHOE_RADIUS, centre-SHOE_LEG-SHOE_TIP/2, -SIGN_RISE/2),
                  (SHOE_WIDTH, SHOE_TIP, SIGN_RISE))

    # Not safety yellow: the manual's gold cue must stand out on the switches.
    switch("UpperGantry", alloy, SWITCH_X, 0, leaves)
    p = Part()
    p.box(steel, (0, 0, -MAGNET_BOX[2]/2), MAGNET_BOX, PANEL_CUT/2)
    p.emit("MagnetBox", (SIDE*MAGNET_X, 0, 0), panel)
    switch("Magnets", blue, MAGNET_X, 0, horseshoe)

    p = Part()
    for x in STRUT_X:
        p.box(steel, (SIDE*x, (MID_HEIGHT+PANEL_Y)/2, STRUT_Z), (STRUT_WIDTH, PANEL_Y-MID_HEIGHT, STRUT_DEPTH))
        p.box(black, (SIDE*x, MID_HEIGHT, (STRUT_Z-EDGE)/2),
              (STRUT_WIDTH+.02, 2*MID_TUBE+.03, EDGE+STRUT_Z+STRUT_DEPTH+.05))
    p.emit("ControlStruts", parent=deck)


def collisions():
    group = place("Collision")

    def box(name, at, size):
        # Godot reads full box dimensions from the empty's scale.
        obj = place("Collision_"+name, at=at, parent=group)
        obj.empty_display_type = 'CUBE'
        obj.empty_display_size = .5
        obj.scale = (size[0], size[2], size[1])

    x, y, z = CENTRE
    pad = COLLISION_EXTRA
    height = RAIL_HEIGHT + pad
    rail_y = y + height/2
    span = 2*EDGE + COLLISION_WIDTH
    box("Floor", (x, y-DEPTH/2, z), (DECK, DEPTH, DECK))
    for s, name in zip(SIGNS, ("Front", "Back")):
        box("Rail_"+name, (x, rail_y, s*EDGE), (span, height, COLLISION_WIDTH))
    box("Rail_Inboard", (x-SIDE*EDGE, rail_y, z), (COLLISION_WIDTH, height, span))
    box("HookBlock", (0, SPOT_Y/2, 0), (BLOCK_WIDTH+2*pad, -SPOT_Y+2*pad, BLOCK_DEPTH+2*pad))


def landing_lamp():
    p = Part()
    p.box(steel, (0, LAMP_FOOT/2, 0), (LAMP_BASE, LAMP_FOOT, LAMP_BASE), LAMP_RIM, axis=1)
    p.pin(black, (0, LAMP_HEIGHT-LAMP_CAP/2, 0), 1, LAMP_RADIUS+LAMP_RIM, LAMP_CAP)
    lamp = p.emit("LandingLamp", (-SIDE*LAMP_PARK, 0, 0))
    p = Part()
    height = LAMP_HEIGHT-LAMP_FOOT-LAMP_CAP
    p.pin(lens, ZERO, 1, LAMP_RADIUS, height)
    p.emit("Lens", (0, LAMP_FOOT+height/2, 0), lamp)


hook()
hanger()
platform = place("Platform", at=CENTRE)
floor(platform)
rails(platform)
controls(platform)
collisions()
landing_lamp()
bpy.context.view_layer.update()
for screen in bpy.data.screens:
    for area in screen.areas:
        if area.type == 'VIEW_3D':
            view = area.spaces.active
            view.shading.color_type = 'MATERIAL'
            view.region_3d.view_location = xyz((CENTRE[0]/2, CENTRE[1]/2, 0))
            view.region_3d.view_distance = 2*PLATFORM_OFFSET
bpy.context.preferences.filepaths.save_version = 0
bpy.ops.wm.save_as_mainfile(filepath=str(HERE/"crane-hook-platform.blend"), compress=True)
bpy.ops.export_scene.gltf(filepath=str(ASSET), export_format='GLB', export_yup=True,
                         export_animations=False, export_cameras=False, export_lights=False)
