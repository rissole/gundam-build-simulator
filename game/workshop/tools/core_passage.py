#!/usr/bin/env python3
"""Which chest parts the power core passes on its way into the dock, judged by the real models.

A part's collision is a box, and the dock is made of rings, rods and split plates with a round opening: their
boxes fill the opening the core slides through (core_guide.gd). This compares the models themselves. The core moves
along Z only, so its nearest reach over each 2 mm cell of its cross-section, seated, is all it ever sweeps. The yoke
goes in with it and the bridge comes along as far as the first stop, so they are judged the same way.

Writes assets/power-core/core-passage.json: the parts the guide lets them pass. Any part the real shapes touch on the
way is an error: the dock's own only meet the core over its last SEAT. --check only compares the models' fingerprint (fast).
"""
import argparse
import hashlib
import json
import math
import struct
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from author_core import CAPTURE, TRAVEL  # noqa: E402
from glb_io import read  # noqa: E402

GAME = HERE.parent
OUT = GAME / "assets/power-core/core-passage.json"
CELL = .002
AXIS = 11.95  # the seated core's middle in the chest's drawing (author_core.py seat)
NEAR = .60  # the core's farthest pad from its axis, and room for a coarse box
LOOSE = .003  # the drawing's own play between a rod and the skin it guides
SEAT = .07  # the last of the way, where the nose plugs in and the flange comes up to the dock's ring
# What hangs on the core on its way in (core_guide.gd): model, node, how far short of its seated place it ends.
RIG = [("res://assets/rig-kit/core_yoke.glb", "Yoke", 0), ("res://assets/rig-kit/core_bridge.glb", "Bridge", TRAVEL - CAPTURE)]


def load(path): return json.loads((GAME / path).read_text())


def triangles(path, cache={}):
    if path in cache: return cache[path]
    doc, blob = read(GAME / path.removeprefix("res://")); found = {}
    def rows(index, form):
        a = doc["accessors"][index]; view = doc["bufferViews"][a["bufferView"]]
        start = view.get("byteOffset", 0) + a.get("byteOffset", 0); step = view.get("byteStride", struct.calcsize(form))
        return [struct.unpack_from(form, blob, start + i * step) for i in range(a["count"])]
    for node in doc["nodes"]:
        if "mesh" not in node: continue
        faces = []
        for p in doc["meshes"][node["mesh"]]["primitives"]:
            at = rows(p["attributes"]["POSITION"], "<3f")
            order = [r[0] for r in rows(p["indices"], {5121: "<B", 5123: "<H", 5125: "<I"}[doc["accessors"][p["indices"]]["componentType"]])]
            faces += [tuple(at[i] for i in order[k:k + 3]) for k in range(0, len(order), 3)]
        found[node["name"]] = faces
    cache[path] = found
    return found


def placed(source, path, drop=0):
    x, y, z, w = source.get("quaternion", [0, 0, 0, 1]); at = source["position"]; memo = {}
    def turned(v):
        if v not in memo:
            t = (2 * (y * v[2] - z * v[1]), 2 * (z * v[0] - x * v[2]), 2 * (x * v[1] - y * v[0]))
            memo[v] = (v[0] + w * t[0] + y * t[2] - z * t[1] + at[0], v[1] + w * t[1] + z * t[0] - x * t[2] + at[1] - drop, v[2] + w * t[2] + x * t[1] - y * t[0] + at[2])
        return memo[v]
    return [tuple(turned(v) for v in face) for face in triangles(path)[source["node"]]]


def cells(face):
    """The cells of the cross-section a triangle lies over."""
    points = [(v[0] / CELL, v[1] / CELL) for v in face]
    for row in range(math.floor(min(p[1] for p in points)), math.floor(max(p[1] for p in points)) + 1):
        low, high = 1e9, -1e9
        for a, b in zip(points, points[1:] + points[:1]):
            if a[1] > b[1]: a, b = b, a
            if b[1] < row or a[1] > row + 1: continue
            for edge in (max(a[1], row), min(b[1], row + 1)):
                x = a[0] + (b[0] - a[0]) * (edge - a[1]) / (b[1] - a[1]) if b[1] - a[1] > 1e-9 else None
                for value in ((x,) if x is not None else (a[0], b[0])): low, high = min(low, value), max(high, value)
        if low <= high:
            for column in range(math.floor(low), math.floor(high) + 1): yield column, row


def inputs():
    core, chest = load("assets/power-core/core-build.json"), load("assets/chest/chest-build.json")
    files = [load("assets/chest/chest-parts.json")["models"], load("assets/power-core/core-parts.json")["models"]]
    drawn_in = lambda sources, models: {uid: dict(s, file=models[s["model"]]) for uid, s in sources.items() if "node" in s and s["model"] in models}  # noqa: E731
    near = {uid: s for uid, s in drawn_in(chest["sources"], files[0]).items() if abs(s["position"][0]) < 1.3 and abs(s["position"][1] - AXIS) < 1.3}
    drawn = drawn_in(core["sources"], files[1])
    print_ = hashlib.sha256(json.dumps([near, drawn], sort_keys=True).encode())
    for path in sorted({s["file"] for s in [*near.values(), *drawn.values()]} | {row[0] for row in RIG}): print_.update((GAME / path.removeprefix("res://")).read_bytes())
    return near, drawn, print_.hexdigest()


def reached(faces, short=0):
    """The nearest a moving shape comes over each cell, `short` of its seated place."""
    reach = {}
    for face in faces:
        z = min(v[2] for v in face) + short
        for cell in cells(face): reach[cell] = min(z, reach.get(cell, z))
    return reach


def standing(faces):
    """The furthest a standing part comes toward it over each cell."""
    top = {}
    for face in faces:
        z = max(v[2] for v in face)
        for cell in cells(face): top[cell] = max(z, top.get(cell, z))
    return top


def depth(top, reach, seat=0):
    """How far a moving shape has gone into a part. With `seat`, the part may take that much, and touching
    along an edge thinner than two cells is a sliding fit."""
    deep = {cell: z - reach[cell] for cell, z in top.items() if cell in reach and z - reach[cell] > (seat or LOOSE)}
    if seat: deep = {(x, y): d for (x, y), d in deep.items() if all(c in deep for c in ((x + 1, y), (x, y + 1), (x + 1, y + 1)))}
    return max(deep.values(), default=0)


def moving(core):
    """The core and what hangs on it: name -> its reach."""
    return {"core": reached(face for source in core.values() for face in placed(source, source["file"])),
            **{node: reached(triangles(path)[node], short) for path, node, short in RIG}}


def met(source, reaches, at=(0, 0)):
    """What meets one chest part, and how deep: None for a part that is nowhere near. `at` moves it aside."""
    faces = [tuple((v[0] + at[0], v[1] + at[1], v[2]) for v in face) for face in placed(source, source["file"], AXIS)]
    low = [min(v[i] for f in faces for v in f) for i in range(3)]; high = [max(v[i] for f in faces for v in f) for i in range(3)]
    if any(low[i] > NEAR or high[i] < -NEAR for i in (0, 1)): return None
    top = standing(faces)
    found = {name: depth(top, reach, SEAT if name == "core" and source.get("sub") == "dock" else 0) for name, reach in reaches.items()}
    return {name: round(d, 4) for name, d in found.items() if d}


def passage():
    near, core, mark = inputs()
    reaches = moving(core)
    judged = {uid: met(source, reaches) for uid, source in sorted(near.items())}
    return dict(inputs=mark, passes=[uid for uid, found in judged.items() if found is not None]), {uid: found for uid, found in judged.items() if found}


def main():
    parser = argparse.ArgumentParser(description=__doc__); parser.add_argument("--check", action="store_true")
    if parser.parse_args().check:
        same = OUT.exists() and json.loads(OUT.read_text())["inputs"] == inputs()[2]
        print("CORE_PASSAGE", "PASS" if same else "FAIL: the core's or the dock's models changed; run core_passage.py"); sys.exit(not same)
    found, struck = passage()
    if struck: sys.exit(f"CORE_PASSAGE FAIL: on its way in the core or its rig meets {struck}")
    OUT.write_text(json.dumps(found, indent=1) + "\n"); print(f"CORE_PASSAGE PASS: {len(found['passes'])} parts beside the core's way are clear of it")


if __name__ == "__main__": main()
