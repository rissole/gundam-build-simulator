"""Where the power core's loose parts and finished pieces stand: the one place that says so.

`author_workshop_blockout.py` builds the shelves, the bank's drawers and the waiting rack
from these tables; `design/game/workshop-upper-body/core_slice.py` checks them. The parts
and their sizes come from the core's data (`assets/power-core/core-parts.json`).

`CORE_STOCK` is the setting a build generator reads: `columns`, extra shelving of its own
(none: the parts hall holds the core), and `homes`, each finished sub-assembly's place on
the waiting rack. `scripts/waiting_rack.gd` is the same rack in the game.

Metres; x east, z toward the gantry. Rooms and part boxes are in millimetres.
"""
import json
import math
import struct
from collections import Counter
from functools import lru_cache
from pathlib import Path

ASSETS = Path(__file__).resolve().parents[1] / "assets"
COLOUR = "#cf7f7a"


def pc(text):
    return [None if n == "-" else "PC-" + n for n in text.split()]


# ------------------------------------------------------------------ shelves
# type: columns wide, then its places as (across, up) from the column's middle and the floor,
# with each place's clear room (across, up, in), millimetres. s, L and c are the hall's own.
# T and t are a tall bay, a whole or half a column wide, for parts standing on end; m is a
# cabinet of 21 small drawers over two wide ones, taken by their fronts like the bank's.
S_ROOM = [(0, y, 790, h, 560) for y, h in ((400, 490), (930, 490), (1460, 590))]
KINDS = {
    "P": (2, [(0, 210, 1590, 1700, 560)]),
    "s": (1, S_ROOM),
    "P": (2, [(0, 210, 1590, 1700, 560)]),
    "L": (2, [(0, 350, 1590, 760, 560), (0, 1150, 1590, 900, 560)]),
    "c": (1, [((i % 2*2-1)*200, 300*(i//2+1), 330, 230, 520) for i in range(12)]),
    "P": (2, [(0, 210, 1590, 1740, 560)]),
    "T": (1, [(0, 350, 790, 1700, 560)]),
    "t": (.5, [(0, 350, 390, 1700, 560)]),
    "m": (1, [((i % 3-1)*250, 1840-225*(i//3), 235, 205, 520) for i in range(21)]
          + [(x, 262, 365, 205, 520) for x in (-190, 190)]),
    # The chest's (chest_storage.py), from the same kit. h: 60 small drawers. k: half shelves. w, f and
    # g: upright slots between sheets, two tiers of five, five and eight full height. l: a long shelf
    # with four levels. R: five tiers of long arms. Places from the floor up, left to right.
    "h": (1, [((i % 5-2)*150, 225+150*(i//5), 135, 100, 520) for i in range(60)]),
    "k": (1, [((i % 2-.5)*380, (210, 810, 1410)[i//2], 370, 530, 560) for i in range(6)]),
    "w": (1, [((i % 5-2)*152, (210, 1110)[i//5], 142, 820, 560) for i in range(10)]),
    "f": (1, [((i-2)*152, 210, 142, 1700, 560) for i in range(5)]),
    "g": (1, [((i-3.5)*94.8, 210, 86, 1700, 560) for i in range(8)]),
    "l": (2, [(0, 210+430*i, 1540, 370, 560) for i in range(4)]),
    "R": (3, [(0, 210+345*i, 2350, 285, 560) for i in range(5)]),
}
DRAWERS, SLOTS = "mch", "wfg"
# Face -> first depth into the hall, then the furniture from there back. Append-only, like the
# hall's own bins: a None is an empty place.
STOCK = {
    "2E": (4.25, [("m", pc("503 504 505 506 507 508 509 510 511 512 513 520 521 522 523 524 525 530 531 532 533 - -")),
                  ("m", pc("534 540 541 542 543 544 545 550 551 552 553 554 555 556 - - - - - - - 502 -")),
                  ("L", pc("514 501"))]),
    "2W": (8.25, [("s", pc("305 301 302")), ("s", pc("307 304 308")), ("s", pc("515 - 303")),
                  ("m", pc("306 310 311 312 313 314 315 316 317 318 319 320 321 322 - - - - - - - - -")),
                  ("m", pc("403 404 405 407 409 410 411 412 414 417 418 423 424 425 426 429 430 431 435 - - 402 408")),
                  ("c", pc("415 422 427 428 434 - - - - - - -")),
                  ("s", pc("401 432 419")), ("s", pc("413 421 433")),
                  ("t", pc("416")), ("t", pc("420")), ("t", pc("406")), ("t", [None])]),
    "3W": (8.25, [("T", pc("203")), ("t", pc("201")), ("t", pc("202")), ("s", pc("204 205 207")), ("s", pc("216 215 251")),
                  ("m", pc("206 208 209 211 212 213 214 217 218 219 220 221 222 223 227 228 233 234 235 - - 210 256")),
                  ("m", pc("242 243 244 252 253 254 255 257 258 271 272 281 282 - - - - - - - - - -")),
                  ("T", pc("225")), ("s", pc("226 232 241")), ("T", pc("231"))]),
}
# Both windings of a coil come off one reel, so the outer one has no place of its own.
SAME_STOCK = {"PC-309": "PC-307"}
# The core's own screws, in the hardware bank at aisle 3's mouth beside the shared ones.
SCREWS = ["PC-F12025", "PC-H8020", "PC-F8016", "PC-H16030", "PC-D12025", "PC-H16"]


@lru_cache(None)
def data():
    return json.loads((ASSETS / "power-core/core-parts.json").read_text())


def families():
    """Every part number with a place in the hall's columns."""
    return [f for _, stock in STOCK.values() for _, fams in stock for f in fams if f]


def small_cabinet():
    """The m cabinet's drawers, by their fronts: x from its middle, y up from the floor; clear room in metres."""
    return [dict(size="medium", x=x/1000, y=y/1000, w=(w+7)/1000, h=(h+10)/1000, clear=[w/1000, h/1000, d/1000]) for x, y, w, h, d in KINDS["m"][1]]


# --------------------------------------------------------------- how a part stands
LEANS = (0, 9, 6, 20, 30, 45)   # degrees back, in order of preference; 0 only for what stands by itself
# What the shelf holds where that isn't the model: the copper strip on its reel (coil.md),
# lying on its side, its axis along the winding's own.
ON_THE_SHELF = {"PC-307": [480, 480, 100]}


def axis_turns():
    """The 24 square-on orientations as (degrees, basis rows), plainest first."""
    from workshop_zones import euler_basis
    found = {}
    for x in (0, 90, -90, 180):
        for y in (0, 90, 180, -90):
            for z in (0, 90, -90, 180):
                basis = [[round(v) for v in row] for row in euler_basis((x, y, z))]
                key = json.dumps(basis)
                rank = (sum(map(bool, (x, y, z))), abs(x)+abs(y)+abs(z))
                if key not in found or rank < found[key][0]:
                    found[key] = (rank, [x, y, z], basis)
    return [v[1:] for v in sorted(found.values(), key=lambda v: (v[0], v[1]))]


def degrees(basis):
    """Godot's YXZ angles of a basis given as rows."""
    x = math.asin(max(-1, min(1, -basis[1][2])))
    if abs(basis[1][2]) < .999999:
        y, z = math.atan2(basis[0][2], basis[2][2]), math.atan2(basis[1][0], basis[1][1])
    else:
        y, z = math.atan2(-basis[2][0], basis[0][0]), 0
    return [round(math.degrees(v), 3)+0. for v in (x, y, z)]


def standing(size, count, room, plumb=False):
    """How a part stands on an open shelf: its broad face to the aisle, leaning back when it is thin.

    All `count` copies fit behind or beside it, 30 mm round the lot and 10 mm apart. Returns
    dict(rotation, lean, front, whole, rail): `front` is what the aisle sees (across, up) of the broad
    face, `whole` whether that is all of it. None if nothing fits. `plumb`: it stands as built, for a hoist.
    """
    best = None
    for angles, basis in axis_turns():
        w, h, d = [sum(abs(basis[i][k])*size[k] for k in range(3)) for i in range(3)]
        for lean in [0] if plumb and basis[1][1] == 1 else [] if plumb else LEANS:
            if not plumb and (lean == 0) != (d >= h/3):
                continue
            c, s = math.cos(math.radians(lean)), math.sin(math.radians(lean))
            tall, deep, pitch = h*c+d*s, h*s+d*c, d/c+10
            if tall+30 > room[1] or w+60 > room[0]:
                continue
            across = int((room[0]-50)//(w+10))
            up = int((room[1]-20)//(h+10)) if lean == 0 else 1
            rows = math.ceil(count/across/up)
            if deep+(rows-1)*pitch > min(room[2]-20, 540):
                continue
            whole = d <= min(w, h)+1e-6
            shown = min(w, h*c)
            score = (shown >= 80 or whole, round(w*h*c, -2), -LEANS.index(lean), -h)
            if best is None or score > best[0]:
                turn = [[1, 0, 0], [0, c, s], [0, -s, c]]
                leant = [[sum(turn[i][k]*basis[k][j] for k in range(3)) for j in range(3)] for i in range(3)]
                best = score, dict(rotation=degrees(leant) if lean else angles, lean=lean, front=[round(w), round(h*c)], whole=whole,
                                   rail=[round(.66*tall/1000, 4), round((-deep/2+(h*c-.66*tall)*s/c)/1000, 4)] if lean else None)
    return best and best[1]


def between(size, room):
    """How a plate stands in an upright slot: its thin way across, as deep in as goes, held by the sheets."""
    best = None
    for angles, basis in axis_turns():
        w, h, d = [sum(abs(basis[i][k])*size[k] for k in range(3)) for i in range(3)]
        if w+10 <= room[0] and h+30 <= room[1] and d <= min(room[2]-20, 540):
            score = (-round(w), round(d))
            if best is None or score > best[0]:
                best = score, dict(rotation=angles, lean=0, front=[round(w), round(h)], whole=False, rail=None)
    return best and best[1]


def shelved(doc=None, stock=None, only=None, few={}, plumb=()):
    """{part number: standing()} for every part on an open shelf: the core's, or another section's
    `stock` [(kind, numbers)] of parts data `doc`, `only` those numbers. `few`: how many of a number fit,
    where that isn't all of them; the shelf shows one either way."""
    doc, stock = doc or data(), stock or [v for _, bays in STOCK.values() for v in bays]
    count = Counter(i["part_id"] for i in doc["items"])
    out = {}
    for kind, fams in stock:
        if kind in DRAWERS:
            continue
        for family, (_, _, *room) in zip(fams, KINDS[kind][1]):
            if family and (only is None or family in only):
                size = ON_THE_SHELF.get(family) or [1000*v for v in doc["parts"][family.lower()]["collision_shapes"][0]["size"]]
                out[family] = between(size, room) if kind in SLOTS else standing(size, min(count[family], few.get(family, 99)), room, family in plumb)
    return out


# ------------------------------------------------------------- the waiting rack
# Halfway between the benches and the rig, its face to the east: south of where the crane's
# platform lands with the foot loads and steps off, east of the hip socket stand's hand wheel.
# Two 1.72 m bays, the first nearer the gantry, on the left of the player in front of it.
RACK = dict(at=(8.38, 7.9), size=(.65, 3.44), height=2.05, bay=1.72)
# Finished piece: its place's room (across, up, in) from the models, bay, shelf height, across from the bay's left end, and
# the sub-assemblies that wait there, left to right.
WAIT = {
    "heart": ((1.32, .37, .36), 0, .15, .06, ["core_heart"]),
    "near panel": ((1.61, .30, .58), 0, .70, .06, ["core_panel_near"]),
    "far panel": ((1.61, .30, .58), 0, 1.06, .06, ["core_panel_far"]),
    "lid": ((1.61, .30, .58), 0, 1.42, .06, ["core_lid"]),
    "door": ((.83, .87, .25), 1, .15, .05, ["core_door"]),
    "coil": ((.13, .62, .61), 1, .15, .98, ["core_coil_1", "core_coil_2", "core_coil_3", "core_coil_4"]),
    "ring quarter": ((.14, .36, .65), 1, 1.10, .05, ["core_quarter_near", "core_quarter_top", "core_quarter_bottom", "core_hinge_quarter"]),
    "front contact": ((.39, .26, .64), 1, 1.10, .74, ["core_contact"]),
    "nose cover": ((.41, .16, .15), 1, 1.10, 1.20, ["core_nose_cover"]),
    "nose": ((.61, .25, .61), 1, 1.55, .05, ["core_nose"]),
    "lead": ((.10, .10, .32), 1, 1.55, .72, ["core_lead_1", "core_lead_2", "core_lead_3", "core_lead_4"]),
    "earth cap": ((.10, .10, .14), 1, 1.55, 1.24, ["core_cap"]),
    # Two more decks between the existing posts. Narrow pieces stand end-on.
    "rim block": ((.10, .15, .4), 0, 1.81, .05, ["core_rim_block_"+str(i) for i in (1,2,3,5,6,7)]),
    "grab block": ((.10, .15, .4), 0, 1.81, .83, ["core_grab_block"]),
    "hinge block": ((.13, .15, .4), 0, 1.81, .96, ["core_hinge_block"]),
    "barrel": ((.10, .15, .2), 0, 1.81, 1.12, ["core_hinge_1","core_hinge_2"]),
    "lever": ((.20, .19, .55), 0, 1.81, 1.39, ["core_lever"]),
    "latch": ((.065, .13, .42), 1, 1.87, .045, ["core_latch_"+str(i) for i in range(1,9)]),
    "tail": ((.047, .13, .2), 1, 1.87, .805, ["core_tail_"+str(i) for i in range(1,9)]),
    "strut": ((.045, .13, .2), 1, 1.87, 1.421, ["core_strut_1","core_strut_2"]),
    "shaft": ((.081, .13, .26), 1, 1.87, 1.571, ["core_shaft"]),
    "pad": ((.12, .10, .21), 1, 1.55, 1.40, ["core_pad_near", "core_pad_far"]),
}


def turned(q):
    """Basis rows of a quaternion (x, y, z, w)."""
    x, y, z, w = q
    return [[1-2*(y*y+z*z), 2*(x*y-z*w), 2*(x*z+y*w)], [2*(x*y+z*w), 1-2*(x*x+z*z), 2*(y*z-x*w)], [2*(x*z-y*w), 2*(y*z+x*w), 1-2*(x*x+y*y)]]


@lru_cache(None)
def corners(model):
    """{node: its mesh's points in the piece's own frame} of one of the core's model files."""
    from glb_io import read
    gltf, blob = read(ASSETS / data()["models"][model].removeprefix("res://assets/"))
    nodes, out = gltf["nodes"], {}

    def collect(node, basis, at, into):
        if "mesh" in node:
            found = set()
            for primitive in gltf["meshes"][node["mesh"]]["primitives"]:
                a = gltf["accessors"][primitive["attributes"]["POSITION"]]
                view = gltf["bufferViews"][a["bufferView"]]
                start, step = view.get("byteOffset", 0)+a.get("byteOffset", 0), view.get("byteStride", 12)
                found.update(struct.unpack_from("<3f", blob, start+k*step) for k in range(a["count"]))
            into += [[at[i]+sum(basis[i][k]*p[k] for k in range(3)) for i in range(3)] for p in found]
        for child in (nodes[c] for c in node.get("children", ())):
            turn, move = turned(child.get("rotation", (0, 0, 0, 1))), child.get("translation", (0, 0, 0))
            collect(child, [[sum(basis[i][k]*turn[k][j] for k in range(3)) for j in range(3)] for i in range(3)],
                    [at[i]+sum(basis[i][k]*move[k] for k in range(3)) for i in range(3)], into)

    for node in nodes:
        if "part_id" in node.get("extras", {}):
            collect(node, turned((0, 0, 0, 1)), (0, 0, 0), out.setdefault(node["name"], []))
    return out


def finished_box(build, solid=None):
    """A finished sub-assembly's box in its own frame, its first piece's: (low, high) metres.

    From the models; with `solid`, a basis to turn it by, the box of the game's collision
    boxes instead, which stand proud of round pieces fitted at an angle."""
    builds = {b["id"]: b for b in data()["builds"]}
    sources = data()["sources"]
    pieces, look = [], [build]
    while look:
        name = look.pop()
        pieces += builds[name]["seats"].values()
        look += [b["id"] for b in builds.values() if b.get("parent") == name]
    root = sources[builds[build]["base"]]
    kinds = {item["instance_id"]: item["kind"] for item in data()["items"]}
    frame, low, high = turned(root["quaternion"]), [1e9]*3, [-1e9]*3
    for uid in pieces:
        source = sources[uid]
        basis = turned(source["quaternion"])
        points = corners(source["model"])[source["node"]]
        if solid:
            shape = data()["parts"].get(kinds[uid], {}).get("collision_shapes", [None])[0]
            points = [[shape["position"][i]+shape["size"][i]*((n >> i & 1)-.5) for i in range(3)] for n in range(8)] if shape else []
        for p in points:
            p = [source["position"][i]+sum(basis[i][k]*p[k] for k in range(3))-root["position"][i] for i in range(3)]
            p = [sum(frame[k][i]*p[k] for k in range(3)) for i in range(3)]
            if solid:
                p = [sum(solid[i][k]*p[k] for k in range(3)) for i in range(3)]
            low, high = [min(a, b) for a, b in zip(low, p)], [max(a, b) for a, b in zip(high, p)]
    return low, high


@lru_cache(None)
def rack_places():
    """The rack's 53 places: [dict(name, build, position, size, home, home_rotation_degrees, room)].

    `position` is the middle of the place's floor and `size` its room (x, y, z). `home` and
    `home_rotation_degrees` put the finished piece's first part where the whole piece stands on
    that floor, `rest` above it on a block; `finished` is the finished piece's own size there.
    """
    from workshop_zones import euler_basis
    (rx, rz), out = RACK["at"], []
    for name, ((w, h, d), bay, y, x, builds) in WAIT.items():
        for i, build in enumerate(builds):
            middle = rz+RACK["size"][1]/2-RACK["bay"]*bay-x-i*(w+.03)-w/2
            low, high = finished_box(build)
            best = None
            for angles, basis in axis_turns():
                dims = [sum(abs(basis[r][k])*(high[k]-low[k]) for k in range(3)) for r in range(3)]  # x in, y up, z across
                over = sum(max(0, a-b) for a, b in zip(dims, (d, h, w)))
                if best is None or over < best[0]-1e-6:
                    best = over, angles, dims
            over, angles, dims = best
            basis = euler_basis(angles)
            centre = [sum(basis[r][k]*(low[k]+high[k])/2 for k in range(3)) for r in range(3)]
            # The game stands it on its collision boxes: a block fills the gap under the round ones.
            rest = max(0, centre[1]-dims[1]/2-finished_box(build, basis)[0][1])
            home = [rx-centre[0], y+rest+dims[1]/2-centre[1], middle-centre[2]]
            if y > 1.8:
                lo, hi = finished_box(build, basis)
                home = [rx+.27-hi[0], y-lo[1], middle-(lo[2]+hi[2])/2]
            out.append(dict(name=name+(f" {i+1}" if len(builds) > 1 else ""), build=build, position=[rx, y, round(middle, 4)], size=[d, h, w], rest=round(rest, 4),
                            home=[round(v, 4) for v in home], home_rotation_degrees=angles, finished=[round(v, 4) for v in dims], over=round(over, 4)))
    return out


CORE_STOCK = dict(columns=[], homes={p["build"]: dict(home=p["home"], home_rotation_degrees=p["home_rotation_degrees"], home_top=p["position"][1])
                                     for p in rack_places()})
