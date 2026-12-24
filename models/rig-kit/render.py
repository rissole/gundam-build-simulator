"""Render the rig kit for review: a contact sheet of every GLB and close-ups
of the five hand controls from the player's eye (1.7 m, 0.8-1.5 m away).

    blender -b --factory-startup --python-exit-code 1 --python models/rig-kit/render.py

Renders the exported GLBs, not the build scene. Demo stands (plain slate
boxes on base plates) carry the face-mounted parts in the close-ups; they
are render-only context. Writes output/renders/*.jpg.
"""
import sys
from math import atan, radians, tan
from pathlib import Path

import bpy
import numpy as np
from mathutils import Matrix, Vector

HERE = Path(__file__).resolve().parent
OUT = HERE / "output"
REN = OUT / "renders"
TILE = 420
SHEET_COLS = 7

C4 = Matrix(((1, 0, 0), (0, 0, -1), (0, 1, 0))).to_4x4()


def bl(p):
    return Vector((p[0], -p[2], p[1]))


def reset(floor=True):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.render.engine = 'BLENDER_EEVEE'
    sc.eevee.taa_render_samples = 48
    sc.view_settings.view_transform = 'Standard'
    sc.view_settings.look = 'None'
    sc.view_settings.exposure = -.25
    sc.render.film_transparent = False
    world = bpy.data.worlds.new("World")
    sc.world = world
    world.use_nodes = True
    bg = world.node_tree.nodes["Background"]
    bg.inputs["Color"].default_value = (.62, .63, .64, 1)
    bg.inputs["Strength"].default_value = .9
    sun = bpy.data.objects.new("Sun", bpy.data.lights.new("Sun", 'SUN'))
    sun.data.energy = 3.2
    sun.data.angle = radians(8)
    sun.rotation_euler = (radians(52), 0, radians(32))
    sc.collection.objects.link(sun)
    fill = bpy.data.objects.new("Fill", bpy.data.lights.new("Fill", 'SUN'))
    fill.data.energy = .8
    fill.data.use_shadow = False
    fill.rotation_euler = (radians(70), 0, radians(-140))
    sc.collection.objects.link(fill)
    if floor:
        bpy.ops.mesh.primitive_plane_add(size=40)
        fl = bpy.context.object
        m = bpy.data.materials.new("Floor")
        m.use_nodes = True
        b = m.node_tree.nodes["Principled BSDF"]
        b.inputs["Base Color"].default_value = (.42, .43, .44, 1)
        b.inputs["Roughness"].default_value = .8
        fl.data.materials.append(m)
    return sc


def mat(name, rgb, rough=.5, metal=.2):
    m = bpy.data.materials.get(name)
    if m:
        return m
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = tuple((int(rgb[i:i+2], 16)/255)**2.2 for i in (0, 2, 4)) + (1,)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    return m


def block(lo, hi, color="58666b", name="Stand"):
    """Render-only context box, Godot coordinates."""
    lo, hi = Vector(lo), Vector(hi)
    bpy.ops.mesh.primitive_cube_add(size=1)
    o = bpy.context.object
    o.name = name
    o.location = bl((lo+hi)/2)
    s = hi - lo
    o.scale = (s.x, s.z, s.y)
    o.data.materials.append(mat("ctx" + color, color))
    return o


def stand(x, z, top, w=.1):
    """A slate column on a base plate from the floor to `top`."""
    block((x-.15, 0, z-.15), (x+.15, .02, z+.15), "39464b")
    block((x-w/2, .02, z-w/2), (x+w/2, top, z+w/2))


def place(name, at=(0, 0, 0), m=None):
    before = set(bpy.context.scene.objects)
    bpy.ops.import_scene.gltf(filepath=str(OUT/f"{name}.glb"))
    new = [o for o in bpy.context.scene.objects if o not in before]
    roots = [o for o in new if o.parent is None or o.parent not in new]
    g = Matrix.Translation(Vector(at)) @ (m if m is not None else Matrix.Identity(4))
    T = C4 @ g @ C4.inverted()
    for o in roots:
        o.matrix_world = T @ o.matrix_world
    bpy.context.view_layer.update()
    return new


def node(objs, name):
    for o in objs:
        if o.name.split(".")[0] == name:
            return o
    raise KeyError(name)


def mount_matrix(objs, name):
    """World matrix (Godot space) of an empty, for stacking GLBs."""
    o = node(objs, name)
    return C4.inverted() @ o.matrix_world @ C4


def camera(eye, target, fov=40, res=(TILE, TILE)):
    sc = bpy.context.scene
    cam = bpy.data.objects.new("Cam", bpy.data.cameras.new("Cam"))
    sc.collection.objects.link(cam)
    cam.location = bl(eye)
    d = bl(target) - bl(eye)
    cam.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
    cam.data.sensor_fit = 'VERTICAL'
    cam.data.angle = radians(fov)
    cam.data.clip_start = .02
    sc.camera = cam
    sc.render.resolution_x, sc.render.resolution_y = res
    sc.render.resolution_percentage = 100
    return cam


def label(cam, text, fov):
    cu = bpy.data.curves.new("Label", 'FONT')
    cu.body = text
    cu.align_x = 'CENTER'
    cu.size = .055*tan(radians(fov)/2)/.36
    o = bpy.data.objects.new("Label", cu)
    bpy.context.scene.collection.objects.link(o)
    o.parent = cam
    o.location = (0, -.9*tan(radians(fov)/2), -1)
    o.visible_shadow = False
    m = bpy.data.materials.new("LabelInk")
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (.03, .03, .035, 1)
    b.inputs["Roughness"].default_value = 1
    cu.materials.append(m)


def render(path):
    sc = bpy.context.scene
    sc.render.filepath = str(path)
    sc.render.image_settings.file_format = 'PNG' if str(path).endswith(".png") else 'JPEG'
    if not str(path).endswith(".png"):
        sc.render.image_settings.quality = 88
    bpy.ops.render.render(write_still=True)


def bounds(objs):
    pts = []
    for o in objs:
        if o.type == 'MESH':
            pts += [o.matrix_world @ Vector(c) for c in o.bound_box]
    lo = Vector([min(p[i] for p in pts) for i in range(3)])
    hi = Vector([max(p[i] for p in pts) for i in range(3)])
    # Back to Godot axes.
    glo, ghi = Vector((lo.x, lo.z, -hi.y)), Vector((hi.x, hi.z, -lo.y))
    return glo, ghi


def frame_tile(objs, text, view=(1.0, .75, 1.35), fov=30, pad=1.12):
    lo, hi = bounds(objs)
    c = (lo+hi)/2
    r = (hi-lo).length/2
    d = Vector(view).normalized()
    dist = r*pad/tan(radians(fov)/2)
    cam = camera(c + d*dist, c, fov)
    label(cam, text, fov)


TILES = [
    ("swing_ram", "swing_ram"), ("clatter_bar", "clatter_bar"),
    ("grab_handle", "grab_handle"), ("lock_pin", "lock_pin"), ("brace_slide", "brace_slide"),
    ("jog_lever", "jog_lever"), ("jog_lever_console", "jog_lever_console"),
    ("selector_table", "selector_table"), ("selector_3way", "selector_3way"),
    ("hand_wheel", "hand_wheel"), ("toggle_clamp", "toggle_clamp"), ("toggle_clamp_hold", "toggle_clamp_hold"),
    ("control_post", "control_post"), ("console_pedestal", "console_pedestal"),
    ("cylinder", "cylinder"), ("clevis_bracket", "clevis_bracket"), ("lead_screw", "lead_screw"),
    ("slewing_ring", "slewing_ring"), ("rail_carriage", "rail_carriage"), ("valve_block", "valve_block"),
    ("status_lamp", "status_lamp"), ("rail_post", "rail_post"), ("handrail_bay", "handrail_bay"),
    ("stair_tread", "stair_tread"), ("stringer_foot_plate", "stringer_foot_plate"),
    ("stair_flight", "stair_flight"), ("landing", "landing"),
    ("t_bar", "t_bar"), ("jog_lever_side", "jog_lever_side"), ("jog_lever_top", "jog_lever_top"),
    ("lift_buttons", "lift_buttons"), ("tip_ring", "tip_ring"),
]


def assembly_post(sel=False):
    post = place("control_post")
    ctl = place("selector_table" if sel else "jog_lever", m=mount_matrix(post, "Mount_Control"))
    return post + ctl


def assembly_console():
    con = place("console_pedestal")
    objs = list(con)
    for i in (1, 2, 3):
        objs += place("jog_lever_console", m=mount_matrix(con, f"Mount_{i}"))
    return objs


def assembly_stair():
    return place("stair_flight") + place("landing", (0, 0, -1.5))


def sheet():
    REN.mkdir(parents=True, exist_ok=True)
    tiles = []
    listed = {n for n, _ in TILES}
    rest = [(g.stem, g.stem) for g in sorted((REN.parent).glob("*.glb")) if g.stem not in listed]
    jobs = [(n, lambda n=n: place(n), t) for n, t in rest + list(TILES)] + [
        ("asm_post", assembly_post, "post + jog_lever"),
        ("asm_console", assembly_console, "console + 3 levers"),
        ("asm_stair", assembly_stair, "stair_flight + landing"),
    ]
    scratch = REN / "_tiles"
    scratch.mkdir(exist_ok=True)
    for key, build, text in jobs:
        reset(floor=key.startswith("asm"))
        objs = build()
        view = (1.0, .75, 1.35)
        if key in ("slewing_ring",):
            view = (.7, .5, 1.4)
        frame_tile(objs, text, view, pad=1.3 if key.startswith("asm") or key == "landing" else 1.12)
        p = scratch / f"{key}.png"
        render(p)
        tiles.append(p)
    rows = (len(tiles) + SHEET_COLS - 1)//SHEET_COLS
    canvas = np.ones((rows*TILE, SHEET_COLS*TILE, 4), dtype=np.float32)
    for k, p in enumerate(tiles):
        img = bpy.data.images.load(str(p))
        px = np.array(img.pixels[:], dtype=np.float32).reshape(TILE, TILE, 4)
        r, c = divmod(k, SHEET_COLS)
        canvas[(rows-1-r)*TILE:(rows-r)*TILE, c*TILE:(c+1)*TILE] = px
        bpy.data.images.remove(img)
    out = bpy.data.images.new("Sheet", SHEET_COLS*TILE, rows*TILE)
    out.pixels[:] = canvas.ravel()
    out.filepath_raw = str(REN/"contact-sheet.jpg")
    out.file_format = 'JPEG'
    bpy.context.scene.render.image_settings.quality = 88
    out.save()
    for p in tiles:
        p.unlink()
    scratch.rmdir()


def closeups():
    REN.mkdir(parents=True, exist_ok=True)
    res = (1200, 900)
    fov = 42
    # 1 Grab handle: the brace slide on a stand, handle at about 1.0 m.
    reset()
    stand(0, 0, .86, .12)
    block((-.3, .86, -.1), (.35, .89, .1))
    place("brace_slide", (0, .89, 0))
    camera((.75, 1.7, .75), (.15, 1.0, 0), fov, res)
    render(REN/"closeup-grab-handle.jpg")
    # 2 Jog lever on its post.
    reset()
    assembly_post()
    camera((.8, 1.7, .95), (0, .66, .08), 40, res)
    render(REN/"closeup-jog-lever.jpg")
    # 3 Selector (table gate) on its post.
    reset()
    assembly_post(sel=True)
    camera((.8, 1.7, .95), (0, .64, .1), 40, res)
    render(REN/"closeup-selector.jpg")
    # 4 Hand wheel on the lead screw's end bearing, axis at 1.05 m.
    reset()
    ya = 1.05
    bed = ya - .075
    for x in (-.3, .3):
        stand(x, 0, bed)
    ls = place("lead_screw", (0, bed, 0))
    place("hand_wheel", m=mount_matrix(ls, "Mount_Wheel"))
    camera((1.35, 1.7, .55), (.45, 1.0, 0), fov, res)
    render(REN/"closeup-hand-wheel.jpg")
    # 4b The same wheel from its stand: on the axis, 0.8 m from the rim, 1.7 m eye.
    camera((1.35, 1.7, 0), (.55, 1.0, 0), 45, (900, 700))
    render(REN/"closeup-hand-wheel-stand.jpg")
    # 5 Toggle clamps on a jaw beam: hold-down (T2) left, push (foot H4/H5) right.
    reset()
    top = 1.0
    for x in (-.45, .45):
        stand(x, -.2, top-.12, .12)
    block((-.6, top-.12, -.5), (.6, top, .05))
    place("toggle_clamp_hold", (-.25, top, 0))
    block((-.33, top, -.32), (-.17, top+.065, -.18), "d2c8bc", "Work")
    place("toggle_clamp", (.25, top, .0))
    block((.18, top, -.45), (.32, top+.11, -.37), "f6ad22", "Jaw")
    camera((.25, 1.7, .95), (0, top, -.12), fov, res)
    render(REN/"closeup-toggle-clamp.jpg")


argv = sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else ["sheet", "closeups"]
if "sheet" in argv:
    sheet()
if "closeups" in argv:
    closeups()
