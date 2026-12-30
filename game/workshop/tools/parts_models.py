"""Shared chest and head model measurements and deterministic asset publishing."""
import struct
from functools import cached_property
from itertools import product

from author_core_parts import act, from_quaternion, neat

POCKET_KG = 3.5                 # the design pockets by size; heavier than this goes in the hand
CARRY = {"pocket": "pocket", "hand": "hand", "two-hand": "two_hand", "trolley": "equipment", "hoist": "equipment", "crane": "equipment"}
def flat(v): return [neat(c, 6) for c in v]


def values(data, blob, index, form, many):
    a = data["accessors"][index]; view = data["bufferViews"][a["bufferView"]]; step = view.get("byteStride", many * struct.calcsize(form)); start = view.get("byteOffset", 0) + a.get("byteOffset", 0)
    return [struct.unpack_from(f"<{many}{form}", blob, start + i * step) for i in range(a["count"])]


class Mesh:
    """A node of a model: its name, how it stands in the assembled model, its mesh's box."""
    def __init__(s, model, data, blob, node):
        s.model, s.node, s.data, s.blob, s.faces = model, node["name"], data, blob, data["meshes"][node["mesh"]]["primitives"]
        s.all = None; s.number, s.finish, s.mirrored = node["extras"]["part_id"], node["extras"].get("finish"), "-mirrored" in data["meshes"][node["mesh"]]["name"]
        s.A, s.at = from_quaternion(node.get("rotation", [0, 0, 0, 1])), node.get("translation", [0, 0, 0])
        boxes = [data["accessors"][p["attributes"]["POSITION"]] for p in s.faces]
        s.low, s.high = [min(b["min"][i] for b in boxes) for i in range(3)], [max(b["max"][i] for b in boxes) for i in range(3)]
        assert "scale" not in node, s.node

    @cached_property
    def middle(s): return s.solid()[1]

    def points(s):
        if s.all is None: s.all = sorted({p for f in s.faces for p in values(s.data, s.blob, f["attributes"]["POSITION"], "f", 3)})
        return s.all

    def solid(s):
        """A closed mesh's volume in cubic metres, and its middle."""
        total, middle = 0, [0, 0, 0]
        for p in s.faces:
            at = values(s.data, s.blob, p["attributes"]["POSITION"], "f", 3); i = [v[0] for v in values(s.data, s.blob, p["indices"], {5123: "H", 5125: "I"}[s.data["accessors"][p["indices"]]["componentType"]], 1)]
            for a, b, c in zip(i[::3], i[1::3], i[2::3]):
                a, b, c = at[a], at[b], at[c]
                part = a[0] * (b[1] * c[2] - b[2] * c[1]) + a[1] * (b[2] * c[0] - b[0] * c[2]) + a[2] * (b[0] * c[1] - b[1] * c[0])
                total += part; middle = [m + part * (u + v + w) / 4 for m, u, v, w in zip(middle, a, b, c)]
        return abs(total) / 6, [m / total for m in middle]


def box_miss(mesh, A, at, q):
    """How far the model's box is from the design's piece, metres. The design's box knows nothing of what is cut away."""
    square = all(min(abs(v), abs(abs(v) - 1)) < 1e-6 for row in A for v in row)
    points = [[a + b for a, b in zip(act(A, p), at)] for p in (product(*zip(mesh.low, mesh.high)) if square else mesh.points())]
    return max(abs(f(p[i] for p in points) - side) for f, box in ((min, (q.lo[0], q.lo[2], -q.hi[1])), (max, (q.hi[0], q.hi[2], -q.lo[1]))) for i, side in enumerate(box))


def publish(files, folders, check, tool):
    """Check or replace only the generated GLBs and data in this component."""
    old = [p for d in folders for p in d.glob("*.glb") if p not in files]
    if check:
        stale = [p.name for p, raw in files.items() if not p.exists() or p.read_bytes() != raw] + [p.name for p in old]
        if stale: raise SystemExit(f"Stale, run {tool}: " + ", ".join(stale))
    else:
        folders[-1].mkdir(parents=True, exist_ok=True)
        for p in old: p.unlink(); p.with_name(p.name + ".import").unlink(missing_ok=True)
        for p, raw in files.items():
            if not p.exists() or p.read_bytes() != raw: p.write_bytes(raw)
