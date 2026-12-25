"""The power core's parts data: assets/power-core/core-parts.json, and the game's
copies of its model GLBs.

    python3 game/workshop/tools/author_core_parts.py [--check]

Every one of the 770 pieces in design/torso/core/core-components.csv gets its own
item, seat and place in one sub-assembly. Nothing is bundled. Inputs: that CSV, the
model GLBs (models/power-core/output), the hole positions the design's own checks
use (door, heart, coil below; shell and ring in core_shell_hardware.py), and the
build tables BUILD here (design/torso/core/*.md "The build").

The running game stocks the parts (WorkshopContent `_apply_core_stock`); its build
steps come with their own packets. Lengths are metres in the core's own frame, Godot axes:
design (X, Y, Z) is (X, Z, -Y); origin on the core's axis.

- `sources`: one record a piece: its model (GLB and node), family and finished pose.
  A copy's mesh is the same mesh, so hand, bench and finished core can't differ.
- `parts`: new kinds, with `standard_hardware` for plain screws and pins.
- `assemblies`: one definition a kind of sub-assembly. Slots are named after the
  first copy's pieces, whose poses are the seats; a child's slot carries its
  root piece's pose in the frame of the parent's root piece, as assembly_runtime.gd
  reads it (snap_position, snap_rotation_degrees). `pages` lists the build pages
  that later become the manual.
- `builds`: the sub-assemblies the player makes, each with its own pieces.
- `items`: stock. `motions`: moving groups, from the design's motion table.
"""
import argparse
import csv
import json
import math
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import author_core_hardware  # noqa: E402
import core_shell_hardware  # noqa: E402
from glb_io import read  # noqa: E402
from part_numbers import PART_NUMBERS  # noqa: E402
from standard_hardware import audit_standard_hardware  # noqa: E402

ROOT = HERE.parents[2]
DESIGN = ROOT / "design" / "torso" / "core"
MODELS = ROOT / "models" / "power-core" / "output"
RIGS = ROOT / "models" / "rigs" / "core" / "output"
OUT = HERE.parent / "assets" / "power-core"
RIG_KIT = HERE.parent / "assets" / "rig-kit"
PATH = OUT / "core-parts.json"

# Where the core is built, stored and docked. Nothing else here or in the scripts
# knows a floor position:
#   rig:     the core's origin on its rig, floor metres (design: 1.30 up); with the rig's packet
#   benches: the workbenches its sub-assemblies are built on; with the build's packets
#   storage: the workshop layout has every part's shelf (parts_hall) and every finished
#            piece's waiting place (core_rack), both from core_storage.py
PLACE = dict(rig=None, benches=None, storage="res://assets/workshop-layout.json")

FILES = {"shell": "06-shell", "nose": "06b-nose-catches", "ring": "07-ring", "door": "01-door", "latch": "03-latch",
         "heart": "heart", "heart_works": "heart-works", "coil": "coil"}
RIG_FILES = ("core_bridge", "core_clamps", "core_yoke")
COILS = (0.0, -.32, -.64, -.96)       # design Y of each coil and lead from the file's
GAME_KINDS = {"W-12": "w-12", "H-12030": "h-12030", "H-12040": "h-12040", "H-12050": "h-12050"}
SPECS = {"PC-F12X25": dict(form="flush_socket_screw", thread="M12", length=25, head_diameter=24, head_height=7, material="steel"),
         "PC-F8X16": dict(form="flush_socket_screw", thread="M8", length=16, head_diameter=16, head_height=5, material="steel"),
         "PC-H8X20": dict(form="socket_cap_screw", thread="M8", length=20, head_diameter=13, head_height=8, material="steel"),
         "PC-H16X30": dict(form="socket_cap_screw", thread="M16", length=30, head_diameter=24, head_height=9, material="steel"),
         "PC-D12X25": dict(form="dowel_pin", diameter=12, length=25, material="steel")}

# The build. One entry a definition: title, copies, pages [(title, pieces)].
# A piece is "number", with "*n" for how many a copy takes and "<" for what must be
# on first: "a b" all of those, "@a" the one nearest to it. The first piece is the
# root. Screws, washers and dowels need no "<": they wait for the pieces they join
# and a screw for its washer. A lower-case name mounts that finished sub-assembly.
BUILD = {
    "core_nose": ("Nose", 1, [
        ("Keyed plug", "PC-207 PC-208 PC-209<PC-208 PC-210<PC-209"),
        ("Plug contact", "PC-211*2<PC-210 PC-212<PC-211 PC-213<PC-212 PC-214<PC-213")]),
    "core_panel": ("Side panel", 2, [
        ("Panel skin and rims", "PC-225 PC-226*2 PC-206*4<@PC-226 PC-F8X16*4:cramp"),
        ("Hoop ribs", "PC-227*2 PC-223*4<@PC-227"),
        ("Catch keepers", "PC-228*4 PC-F8X16*8:keeper")]),
    "core_quarter": ("Ring quarter", 3, [
        ("Latch sleeves", "PC-241 PC-242*2"),
        ("Dock bolt", "PC-H16-CAPTIVE PC-243<PC-H16-CAPTIVE")]),
    "core_hinge_quarter": ("Hinge quarter", 1, [
        ("Latch sleeves", "PC-241 PC-242*2"),
        ("Dock bolt", "PC-H16-CAPTIVE PC-243<PC-H16-CAPTIVE"),
        ("Hinge bushes", "PC-244*4")]),
    "core_contact": ("Front contact", 1, [
        ("Foot and plate", "PC-252 PC-251 W-12*2 H-12050*2"),
        ("Holders and bars", "PC-253*4<PC-251,H-12050 PC-256<PC-253 PC-257<PC-253 PC-214*4<@PC-253,PC-256,PC-257"),
        ("Sprung contacts", "PC-235*4<@PC-253 PC-254*4<@PC-235 PC-255*4<@PC-254"),
        ("Lead terminal", "PC-258<PC-256 PC-H8X20*2")]),
    "core_nose_cover": ("Nose cover", 1, [("Nose cover", "PC-271 PC-272 PC-218*2")]),
    "core_lid": ("Lid", 1, [
        ("Lid skin and rims", "PC-231 PC-232*2 PC-206*4<@PC-232 PC-F8X16*4 PC-227*2 PC-223*4<@PC-227"),
        ("Catches", "PC-233*8 PC-H8X20*16 PC-235*8<@PC-233 PC-234*8<@PC-235 PC-D12X25*8")]),
    "core_pad": ("Lifting pad", 2, [("Lifting pads", "PC-281 PC-282 PC-F8X16*2")]),
    "core_hinge": ("Hinge barrel", 2, [("Hinge barrels", "PC-507 PC-509 PC-508*2<PC-509 PC-510*2<@PC-508")]),
    "core_rim_block": ("Rim block", 6, [("Plate and rim", "PC-502 PC-D12X25*2")]),
    "core_grab_block": ("Grab-bar block", 1, [("Grab bar", "PC-503 PC-505 W-12*2 H-12040*2 PC-D12X25*2")]),
    "core_hinge_block": ("Hinge block", 1, [("Hinge side", "PC-504 core_hinge*2 W-12*4 H-12040*4 PC-D12X25*2")]),
    "core_latch": ("Latch", 8, [("Latches", "PC-520 PC-521 PC-522<PC-521 PC-523<PC-522 core_tail<PC-523 PC-D12X25")]),
    "core_tail": ("Bolt tail", 8, [("Latches", "PC-524 PC-525")]),
    "core_shaft": ("Lever shaft", 1, [("Lever shaft", "PC-531 PC-532")]),
    "core_strut": ("Snatch strut", 2, [("Snatch springs", "PC-543 PC-544 PC-542<PC-544")]),
    "core_lever": ("Door lever", 1, [
        ("Lever arm", "PC-550 PC-551 H-12050*2"),
        ("Grip", "PC-552<PC-551 PC-553*5<PC-552 PC-554<PC-553")]),
    "core_door": ("Pressure door", 1, [
        ("Plate and rim", "PC-501 core_rim_block*6"),
        ("Grab bar", "core_grab_block"),
        ("Hinge side", "core_hinge_block"),
        ("Latches", "core_latch*8<core_rim_block,core_grab_block,core_hinge_block PC-H8X20*16"),
        ("Lever shaft", "PC-530 core_shaft<PC-530"),
        ("Slotted disc", "PC-533<core_shaft,core_latch PC-534<PC-533"),
        ("Rim screws", "PC-506*10<@core_rim_block/core_grab_block/core_hinge_block"),
        ("Snatch springs", "PC-540<PC-534 PC-541<PC-540 PC-F12X25 PC-D12X25*2 core_strut*2<PC-D12X25,PC-F12X25"),
        ("Windows", "PC-511*8:back PC-512*8<@PC-511:back PC-511*8:front<@PC-512 PC-513*8<@PC-511:front PC-F8X16*8:frame"),
        ("Two rubbers", "PC-514 PC-515"),
        ("Front cover", "PC-545<core_strut PC-F8X16*4:cover"),
        ("Lever on", "core_lever<PC-534 PC-555<core_lever PC-556<PC-555")]),
    "core_coil": ("Coil", 4, [
        ("Core tube", "PC-301 PC-302 PC-304*1:rear<PC-302"),
        ("Start bar", "PC-306<PC-302 PC-305<PC-304:rear PC-303<PC-305,PC-306 PC-304*1:front<PC-303"),
        ("Inner layer", "PC-307<PC-303,PC-306"),
        ("Layer sleeve", "PC-308<PC-307"),
        ("Outer layer", "PC-309<PC-308"),
        ("Terminals", "PC-310<PC-309 PC-311<PC-309 PC-F8X16*2"),
        ("Cover and shoe", "PC-312<PC-310,PC-311 PC-314<PC-309"),
        ("Straps", "PC-313*3<PC-312,PC-314,PC-F8X16")]),
    "core_lead": ("Coil lead", 4, [
        ("Lead bar", "PC-316 PC-315 PC-317<PC-315 PC-318*2<PC-317"),
        ("Quarter-turn locks", "PC-319*2<@PC-318 PC-320*2<@PC-319")]),
    "core_cap": ("Earth cap", 1, [("Earth cap", "PC-321 PC-322 PC-318<PC-322 PC-319<PC-318 PC-320<PC-319")]),
    "core_heart": ("Heart", 1, [
        ("Rear drum", "PC-401 PC-402 W-12*3:carrier H-12030*3:carrier"),
        ("Rear electrode", "PC-403<H-12030:carrier PC-404<PC-403 PC-405*1:rear<PC-404"),
        ("Three posts", "PC-406*3<H-12030:carrier"),
        ("Rings and spacers", "PC-407*3:1<@PC-406 PC-408*1:rear<PC-407:1 PC-407*3:2<PC-408:rear PC-409<PC-407:2 PC-407*3:3<PC-409 PC-408*1:front<PC-407:3 PC-407*3:4<PC-408:front"),
        ("Spring the stack", "PC-410<PC-407:4 PC-411*3<PC-410 PC-412*3<@PC-411"),
        ("Arc tube", "PC-413<PC-412,PC-405:rear"),
        ("Front electrode", "PC-405*1:front<PC-413 PC-414<PC-405:front PC-417<PC-414 PC-418*3<@PC-412"),
        ("Glass tube", "PC-415*1:rear<PC-402 PC-416<PC-415:rear,PC-417,PC-418 PC-415*1:front<PC-416 PC-419<PC-415:front"),
        ("Tie bars", "PC-420*6<PC-419 W-12*6:bars H-12050*6"),
        ("Hoops", "PC-421*3<H-12050 PC-F8X16*6"),
        ("Rear glass", "PC-415*1:window PC-427<PC-415:window PC-428<PC-427"),
        ("Feed-through", "PC-423<H-12050 PC-422<PC-423 W-12*3:feed H-12030*3:feed"),
        ("Starter socket", "PC-425<H-12030:feed PC-424<PC-425 PC-426<PC-424"),
        ("Grab bar", "PC-429<PC-428 W-12*4:grab H-12030*4:grab"),
        ("Front sleeve", "PC-431*3<PC-426 PC-432<PC-431"),
        ("Gas flask", "PC-430<PC-432"),
        ("Ring contact", "PC-433<PC-430,PC-432 PC-434<PC-433 PC-F12X25*3"),
        ("First glow", "PC-435<PC-F12X25")]),
    # On the rig. No root: the four pads carry the rails.
    "power_core": ("Power core", 1, [
        ("Keel rails", "PC-201 PC-202"),
        ("Bottom skin", "PC-203<PC-201,PC-202 W-12*8:skin H-12040*8:skin"),
        ("End rims", "PC-204<H-12040:skin PC-205<H-12040:skin PC-206*4<@PC-204/PC-205 PC-F8X16*4"),
        ("Nose", "core_nose<PC-205 PC-F12X25*4:nose"),
        ("Coil saddles", "PC-216*4<H-12040:skin H-12030*8:saddle PC-217*4<@PC-216 PC-H8X20*4"),
        ("Cradle walls", "PC-215*8<H-12030:saddle PC-222*16<@PC-215"),
        ("Coil rubbers", "PC-218*16<PC-222"),
        ("Upstands", "PC-219*3<PC-222 PC-220*3<PC-222 PC-F12X25*12:upstand"),
        ("Red mark", "PC-221<PC-203"),
        ("Far panel", "core_panel*1:far<PC-F12X25,PC-218,PC-F8X16 PC-H16X30*3:panel"),
        ("Rear ring", "core_hinge_quarter<PC-H16X30:panel core_quarter*1:bottom<core_hinge_quarter core_quarter*1:near<core_quarter:bottom "
                      "core_quarter*1:top<core_quarter:near PC-D12X25*4<core_quarter:top PC-H16X30*8:ring<PC-D12X25"),
        ("Front contact", "core_contact<PC-H16X30:ring W-12*2:foot H-12030*2:foot"),
        ("Hang the door", "core_door<PC-H16X30:ring"),
        ("Coils and leads", "core_coil*4<H-12030:foot core_cap<core_coil core_lead*4<core_coil"),
        ("Nose cover", "core_nose_cover<core_lead"),
        ("Heart", "core_heart<core_door,core_coil,core_lead"),
        ("Near panel", "core_panel*1:near<core_heart,core_nose_cover,core_cap H-12040*3:panel"),
        ("Lid", "core_lid<H-12040:panel"),
        ("Lifting pads", "core_pad*2<core_lid H-12040*4:pad")]),
}
CARRY = {"power_core": "equipment", **{k: "hand" for k in ("core_hinge", "core_latch", "core_lead", "core_cap", "core_pad", "core_nose_cover", "core_rim_block", "core_tail", "core_shaft", "core_strut")}}


# Little matrices: rows of a rotation, and a position.
def mul(A, B): return [[sum(A[i][k] * B[k][j] for k in range(3)) for j in range(3)] for i in range(3)]
def act(A, v): return [sum(A[i][k] * v[k] for k in range(3)) for i in range(3)]
def flip(A): return [list(c) for c in zip(*A)]
def far(a, b): return math.dist(a, b)
IDENTITY = [[1, 0, 0], [0, 1, 0], [0, 0, 1]]


def about(axis, degrees):
    """Right-handed about one Godot axis."""
    c, s = math.cos(math.radians(degrees)), math.sin(math.radians(degrees)); i, j = (axis + 1) % 3, (axis + 2) % 3
    A = [row[:] for row in IDENTITY]; A[i][i] = A[j][j] = c; A[i][j] = -s; A[j][i] = s
    return A


def from_quaternion(q):
    x, y, z, w = q
    return [[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)], [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)],
            [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]]


def to_quaternion(A):
    t = [1 + A[0][0] - A[1][1] - A[2][2], 1 - A[0][0] + A[1][1] - A[2][2], 1 - A[0][0] - A[1][1] + A[2][2], 1 + A[0][0] + A[1][1] + A[2][2]]
    i = max(range(4), key=lambda k: t[k]); s = 2 * math.sqrt(t[i]); d = [A[2][1] - A[1][2], A[0][2] - A[2][0], A[1][0] - A[0][1]]
    if i == 3: q = [d[0] / s, d[1] / s, d[2] / s, s / 4]
    else:
        q = [0.0] * 4; j, k = (i + 1) % 3, (i + 2) % 3
        q[i] = s / 4; q[j] = (A[i][j] + A[j][i]) / s; q[k] = (A[i][k] + A[k][i]) / s; q[3] = d[i] / s
    return [neat(v, 7) for v in q]


def euler(A):
    """Godot's YXZ degrees. Z is what is left once Y and X are undone, so a part
    standing at X 90, where Y and Z turn the same way, stays exact."""
    level = math.hypot(A[0][2], A[2][2])
    x = math.degrees(math.atan2(-A[1][2], level)); y = math.degrees(math.atan2(A[0][2], A[2][2])) if level > 1e-6 else 0.0
    rest = mul(flip(mul(about(1, y), about(0, x))), A)
    return [neat(v, 5) for v in (x, y, math.degrees(math.atan2(rest[1][0], rest[0][0])))]


def seat_in(parent, lie, child):
    """A copy's seat as assembly_runtime.gd reads it: the child's root piece in the
    frame of the parent's root piece. `parent` and `child` are the first copies' roots, `lie` is lie()."""
    B, q = (parent["A"], parent["at"]) if parent else (IDENTITY, [0, 0, 0])
    at = act(lie[0], child["at"]); at = act(flip(B), [at[i] + lie[1][i] - q[i] for i in range(3)])
    return [neat(v, 6) for v in at], euler(mul(flip(B), mul(lie[0], child["A"])))


def neat(v, places=5):
    v = round(v, places)
    return 0.0 if v == 0 else v


def godot(p): return [p[0], p[2], -p[1]]


def upright(axis):
    """A rotation that takes a screw's +Y onto `axis`."""
    x = [0, 0, 1] if abs(axis[1]) > .9 else [0, 1, 0]
    z = [x[1] * axis[2] - x[2] * axis[1], x[2] * axis[0] - x[0] * axis[2], x[0] * axis[1] - x[1] * axis[0]]
    n = math.hypot(*z); z = [c / n for c in z]
    x = [axis[1] * z[2] - axis[2] * z[1], axis[2] * z[0] - axis[0] * z[2], axis[0] * z[1] - axis[1] * z[0]]
    return flip([x, list(axis), z])


def works_hardware():
    """The door's, heart's and coils' screws, washers and dowels, in the same records
    as core_shell_hardware.py: door_checks.pieces(), heart_checks.pieces(), coil_checks.coil()."""
    sys.path.insert(0, str(DESIGN))
    import door_checks as door
    import core_checks
    out = []

    def add(part, of, into, at, axis): out.append(dict(part=part, of=of, into=into, at=[v / 1000 for v in at], axis=axis))   # hosts: the nearest of that number

    def polar(a, r, w): c, s = math.cos(math.radians(a)), math.sin(math.radians(a)); return r * c - w * s, r * s + w * c

    # Door: u out along angle a, w across it, d back from its front face at Y -1060.
    def on_door(part, of, into, a, u, w, d, axis):
        x, z = polar(a, u, w); ax, az = polar(a, axis[0], axis[1]); add(part, of, into, (x, -1060 - d, z), [ax, -axis[2], az])
    back, front, inward = (0, 0, 1), (0, 0, -1), (-1, 0, 0)
    for k in range(8):
        a = 45 * k; block = "PC-503" if k == 0 else "PC-504" if k == 4 else "PC-502"
        on_door("PC-F8X16", "PC-513", "PC-501", a + 22.5, 130, 0, 0, front)
        # Each frame has half its countersink: it holds this frame and the next one round.
        out[-1].update(toward=[.13 * math.cos(math.radians(a)), .13 * math.sin(math.radians(a)), 1.06], also="PC-513",
                       toward_also=[.13 * math.cos(math.radians(a + 45)), .13 * math.sin(math.radians(a + 45)), 1.06])
        for s in (-1, 1):
            on_door("PC-D12X25", block, "PC-501", a + s * door.RIM_DOWEL[1], door.RIM_DOWEL[0], 0, 20, back)
            on_door("PC-H8X20", "PC-520", "PC-501", a + 22.5, 310, s * 25.3, 28, back)
        on_door("PC-D12X25", "PC-524", "PC-522", a + 22.5, 223, 0, 33.5, back)
    for s in (-1, 1):
        for y in (64.5, 102.5):
            on_door("W-12", "PC-504", "PC-507", 180, 350, s * y, 57.5, inward)
            on_door("H-12040", "PC-504", "PC-507", 180, 347.5, s * y, 57.5, inward)
        on_door("W-12", "PC-503", "PC-505", 0, 325, s * 62, 40, inward)
        on_door("H-12040", "PC-503", "PC-505", 0, 322.5, s * 62, 40, inward)
        on_door("H-12050", "PC-550", "PC-551", core_checks.SHUT, 57, s * 14, 128, front)
    on_door("PC-F12X25", "PC-541", "PC-531", 0, 0, 0, 0, front)
    for c in (60, 120, 240, 300): on_door("PC-F8X16", "PC-545", "PC-501", 67.5 + c, 88, 0, -8, front)
    for s in (0, 180): on_door("PC-D12X25", "PC-501", "PC-501", 67.5 + s, door.ANCHOR, 0, 6.5, back)

    def in_heart(part, of, into, a, r, y, w=0):
        x, z = polar(a, r, w); add(part, of, into, (x, y, z), [0, 1, 0])
    for a in (90, 210, 330):
        in_heart("W-12", "PC-402", "PC-401", a, 118, -763); in_heart("H-12030", "PC-402", "PC-401", a, 118, -760.5)
        in_heart("W-12", "PC-422", "PC-419", a, 75, 70); in_heart("H-12030", "PC-422", "PC-419", a, 75, 72.5)
        in_heart("PC-F12X25", "PC-434", "PC-431", a, 110, 245)
    for a in range(30, 390, 60): in_heart("W-12", "PC-419", "PC-420", a, 164, 60); in_heart("H-12050", "PC-419", "PC-420", a, 164, 62.5)
    for y, a in ((-220, 30), (-380, 150), (-540, 270)):
        for o in (11, -11): x, z = polar(a, 178.9, o); ax, az = polar(a, 1, 0); add("PC-F8X16", "PC-421", "PC-420", (x, y, z), [ax, 0, az])
    for s in (1, -1):
        for z in (22, -22): add("W-12", "PC-401", "PC-429", (s * 162, -1035, z), [s, 0, 0]); add("H-12030", "PC-401", "PC-429", (s * 164.5, -1035, z), [s, 0, 0])

    for shift in COILS:
        for w, top, of, into in ((-25, -60, "PC-306", "PC-310"), (25, -54, "PC-309", "PC-311")):
            x, z = polar(45, 286, w); add("PC-F8X16", of, into, (x, 100 + 1000 * shift + top, z), [0, -1, 0])
    return out


def load_models():
    """{uid: piece} for every modelled piece, its pose and the middle of its mesh."""
    pieces, triangles = {}, {}
    for model, stem in FILES.items():
        data, binary = read(MODELS / (stem + ".glb"))
        nodes = data["nodes"]; copies = COILS if model == "coil" else COILS[:1]
        for node in nodes:
            info = node.get("extras", {}); uid = info.get("instance_id")
            if not uid: continue
            A = from_quaternion(node.get("rotation", [0, 0, 0, 1])); at = node.get("translation", [0, 0, 0])
            assert node.get("scale", [1, 1, 1]) == [1, 1, 1], uid
            lows, highs, count = [], [], 0

            def visit(n, B, p):
                nonlocal count
                for prim in data["meshes"][n["mesh"]]["primitives"] if "mesh" in n else ():
                    a = data["accessors"][prim["attributes"]["POSITION"]]; count += data["accessors"][prim["indices"]]["count"] // 3
                    corners = [[act(B, (x, y, z))[c] + p[c] for c in range(3)] for x in (a["min"][0], a["max"][0]) for y in (a["min"][1], a["max"][1]) for z in (a["min"][2], a["max"][2])]
                    lows.append([min(q[c] for q in corners) for c in range(3)]); highs.append([max(q[c] for q in corners) for c in range(3)])
                for c in n.get("children", ()):
                    m = nodes[c]; q = act(B, m.get("translation", [0, 0, 0])); visit(m, mul(B, from_quaternion(m.get("rotation", [0, 0, 0, 1]))), [p[i] + q[i] for i in range(3)])
            visit(node, IDENTITY, [0, 0, 0])          # in the piece's own frame
            low = [min(v[c] for v in lows) for c in range(3)]; high = [max(v[c] for v in highs) for c in range(3)]
            family, number = uid.split("__"); once = "PC-321" in info.get("merge_group", "")
            step = 2 if model == "coil" and family in ("PC-304", "PC-318", "PC-319", "PC-320") else 3 if family == "PC-313" else 1
            if family == "PC-H16-CAPTIVE": uid = f"{family}__C{number}"      # __001 to __004 are the prepared core's
            for k, y in enumerate(copies):
                name = uid if k == 0 or once else f"{family}__{int(number) + COPY_STEP[family] * k:03}"
                if once: y = COILS[3]
                elif k and name in pieces: raise SystemExit("Two pieces named " + name)
                shift = [at[0], at[1], at[2] - y]
                group = info.get("merge_group", ""); motion = info.get("motion_group", "")
                pieces[name] = dict(uid=name, part=family, model=model, node=node["name"], A=A, at=shift, low=low, high=high, group=group, motion=motion,
                                    copy=k + 1 if model == "coil" and not once else 0, tint=info["finish"])
                if once: break
            triangles[(model, uid)] = count
    return pieces, triangles


# How far a later coil's or lead's piece numbers run on from the file's.
COPY_STEP = defaultdict(lambda: 1, {"PC-304": 2, "PC-313": 3, "PC-318": 3, "PC-319": 3, "PC-320": 3})


def place_hardware(pieces):
    data, _ = read(author_core_hardware.PATH); box = {}
    for n in data["nodes"]:
        a = data["accessors"][data["meshes"][n["mesh"]]["primitives"][0]["attributes"]["POSITION"]]; t = n.get("translation", [0, 0, 0])
        box[n["name"]] = [[a[k][c] + t[c] for c in range(3)] for k in ("min", "max")]
    count = Counter(); placed = []
    for r in core_shell_hardware.hardware() + works_hardware():
        count[r["part"]] += 1
        # The game already has stock numbered H-12030__001: the core's own copies are __C001.
        uid = f'{r["part"]}__{"C" if r["part"] in GAME_KINDS else ""}{count[r["part"]]:03}'
        axis = godot(r["axis"]); low, high = box[r["part"]]
        placed.append(dict(uid=uid, part=r["part"], model="hardware", node=r["part"], A=upright(axis), at=godot(r["at"]), low=low, high=high,
                           group="", motion="", copy=0, tint="dark steel", axis=axis, **{k: r[k] for k in ("of", "into", "also", "toward", "toward_also") if k in r}))
    for p in placed: pieces[p["uid"]] = p
    return pieces


# Which copy a piece belongs to, by the models' merge groups; the door's by place.
GROUPS = {"PC-110_1": ("core_panel", "near"), "PC-110_2": ("core_panel", "far"), "PC-112": ("core_lid", ""), "PC-120_1": ("core_quarter", "near"),
          "PC-120_2": ("core_quarter", "top"), "PC-120_3": ("core_hinge_quarter", ""), "PC-120_4": ("core_quarter", "bottom"), "PC-170": ("core_contact", ""),
          "PC-115": ("core_nose_cover", ""), "PC-160_1": ("core_pad", "near"), "PC-160_2": ("core_pad", "far"), "PC-321": ("core_cap", ""), "PC-140": ("core_heart", "")}
NOSE = {"PC-207", "PC-208", "PC-209", "PC-210", "PC-211", "PC-212", "PC-213", "PC-214"}
DOOR = {"core_rim_block": ["PC-502"], "core_grab_block": ["PC-503", "PC-505"], "core_hinge_block": ["PC-504"], "core_hinge": ["PC-507", "PC-508", "PC-509", "PC-510"],
        "core_latch": ["PC-520", "PC-521", "PC-522", "PC-523"], "core_tail": ["PC-524", "PC-525"], "core_shaft": ["PC-531", "PC-532"],
        "core_strut": ["PC-542", "PC-543", "PC-544"], "core_lever": ["PC-550", "PC-551", "PC-552", "PC-553", "PC-554"]}
DOOR_OF = {part: name for name, parts in DOOR.items() for part in parts}
PARENT = {**{k: "power_core" for k in BUILD if k != "power_core"}, **{k: "core_door" for k in DOOR}, "core_hinge": "core_hinge_block", "core_tail": "core_latch"}
# How a later copy lies to the first: turned about the core's axis, slid along, or
# (the far side panel) turned end for end about Y -0.23.
COPY = {"core_panel": "end", "core_quarter": "turn", "core_pad": "turn", "core_rim_block": "turn", "core_latch": "turn", "core_tail": "turn", "core_strut": "turn",
        "core_hinge": "slide", "core_coil": "slide", "core_lead": "slide"}
# A tag picks some of one number: screws by the piece under their head, the rest
# from the rear forwards.
TAG_OF = {"cramp": ["PC-206"], "keeper": ["PC-228"], "carrier": ["PC-402"], "bars": ["PC-419"], "feed": ["PC-422"], "grab": ["PC-401"], "skin": ["PC-203"], "saddle": ["PC-216"], "nose": ["PC-207"], "upstand": ["PC-219", "PC-220"],
          "foot": ["PC-252"], "cover": ["PC-545"], "frame": ["PC-513"], "pad": ["PC-281"], "panel": ["PC-219", "PC-225"], "ring": ["PC-241"]}
RANK = {("PC-415", "window"): 0, ("PC-415", "rear"): 1, ("PC-415", "front"): 2}
MOTIONS = {  # design axes: pivot (metres), axis, travel, unit
    "door": ([-.42, -1.12, 0], [0, 0, -1], [0, 100], "deg"), "lever": ([0, -1.06, 0], [0, -1, 0], [0, 112.5], "deg"),
    **{f"latch_{k}": (None, [math.cos(math.radians(45 * k - 22.5)), 0, math.sin(math.radians(45 * k - 22.5))], [0, -.05], "m") for k in range(1, 9)},
    **{f"latch_spring_{k}": (None, [math.cos(math.radians(45 * k - 22.5)), 0, math.sin(math.radians(45 * k - 22.5))], [1, 1.893], "length") for k in range(1, 9)},
    **{f"hinge_pin_{k}": (None, [0, 0, -1 if k % 2 else 1], [0, .008], "m") for k in range(1, 5)},
    **{f"lock_{k}": ([.2376, y, .2376], [.7071, 0, .7071], [0, -90], "deg, with 3 mm inwards") for k, y in ((1, .135), (2, .385), (3, .065))},
    "catch_1": ([.2252, .37, .3030], [0, 1, 0], [0, 8], "deg"), "catch_2": ([-.2252, .37, .3030], [0, 1, 0], [0, -8], "deg"),
    **{f"dock_bolt_{k}": (None, [0, 1, 0], [0, -.02], "m") for k in range(1, 5)}, "contact_pin": (None, [0, 1, 0], [0, .006], "m"), "heart": (None, [0, 1, 0], [0, -.845], "m")}


def middle(p):
    c = act(p["A"], [(a + b) / 2 for a, b in zip(p["low"], p["high"])])
    return [c[i] + p["at"][i] for i in range(3)]


def number(uid): return uid.split("__")[0]


def group_pieces(pieces):
    """Every sub-assembly's copies in order: {definition: [{label, pieces}]}."""
    groups = defaultdict(lambda: defaultdict(list))
    def turn(p): return round(math.degrees(math.atan2(middle(p)[1], middle(p)[0])), 1) % 360
    for p in pieces.values():
        if p["model"] == "hardware": continue
        g, part = p["group"], p["part"]
        if part in DOOR_OF:
            name = DOOR_OF[part]
            label = {"core_rim_block": lambda: round(turn(p) / 45), "core_latch": lambda: int(turn(p) // 45) + 1, "core_tail": lambda: int(turn(p) // 45) + 1,
                     "core_hinge": lambda: 1 if middle(p)[1] > 0 else 2, "core_strut": lambda: 1 if turn(p) < 180 else 2}.get(name, lambda: "")()
        elif g.startswith("PC-150"): name, label = "core_door", ""
        elif g.startswith("PC-130"): name, label = "core_coil", p["copy"]
        elif g.startswith("PC-131"): name, label = "core_lead", p["copy"]
        elif g.startswith("PC-100"): name, label = ("core_nose", "") if part in NOSE else ("power_core", "")
        else: name, label = GROUPS[re.sub(r"^(PC-\d+)\.(bolt|hook)", lambda m: m[1], re.split(r"[ ]|\.pin", g)[0]) if g.split()[0] in GROUPS or "bolt" not in g and "hook" not in g else g.split(".")[0] + ("_" + g[-1] if "bolt" in g else "")]
        groups[name][label].append(p); p["home"] = (name, label)
    # Hosts, then the screws: each belongs to the smallest sub-assembly that holds
    # both pieces it joins. A block's dowels go in on the bench, so they are its own.
    named = defaultdict(list)
    for p in pieces.values(): named[p["part"]].append(p)
    def chain(home):
        out = [home]
        while out[-1][0] != "power_core":
            name = PARENT[out[-1][0]]; out.append((name, home[1] if name == "core_latch" else ""))
        return out
    for p in pieces.values():
        if p["model"] != "hardware": continue
        for key in ("of", "into", "also"):
            seek = p.get("toward_also" if key == "also" else "toward") or p["at"]
            if "__" not in p.get(key, "__"): p[key] = min((q for q in named[p[key]] if q is not p), key=lambda q: far(middle(q), seek))["uid"]
        a, b = (chain(pieces[p[key]]["home"]) for key in ("of", "into"))
        home = a[0] if p["part"] == "PC-D12X25" and number(p["of"]) in ("PC-502", "PC-503", "PC-504") else next(h for h in a if h in b)
        groups[home[0]][home[1]].append(p); p["home"] = home
    order = {"near": 0, "top": 1, "far": 1, "bottom": 2, "": 0}
    return {name: [dict(label=label, pieces=copies[label]) for label in sorted(copies, key=lambda v: order.get(v, v))] for name, copies in groups.items()}


def lie(name, first, copy, root):
    """How `copy` lies to the first of its kind: rotation, shift."""
    if copy is first: return IDENTITY, [0, 0, 0]
    a, b = (middle(next(p for p in c["pieces"] if p["part"] == root)) for c in (first, copy))
    if COPY[name] == "slide": return IDENTITY, [b[i] - a[i] for i in range(3)]
    if COPY[name] == "end": return about(1, 180), [0, 0, .46]
    return about(2, round(math.degrees(math.atan2(b[1], b[0]) - math.atan2(a[1], a[0])), 3)), [0, 0, 0]


def mount(name, label): return name[5:] + (f"_{label}" if label != "" else "")


def author():
    pieces, triangles = load_models(); place_hardware(pieces)
    rows = list(csv.DictReader((DESIGN / "core-components.csv").read_text().splitlines()))
    shown = lambda part: PART_NUMBERS.get(part, part)   # the six screws' models and kinds keep their working names
    have = Counter(shown(p["part"]) for p in pieces.values())
    assert have == Counter({r["part_id"]: int(r["qty"]) for r in rows}), "Pieces differ from core-components.csv"
    names = {r["part_id"]: re.sub(r"(?<=\d) x (?=\d)", " \u00d7 ", r["name"]) for r in rows}; finish = {r["part_id"]: r["finish"] for r in rows}
    groups = group_pieces(pieces); definitions, builds, worst = {}, [], (0, "")
    for name, (title, copies, pages) in BUILD.items():
        assert len(groups[name]) == copies, (name, [c["label"] for c in groups[name]])
        first = groups[name][0]; pool = defaultdict(list)
        for p in first["pieces"]: pool[p["part"]].append(p)
        for child, parent in PARENT.items():
            if parent == name:
                for c in groups[child]:
                    if name == "core_latch" and c["label"] != first["label"]: continue
                    A, shift = lie(child, groups[child][0], c, BUILD[child][2][0][1].split()[0])
                    spots = [middle(p) for p in c["pieces"]]
                    pool[child].append(dict(uid=mount(child, c["label"] if name != "core_latch" else ""), part=child, label=c["label"], lie=(A, shift), middle=[sum(v[i] for v in spots) / len(spots) for i in range(3)]))
        slots, order, taken, holder = {}, [], defaultdict(dict), {p["uid"]: p["uid"] for p in first["pieces"]}
        for parts in list(pool.values()):
            for p in parts:
                if "lie" in p:
                    label = p["label"]; stack = [(p["part"], label)]
                    while stack:
                        kid = stack.pop()
                        for c in groups[kid[0]]:
                            if c["label"] == kid[1]: holder.update({q["uid"]: p["uid"] for q in c["pieces"]})
                        stack += [(k, c["label"]) for k, v in PARENT.items() if v == kid[0] for c in groups[k] if kid[0] != "core_latch" or c["label"] == kid[1]]
        def spot(p): return p["middle"] if "middle" in p else middle(p)

        def pick(part, tag, n):
            rest = [p for p in pool[part] if p["uid"] not in slots]
            if tag in TAG_OF and part in GAME_KINDS or tag in TAG_OF and part in SPECS: rest = [p for p in rest if number(p["of"]) in TAG_OF[tag]]
            elif (part, tag) in RANK: rest = [sorted(pool[part], key=lambda p: -spot(p)[2])[RANK[part, tag]]]
            elif part.startswith("core_") and tag: rest = [p for p in rest if p["label"] == tag]
            elif tag in ("rear", "back", "front") or tag.isdigit(): rest = sorted(rest, key=lambda p: spot(p)[2] * (1 if tag == "front" else -1))[:n]
            assert len(rest) == n, f"{name}: {part}:{tag} wants {n}, has {len(rest)}"
            return sorted(rest, key=lambda p: p["uid"])

        def waits(p, rule):
            out = []
            for dep in filter(None, rule.split(",")):
                near = dep.startswith("@"); found = []
                for option in dep.lstrip("@").split("/"):
                    part, _, tag = option.partition(":")
                    found += [q for uid, q in taken[part].items() if not tag or tag in q["tags"]]
                assert found, f"{name}: {p['uid']} waits for {dep}, which comes later"
                out += [min(found, key=lambda q: far(spot(q["piece"]), spot(p)))["piece"]["uid"]] if near else [q["piece"]["uid"] for q in found]
            return out
        root = None; page_list = []
        for page, text in pages:
            page_slots = []
            for token in text.split():
                head, _, rule = token.partition("<"); head, _, tag = head.partition(":"); part, _, n = head.partition("*"); tag = tag or ""
                for p in pick(part, tag, int(n or 1)):
                    need = waits(p, rule)
                    if "of" in p:
                        need += [holder[p[k]] for k in ("of", "into", "also") if p.get(k) in holder]
                        if part != "W-12": need += [q["piece"]["uid"] for q in taken["W-12"].values() if far(q["piece"]["at"], p["at"]) < .003]
                    if root and not need: need = [root]
                    slot = dict(requires=sorted(set(need) - {p["uid"]}))
                    if "lie" in p:
                        at, turned = seat_in(pieces[root] if root else None, p["lie"], next(q for q in groups[part][0]["pieces"] if q["part"] == BUILD[part][2][0][1].split()[0]))
                        slot.update(assembly=part, milestone="ready", snap_position=at, snap_rotation_degrees=turned)
                    else:
                        slot.update(accepts=GAME_KINDS.get(part, part.lower()), pose_source=p["uid"])
                    slots[p["uid"]] = slot; page_slots.append(p["uid"])
                    taken[part][p["uid"]] = dict(piece=p, tags={tag})
                    if root is None and name != "power_core": root = p["uid"]
            page_list.append(dict(title=page, slots=page_slots))
        left = [p["uid"] for parts in pool.values() for p in parts if p["uid"] not in slots]
        assert not left, f"{name}: on no page: {left[:6]}"
        definitions[name] = dict(title=title, carry_class=CARRY.get(name, "two_hand"), interaction="components",
                                 **({"root_slot": root, "frame_source": root, "work_locations": ["station"]} if root else {}),
                                 slots=slots, milestones=dict(ready=list(slots)), pages=page_list)
        # Every later copy's pieces, one to a seat.
        for c in groups[name]:
            A, shift = lie(name, first, c, number(root)) if root else (IDENTITY, [0, 0, 0]); seats = {}
            free = defaultdict(list)
            for p in c["pieces"]: free[p["part"]].append(p)
            for p in first["pieces"]:
                want = act(A, middle(p)); want = [want[i] + shift[i] for i in range(3)]
                best = min(free[p["part"]], key=lambda q: far(middle(q), want)); free[p["part"]].remove(best)
                miss = far(middle(best), want); worst = max(worst, (miss, f'{name}_{c["label"]} {best["uid"]}')); seats[p["uid"]] = best["uid"]
            home = PARENT.get(name); up = c["label"] if home == "core_latch" else ""
            builds.append(dict(id=name + (f'_{c["label"]}' if c["label"] != "" else ""), definition=name, seats=seats, **({"base": seats[root]} if root else {}),
                               **({"parent": home + (f"_{up}" if up else ""), "slot": mount(name, "" if home == "core_latch" else c["label"])} if home else {})))
    kinds = {}
    for p in pieces.values():
        if p["part"] in GAME_KINDS or p["part"].lower() in kinds: continue
        size = [b - a for a, b in zip(p["low"], p["high"])]; longest = max(size); part = p["part"]; family = shown(part)
        kinds[part.lower()] = dict(family=family, variant="power_core", title=f"{family} \u00b7 {names[family]}", short_title=names[family], finish=finish[family],
                                   carry_class="pocket" if longest <= .09 else "hand" if longest <= .45 else "two_hand",
                                   collision_shapes=[dict(type="box", position=[neat((a + b) / 2) for a, b in zip(p["low"], p["high"])], size=[neat(v) for v in size])],
                                   **({"standard_hardware": SPECS[part]} if part in SPECS else {}))
    audit_standard_hardware(kinds)
    sources, members = {}, defaultdict(list)
    for uid, p in pieces.items():
        sources[uid] = dict(family=shown(p["part"]), model=p["model"], node=p["node"], position=[neat(v) for v in p["at"]], quaternion=to_quaternion(p["A"]))
        if p["motion"] and not p["motion"].startswith(("inner_", "outer_")): members[p["motion"]].append(uid)
    motions = {k: dict(pivot=godot(v[0]) if v[0] else None, axis=[neat(c, 4) for c in godot(v[1])], travel=v[2], unit=v[3], sources=members.get(k, [])) for k, v in MOTIONS.items()}
    assert set(members) <= set(motions), set(members) - set(motions)
    doc = dict(version=1, about="Generated by game/workshop/tools/author_core_parts.py; do not edit.", place=PLACE,
               models={m: f"res://assets/power-core/{stem}.glb" for m, stem in {**FILES, "hardware": "hardware"}.items()},
               shared_kinds=sorted(GAME_KINDS.values()), parts=kinds, assemblies=definitions, builds=builds,
               items=[dict(instance_id=u, source_id=u, part_id=shown(p["part"]), kind=GAME_KINDS.get(p["part"], p["part"].lower())) for u, p in pieces.items()],
               sources=sources, motions=motions)
    return doc, worst


def text(doc):
    """One line a record: readable diffs, small file."""
    line = lambda v: json.dumps(v, ensure_ascii=False, separators=(",", ":"))  # noqa: E731
    out = []
    for key, value in doc.items():
        if key == "assemblies": body = "{\n" + ",\n".join(f"{line(k)}:{{" + ",\n".join(f" {line(f)}:" + ("{\n" + ",\n".join(f"  {line(s)}:{line(d)}" for s, d in v.items()) + "}" if f == "slots" else line(v)) for f, v in d.items()) + "}" for k, d in value.items()) + "}"
        elif isinstance(value, dict) and key != "place": body = "{\n" + ",\n".join(f"{line(k)}:{line(v)}" for k, v in value.items()) + "}"
        elif isinstance(value, list): body = "[\n" + ",\n".join(map(line, value)) + "]"
        else: body = line(value)
        out.append(f"{line(key)}:{body}")
    return "{\n" + ",\n".join(out) + "}\n"


def main():
    check = argparse.ArgumentParser(); check.add_argument("--check", action="store_true"); check = check.parse_args().check
    doc, worst = author()
    files = {PATH: text(doc).encode(), author_core_hardware.PATH: author_core_hardware.build()}
    files.update({OUT / (stem + ".glb"): (MODELS / (stem + ".glb")).read_bytes() for stem in FILES.values()})
    files.update({RIG_KIT / (stem + ".glb"): (RIGS / (stem + ".glb")).read_bytes() for stem in RIG_FILES})
    assert worst[0] < .0005, f"A copy's piece misses its seat by {1000 * worst[0]:.2f} mm: {worst[1]}"
    stale = [p.name for p, raw in files.items() if not p.exists() or p.read_bytes() != raw]
    if check:
        if stale: raise SystemExit("Stale, run author_core_parts.py: " + ", ".join(stale))
    else:
        for p, raw in files.items(): p.write_bytes(raw)
    print(f"{len(doc['items'])} pieces, {len(doc['parts'])} new kinds, {len(doc['assemblies'])} definitions, {len(doc['builds'])} builds, "
          f"{sum(len(d['pages']) for d in doc['assemblies'].values())} pages; worst seat {1000 * worst[0]:.3f} mm ({worst[1]})")


if __name__ == "__main__":
    main()
