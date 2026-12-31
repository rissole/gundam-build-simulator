"""Fit a box in the plane of a sloping panel, in the stock mesh's local coordinates."""
import math
import struct
from pathlib import Path

from glb_io import read


def panel_boxes(chest, slots, families, rake):
    # A world-aligned envelope fills the gap behind a raked sheet. That hides
    # the next fixing and can put a carried edge through its supporting beam.
    c, s = math.cos(math.radians(rake)), math.sin(math.radians(rake))
    models = {}
    pending = set(families)
    for uid in slots:
        source = chest["sources"][uid]
        family = source["family"]
        if family not in pending:
            continue
        pending.remove(family)
        model = source["model"]
        if model not in models:
            models[model] = read(Path(__file__).resolve().parents[1] / chest["models"][model].removeprefix("res://"))
        data, blob = models[model]
        node = next(n for n in data["nodes"] if n["name"] == source["node"])
        points = []
        for primitive in data["meshes"][node["mesh"]]["primitives"]:
            a = data["accessors"][primitive["attributes"]["POSITION"]]
            view = data["bufferViews"][a["bufferView"]]
            start = view.get("byteOffset", 0) + a.get("byteOffset", 0)
            for i in range(a["count"]):
                x, y, z = struct.unpack_from("<fff", blob, start + i * view.get("byteStride", 12))
                points.append((x, c*y+s*z, c*z-s*y))
        limits = [(min(axis), max(axis)) for axis in zip(*points)]
        x, y, z = [(lo+hi)/2 for lo, hi in limits]
        chest["parts"][family.lower()]["collision_shapes"] = [dict(
            type="box", rotation_degrees=[rake, 0, 0],
            position=[round(v, 6) for v in (x, c*y-s*z, c*z+s*y)],
            size=[round(hi-lo, 6) for lo, hi in limits])]
    assert not pending, pending
