#!/usr/bin/env python3
"""Which chest parts the power core passes on its way into the dock, judged by the real models.

A part's collision is a box, and the dock is made of rings, rods and split plates with a round opening: their
boxes fill the opening the core slides through (core_guide.gd). This compares the models themselves. The core moves
along Z only, so its nearest reach over each 2 mm cell of its cross-section, seated, is all it ever sweeps.

Writes assets/power-core/core-passage.json: the parts the guide lets the core pass. Any part besides the dock's own
seat that the core's real shape touches is an error. --check only compares the models' fingerprint (fast).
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
from glb_io import read  # noqa: E402

GAME = HERE.parent
OUT = GAME / "assets/power-core/core-passage.json"
CELL = .002
AXIS = 11.95  # the seated core's middle in the chest's drawing (author_core.py seat)
NEAR = .60  # the core's farthest pad from its axis, and room for a coarse box
LOOSE = .003  # the drawing's own play between a rod and the skin it guides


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
    for path in sorted({s["file"] for s in [*near.values(), *drawn.values()]}): print_.update((GAME / path.removeprefix("res://")).read_bytes())
    return near, drawn, print_.hexdigest()


def passage():
    near, core, mark = inputs()
    reach = {}
    for source in core.values():
        for face in placed(source, source["file"]):
            z = min(v[2] for v in face)
            for cell in cells(face): reach[cell] = min(z, reach.get(cell, z))
    passes, struck = [], {}
    for uid, source in sorted(near.items()):
        faces = placed(source, source["file"], AXIS)
        low = [min(v[i] for f in faces for v in f) for i in range(3)]; high = [max(v[i] for f in faces for v in f) for i in range(3)]
        if any(low[i] > NEAR or high[i] < -NEAR for i in (0, 1)): continue
        passes.append(uid)
        if source.get("sub") == "dock": continue  # it seats on these: the gauge proves their bore in play
        depth = max((max(v[2] for v in face) - reach[cell] for face in faces for cell in cells(face) if cell in reach), default=0)
        if depth > LOOSE: struck[uid] = round(depth, 4)
    return dict(inputs=mark, passes=passes), struck


def main():
    parser = argparse.ArgumentParser(description=__doc__); parser.add_argument("--check", action="store_true")
    if parser.parse_args().check:
        same = OUT.exists() and json.loads(OUT.read_text())["inputs"] == inputs()[2]
        print("CORE_PASSAGE", "PASS" if same else "FAIL: the core's or the dock's models changed; run core_passage.py"); sys.exit(not same)
    found, struck = passage()
    if struck: sys.exit(f"CORE_PASSAGE FAIL: the core's real shape meets {struck}")
    OUT.write_text(json.dumps(found, indent=1) + "\n"); print(f"CORE_PASSAGE PASS: {len(found['passes'])} parts beside the core's way are clear of it")


if __name__ == "__main__": main()
