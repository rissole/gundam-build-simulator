"""Block views of our own hall, drawn from the layout data, as guide pictures for the look paintings.

Run with any Python that has numpy (Blender's bundled one does), from the repository root:
  <Blender>/python/bin/python3 design/game/workshop-look/guide.py [view ...]
Reads workshop-layout.json, hip-workshop.json and cameras.json; writes guides/<view>.png.
Hall and gantry come from the layout's solids; shelving, lifts, rigs and the robot are massing.
Colours are the approved paints, so a painter can read what each block is.
"""
import json, math, random, struct, sys, zlib
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
GAME = HERE.parents[2] / "game" / "workshop"
sys.path.insert(0, str(GAME / "tools"))
import workshop_zones as zones

LAYOUT = json.loads((GAME / "assets" / "workshop-layout.json").read_text())
HIP = json.loads((GAME / "assets" / "hip-workshop.json").read_text())
W = LAYOUT["workshop"]
C = dict(floor=(196, 197, 195), pad=(182, 184, 183), wall=(208, 210, 209), roof=(188, 192, 194), slate=(98, 114, 124),
         deep=(58, 72, 80), yellow=(246, 173, 34), ochre=(187, 137, 59), rubber=(49, 54, 62), armour=(228, 222, 208),
         metal=(150, 154, 156), light=(255, 255, 248), deck=(120, 128, 132), glass=(222, 234, 240), top=(170, 176, 178))
BOXES = []


def box(lo, hi, colour):
    BOXES.append((tuple(min(a, b) for a, b in zip(lo, hi)), tuple(max(a, b) for a, b in zip(lo, hi)), C.get(colour, colour)))


def at(x, y, z, w, h, d, colour):
    box((x - w / 2, y - h / 2, z - d / 2), (x + w / 2, y + h / 2, z + d / 2), colour)


def rail(x0, x1, z0, z1, y, colour="ochre", gap=1.4):
    """A handrail along one side of a deck: two rails, posts and a toe board."""
    length = max(x1 - x0, z1 - z0)
    for h in (.55, 1.1):
        box((x0 - .025, y + h - .025, z0 - .025), (x1 + .025, y + h + .025, z1 + .025), colour)
    n = max(1, round(length / gap))
    for i in range(n + 1):
        at(x0 + (x1 - x0) * i / n, y + .55, z0 + (z1 - z0) * i / n, .06, 1.1, .06, colour)


def deck(x0, x1, z0, z1, y, sides="", colour="ochre", legs=True):
    box((x0, y - .16, z0), (x1, y, z1), "deck")
    box((x0 - .02, y - .06, z0 - .02), (x1 + .02, y - .01, z1 + .02), "yellow")
    if legs:
        for x in (x0 + .1, x1 - .1):
            for z in (z0 + .1, z1 - .1):
                at(x, (y - .16) / 2, z, .14, y - .16, .14, "slate"); at(x, .02, z, .32, .04, .32, "deep")
    for s in sides.split():
        rail(*{"x-": (x0, x0, z0, z1), "x+": (x1, x1, z0, z1), "z-": (x0, x1, z0, z0), "z+": (x0, x1, z1, z1)}[s], y, colour)


def paint(solid):
    uid, kind = solid["id"], solid["material"]
    if uid.startswith("truss"): return "slate"
    if uid.startswith("roof"): return "roof"
    if uid.startswith("wall"): return "wall"
    if "_mark" in uid: return "yellow"
    if uid.startswith("floor"): return "floor"
    if "crane_bridge" in (solid["parent"], uid) or uid.startswith(("crane_bridge", "crane_trolley")): return "yellow"
    if any(k in uid for k in ("_rail", "_post", "guard", "davit", "boom")) and kind == "yellow": return "ochre"
    if any(k in uid for k in ("_pad", "saddle", "contact", "_block")): return "rubber"
    return {"yellow": "yellow", "steel": "slate", "dark": "deep", "deck": "deck", "wall": "wall", "floor": "floor"}[kind]


def solids():
    for s in W["solids"]:
        if s.get("hidden") or not W["groups"].get(s["parent"], {}).get("enabled", True):
            continue
        lo, hi = zones.world_box(s, W["groups"])
        box(lo, hi, paint(s))
    x0, x1, z0, z1 = zones.INTERIOR
    for b in W["bays"].values():
        a = b["bounds"]
        for lo, hi in (((a[0], a[2]), (a[1], a[2] + .1)), ((a[0], a[3] - .1), (a[1], a[3])), ((a[0], a[2]), (a[0] + .1, a[3])), ((a[1] - .1, a[2]), (a[1], a[3]))):
            box((lo[0], 0, lo[1]), (hi[0], .005, hi[1]), "yellow")
    # Roof lights in rows, clerestory glazing on the long walls, wall base.
    for x in (-7, 6, 19):
        for z in range(-6, 38, 4):
            at(x, 23.7, z, .5, .12, 2.6, "light")
    for x, s in ((x0, 1), (x1, -1)):
        box((x, 17.4, -8), (x + s * .05, 21.2, 38), "glass")
        for z in range(-8, 39, 2): at(x + s * .08, 19.3, z, .1, 3.8, .12, "slate")


def shelving():
    rnd = random.Random(7)
    hall = W["parts_hall"]
    yaw = {"south": (0, 1), "north": (0, -1), "east": (1, 0), "west": (-1, 0)}
    top = hall["height"]
    for c in hall["columns"] + hall["end_bays"]:
        x0, x1, z0, z1 = c["x0"], c["x1"], c["z0"], c["z1"]
        fx, fz = yaw[c["facing"]]
        along = (z0, z1) if fx else (x0, x1)
        face = (x1 if fx > 0 else x0) if fx else (z1 if fz > 0 else z0)
        depth = min(.6, (x1 - x0) if fx else (z1 - z0))

        def put(a0, a1, y0, y1, d0, d1, colour):  # d: metres in from the front
            n = fx or fz
            f0, f1 = face - n * d0, face - n * d1
            if fx: box((f0, y0, a0), (f1, y1, a1), colour)
            else: box((a0, y0, f0), (a1, y1, f1), colour)
        for a in along: put(a - .03, a + .03, 0, top, 0, depth, "slate")
        put(*along, 0, .1, .02, depth, "deep"); put(*along, top - .06, top, 0, depth, "slate")
        a0, a1 = along[0] + .04, along[1] - .04
        grid = {"d": (4, 1), "c": (6, 2), "m": (8, 3)}.get(c["type"])
        if grid:
            rows, cols = grid
            put(a0, a1, .1, top - .06, .05, depth, "deep")
            for i in range(rows):
                for j in range(cols):
                    h = (top - .2) / rows; w = (a1 - a0) / cols
                    y = .12 + i * h; a = a0 + j * w
                    put(a + .008, a + w - .008, y + .008, y + h - .008, 0, .05, "slate")
                    put(a + w * .1, a + w * .9, y + h * .45, y + h * .85, -.006, 0, "armour")
                    put(a + w * .3, a + w * .7, y + h * .12, y + h * .2, -.03, 0, "metal")
            continue
        levels = hall["shelves"] if c["type"] == "s" else hall["decks"] if c["type"] in "LX" else [.16]
        for i, y in enumerate(levels):
            put(a0, a1, y - .05, y, 0, depth, "slate"); put(a0, a1, y - .06, y, -.01, 0, "deep"); put(a0 + .08, a0 + .38, y - .055, y - .005, -.014, 0, "armour")
            room = (levels[i + 1] if i + 1 < len(levels) else top - .1) - y - .1
            if i < len(c["families"]) and c["families"][i]:
                n = rnd.choice((1, 2, 2, 3)); w = (a1 - a0) / n
                for j in range(n):
                    g = w * rnd.uniform(.08, .2); h = room * rnd.uniform(.35, .8)
                    put(a0 + j * w + g, a0 + (j + 1) * w - g, y, y + h, .08, depth * .8, rnd.choice(("armour", "metal", "metal", "deep")))
    for s in hall["sections"]:  # each aisle's sign beam, tied to the shelving on both sides
        z = s.get("sign_z", s["z1"])
        if s.get("title") is None: continue
        for x in (s["x0"], s["x1"]): at(x, 1.7, z - .05, .1, 3.4, .1, "slate")
        box((s["x0"] - .05, 3.15, z - .12), (s["x1"] + .05, 3.45, z), "slate")
        box((s["cx"] - .8, 3.2, z), (s["cx"] + .8, 3.4, z + .02), "armour")
        for x in (s["x0"] + .12, s["x1"] - .12): box((x - .04, 0, s["z0"]), (x + .04, .006, s["z1"]), "armour")
    for b in hall["benches"]:
        box((b["x0"], b["top"] - .08, b["z0"]), (b["x1"], b["top"], b["z1"]), "metal")
        for x in (b["x0"] + .08, b["x1"] - .08):
            for z in (b["z0"] + .08, b["z1"] - .08): at(x, b["top"] / 2 - .04, z, .1, b["top"] - .08, .1, "slate")


def lifts():
    for e in W["elevators"].values():
        x, _, z = e["origin"]; w, d = e["shaft_size"]; top = e["guide_top"] + .8
        for sx in (-1, 1):
            for sz in (-1, 1): at(x + sx * w / 2, top / 2, z + sz * d / 2, .22, top, .22, "slate")
        for y in np.arange(3.2, top, 3.2):
            for s in (-1, 1):
                at(x + s * w / 2, y, z, .12, .14, d, "slate"); at(x, y, z + s * d / 2, w, .14, .12, "slate")
        cw, cd = e["size"]
        at(x, .1, z, cw, .14, cd, "deck")
        for s in (-1, 1): rail(x + s * cw / 2, x + s * cw / 2, z - cd / 2, z + cd / 2, .17, "yellow")
        at(x, 2.5, z, cw, .1, cd, "yellow")


def rigs():
    for p in HIP["equipment"]["platforms"]:
        x0, x1, z0, z1 = p["deck"]
        deck(x0, x1, z0, z1, p["top"], " ".join(k for k, v in p["edges"].items() if v == "rail"))
        for f in p["stairs"]:
            n = f["risers"]
            for i in range(n):
                s = -1 if f["edge"].endswith("-") else 1
                x = (x0 if s < 0 else x1) + s * f["run"] * (i + .5) / n
                at(x, p["top"] * (1 - (i + 1) / (n + .5)), f["at"], f["run"] / n, .05, f["width"], "yellow")
    r = W["rail"]; g = r["galleries"]
    x = r["station_x"]
    for px in (r["station_x"], r["lanes"]["parking"]):
        t = r["table"]
        box((px - t["half_width"], 0, t["z"][0]), (px + t["half_width"], .012, t["z"][1]), "deep")
        for s in (-1, 1):
            a, b = sorted((px + s * g["deck"][0], px + s * g["deck"][1]))
            deck(a, b, *g["z"], 1.5, "x+" if s > 0 else "x-", "yellow")
            n = 8
            for i in range(n): at((a + b) / 2, 1.5 * (i + .5) / n, 10.25 + 1.75 * (i + .5) / n, .55, .05, .2, "yellow")
    # The lying right leg on the parked rig, on its low yellow beam.
    p = r["lanes"]["parking"]
    at(p, .55, 14.6, .5, .4, 8, "yellow")
    leg(p, None)
    t = r["tailstock"]
    for s in (-1, 1):
        a, b = sorted((x + s * t["legs"][0], x + s * t["legs"][1]))
        box((a - .15, 0, t["z"][0]), (b + .15, t["top"], t["z"][1]), "slate")
        at((a + b) / 2, .05, sum(t["z"]) / 2, 1.1, .1, 1.3, "deep")
    box((x - 2.1, t["top"] - .4, t["z"][0]), (x + 2.1, t["top"] + .2, t["z"][1]), "slate")
    at(x, t["parked_axis"], t["z"][1] + .1, 2.6, .5, .3, "yellow")
    hs = r["headstock"]["parked_x"]
    at(hs, 1.45, 20.6, .9, 2.9, .9, "yellow")
    tw = r["towers"]
    for lane, s in (("left", -1), ("right", 1)):
        a, b = sorted((r["lanes"][lane] + s * tw["x"][0], r["lanes"][lane] + s * tw["x"][1]))
        box((a, 0, tw["z"][0]), (b, tw["top"], tw["z"][1]), "slate")
        a, b = sorted((r["lanes"][lane] + s * tw["base"][0], r["lanes"][lane] + s * tw["base"][1]))
        box((a, 0, tw["base_z"][0]), (b, .15, tw["base_z"][1]), "deep")
        c = r["lanes"][lane] + s * 2.8
        at(c, 3.4, sum(tw["z"]) / 2, .5, 1.2, 1.2, "yellow")
    j = LAYOUT["foot_jig"]; c = j["head"]["center"]; s = j["head"]["size"]
    at(c[0], 1.3, c[2], s[0], 2.6, s[2], "slate"); at(c[0], 1.35, c[2] + s[2] / 2, 1.9, 1.9, .3, "yellow")
    b = j["beams"]
    for q in (-1, 1): box((j["axis"][0] + q * b["x"] - .12, 1.0, b["z"][0]), (j["axis"][0] + q * b["x"] + .12, 1.25, b["z"][1]), "yellow")
    foot(14.1, 1.35, 4.6)
    m = W["mobile_platform"]; x, _, z = m["parking"]
    deck(x - .6, x + .6, z - 1.1, z + 1.1, .6, "x- x+", "yellow")
    c = W["crane"]["console"]; at(c[0], .5, c[2], .3, 1.0, .3, "yellow")
    # The crane's hook and riding platform, parked.
    x, y, z = W["crane"]["park"]
    at(x, (y + 23) / 2, z, .06, 23 - y, .06, "deep"); at(x, y, z, .6, .6, .6, "yellow")
    at(x + 1.4, y + .1, z, 2.8, .16, .16, "yellow")
    box((x + 2.05, y - 1.3, z - .75), (x + 3.55, y - 1.2, z + .75), "deck")
    for k in (-1, 1): rail(x + 2.05, x + 3.55, z + k * .75, z + k * .75, y - 1.2, "yellow")


def foot(x, y, z):
    at(x, y - .75, z - .1, 1.5, .5, 2.8, "armour"); at(x, y - .3, z - .5, 1.2, .5, 1.7, "armour"); at(x, y + .1, z + .4, .9, .5, .9, "deep")


def leg(x, z=None):
    """A leg's massing: lying along z on the parked rig, or standing at the hip."""
    parts = [(0, 1.5, 1.35, 1.6, "armour"), (1.5, 3.6, 1.6, 1.7, "armour"), (3.6, 4.3, 1.1, 1.1, "deep"), (4.3, 7.2, 1.55, 1.6, "armour"), (7.2, 7.9, 1.0, 1.0, "deep")]
    for a, b, w, d, colour in parts:
        if z is None: box((x - w / 2, 2.35 - d / 2, 11 + a), (x + w / 2, 2.35 + d / 2, 11 + b), colour)
        else: box((x - w / 2, 2.7 + a, z - d / 2), (x + w / 2, 2.7 + b, z + d / 2), colour)


def robot():
    for x in W["robot"]["hips"]:
        z = W["robot"]["origin"][2]
        foot(x, 2.45, z); leg(x, z)
    at(13, 11.0, 26, 3.4, 1.5, 1.9, "armour"); at(13, 12.1, 26, 1.8, .8, 1.5, "deep"); at(13, .7, 26, 5.4, 1.4, 5.0, "deep")


def stores():
    """What stands on the store stands: the big pieces, as blocks."""
    at(-7, 3.4, 27.5, 4.6, 3.6, 2.6, "armour"); at(-7, 5.4, 27.5, 2.2, .6, 1.6, "deep")
    at(-7, 2.4, 31.3, 1.9, 2.0, 1.9, "deep"); at(-7, 2.3, 35, 3.0, 2.4, 1.4, "armour")
    for x, z in ((-5.5, 5.5), (-8.8, 7.3)): at(x, 2.2, z, 1.7, 1.5, 2.2, "armour")
    for key in ("baseplate", "left", "right", "top", "crown"):  # the head's pieces, each on its own posts
        b = [zones.world_box(s, W["groups"]) for s in W["solids"] if s["id"].startswith("head_%s_store" % key)]
        lo = [min(q[0][i] for q in b) for i in range(3)]; hi = [max(q[1][i] for q in b) for i in range(3)]
        box((lo[0], hi[1], lo[2]), (hi[0], hi[1] + .8, hi[2]), "armour")
    for x in (-10.5, -9.0, -7.25, -5.8, -4.1, -2.9):  # leg bones on low racks
        for z in (19, 22): at(x, .8, z, .9, 1.6, .3, "slate")
        at(x, 1.85, 20.5, .7, .5, 4.4, "metal")


def crane_bay():
    """Proposed, for the crane-bay view only: the platform's painted landing spot and the duct to the gantry's foot."""
    x0, x1, z0, z1 = 9.4 - 1.45, 9.4 + 1.45, 20.72 - 1.2, 20.72 + 1.2
    for a, b, c, d in ((x0, x1, z1 - .1, z1), (x0, x0 + .1, z0, z1), (x1 - .1, x1, z0, z1)): box((a, 0, c), (b, .006, d), "yellow")
    for i in range(12): box((x0 + i * 2.9 / 12, 0, z0), (x0 + (i + 1) * 2.9 / 12, .006, z0 + .25), "yellow" if i % 2 else "rubber")
    for a, b, c, d in ((7.68, 7.92, 23.1, 25.7), (7.68, 9.32, 25.46, 25.7), (9.08, 9.32, 25.46, 30.4)): box((a, 0, c), (b, .05, d), "slate")


# ------------------------------------------------------------------ drawing
SHADE = {(0, 1): 1.0, (0, -1): .74, (1, 1): .90, (1, -1): .80, (2, 1): .86, (2, -1): .93}


def render(view, width=1600, height=900):
    eye = np.array(view["eye"], float); f = np.array(view["look"], float) - eye; f /= np.linalg.norm(f)
    r = np.cross(f, (0, 1, 0)); r /= np.linalg.norm(r); u = np.cross(r, f)
    k = height / 2 / math.tan(math.radians(view["fov"]) / 2)
    depth = np.full((height, width), 1e9); ids = np.zeros((height, width), int); img = np.zeros((height, width, 3)); img[:] = C["wall"]
    face_id = 0
    for lo, hi, colour in BOXES:
        for axis in range(3):
            for sign in (-1, 1):
                face_id += 1
                at_ = (hi if sign > 0 else lo)[axis]
                if (eye[axis] - at_) * sign <= 0: continue
                b, c = [i for i in range(3) if i != axis]
                quad = []
                for p, q in ((lo[b], lo[c]), (hi[b], lo[c]), (hi[b], hi[c]), (lo[b], hi[c])):
                    v = np.zeros(3); v[axis] = at_; v[b] = p; v[c] = q
                    v -= eye; quad.append((v @ r, v @ u, v @ f))
                near = .08; clip = []
                for i in range(4):
                    a, e = quad[i], quad[(i + 1) % 4]
                    if a[2] >= near: clip.append(a)
                    if (a[2] >= near) != (e[2] >= near):
                        t = (near - a[2]) / (e[2] - a[2]); clip.append(tuple(a[j] + t * (e[j] - a[j]) for j in range(3)))
                if len(clip) < 3: continue
                pts = [(width / 2 + k * p[0] / p[2], height / 2 - k * p[1] / p[2]) for p in clip]
                xs = [p[0] for p in pts]; ys = [p[1] for p in pts]
                x0, x1 = max(0, math.floor(min(xs))), min(width, math.ceil(max(xs)) + 1); y0, y1 = max(0, math.floor(min(ys))), min(height, math.ceil(max(ys)) + 1)
                if x0 >= x1 or y0 >= y1: continue
                gx, gy = np.meshgrid(np.arange(x0, x1) + .5, np.arange(y0, y1) + .5)
                mask = np.ones(gx.shape, bool)
                area = sum(pts[i][0] * pts[(i + 1) % len(pts)][1] - pts[(i + 1) % len(pts)][0] * pts[i][1] for i in range(len(pts)))
                for i in range(len(pts)):
                    (ax, ay), (bx, by) = pts[i], pts[(i + 1) % len(pts)]
                    mask &= ((bx - ax) * (gy - ay) - (by - ay) * (gx - ax)) * (1 if area > 0 else -1) >= 0
                if not mask.any(): continue
                n = np.zeros(3); n[axis] = 1
                nr, nu, nf = n @ r, n @ u, n @ f
                d = at_ - eye[axis]
                den = nr * (gx - width / 2) / k - nu * (gy - height / 2) / k + nf
                with np.errstate(divide="ignore", invalid="ignore"): z = d / den
                sub = depth[y0:y1, x0:x1]; mask &= (z > 0) & (z < sub - 1e-4)
                sub[mask] = z[mask]; ids[y0:y1, x0:x1][mask] = face_id
                shade = SHADE[(axis, sign)] if colour != C["light"] else 1.0
                img[y0:y1, x0:x1][mask] = np.array(colour) * shade
    edge = np.zeros(ids.shape, bool)
    edge[:, 1:] |= ids[:, 1:] != ids[:, :-1]; edge[1:] |= ids[1:] != ids[:-1]
    fade = np.clip(1.15 - depth / 60, .25, .6)[..., None]
    img = np.where(edge[..., None], img * (1 - fade) + np.array((40, 48, 54)) * fade, img)
    haze = np.clip(depth / 220, 0, .2)[..., None]; img = img * (1 - haze) + 225 * haze
    return img.clip(0, 255).astype(np.uint8)


def save(path, img):
    h, w, _ = img.shape
    raw = b"".join(b"\0" + img[y].tobytes() for y in range(h))
    chunk = lambda t, d: struct.pack(">I", len(d)) + t + d + struct.pack(">I", zlib.crc32(t + d))
    path.write_bytes(b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0)) + chunk(b"IDAT", zlib.compress(raw, 9)) + chunk(b"IEND", b""))


if __name__ == "__main__":
    solids(); shelving(); lifts(); rigs(); stores(); robot()
    views = json.loads((HERE / "cameras.json").read_text())
    for name in sys.argv[1:] or views:
        hall = len(BOXES)
        if name == "crane-bay": crane_bay()
        save(HERE / "guides" / (name + ".png"), render(views[name]))
        del BOXES[hall:]
        print(name)
