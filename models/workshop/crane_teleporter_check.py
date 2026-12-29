"""The crane teleporter's sizes and check. Plain Python, no Blender:

    python3 models/workshop/crane_teleporter_check.py [FILE.glb]      # output/crane_teleporter.glb if none is named

Prints PASS, or each fault with its place. Godot axes, metres, +Y up. Origin: the floor under the pad's middle. The player walks
on from +Z and faces -Z, where the button is. Brief: design/game/workshop-look/model-briefs/C1-teleporter.md
"""
import json
import struct
import sys
from math import atan2, cos, degrees, floor, hypot, radians, sin
from pathlib import Path

HALF, TOP = .600, 1.300                 # the whole pad with its rail: half its width and depth, and its height
HOUSING = (.150, .950, -.660)            # the button's housing may reach further back: to this side, above this, as far as this
TREAD, WALK = .120, .47                 # the walking face, and the radius it is measured to
GLASS = .112                            # the lit floor between the treads: no higher
LIT = (.15, .35)                        # its share of the walking face
RAIL = (.530, 1.120, .034, 78)          # the rail: radius and height of its middle, half its thickness, how far it goes to each side
POSTS = (-72, -24, 24, 72)              # degrees from the button, to the player's right
AXIS = (0, sin(radians(40)), cos(radians(40)))            # the way the button faces
SEAT = (0, 1.176, -.462)                # Button's origin on that axis
LENS = (.101, -.030, .022)              # the button's radius, and how far it reaches along its axis, at rest
TRAVEL = .014                           # how far it goes in
STEM = .045                             # what of it lies deeper is no thicker than this
DUCT = (.130, .035, -.800, -2.640, .268)   # half its width, its height past the third number, and its cut end: z = -2.640 + .268 x
MOST, MOST_DUCT = 16000, 1500
BODY = {"gunmetal", "steel", "copper", "graphite", "rubber", "deck"}
NODES = {"CraneTeleporter": BODY, "Button": {"glow"}, "Lamp_Floor": {"glow"}, "Lamp_Posts": {"glass", "glow"}, "Lamp_Rim": {"glass"},
         "Duct": {"gunmetal", "steel", "rubber"}, "Hand": None}
KIND = {5120: "b", 5121: "B", 5122: "h", 5123: "H", 5125: "I", 5126: "f"}


def read(path):
    """Each node by name: its place, its paints, its triangles in the model's frame and the paint of each."""
    data = path.read_bytes()
    size = struct.unpack_from("<I", data, 12)[0]
    doc, blob = json.loads(data[20:20+size]), data[28+size:]

    def values(index):
        a = doc["accessors"][index]
        view, kind = doc["bufferViews"][a["bufferView"]], KIND[a["componentType"]]
        n = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4}[a["type"]]
        step = view.get("byteStride") or n*struct.calcsize(kind)
        at = view.get("byteOffset", 0)+a.get("byteOffset", 0)
        rows = [struct.unpack_from(f"<{n}{kind}", blob, at+i*step) for i in range(a["count"])]
        return [r[0] for r in rows] if n == 1 else rows

    out = {}

    def walk(index, turn, at):
        node = doc["nodes"][index]
        x, y, z, w = node.get("rotation", (0, 0, 0, 1))
        own = [[1-2*(y*y+z*z), 2*(x*y-z*w), 2*(x*z+y*w)], [2*(x*y+z*w), 1-2*(x*x+z*z), 2*(y*z-x*w)], [2*(x*z-y*w), 2*(y*z+x*w), 1-2*(x*x+y*y)]]
        scale = node.get("scale", (1, 1, 1))
        here = apply(turn, at, node.get("translation", (0, 0, 0)))
        turned = [[sum(turn[i][k]*own[k][j] for k in range(3))*scale[j] for j in range(3)] for i in range(3)]
        faces, paints, painted = [], set(), []
        for part in doc["meshes"][node["mesh"]]["primitives"] if "mesh" in node else []:
            paints.add(doc["materials"][part["material"]]["name"].split(".")[0] if "material" in part else "none")
            points = [apply(turned, here, p) for p in values(part["attributes"]["POSITION"])]
            order = values(part["indices"])
            faces += [tuple(points[k] for k in order[i:i+3]) for i in range(0, len(order), 3)]
            painted += [doc["materials"][part["material"]]["name"].split(".")[0] if "material" in part else "none"]*(len(order)//3)
        out[node["name"]] = {"at": here, "up": tuple(turned[i][1] for i in range(3)), "paints": paints, "faces": faces, "painted": painted}
        for child in node.get("children", []):
            walk(child, turned, here)

    for index in doc["scenes"][doc.get("scene", 0)]["nodes"]:
        walk(index, [[1, 0, 0], [0, 1, 0], [0, 0, 1]], (0, 0, 0))
    return out


def apply(m, at, p):
    return tuple(at[i]+sum(m[i][k]*p[k] for k in range(3)) for i in range(3))


def points(faces, step=.012):
    """Points all over the triangles, close enough that nothing thicker than a screw slips through."""
    for a, b, c in faces:
        n = max(1, int(max(hypot(*(q[i]-p[i] for i in range(3))) for p, q in ((a, b), (b, c), (c, a)))/step)+1)
        for i in range(n+1):
            for j in range(n+1-i):
                yield tuple(a[k]+(b[k]-a[k])*i/n+(c[k]-a[k])*j/n for k in range(3))


def on_axis(p):
    """How far along the button's axis a point lies from SEAT, and how far beside it."""
    d = [p[i]-SEAT[i] for i in range(3)]
    t = sum(d[i]*AXIS[i] for i in range(3))
    return t, hypot(*(d[i]-t*AXIS[i] for i in range(3)))


def solids(faces):
    """Edges that don't close, and the places of solids turned inside out."""
    ids, edges, root = {}, {}, []

    def find(i):
        while root[i] != i:
            root[i] = root[root[i]]
            i = root[i]
        return i

    named = []
    for face in faces:
        k = []
        for p in face:
            key = tuple(round(v*2e5) for v in p)
            if key not in ids:
                ids[key] = len(root)
                root.append(len(root))
            k.append(ids[key])
        if len(set(k)) < 3:
            continue
        named.append((k, face))
        for i in range(3):
            edge = (k[i-1], k[i])
            edges[edge] = edges.get(edge, 0)+1
            root[find(edge[0])] = find(edge[1])
    open_ = sum(1 for (a, b), n in edges.items() if edges.get((b, a), 0) != n)
    volume, spot = {}, {}
    for k, (a, b, c) in named:
        g = find(k[0])
        o = spot.setdefault(g, a)
        u, v, w = ([p[i]-o[i] for i in range(3)] for p in (a, b, c))
        volume[g] = volume.get(g, 0)+(u[0]*(v[1]*w[2]-v[2]*w[1])-u[1]*(v[0]*w[2]-v[2]*w[0])+u[2]*(v[0]*w[1]-v[1]*w[0]))/6
    return open_, [spot[g] for g, v in volume.items() if v <= 0]


def highest(faces, spots):
    """The upper surface over each spot (x, z): its height, None over a hole."""
    cell, grid = .05, {}
    for f in faces:
        x, z = [p[0] for p in f], [p[2] for p in f]
        for i in range(floor(min(x)/cell), floor(max(x)/cell)+1):
            for j in range(floor(min(z)/cell), floor(max(z)/cell)+1):
                grid.setdefault((i, j), []).append(f)
    out = []
    for x, z in spots:
        best = None
        for a, b, c in grid.get((floor(x/cell), floor(z/cell)), []):
            area = (b[0]-a[0])*(c[2]-a[2])-(c[0]-a[0])*(b[2]-a[2])
            if abs(area) < 1e-12:
                continue
            u = ((x-a[0])*(c[2]-a[2])-(c[0]-a[0])*(z-a[2]))/area
            v = ((b[0]-a[0])*(z-a[2])-(x-a[0])*(b[2]-a[2]))/area
            if u >= 0 and v >= 0 and u+v <= 1:
                y = a[1]+u*(b[1]-a[1])+v*(c[1]-a[1])
                best = y if best is None or y > best else best
        out.append(best)
    return out


def check(path):
    model, bad = read(path), []

    def no(what, p=None):
        bad.append(what+("" if p is None else "  at (%.3f, %.3f, %.3f)" % tuple(p)))

    if set(model) != set(NODES):
        no(f"nodes: missing {sorted(set(NODES)-set(model))}, not asked for {sorted(set(model)-set(NODES))}")
        return bad, model
    for name, paints in NODES.items():
        got = model[name]
        if paints is not None and not got["faces"]:
            no(name+": no triangles")
        elif paints is not None and got["paints"]-paints:
            no(f"{name}: paint {sorted(got['paints']-paints)}")
        want = SEAT if name == "Button" else apply([[0, AXIS[0], 0], [0, AXIS[1], 0], [0, AXIS[2], 0]], SEAT, (0, LENS[2], 0)) if name == "Hand" else (0, 0, 0)
        if max(abs(got["at"][i]-want[i]) for i in range(3)) > .001:
            no(f"{name}: origin, not at (%.3f, %.3f, %.3f)" % want, got["at"])
        open_, turned = solids(got["faces"])
        if open_:
            no(f"{name}: {open_} edges don't close")
        for p in turned[:3]:
            no(name+": a solid inside out", p)
    if any(abs(model["Button"]["up"][i]-AXIS[i]) > .001 for i in range(3)):
        no("Button: its own +Y is not the way it faces")
    count = {name: len(got["faces"]) for name, got in model.items()}
    if sum(count.values()) > MOST or count["Duct"] > MOST_DUCT:
        no(f"triangles: {sum(count.values())} of {MOST}, duct {count['Duct']} of {MOST_DUCT}")

    worst = {}                          # the first point of each kind of fault

    def first(what, p):
        worst.setdefault(what, p)

    pad = [f for name in ("CraneTeleporter", "Lamp_Floor", "Lamp_Posts", "Lamp_Rim") for f in model[name]["faces"]]
    low, guard = 9, -9
    for p in points(pad):
        x, y, z = p
        r, t, side = hypot(x, z), *on_axis(p)
        low = min(low, y)
        back = HOUSING[2] if abs(x) < HOUSING[0] and y > HOUSING[1] else -HALF
        if abs(x) > HALF+.001 or z > HALF+.001 or z < back-.001 or y > TOP+.001:
            first("outside the pad's size", p)
        if TREAD+.004 < y and (r < .34 or y < 1.0 and r < .44):
            first("in the player's room over the pad", p)
        if y > TREAD+.004 and z > -.07:
            first("in the open front: only the rail's side stands above the tread", p)
        if side < LENS[0]+.002 and t > LENS[1]-TRAVEL-.001 and not (side <= STEM+.004 and t < LENS[1]):
            first("in the button's way", p)
        if LENS[0] < side < .137 and abs(t) < .06:
            guard = max(guard, t)
    if abs(low) > .001:
        no(f"the feet stand at y {low:.3f}, not 0")
    if not LENS[2]+.004 <= guard <= LENS[2]+.012:
        no(f"the guard's ring stands {guard-LENS[2]:.3f} before the button, not .004 to .012")
    reach = [-9, 9]
    for p in points(model["Button"]["faces"]):
        t, side = on_axis(p)
        reach = [max(reach[0], t), min(reach[1], side)]
        if side > LENS[0] or t > LENS[2]+.001 or t < LENS[1]-.031 or t < LENS[1]-.001 and side > STEM:
            first("Button: outside its room", p)
    if abs(reach[0]-LENS[2]) > .001:
        no(f"Button: its front lies at {reach[0]:.3f}, not {LENS[2]:.3f}")
    ends = 9
    for p in points(model["Duct"]["faces"]):
        x, y, z = p
        ends = min(ends, z-DUCT[3]-DUCT[4]*x)
        if abs(x) > DUCT[0]+.001 or y < -.001 or z > -.55 or y > (DUCT[1] if z < DUCT[2] else TREAD)+.001:
            first("Duct: outside its room", p)
    if not -.001 <= ends <= .004:
        no(f"Duct: its end lies {ends:.3f} from the tower's slab")
    for what, p in worst.items():
        no(what, p)

    # The rail and its posts are where hands and legs expect them.
    for a in range(-RAIL[3], RAIL[3]+1, 6):
        if abs(a) < 18:
            continue                    # the button's housing
        x, z = RAIL[0]*sin(radians(a)), -RAIL[0]*cos(radians(a))
        y = highest(model["CraneTeleporter"]["faces"], [(x*.9999, z*.9999)])[0]
        if y is None or not RAIL[1]+RAIL[2]-.002 <= y <= RAIL[1]+RAIL[2]+.022:
            no(f"no rail {a} degrees from the button" if y is None or y < 1 else f"rail {a} degrees from the button: its top at y {y:.3f}")
    glow = [p for p in points(model["Lamp_Posts"]["faces"]) if .5 < p[1] < .9]
    for a in POSTS:
        if not any(abs(degrees(atan2(p[0], -p[2]))-a) < 4 and abs(hypot(p[0], p[2])-RAIL[0]) < .05 for p in glow):
            no(f"no lit post {a} degrees from the button")

    # The walking face: true, and the light shows between the treads.
    spots = [(x*.0171+.0031, z*.0171+.0047) for x in range(-28, 28) for z in range(-28, 28)]
    spots = [s for s in spots if hypot(*s) < WALK]
    tread, lit = highest(model["CraneTeleporter"]["faces"], spots), highest(model["Lamp_Floor"]["faces"], spots)
    shown = 0
    for s, y, g in zip(spots, tread, lit):
        if y is not None and y > .9:
            continue                    # under the housing
        if g is not None and (y is None or g > y):
            shown += 1
            if g > GLASS+.001:
                no("Lamp_Floor: too high", (s[0], g, s[1]))
                break
        elif y is None or y < TREAD-.016:
            no("a hole in the walking face", (s[0], y or 0, s[1]))
            break
    if not LIT[0] <= shown/len(spots) <= LIT[1]:
        no(f"light shows on {shown/len(spots):.0%} of the walking face, not {LIT[0]:.0%} to {LIT[1]:.0%}")
    return bad, model


if __name__ == "__main__":
    file = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parent/"output"/"crane_teleporter.glb"
    faults, found = check(file)
    print("triangles", {name: len(got["faces"]) for name, got in found.items() if got["faces"]}, "in all", sum(len(got["faces"]) for got in found.values()))
    for line in faults:
        print("NO ", line)
    print("FAIL" if faults else "PASS", file.name)
    sys.exit(bool(faults))
