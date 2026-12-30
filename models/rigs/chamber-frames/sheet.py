"""The picture sheet by which the two turning frames are judged: the real chamber and rings in them.

    blender -b --factory-startup --python-exit-code 1 --python models/rigs/chamber-frames/sheet.py -- [FOLDER]

FOLDER holds frame_hanger.glb, frame_rim.glb, frame_ring.glb, guide_pad.glb and flare_marks.glb (default output/ beside this
script); writes FOLDER/chamber_frames.jpg. World is Y up, the player and the crane's rider on the +Z side. Rows, left to right:

    chamber  upright in its frame      | lifted, half turned        | turned over on its pads, frame off
    rings    on the ring stand         | half turned                | on the flare, hooks dropped and folded
    close    a bearing shut, open, cut | a hook, cut; pad and stool | hub and index pin; the two marks
"""
import importlib.util
import json
import sys
from functools import cache
from math import atan2, cos, degrees, radians, sin
from pathlib import Path
from tempfile import TemporaryDirectory

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
WORKSHOP = ROOT/"models"/"workshop"


def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


base = load("chamber_sheet", WORKSHOP/"chamber_sheet.py")      # light, materials, placing GLB nodes
fit = load("chamber_frames_fit", HERE/"fit.py")                 # the real chamber and rings from the game's exports
import bmesh
import bpy
import numpy as np
from mathutils import Matrix

kit, rot, bring, C4, C4I = base.kit, base.rot, base.bring, base.C4, base.C4I
SPEC = json.loads((HERE/"spec.json").read_text())
GAME, FIT, MODELS = SPEC["game"], SPEC["fit"], SPEC["models"]
X, Y, Z = (1, 0, 0), (0, 1, 0), (0, 0, 1)

PIVOT_A = FIT["body"]["pivot_A"]                                # chamber frame: x = P, y = A - PIVOT_A, z = -Q
U0, W0 = FIT["pair"]["pivot"]                                   # ring frame: x = V, y = W - W0, z = U - U0
BED = GAME["pads"]["y"]
FLARE_END = -1.935 - PIVOT_A                                    # the flare's wide end in the chamber frame
UPRIGHT = (0, BED+.14-FLARE_END, 0)                             # the flare on the stools
OVER = (0, BED+.14+(-.9-PIVOT_A), 0)                            # turned over, the guides' face A -.9 on the pads
STOOL_R = .425
STAND_PIVOT = 1.45                                              # ring_stand.glb's origin, as in the hall
# ring_stand's own origin is at U .018, W .207, so a level ring on it has its frame's origin here.
ON_STAND = (-.058, STAND_PIVOT+.008, 0)
BELL_TURN, BELL_AT = fit.B.kit.BELL[1]
# The crane's slew when the rings go on the turned-over flare: 90 at pickup plus WB4's slew, from the engine's cant.
SLEWED = 90+(360-degrees(atan2(BELL_TURN[1][0], BELL_TURN[0][0]))) % 360-180

TINT = (("rubber", "2b2d30"), ("copper", "a8643c"), ("bronze", "8f7040"), ("brass", "a08446"), ("ceramic", "bdb7a8"),
        ("alumin", "aab0b4"), ("titan", "737b83"), ("", "868c91"))
FOLDER = HERE/"output"


def at(x, y, z):
    return Matrix.Translation((x, y, z))


@cache
def pieces(group):
    """The real engine's pieces in their frame's own axes: 'body' for the chamber collar, 'pair' for the rings'."""
    out = []
    for uid, material in fit.parts(group):
        verts, tris = fit.B.mesh(uid)
        if group == "body":
            verts = [(p, a-PIVOT_A, -q) for p, q, a in verts]
        else:
            verts = [(v, w-W0, u-U0) for u, v, w in map(fit.B.W.level, verts)]
        out.append((uid, next(t for k, t in TINT if k in material), verts, tris))
    return out


def paint(tint, section):
    """The robot's part in one plain colour. With `section` its inside is flat tan, so a clipped solid reads as a section."""
    name = ("Cut " if section else "Robot ")+tint
    made = name not in bpy.data.materials
    m = kit["mat"](name, tint, .45, .35)
    if section and made:
        tree = m.node_tree
        inside, flat, mix = (tree.nodes.new("ShaderNode"+t) for t in ("NewGeometry", "Emission", "MixShader"))
        flat.inputs["Color"].default_value = (.50, .33, .17, 1)
        tree.links.new(inside.outputs["Backfacing"], mix.inputs[0])
        tree.links.new(tree.nodes["Principled BSDF"].outputs[0], mix.inputs[1])
        tree.links.new(flat.outputs[0], mix.inputs[2])
        tree.links.new(mix.outputs[0], next(n for n in tree.nodes if n.type == "OUTPUT_MATERIAL").inputs["Surface"])
    return m


def engine(group, place, section=False):
    for uid, tint, verts, tris in pieces(group):
        mesh = bpy.data.meshes.new(uid)
        mesh.from_pydata([kit["bl"](p) for p in verts], [], tris)
        weld = bmesh.new()
        weld.from_mesh(mesh)
        bmesh.ops.remove_doubles(weld, verts=weld.verts, dist=1e-5)
        weld.to_mesh(mesh)
        weld.free()
        for face in mesh.polygons:
            face.use_smooth = True
        mesh.set_sharp_from_angle(angle=radians(40))
        mesh.materials.append(paint(tint, section))
        o = bpy.data.objects.new(uid, mesh)
        bpy.context.scene.collection.objects.link(o)
        o.matrix_world = C4 @ place @ C4I


def nodes(file, places):
    """Bring a GLB and put each node where places[name] says; a node with no place is left out."""
    seen = set()

    def where(name):
        seen.add(name)
        return places.get(name, [])

    bring(FOLDER/f"{file}.glb", where)
    missing = sorted(set(places)-seen)
    assert not missing, f"{file}.glb has no node {missing}"


def hanger(centre, yaw=0, pull=False):
    """The bridge stays with the magnets; the yoke slews under it with its two index pins."""
    yoke = centre @ rot(Y, yaw)
    out = at(*MODELS["frame_hanger"]["Index"]["travel"]) if pull else Matrix.Identity(4)
    nodes("frame_hanger", {"Bridge": [centre], "Yoke": [yoke], "Index": [yoke @ out, yoke @ rot(Y, 180) @ out]})


def rim(load, shut=True):
    fingers = GAME["fingers"]
    places = {"Collar": [load]}
    for name, open_by in zip(("Upper", "Lower"), fingers["open_about_z"]):
        r, y = fingers[name.lower()]
        places[name] = [load @ rot(Y, b) @ at(r, y, 0) @ rot(Z, 0 if shut else open_by) for b in fingers["bearings"]]
    nodes("frame_rim", places)


def ring_hooks(load, held=True):
    """Held: hooks up under the screw ring, teeth out. Not held: teeth in, hooks down and folded."""
    drop = 0 if held else FIT["pair"]["hook"]["rise"]
    back = 0 if held else MODELS["frame_ring"]["Tooth"]["back"]
    places = {"Collar": [load], "Hook": [], "Tooth": []}
    for b, fold in zip(GAME["hooks"]["bearings"], MODELS["frame_ring"]["Hook"]["folded"]):
        r = FIT["pair"]["hook"]["shaft_r"]
        hook = load @ at(r*sin(radians(b)), -.155-drop, .040+r*cos(radians(b))) @ rot(Y, b-90 + (0 if held else fold))
        places["Hook"].append(hook)
        places["Tooth"].append(hook @ at(back, 0, 0))
    nodes("frame_ring", places)


def marks(load, *names):
    nodes("flare_marks", {name: [load @ at(0, FLARE_END, 0)] for name in names})


def bed(stools=tuple(range(30, 360, 60)), pads=tuple(GAME["pads"]["bearings"])):
    """A plain piece of the low bed."""
    kit["block"]((-.60, .22, -.60), (.60, BED, .60), "46535f")
    kit["block"]((-.34, 0, -.34), (.34, .22, .34), "333f47")
    bring(WORKSHOP/"output"/"bed_stool.glb", lambda name: [at(0, BED, 0) @ rot(Y, b) @ at(STOOL_R, 0, 0) for b in stools])
    nodes("guide_pad", {"Pad": [at(0, BED, 0) @ rot(Y, b) @ at(GAME["pads"]["r"], 0, 0) for b in pads]})


def ring_stand():
    """As fit.py reads it: the arm and yoke swung to their bearing, on a plain bench."""
    swung = at(0, STAND_PIVOT, 0) @ rot(Y, FIT["pair"]["stand_arm"]-180)
    bring(WORKSHOP/"output"/"ring_stand.glb", lambda name: [swung if name in ("Arm", "Yoke") else at(0, STAND_PIVOT, 0)])
    kit["block"]((-.60, .79, -.30), (.45, STAND_PIVOT-.60, .30), "46535f")
    kit["block"]((-.45, 0, -.22), (.30, .79, .22), "333f47")


def chamber(origin, turn=0, shut=True, lift=0, pull=False, frame=True, section=False):
    """The chamber about its frame's X axis, and the frame `lift` over it."""
    centre = at(*origin)
    load = centre @ rot(X, turn)
    engine("body", load, section)
    marks(load, "Mark_1")
    if frame:
        rim(at(0, lift, 0) @ load, shut)
        hanger(at(0, lift, 0) @ centre, pull=pull)


def rings(origin, yaw=90, turn=0, held=True, pull=False):
    centre = at(*origin)
    load = centre @ rot(Y, yaw) @ rot(X, turn)
    engine("pair", load)
    ring_hooks(load, held)
    hanger(centre, yaw, pull)


def rings_on_flare():
    """The rings turned over on the turned-over chamber, the frame let go and about to rise off."""
    bed()
    chamber(OVER, GAME["turn_about_x"]["body"], frame=False)
    # The turned rings' pivot: the level pivot carried onto the engine by BELL, then turned over with the chamber.
    p, q, a = (sum(BELL_TURN[i][j]*v for j, v in enumerate((U0, 0, W0)))+BELL_AT[i] for i in range(3))
    rings((p, OVER[1]-(a-PIVOT_A), q), SLEWED, GAME["turn_about_x"]["pair"], held=False)


# ---- shots: (left, top, width, height) in the tile, eye, target, vertical field of view, clips ---------------------------

W, H = (533, 534, 533), 420
FULL = (0, 0, None, H)
LEFT, RIGHT = (0, 0, .5, H), (.5, 0, .5, H)


def add(a, *steps):
    return tuple(a[i]+sum(k*v[i] for k, v in steps) for i in range(3))


def riding(load, side=.4):
    """The rider's eye: 1.6 over the load, 2.4 m off."""
    return (side, load[1]+1.6, (2.4**2-side**2)**.5)


def standing(side=.75):
    """The player's eye: 1.63 over the floor, 2.4 m off."""
    return (side, 1.63, (2.4**2-side**2)**.5)


def bearing_shot(box, b=326.25):
    """One finger bearing of the chamber collar from outside, a little round from it."""
    out, side = (cos(radians(b)), 0, -sin(radians(b))), (sin(radians(b)), 0, cos(radians(b)))
    target = add(UPRIGHT, (.510, out), (-.405, Y))
    flat, turned = 1.0*cos(radians(24)), radians(-38)
    eye = add(target, (flat*cos(turned), out), (flat*sin(turned), side), (1.0*sin(radians(24)), Y))
    return (box, eye, target, 18, None)


def bearing_section(box, b=326.25):
    """The same bearing cut just beside its fingers and seen along the tangent: the bite on the armour ring."""
    out, side = (cos(radians(b)), 0, -sin(radians(b))), (sin(radians(b)), 0, cos(radians(b)))
    target = add(UPRIGHT, (.497, out), (-.390, Y))
    return (box, add(target, (1.2, side)), target, 8.4, (1.2-.0305, 1.3))


def hook_shot(box, centre, b=355):
    """A section: everything before the plane just in front of the hook is cut away."""
    out, side = (sin(radians(b)), 0, cos(radians(b))), (cos(radians(b)), 0, -sin(radians(b)))
    r = FIT["pair"]["hook"]["shaft_r"]
    target = add(centre, (r-.050, out), (.040, Z), (-.085, Y))
    return (box, add(target, (1.6, side)), target, 10.5, (1.6-.0135, 10))


def mark_shot(box, b):
    out = (cos(radians(b)), 0, -sin(radians(b)))
    target = add(UPRIGHT, (.470, out), (FLARE_END+.009, Y))
    return (box, add(target, (.34*cos(radians(38)), out), (.34*sin(radians(38)), Y)), target, 17, None)


def scenes():
    """Nine tiles, left to right and top to bottom; each is a list of (scene, shots)."""
    turn = GAME["turn_about_x"]
    lifted, carried = (0, 1.45, 0), (ON_STAND[0], 2.15, 0)
    close = (0, 1.0, 0)

    def upright(**k):
        bed()
        chamber(UPRIGHT, **k)

    def on_stand():
        ring_stand()
        rings(ON_STAND)

    def in_air():
        ring_stand()
        rings(carried, turn=turn["pair"]/2, pull=True)

    def hook():
        engine("pair", at(*close), section=True)
        ring_hooks(at(*close))
        kit["block"]((-.30, .40, .25), (-.29, 1.60, .90), "333f47")               # nothing of the far side behind

    def held_hook():
        engine("pair", at(*close))
        ring_hooks(at(*close))

    def with_both_marks():
        bed()
        chamber(UPRIGHT, frame=False)
        marks(at(*UPRIGHT), "Mark_2")

    hub = add(UPRIGHT, (.60, X), (.035, Y), (.035, Z))
    return [
        [(upright, [(FULL, standing(), (0, 1.11, 0), 45, None)])],
        [(lambda: (bed(), chamber(lifted, turn["body"]/2, pull=True)),
          [(FULL, riding(lifted), (0, 1.42, 0), 43, None)])],
        [(lambda: (bed(), chamber(OVER, turn["body"], shut=False, lift=.35)),
          [(FULL, standing(), (0, 1.23, 0), 50, None)])],
        [(on_stand, [(FULL, standing(), (0, 1.60, 0), 50, None)])],
        [(in_air, [(FULL, riding(carried), (0, 2.20, 0), 41, None)])],
        [(rings_on_flare, [(FULL, standing(), (0, 1.55, 0), 57, None)])],
        [(upright, [bearing_shot((0, 0, .5, 250))]), (lambda: upright(shut=False), [bearing_shot((.5, 0, .5, 250))]),
         (lambda: upright(section=True), [bearing_section((0, 250, None, 170))])],
        [(hook, [hook_shot(LEFT, close)]),
         (held_hook, [((.5, 0, None, 210), (.55, .52, 1.24), (-.05, .88, .525), 26, None)]),
         (lambda: bed(stools=(270,), pads=(270,)),
          [((.5, 210, None, 210), (.95, .68, .47), (0, .378, .376), 17, None)])],
        [(lambda: upright(pull=True), [((0, 0, None, 250), add(hub, (.84, X), (.20, Y), (.50438, Z)), hub, 15.5, None)]),
         (with_both_marks, [mark_shot((0, 250, .5, 170), -11.25), mark_shot((.5, 250, .5, 170), 191.25)])],
    ]


def shoot(shot, width, path):
    (left, top, share, height), eye, target, fov, clip = shot
    left = round(left*width)
    wide = width-left if share is None else round(share*width)
    camera = kit["camera"](eye, target, fov, (wide, height))
    if clip:
        camera.data.clip_start, camera.data.clip_end = clip
    kit["render"](path)
    image = bpy.data.images.load(str(path))
    pixels = np.empty(wide*height*4, np.float32)
    image.pixels.foreach_get(pixels)
    bpy.data.images.remove(image)
    return left, top, pixels.reshape(height, wide, 4)[::-1]      # Blender counts rows from below


def main():
    global FOLDER
    args = sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else []
    FOLDER = Path(args[0]).resolve() if args else FOLDER
    board = np.ones((3*H, sum(W), 4), np.float32)
    with TemporaryDirectory() as temp:
        for n, tile in enumerate(scenes()):
            row, column = divmod(n, 3)
            x0, y0 = sum(W[:column]), row*H
            for scene, shots in tile:
                base.hall()
                scene()
                for shot in shots:
                    left, top, pixels = shoot(shot, W[column], Path(temp)/"shot.png")
                    high, wide = pixels.shape[:2]
                    board[y0+top:y0+top+high, x0+left:x0+left+wide] = pixels
                    if left:
                        board[y0+top:y0+top+high, x0+left-1:x0+left+1, :3] = .85
                    if top:
                        board[y0+top-1:y0+top+1, x0+left:x0+left+wide, :3] = .85
    for x in (W[0], W[0]+W[1]):
        board[:, x-2:x+2, :3] = .97
    for y in (H, 2*H):
        board[y-2:y+2, :, :3] = .97
    image = bpy.data.images.new("sheet", sum(W), 3*H)
    image.pixels.foreach_set(board[::-1].ravel())
    image.file_format = "JPEG"
    image.filepath_raw = str(FOLDER/"chamber_frames.jpg")
    FOLDER.mkdir(parents=True, exist_ok=True)
    image.save()
    print("sheet", image.filepath_raw)


if __name__ == "__main__":
    main()
