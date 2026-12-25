"""Check output/parts_trolley.glb against the game's sizes: nodes, footprint, deck faces, free spaces, casters that turn, solids.

    blender -b --factory-startup --python-exit-code 1 --python models/parts-trolley/check.py
"""
import sys
from math import hypot, radians
from pathlib import Path

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
kit = {"__file__": str(HERE.parent/"rig-kit"/"check.py"), "__name__": "kit_check"}
exec(compile(Path(kit["__file__"]).read_text().rsplit("\nmain()", 1)[0], "check", "exec"), kit)
import bpy
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree

MOST = 14000
FINISHES = {"slate", "deck", "ochre", "yellow", "steel", "deep_slate", "graphite", "rubber", "lamp"}
AT = {"Body": (0, 0, 0), **{f"Arms_{i+1}": (0, .20+.24*i, 0) for i in range(4)},
      **{f"Bar_{i}": (s*.625, 1.02, -.10) for i, s in enumerate((-1, 1))}, **{f"Lamp_{i}": (s*.625, 1.04, -.10) for i, s in enumerate((-1, 1))},
      **{f"{w}_{i}": (s*.54-t, y, z) for w, y, t in (("Swivel", .25, 0), ("Wheel", .07, .035)) for i, (s, z) in enumerate((s, z) for s in (-1, 1) for z in (-.31, .11))}}
# (what lies there, low corner, high corner, the nodes that may be in it)
FREE = [("a load on the lower deck", (-.598, .301, -.41), (.598, .819, .2095), ""), ("a load on the top deck", (-.60, .861, -.40), (.60, 1.81, .20), ""),
        ("long parts on the rack", (-1.5, .16, .2505), (1.5, 1.26, .70), "Arms"), ("the lower deck's ends", (-.70, .32, -.36), (.70, .80, .16), "")]
bad = []


def say(ok, text):
    print("ok  " if ok else "NO  ", text)
    if not ok: bad.append(text)


r = kit["check"](HERE/"output"/"parts_trolley.glb")
say(r["pieces"] == 1, f"every piece touches another: {r['pieces']} group(s) {r['loose'][:6]}")
say(not r["inverted"] and not r["nonmanifold"], f"normals outward {r['inverted']}, open edges {r['nonmanifold']}")
say(r["tris"] <= MOST, f"{r['tris']} triangles, at most {MOST}")
say(set(r["materials"]) <= FINISHES, f"finishes {r['materials']}")
objs = {o.name: o for o in bpy.context.scene.objects if o.type == "MESH"}
say(set(objs) == set(AT), f"nodes missing {sorted(set(AT)-set(objs))}, too many {sorted(set(objs)-set(AT))}")
world = {}
for n, o in objs.items():
    at = kit["godot"](o.matrix_world.translation)
    if n in AT and (at-Vector(AT[n])).length > 1e-4: say(False, f"{n} has its origin at {[round(v, 4) for v in at]}, not {AT[n]}")
    o.data.calc_loop_triangles()
    world[n] = ([kit["godot"](o.matrix_world @ v.co) for v in o.data.vertices], [tuple(t.vertices) for t in o.data.loop_triangles])
tree = lambda n: BVHTree.FromPolygons(*world[n])
still = [v for n, (vs, _) in world.items() if n[:5] not in ("Swive", "Wheel") for v in vs]
say(all(abs(v.x) <= .6505 and -.4505 <= v.z <= .4505 for v in still), "nothing outside x 0.65, z 0.45")
say(min(v.y for v in still) > .15 and max(v.y for v in still) < 1.225, "nothing but casters below 0.15, nothing above 1.22")
body = tree("Body")
for name, top, start in (("top", .86, .90), ("lower", .30, .80)):
    ys = [body.ray_cast(Vector((x*.05, start, -.10+z*.05)), Vector((0, -1, 0)))[0] for x in range(-12, 13) for z in range(-6, 7)]
    off = [1000*abs(p.y-top) if p else 99 for p in ys]
    say(max(off) < 1, f"{name} deck flat at {top}: worst {max(off):.1f} mm")
box = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]
for what, lo, hi, may in FREE:
    t = BVHTree.FromPolygons([Vector((x, y, z)) for x in (lo[0], hi[0]) for y in (lo[1], hi[1]) for z in (lo[2], hi[2])], box)
    inn = [n for n in world if not (may and n.startswith(may)) and (tree(n).overlap(t) or all(lo[i] < world[n][0][0][i] < hi[i] for i in range(3)))]
    say(not inn, f"room for {what} {inn}")
for i in range(1, 5):
    vs = [v-Vector(AT[f"Arms_{i}"]) for v in world.get(f"Arms_{i}", ([], []))[0]]
    say(all(v.y < .0005 and (v.y > -.0205 if v.z > .2505 else v.y > -.05) for v in vs), f"Arms_{i}: nothing above y 0, 0.02 thick in front of the upright")
    top = [v for v in vs if abs(v.y) < .0005]
    say(top and max(v.z for v in top) > .44 and min(v.z for v in top) < .26, f"Arms_{i}: bears from z 0.25 to 0.45")
for i in range(4):
    s, w = world[f"Swivel_{i}"], world[f"Wheel_{i}"]; ax = Vector(AT[f"Swivel_{i}"]); pts = [v-ax for v in s[0]+w[0]]
    reach = max(hypot(v.x, v.z) for v in pts); low = min(v.y for v in w[0])
    say(reach < .125 and abs(low) < .001 and max(v.y for v in s[0]) < .2515, f"caster {i}: turns within {1000*reach:.0f} mm (125), its wheel stands on the floor {1000*low:.1f}")
    faces = s[1]+[tuple(k+len(s[0]) for k in f) for f in w[1]]; hit = []
    for a in range(0, 360, 30):
        m = Matrix.Rotation(radians(a), 4, "Y"); P = [m @ v+ax-Vector((0, .002, 0)) for v in pts]
        if BVHTree.FromPolygons(P, faces).overlap(body): hit.append(a)
    say(not hit, f"caster {i} strikes nothing as it turns {hit}")
    say(not BVHTree.FromPolygons(*w).overlap(BVHTree.FromPolygons([v for v in s[0]], [f for f in s[1] if min(s[0][k].y for k in f) > .10])), f"wheel {i} turns free in its fork")
holes = sum(1 for s in (-1, 1) for n in range(52) for side in (-1, 1) for p in [body.ray_cast(Vector((s*.45+side*.06, .19+.02*n, .23)), Vector((-side, 0, 0)))[0]] if p and abs(p.x-s*.45) < .022)
say(holes == 208, f"pin holes on both x faces of both uprights, y 0.19 to 1.21: {holes} of 208")
print("PASS parts_trolley" if not bad else f"FAIL {len(bad)}")
sys.exit(bool(bad))
