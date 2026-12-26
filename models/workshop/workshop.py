"""The workshop's furniture: every size, the check and the sheet. A run's own script shapes the models and calls finish().

    blender -b --factory-startup --python-exit-code 1 --python models/workshop/workshop.py      # do the sizes fit each other?

Godot axes, metres, +Y up. Everything of a bay is measured in the bay's own frame: x across from the middle of a column
0.80 wide, y from the floor, z from the middle of its depth, +z the aisle. MODELS says for each model:
    size   its outermost faces, within 1 mm              free   boxes that must stay empty (what, low, high)
    room   the boxes it must stay inside, if not all     flat   faces that must be true (what, axis, u0, u1, v0, v1, at)
    most   triangles     paints  what it may be made of     cards  where a printed card goes (width, height, x, y, z)
    joint  boxes inside a neighbour where only its hooks may go; the neighbour keeps them empty
"""
import importlib.util
import json
import sys
import tempfile
from math import cos, pi, sin, tan
from pathlib import Path

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]


def _borrow(path, name, until=None):
    """The rig kit's own code: build.py whole, check.py and render.py without their main part."""
    if until is None:
        spec = importlib.util.spec_from_file_location(name, path)
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        return module
    space = {"__file__": str(path), "__name__": name}
    exec(compile(path.read_text().split(until, 1)[0], str(path), "exec"), space)
    return space


kit = _borrow(ROOT/"models"/"rig-kit"/"build.py", "rig_kit")
kit.PALETTE["slate"] = ("5d6a78",) + kit.PALETTE["slate"][1:]                          # the one slate, design/game/workshop-look/kit.md
_check = _borrow(ROOT/"models"/"rig-kit"/"check.py", "kit_check", "\ndef main():")
_draw = _borrow(ROOT/"models"/"rig-kit"/"render.py", "kit_render", "\nTILES = [")
import bpy
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree

Part, obj, V, move, rot = kit.Part, kit.obj, kit.V, kit.move, kit.rot

# ---------------------------------------------------------------- the bay everything fits
PITCH, DEPTH = .80, .60                 # a column: from upright to upright, and from its back to the aisle
LOW, HIGH, TOP = .15, 1.95, 2.10        # the opening's floor and roof, and the top of it all
WEB, POST = .0025, .025                 # an upright: half its thin wall between two bays, half its post on the aisle
BACK, SHELF = -.288, .284               # the back panel's face, and how far out a shelf may reach behind the posts
FACE = .285                             # the posts' back; their front is at DEPTH/2
FRONT = .245                            # the back of a drawer front
DECK = .060                             # a shelf's whole thickness
CARD_Z = .0225                          # a card's plate, in a front's frame
SLATE = {"slate", "deep_slate", "steel", "graphite", "rubber", "deck"}


def levels(n):
    """The upper faces of n shelves on one opening."""
    return [LOW+DECK+(HIGH-LOW)*i/n for i in range(n)]


def rows(n):
    """The middles of n equal drawer rows, from the floor up."""
    return [LOW+(HIGH-LOW)*(i+.5)/n for i in range(n)]


def across(n):
    return [.75*((i+.5)/n-.5) for i in range(n)]


# Drawers of a cabinet: (front, x, y, the room each must have behind it: across, up, in)
DRAWERS = {
    "d": [("front_d", 0, y, (.700, .400, .520)) for y in rows(4)],
    "c": [("front_c", x, y, (.330, .230, .520)) for y in rows(6) for x in across(2)],
    "m": [("front_m2", x, rows(8)[0], (.355, .205, .520)) for x in across(2)]
         + [("front_m", x, y, (.235, .205, .520)) for y in rows(8)[1:] for x in across(3)],
    "h": [("front_h", x, y, (.135, .100, .520)) for y in rows(12) for x in across(5)],
}
BANK = json.loads((ROOT/"game"/"workshop"/"assets"/"workshop-layout.json").read_text())["workshop"]["parts_hall"]["fasteners"]["drawers"]
# front: (width, height, its card, the card's middle, the pull's width). A card is 2 : 1 with a picture, the number and the name below, or 3 : 1 with
# picture and number alone, where a name would be too small to read.
FRONTS = {
    "front_d": (.744, .444, (.300, .150), .117, .240), "front_c": (.369, .294, (.300, .150), .048, .160),
    "front_m2": (.369, .219, (.200, .100), .038, .130), "front_m": (.244, .219, (.200, .100), .038, .110),
    "front_h": (.144, .144, (.120, .040), .036, .070), "front_b1": (.573, .272, (.300, .150), .040, .200),
    "front_b2": (.282, .132, (.160, .080), .0145, .110), "front_b3": (.1365, .062, (.114, .038), .0075, .060),
}
FRONT_MOST = {"front_d": 360, "front_c": 340, "front_m2": 320, "front_m": 300, "front_h": 260, "front_b1": 340, "front_b2": 320, "front_b3": 240}
STRIP, ARM = -.273, .560                # a rack strip's face, and an arm's length from there; its tip takes the last 14 mm
SLOTS = [.21+.075*k for k in range(-2, 23)]          # a post's slots, their middles: every shelf and bar hangs in one, so a shelf can go up or down by 75
ARM_SLOTS = [.16+.04*k for k in range(43)]            # a rack strip's: arms every 200 and every 360 both meet them
DIVIDERS = {"divider_48": .480, "divider_80": .800, "divider_166": 1.660}
BARS = {"bar_40": 1, "bar_80": 2, "bar_160": 4, "bar_240": 6}                                      # width in half columns
SADDLES = {"saddle_60": (.030, .054, .040, .048, .090), "saddle_200": (.100, .156, .060, .116, .210)}   # bar's radius, its axis above the shelf; across, up, in
CLIPS = {"clip_200": (.200, .100, .060), "clip_114": (.114, .038, .028), "clip_84": (.084, .028, .028)}  # a shelf's card, and how far below the shelf's top its middle hangs; the last for the eight narrow slots
DECKS = {"deck_40": 1, "deck_80": 2, "deck_160": 4, "deck_240": 6}                    # width in half columns


def _bay_room(half, y0, y1, z0=BACK, z1=SHELF):
    return ((-half, y0, z0), (half, y1, z1))


def _models():
    m = {}
    m["upright"] = dict(run="S1", most=700, paints={"slate", "deep_slate", "steel"}, size=((-.045, 0, BACK), (.045, HIGH, DEPTH/2)),
        room=[((-POST, 0, FACE), (POST, HIGH, DEPTH/2)), ((-WEB, LOW, BACK), (WEB, HIGH, FACE)),
              ((-WEB, 0, .205), (WEB, LOW, FACE)), ((-.045, 0, .205), (.045, .032, DEPTH/2))],
        free=[(f"a hook in the slot at {y:.3f}", (-.0055, y-.018, .2893), (.0055, y+.018, .3005)) for y in SLOTS])
    half = PITCH/2
    m["bay_shell"] = dict(run="S1", most=180, paints={"slate", "deep_slate"}, size=((-half, 0, -DEPTH/2), (half, TOP, DEPTH/2)),
        room=[((-half, LOW, -DEPTH/2), (half, HIGH, BACK)), ((-half, 0, -DEPTH/2), (half, .135, .200)),
              ((-half+WEB, .135, -DEPTH/2), (half-WEB, LOW, SHELF)), ((-half, HIGH, -DEPTH/2), (half, TOP, DEPTH/2))],
        flat=[("the plinth's top, where a shelf or a cabinet stands", "y", -.38, .38, -.27, .27, LOW),
              ("the back's field, where dividers and racks stand against it", "z", -.32, .32, .23, 1.87, BACK),
              ("a name plate's place on the cap", "z", -.31, .31, 1.970, 2.080, .298)])
    m["bank_body"] = dict(run="S1", most=220, paints={"slate", "deep_slate", "steel"}, size=((-.6, 0, -.150), (.6, TOP, DEPTH/2)),
        room=[((-.6, 0, -.150), (.6, TOP, .243)), ((-.6, .010, .243), (-.580, TOP, .300)), ((.580, .010, .243), (.6, TOP, .300)),
              ((-.6, 1.826, .243), (.6, TOP, .300)), ((-.6, 0, .243), (.6, .138, .300))],
        flat=[("the name's place", "z", -.54, .54, 1.850, 2.050, .298), ("the sheet right behind the fronts", "z", -.57, .57, .15, 1.81, .243)])
    for name, deep in (("end_panel_60", .585),):
        m[name] = dict(run="S1", most=220, paints={"slate", "deep_slate", "steel"}, size=((-deep/2, .035, 0), (deep/2, TOP, .021)),
            flat=[("the big number's place", "z", -deep/2+.075, deep/2-.075, .80, 1.90, .015)])
    for kind, drawers in DRAWERS.items():
        free = [(f"drawer {i+1}", (x-w/2-.002, y-h/2, FRONT-d), (x+w/2+.002, y+h/2, .300)) for i, (_, x, y, (w, h, d)) in enumerate(drawers)]
        m[f"cabinet_{kind}"] = dict(run="S1", most={"d": 140, "c": 180, "m": 220, "h": 280}[kind], paints={"slate", "deep_slate"},
            size=((-.395, LOW, None), (.395, HIGH, .243)), room=[_bay_room(.395, LOW, HIGH, -.286, .243)], free=free)
    for name, (w, h, (cw, ch), cy, pull) in FRONTS.items():
        m[name] = dict(run="S1", most=FRONT_MOST[name], paints={"slate", "deep_slate", "steel", "graphite", "rubber"},
            size=((-w/2, -h/2, 0), (w/2, h/2, None)), room=[((-w/2, -h/2, 0), (w/2, h/2, .0275)), ((-pull/2-.006, -h/2+.003, .0275), (pull/2+.006, cy-ch/2-.002, .052))],
            cards=[(cw, ch, 0, cy, CARD_Z)], stands_out=.040)
    for name, n in DECKS.items():
        half = n*PITCH/4
        m[name] = dict(run="S1", most=170+30*n, paints={"slate", "deep_slate", "steel", "rubber"},
            size=((-half+WEB, -DECK, BACK), (half-WEB, 0, .292)),
            room=[_bay_room(half-WEB, -DECK, 0), ((-half+POST+.001, -DECK, SHELF), (half-POST-.001, 0, .292))],
            flat=[("where parts lie", "y", -half+.045, half-.045, -.250, .250, 0),
                  ("where card holders clip on", "z", -half+.045, half-.045, -.050, -.010, .292)])
    for name, (w, h, up) in CLIPS.items():
        m[name] = dict(run="S1", most=90, paints={"slate", "deep_slate", "steel"}, size=((-w/2-.0045, -h/2-.004, None), (w/2+.0045, None, .006)), cards=[(w, h, 0, 0, .002)],
            room=[((-w/2-.0045, -h/2-.004, 0), (w/2+.0045, up+.004, .006))], joint=[((-w/2, up-.0004, -.020), (w/2, up+.004, .001))])
    # ---- S2: what holds the parts
    for name, high in DIVIDERS.items():
        m[name] = dict(run="S2", most=180, paints=SLATE, size=((-.0035, 0, BACK), (.0035, high, .280)))
    for name, n in BARS.items():
        half = n*PITCH/4-POST
        m[name] = dict(run="S2", most=160, paints=SLATE, size=((None, -.021, FACE), (None, .021, None)), room=[((-half, -.021, FACE), (half, .021, DEPTH/2))],
            joint=[((min(q*(half-.012), q*(half+.0245)), -.017, .2995), (max(q*(half-.012), q*(half+.0245)), .017, .306)) for q in (-1, 1)]
                 +[((min(q*(half+.0200), q*(half+.0245)), -.016, .2895), (max(q*(half+.0200), q*(half+.0245)), .016, .3005)) for q in (-1, 1)])
    m["rack_strip"] = dict(run="S2", most=820, paints={"slate", "deep_slate", "steel"}, size=((-POST, LOW, BACK), (POST, HIGH, STRIP)),
        free=[(f"a claw in the slot at {y:.2f}", (-.0056, max(y-.0112, LOW+.0002), -.2838), (.0056, y+.0112, STRIP+.0005)) for y in ARM_SLOTS])
    m["rack_arm"] = dict(run="S2", most=260, paints=SLATE, size=((-.022, -DECK, None), (.022, .012, ARM)),
        joint=[((-.0052, -.0205, -.010), (.0052, .0002, .001)), ((-.0052, -.0600, -.010), (.0052, -.0395, .001))],
        room=[((-.022, -DECK, 0), (.022, 0, ARM)), ((-.022, 0, ARM-.014), (.022, .012, ARM))], flat=[("where bars lie", "y", -.014, .014, .030, .530, 0)])
    m["clip_arm"] = dict(run="S2", most=110, paints=SLATE, size=((-.0615, None, None), (.0615, None, .006)), cards=[(.114, .038, 0, -.026, .002)],
        room=[((-.0615, -.049, 0), (.0615, .0165, .006))], joint=[((-.020, .0122, -.0185), (.020, .0165, .001)), ((-.020, .002, -.0185), (.020, .0165, -.0142))])
    for name, (r, y, wide, high, deep) in SADDLES.items():
        m[name] = dict(run="S2", most=160, paints=SLATE, size=((-wide/2, 0, -deep/2), (wide/2, high, deep/2)), seat=(r, y, wide/2-.004))
    m["stand_foot"] = dict(run="S2", most=520, paints=SLATE, size=((-.16, 0, -.16), (.16, None, .16)), room=[((-.16, 0, -.16), (.16, .20, .16))],
        free=[("the post", (-.0595, .040, -.0595), (.0595, .30, .0595))])
    m["stand_post"] = dict(run="S2", most=60, paints={"slate"}, size=((-.06, 0, -.06), (.06, 1, .06)), stretch=1)
    m["stand_head"] = dict(run="S2", most=220, paints=SLATE, size=((-.12, -.070, -.12), (.12, 0, .12)), flat=[("where the part lies", "y", -.100, .100, -.100, .100, 0)])
    m["stand_lip"] = dict(run="S2", most=280, paints=SLATE, size=((-.12, -.070, -.12), (.12, .070, .12)),
        room=[((-.12, -.070, -.12), (.12, 0, .12)), ((.086, 0, -.12), (.12, .070, .12))], flat=[("where the part lies", "y", -.100, .070, -.100, .100, 0)])
    m["stand_cup"] = dict(run="S2", most=220, paints=SLATE, size=((-.066, -.110, -.066), (.066, None, .066)), room=[((-.066, -.110, -.066), (.066, -.062, .066))],
        free=[("the pad's ball", (-.022, -.076, -.022), (.022, -.050, .022))])
    m["stand_tilt"] = dict(run="S2", most=320, paints=SLATE, size=((-.105, None, -.105), (.105, .050, .105)), room=[((-.105, .014, -.105), (.105, .050, .105)), ((-.036, -.036, -.036), (.036, .016, .036))],
        flat=[("where the part lies", "y", -.080, .080, -.080, .080, .050)])
    m["stand_beam"] = dict(run="S2", most=80, paints={"slate"}, size=((0, -.140, -.045), (1, 0, .045)), stretch=0)
    m["stand_end"] = dict(run="S2", most=160, paints=SLATE, size=((0, -.165, -.0595), (None, .025, .0595)), room=[((0, -.165, -.0595), (.030, .025, .0595))])
    return m


MODELS = _models()


# ---------------------------------------------------------------- the check
def _mesh(path):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=str(path))
    bpy.context.view_layer.update()
    co, tri, empties, nodes = [], [], {}, []
    for o in bpy.context.scene.objects:
        if o.type != "MESH":
            empties[o.name] = _check["godot"](o.matrix_world.translation)
            continue
        nodes.append((o.name, _check["godot"](o.matrix_world.translation)))
        o.data.calc_loop_triangles()
        base = len(co)
        co += [_check["godot"](o.matrix_world @ v.co) for v in o.data.vertices]
        tri += [tuple(base+i for i in t.vertices) for t in o.data.loop_triangles]
    return co, tri, empties, nodes


def _outside(poly, boxes, slack=.0006):
    """The pieces of a flat polygon that lie in none of the boxes."""
    rest = [poly]
    for lo, hi in boxes:
        left = []
        for piece in rest:
            for i in range(3):
                for sign, at in ((-1, lo[i]-slack), (1, hi[i]+slack)):
                    if len(piece) < 3:
                        break
                    side = [sign*(p[i]-at) for p in piece]                             # over 0: outside this face
                    out, inn = [], []
                    for k in range(len(piece)):
                        p, q, a, b = piece[k-1], piece[k], side[k-1], side[k]
                        if (a > 0) != (b > 0):
                            c = p+(q-p)*(a/(a-b))
                            out.append(c); inn.append(c)
                        (out if b > 0 else inn).append(q)
                    if len(out) > 2:
                        left.append(out)
                    piece = inn
        rest = left
    return [p for p in rest if sum((p[i]-p[0]).cross(p[i+1]-p[0]).length for i in range(1, len(p)-1)) > 2e-7]


BOX = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]


def _in(tree, co, lo, hi, slack=.0004):
    lo, hi = Vector(lo)+Vector((slack,)*3), Vector(hi)-Vector((slack,)*3)
    corners = [Vector((x, y, z)) for x in (lo.x, hi.x) for y in (lo.y, hi.y) for z in (lo.z, hi.z)]
    return bool(tree.overlap(BVHTree.FromPolygons(corners, BOX))) or any(all(lo[i] < v[i] < hi[i] for i in range(3)) for v in co)


def _flat(tree, axis, u0, u1, v0, v1, at, reach=.2):
    """Largest distance in mm from a plane over a rectangle, seen from outside. y: u is x, v is z. z: u is x, v is y."""
    worst = 0
    for i in range(13):
        for j in range(9):
            u, v = u0+(u1-u0)*i/12, v0+(v1-v0)*j/8
            start, way = (Vector((u, at+reach, v)), Vector((0, -1, 0))) if axis == "y" else (Vector((u, v, at+reach)), Vector((0, 0, -1)))
            hit = tree.ray_cast(start, way)[0]
            worst = max(worst, 99 if hit is None else 1000*abs((hit.y if axis == "y" else hit.z)-at))
    return worst


def check(name, folder):
    """What is wrong with one exported model, as a list."""
    spec, path, bad = MODELS[name], folder/f"{name}.glb", []
    r = _check["check"](path)
    if r["pieces"] != 1:
        bad.append(f"{r['pieces']-1} loose pieces: {r['loose'][:4]}")
    if r["inverted"] or r["nonmanifold"]:
        bad.append(f"{r['inverted']} shells inside out, {r['nonmanifold']} open edges")
    if r["tris"] > spec["most"]:
        bad.append(f"{r['tris']} triangles, at most {spec['most']}")
    if set(r["materials"]) - spec["paints"]:
        bad.append(f"paints it may not have: {sorted(set(r['materials'])-spec['paints'])}")
    co, tri, empties, nodes = _mesh(path)
    want = "".join(w.capitalize() for w in name.split("_"))
    if [n for n, _ in nodes] != [want] or nodes[0][1].length > 1e-5:
        bad.append(f"one mesh called {want}, its origin at zero: {[(n, [round(c, 4) for c in at]) for n, at in nodes]}")
    lo, hi = (Vector([f(v[i] for v in co) for i in range(3)]) for f in (min, max))
    for side, got, asked in (("low", lo, spec["size"][0]), ("high", hi, spec["size"][1])):
        off = [f"{a} {g:.4f} not {w}" for a, g, w in zip("xyz", got, asked) if w is not None and abs(g-w) > .001]
        if off:
            bad.append(f"size, {side} side: {', '.join(off)}")
    if "room" in spec:
        out = [c for t in tri for c in _outside([co[i] for i in t], spec["room"]+spec.get("joint", []))]
        if out:
            far = max((sum(p, Vector())/len(p) for p in out), key=lambda c: c.length)
            bad.append(f"{len(out)} faces leave its room, one near {[round(c, 4) for c in far]}")
    tree = BVHTree.FromPolygons(co, tri)
    for what, a, b in spec.get("free", []):
        if _in(tree, co, a, b):
            bad.append(f"no room for {what}: {a} to {b}")
    for what, axis, u0, u1, v0, v1, at in spec.get("flat", []):
        worst = _flat(tree, axis, u0, u1, v0, v1, at)
        if worst > .6:
            bad.append(f"{what}: up to {worst:.1f} mm off {axis} {at}")
    for i, (w, h, x, y, z) in enumerate(spec.get("cards", [])):
        worst = _flat(tree, "z", x-w/2+.002, x+w/2-.002, y-h/2+.002, y+h/2-.002, z)       # its frame may cover 1.5 mm of the edge
        if worst > .3:
            bad.append(f"card {i+1}: its plate is up to {worst:.1f} mm off z {z}, or something covers it")
        node = empties.get("Card" if i == 0 else f"Card_{i+1}")
        if node is None or (node-Vector((x, y, z+.0005))).length > 1e-4:
            bad.append(f"card {i+1}: an empty at {(x, y, round(z+.0005, 4))}, not {node and [round(c, 4) for c in node]}")
    if "seat" in spec:
        r0, y, half = spec["seat"]
        gaps = [1000*(tree.find_nearest(Vector((half*(i/4-1), y, 0)))[3]-r0) for i in range(9)]
        if max(map(abs, gaps)) > .6 or max(abs(v.z) for v in co if v.y > .001) < .70*r0:
            bad.append(f"a round bar {2000*r0:.0f} across with its axis {1000*y:.0f} up should just touch: {min(gaps):+.1f} to {max(gaps):+.1f} mm")
    if "stretch" in spec and any(min(abs(v[spec["stretch"]]), abs(v[spec["stretch"]]-1)) > 1e-4 for v in co):
        bad.append(f"the game stretches it along {'xyz'[spec['stretch']]}: no point may lie between its two ends")
    if "stands_out" in spec and hi.z < spec["stands_out"]:
        bad.append(f"the pull stands out {1000*(hi.z-.025):.0f} mm, at least {1000*(spec['stands_out']-.025):.0f}")
    return bad, r["tris"]


# ---------------------------------------------------------------- does it all fit?
def placed(name, at=(0, 0, 0)):
    spec = MODELS[name]
    return [(tuple(a+b for a, b in zip(lo, at)), tuple(a+b for a, b in zip(hi, at))) for lo, hi in spec.get("room", [spec["size"]])]


def cabinet(kind, x=0):
    return [(f"cabinet_{kind}", (x, 0, 0))] + [(f, (x+u, y, FRONT)) for f, u, y, _ in DRAWERS[kind]]


def shelves(n, x=0, wide=2):
    return [({v: k for k, v in DECKS.items()}[wide], (x, y, 0)) for y in levels(n)]


# What the hall's storage plan counts on: kind, shelves, half columns wide, then places, clear across, up, in (workshop-upper-body/lists.py)
CLEAR = [("s", 3, 2, 1, .790, .490, .560), ("k", 3, 2, 2, .385, .480, .560), ("v", 3, 2, 5, .142, .480, .560), ("w", 2, 2, 5, .142, .820, .560),
         ("f", 1, 2, 5, .142, 1.700, .560), ("g", 1, 2, 8, .086, 1.700, .560), ("t", 1, 1, 1, .390, 1.700, .560), ("l", 4, 4, 1, 1.590, .370, .560),
         ("L", 2, 4, 1, 1.590, .760, .560), ("P", 1, 4, 1, 1.590, 1.590, .560), ("Q", 1, 6, 1, 2.390, 1.590, .560), ("r", 9, 6, 1, 2.390, .140, .545), ("R", 5, 6, 1, 2.390, .300, .545)]
DIVIDED = {"v": ("divider_48", 5), "w": ("divider_80", 5), "f": ("divider_166", 5), "g": ("divider_166", 8)}


def holders(kind, n, wide, x=0):
    """The dividers and bars of an open bay."""
    if kind in DIVIDED:
        name, slots = DIVIDED[kind]
        return [(name, (x+.75*(i/slots-.5), y, 0)) for y in levels(n) for i in range(1, slots)]
    return [({v: k for k, v in BARS.items()}[wide], (x, 1.11, 0))] if kind in "tPQ" else []


def fits():
    """The rooms of a row's pieces never meet, and what is left between them is what the storage plan counts on. Hooks meet slots."""
    bad = []
    slot = lambda y, grid: min(abs(y-g) for g in grid) < .0005
    bad += [f"no slot for a shelf at {y:.3f}" for n in (1, 2, 3, 4) for y in levels(n) if not slot(y, SLOTS)] + ([] if slot(1.11, SLOTS) else ["no slot for the bar"])
    bad += [f"no slot for an arm's claws at {y:.3f}" for n in (5, 9) for y in levels(n) if not (slot(y-.010, ARM_SLOTS) and slot(y-.050, ARM_SLOTS))]
    def meet(a, b, slack=.0001):
        return all(a[0][i] < b[1][i]-slack and b[0][i] < a[1][i]-slack for i in range(3))
    bays = {k: cabinet(k) for k in DRAWERS} | {k: shelves(n, 0, w)+holders(k, n, w) for k, n, w, *_ in CLEAR if k not in "rR"}
    bays |= {k: [(a, (x, y, z)) for x in (-PITCH, 0, PITCH) for a, y, z in [("rack_strip", 0, 0)]+[("rack_arm", y, STRIP) for y in levels(n)]] for k, n, *_ in CLEAR if k in "rR"}
    for kind, inside in bays.items():
        wide = next((w for k, _, w, *_ in CLEAR if k == kind), 2)
        half = wide*PITCH/4
        steel = [("upright", (-half, 0, 0)), ("upright", (half, 0, 0))]
        steel += [("bay_shell", (PITCH*(i-(wide/2-1)/2), 0, 0)) for i in range(max(1, wide//2))]
        pieces = [(n, at, placed(n, at)) for n, at in steel+inside]
        for i, (a, at, ra) in enumerate(pieces):
            for b, bt, rb in pieces[i+1:]:
                if any(meet(p, q) for p in ra for q in rb) and not (wide == 1 and "bay_shell" in (a, b)):
                    bad.append(f"{kind}: {a} at {at} meets {b} at {bt}")
        for k, n, w, places, cx, cy, cz in CLEAR:
            if k != kind:
                continue
            for y in levels(n):
                for p in range(places):
                    x = (half*2-.05*(places > 1))*((p+.5)/places-.5)
                    back = STRIP if k in "rR" else BACK                                # a rack's strips take 15 mm: 546 deep between strip and tip, not 560
                    room = ((x-cx/2, y, max(back, FACE-.001-cz)), (x+cx/2, y+cy, STRIP+ARM-.014 if k in "rR" else FACE-.001))
                    if room[0][2] < BACK or any(meet(room, q) for _, _, r in pieces for q in r):
                        bad.append(f"{kind}: no {cx} x {cy} x {cz} at {[round(v, 3) for v in (x, y)]}")
    print("PASS the sizes fit each other" if not bad else "\n".join(["NO   "+b for b in sorted(set(bad))]+[f"FAIL {len(set(bad))}"]))
    return not bad


# ---------------------------------------------------------------- the sheet
FONT = ROOT/"design"/"game"/"workshop-look"/"fonts"/"SairaCondensed-SemiBold.ttf"


TILE = 266


def _place(name, at, folder, m=None):
    _draw["OUT"] = folder
    return _draw["place"](name, at, m)


def _card(w, h, at, number, name="Outer guide cap"):
    """A printed card as the game will draw it. Not part of any model."""
    x, y, z = at
    _draw["block"]((x-w/2, y-h/2, z), (x+w/2, y+h/2, z+.0004), "e4e2dc")
    two = w/h < 2.5                                                                     # room for the name
    a = .60*h if two else .84*h                                                         # the picture's side
    m, up = .06*h if two else .08*h, y+h/2-(.06*h if two else .08*h)
    _draw["block"]((x-w/2+m, up-a, z), (x-w/2+m+a, up, z+.0007), "9aa1a7")
    left = -w/2+2*m+a
    _text(number, x+(left+w/2-m)/2, up-a/2, z, (w/2-m-left)*.96, (.56 if two else .60)*a)
    if two:
        _text(name, x, y-h/2+.16*h, z, w-3*m, .17*h)


def _text(words, x, y, z, room, caps):
    """One line, its capitals `caps` high and centred on (x, y), narrowed to its room."""
    cu = bpy.data.curves.new("Words", "FONT")
    cu.body, cu.font, cu.align_x = "H", bpy.data.fonts.load(str(FONT), check_existing=True), "CENTER"
    o = bpy.data.objects.new("Words", cu)
    bpy.context.scene.collection.objects.link(o)
    bpy.context.view_layer.update()
    cu.size = caps/o.dimensions.y                                                       # Blender's size is not the type's own
    cu.body = words
    ink = bpy.data.materials.get("Ink") or bpy.data.materials.new("Ink")
    ink.use_nodes = True
    ink.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (.02, .03, .04, 1)
    cu.materials.append(ink)
    bpy.context.view_layer.update()
    small = min(1, room/max(o.dimensions.x, 1e-6))
    cu.size *= small
    o.matrix_world = _draw["C4"] @ move(x, y-caps*small/2, z+.0010)


def _row(pieces, folder, cards=True):
    number = 503
    for name, at in pieces:
        _place(name, at, folder)
        if cards:
            for w, h, x, y, z in MODELS[name].get("cards", []):
                _card(w, h, (at[0]+x, at[1]+y, at[2]+z), f"PC-{number}")
                number += 1


def _shot(eye, at, fov, size):
    _draw["camera"](eye, at, fov, size)
    path = Path(tempfile.gettempdir())/f"workshop-{abs(hash((eye, at, size)))}.png"
    _draw["render"](path)
    return path


def _board(shots, size, out):
    import numpy as np
    board = np.ones((size[1], size[0], 4), np.float32)
    for path, (x, y) in shots:
        im = bpy.data.images.load(str(path)); w, h = im.size
        a = np.empty(w*h*4, np.float32); im.pixels.foreach_get(a)
        board[size[1]-y-h:size[1]-y, x:x+w] = a.reshape(h, w, 4)
    im = bpy.data.images.new("sheet", *size); im.pixels.foreach_set(board.ravel())
    im.file_format, im.filepath_raw = "JPEG", str(out)
    im.save(quality=88)
    print("sheet", out)


def _trolley(at, turn):
    _draw["OUT"] = ROOT/"models"/"parts-trolley"/"output"
    _draw["place"]("parts_trolley", at, rot((0, 1, 0), turn))
    for m in bpy.data.materials:                                                       # the trolley is drawn in the one slate too
        if m.name.startswith("slate") and m.use_nodes:
            m.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = tuple((int("5d6a78"[i:i+2], 16)/255)**2.2 for i in (0, 2, 4))+(1,)


def _loads(x, y, wide, folder):
    """Stand-ins for parts on a shelf."""
    for u, w, h, d, c in ((-.24, .16, .24, .30, "3a4048"), (.02, .20, .13, .22, "8f969c"), (.25, .17, .30, .26, "cfc8b8")):
        _draw["block"]((x+u*wide-w/2, y, -d/2), (x+u*wide+w/2, y+h, d/2), c)


def sheet_S1(folder, out):
    row, x = [("upright", (-.4, 0, 0))], 0
    for kind in "shmcd":
        row += [("bay_shell", (x, 0, 0)), ("upright", (x+.4, 0, 0))]
        row += cabinet(kind, x) if kind != "s" else shelves(3, x)+[("clip_200", (x-.24, y-.060, .292)) for y in levels(3)]
        x += PITCH
    end = x-PITCH/2
    bank = [("bank_body", (0, 0, 0))]+[(f"front_{n}", (d["x"], d["y"], FRONT)) for d in BANK for n in ("b1", "b2", "b3") if abs(FRONTS[f"front_{n}"][1]-d["h"]) < .002]
    def scene():
        _draw["reset"]()
        _row(row, folder)
        _place("end_panel_60", (end+WEB, 0, -.0075), folder, rot((0, 1, 0), 90))
        for y in levels(3):
            _loads(0, y, 1, folder)
    shots = []
    scene(); _trolley((-1.15, 0, .55), 80)
    shots.append((_shot((1.05, 1.65, 4.3), (1.12, .98, 0), 36, (1600, 800)), (0, 0)))
    scene()
    for i, (eye, at, fov) in enumerate([((1.15, 1.55, 1.15), (1.05, 1.18, .27), 50), ((-.15, 1.50, 1.20), (.02, .62, .2), 55), ((.50, .62, .85), (.40, .10, .28), 34)]):
        shots.append((_shot(eye, at, fov, (533, 500)), (533*i, 800)))
    _draw["reset"](); _row(bank, folder)                                                # the screw cabinet at the aisle's mouth
    for i, (eye, at, fov) in enumerate([((.55, 1.6, 2.6), (0, 1.02, .1), 52), ((.35, 1.55, .95), (.12, 1.30, .28), 44)]):
        shots.append((_shot(eye, at, fov, (800, 700)), (800*i, 1300)))
    names = [n for n, s in MODELS.items() if s["run"] == "S1"]
    for i, name in enumerate(names):
        shots.append((_tile(name, folder), (TILE*(i % 6), 2000+TILE*(i//6))))
    _board(shots, (1600, 2000+TILE*((len(names)+5)//6)), out)


def _tile(name, folder, view=(.8, .55, 1.3), side=TILE):
    _draw["reset"](False)
    _draw["frame_tile"](_place(name, (0, 0, 0), folder), name, view, 30)
    sc = bpy.context.scene
    sc.render.resolution_x = sc.render.resolution_y = side
    path = Path(tempfile.gettempdir())/f"workshop-{name}-{view[1]}.png"
    _draw["render"](path)
    return path


def sheet_S2(folder, out):
    """Drawn with the run's own holders on the block-outs' or the finished steel, whichever is in output/."""
    steel = HERE/"output" if (HERE/"output"/"upright.glb").exists() else HERE/"work"/"rough"
    own = lambda n: folder if MODELS[n]["run"] == "S2" else steel
    bays, x = [], 0
    for kind, n, wide in (("f", 1, 2), ("w", 2, 2), ("t", 1, 1), ("t", 1, 1), ("L", 2, 4), ("r", 9, 6)):
        w = wide*PITCH/2
        x += w/2
        bays.append((kind, n, wide, x)); x += w/2
    def scene():
        _draw["reset"]()
        pieces = [("upright", (0, 0, 0))]+[("upright", (at+w*PITCH/4, 0, 0)) for _, _, w, at in bays]
        pieces += [("bay_shell", (PITCH*(i+.5), 0, 0)) for i in range(round(x/PITCH))]
        for kind, n, wide, at in bays:
            if kind == "r":
                pieces += [(a, (at+u, y, z)) for u in (-PITCH, 0, PITCH) for a, y, z in [("rack_strip", 0, 0)]+[("rack_arm", y, STRIP) for y in levels(n)]]
                pieces += [("clip_arm", (at, y, STRIP+ARM)) for y in levels(n)]
                for i, y in enumerate(levels(n)):
                    _draw["block"]((at-1.1+.07*i, y, -.05), (at+1.0-.04*i, y+.05+.004*i, .02+.006*i), ("8f969c", "3a4048", "cfc8b8")[i % 3])
                continue
            pieces += shelves(n, at, wide)+holders(kind, n, wide, at)
            if kind in DIVIDED:
                pieces += [("clip_114", (at+.15*(i-2), y-.028, .292)) for y in levels(n) for i in range(5)]
            else:
                pieces += [("clip_200", (at, y-.060, .292)) for y in levels(n)]
            for y in levels(n):
                if kind in DIVIDED:
                    for i in range(5):
                        _draw["block"]((at+.15*(i-2)-.02-.006*i, y, -.2), (at+.15*(i-2)+.02, y+(.66 if n == 2 else 1.25)-.07*i, .18), ("8f969c", "3a4048", "cfc8b8")[i % 3])
                elif kind == "t":
                    _draw["block"]((at-.1, y, -.12), (at+.1, y+1.35, .08), "8f969c")
                else:
                    for u, name in ((-.42, "saddle_200"), (.42, "saddle_60")):
                        r, up, *_ = SADDLES[name]
                        pieces += [(name, (at+u+v, y, 0)) for v in (-.2, .2)]
                        _draw["block"]((at+u-.3, y+up-r*.70, -r*.70), (at+u+.3, y+up+r*.70, r*.70), "8f969c")
        for i, (name, at) in enumerate(pieces):
            _place(name, at, own(name))
            for w, h, u, v, z in MODELS[name].get("cards", []):
                _card(w, h, (at[0]+u, at[1]+v, at[2]+z), f"CH-{100+i}")
    def stand(cx, cz, wide, deep, top, head="stand_head"):
        """head stand_tilt: four pads leaning to the middle, under something with sloping sides."""
        for sx in (-1, 1):
            for sz in (-1, 1):
                at = (cx+sx*wide/2, 0, cz+sz*deep/2)
                _place("stand_foot", at, folder)
                _place("stand_post", (at[0], .040, at[2]), folder, Matrix.Diagonal((1, top-.110, 1, 1)))
                if head == "stand_tilt":
                    _place("stand_cup", (at[0], top, at[2]), folder)
                    _place(head, (at[0], top-.050, at[2]), folder, rot((0, 0, 1), 28*sx))
                    continue
                _place(head, (at[0], top, at[2]), folder, rot((0, 1, 0), 0 if sx > 0 else 180))
        for sz in (-1, 1):
            long = wide-.12
            _place("stand_beam", (cx-long/2, top-.12, cz+sz*deep/2), folder, Matrix.Diagonal((long, 1, 1, 1)))
            _place("stand_end", (cx-long/2, top-.12, cz+sz*deep/2), folder)
            _place("stand_end", (cx+long/2, top-.12, cz+sz*deep/2), folder, rot((0, 1, 0), 180))
        if head == "stand_tilt":                                                       # a stand-in whose sides slope at 28 degrees
            p, k = Part(), tan(28*pi/180)
            low, out = wide/2-.12, wide/2+.10
            f = lambda x: top-.050+.0505/cos(28*pi/180)+k*(x-wide/2)
            p.prism("deck", [(-low, f(low)), (low, f(low)), (out, f(out)), (out, f(out)+.20), (-out, f(out)+.20), (-out, f(out))], "z", cz-deep*.62, cz+deep*.62)
            me = bpy.data.meshes.new("Load")
            p.bm.normal_update(); p.bm.to_mesh(me); me.materials.append(_draw["mat"]("ctxcfc8b8", "cfc8b8"))
            o = bpy.data.objects.new("Load", me)
            bpy.context.scene.collection.objects.link(o)
            o.matrix_world = Matrix.Translation((cx, 0, 0))                          # a Part's points are Blender's already
            return
        out = wide/2+(.084 if head == "stand_lip" else .16)
        _draw["block"]((cx-out, top, cz-deep*.62), (cx+out, top+.4, cz+deep*.62), "cfc8b8")
    shots = []
    scene(); stand(-1.15, .75, 1.10, .8, .75, "stand_lip")
    shots.append((_shot((2.35, 1.85, 6.6), (2.25, .90, 0), 36, (1600, 800)), (0, 0)))
    for i, (eye, at, fov) in enumerate([((.95, 1.6, 1.25), (.75, .75, .05), 60), ((3.3, 1.35, 1.1), (3.0, .75, 0), 50), ((x-1.9, 1.55, 1.35), (x-1.15, 1.10, .1), 46)]):
        shots.append((_shot(eye, at, fov, (533, 500)), (533*i, 800)))
    _draw["reset"](); stand(0, 0, 1.10, .8, .75, "stand_lip"); _trolley((-1.75, 0, -.2), 80)
    shots.append((_shot((1.55, 1.35, 2.35), (-.25, .55, 0), 40, (800, 600)), (0, 1300)))
    _draw["reset"](); stand(0, 0, .70, .5, .55, "stand_tilt")
    shots.append((_shot((.95, 1.10, 1.55), (0, .42, 0), 40, (800, 600)), (800, 1300)))
    names = [n for n, s in MODELS.items() if s["run"] == "S2"]
    shots += [(_tile(name, folder), (TILE*(i % 6), 1900+TILE*(i//6))) for i, name in enumerate(names)]
    _board(shots, (1600, 1900+TILE*((len(names)+5)//6)), out)


SHEETS = {"S1": sheet_S1, "S2": sheet_S2}


def finish(run, builders, folder=None, sheet=True):
    """builders: name -> a function that returns the model's Part. Export, check, draw. `-- only name name` checks just those."""
    folder = folder or HERE/"output"
    folder.mkdir(parents=True, exist_ok=True)
    kit.OUT = folder
    asked = [n for n, s in MODELS.items() if s["run"] == run]
    only = sys.argv[sys.argv.index("only")+1:] if "only" in sys.argv else asked
    missing, wrong = [n for n in only if n not in builders], 0
    for name in only:
        if name in missing:
            print(f"NO   {name}: nobody builds it"); wrong += 1
            continue
        kit.reset()
        root = obj("".join(w.capitalize() for w in name.split("_")), builders[name]())
        for i, (w, h, x, y, z) in enumerate(MODELS[name].get("cards", [])):
            obj("Card" if i == 0 else f"Card_{i+1}", None, (x, y, z+.0005), root)
        bpy.context.view_layer.update()
        kit.export(name)
        bad, tris = check(name, folder)
        print(f"{'NO ' if bad else 'ok '}  {name:14s} {tris:4d} of {MODELS[name]['most']} triangles", *("\n       "+b for b in bad))
        wrong += bool(bad)
    if sheet and "only" in sys.argv:                                                    # each one large, from in front above and from behind below
        shots = [(_tile(n, folder, v, 400), (400*(2*(i % 2)+j), 400*(i//2))) for i, n in enumerate(only) if n in builders
                 for j, v in enumerate(((.8, .55, 1.3), (-.8, -.6, -1.2)))]
        (HERE/"work").mkdir(exist_ok=True)
        _board(shots, (1600, 400*((len(only)+1)//2)), HERE/"work"/"only.jpg")
    elif sheet and not missing:
        SHEETS[run](folder, folder/f"{run}.jpg")
    print(f"PASS {run}, {len(only)} models" if not wrong else f"FAIL {run}: {wrong} of {len(only)}")
    return not wrong


if __name__ == "__main__":
    sys.exit(not fits())
