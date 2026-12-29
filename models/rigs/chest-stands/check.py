"""Hold the stands' and the stud's GLBs against spec.json, then draw them: each by itself, the stands up and down beside the lift, with the beam and the hoist, and close to.

    blender -b --factory-startup --python-exit-code 1 -P models/rigs/chest-stands/check.py -- [nosheet]

Reads spec.json and output/*.glb; writes output/contact-sheet.jpg. Prints PASS, or each fault with its place. Exits 1 on a fault.
Checks what dry_run.py does, on the real meshes, and that every solid is closed, faces outward and touches the rest of its node.
"""
import json, sys
from math import cos, pi, radians, sin, tan
from pathlib import Path
import bpy
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree
DIR = Path(__file__).resolve().parent; HERE = DIR.parent; sys.dont_write_bytecode = True
src = (HERE.parent/"rig-kit/check.py").read_text().rsplit("\nmain()", 1)[0]
kit = {"__file__": str(HERE.parent/"rig-kit/check.py"), "__name__": "kit_check"}; exec(compile(src, "kit_check", "exec"), kit)
MATS = {"slate", "deep_slate", "deck", "yellow", "ochre", "steel", "graphite", "rubber", "bronze", "lamp", "steel_thread", "wood"}
arg = sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else []; SPEC = json.loads((DIR/"spec.json").read_text())
bl = lambda p: Vector((p[0], -p[2], p[1])); gd = kit["godot"]; mm = lambda p: "("+", ".join(f"{v:+.3f}" for v in p)+")"

def load(name):
    before = set(bpy.context.scene.objects); bpy.ops.import_scene.gltf(filepath=str(next(p for p in (DIR/"output"/f"{name}.glb", HERE/"chest-lift/output"/f"{name}.glb", HERE/"chest-hoist/output"/f"{name}.glb") if p.exists()))); bpy.context.view_layer.update()
    return [o for o in bpy.context.scene.objects if o not in before]
def islands(o):
    """The mesh's solids, and how many edges are open. Edges are matched by place and direction, so two solids that share a whole face stay whole (they count as one)."""
    key, co, tri = {}, [], []; w = o.matrix_world
    for t in o.data.loop_triangles:
        f = []
        for i in t.vertices:
            p = w @ o.data.vertices[i].co; k = tuple(round(v, 5) for v in p)
            if k not in key: key[k] = len(co); co.append(p)
            f.append(key[k])
        if len(set(f)) == 3: tri.append(f)
    up, at, net = list(range(len(tri))), {}, {}
    def root(a):
        while up[a] != a: up[a] = up[up[a]]; a = up[a]
        return a
    for n, f in enumerate(tri):
        for a, b in zip(f, f[1:]+f[:1]): at.setdefault((a, b), []).append(n); net[min(a, b), max(a, b)] = net.get((min(a, b), max(a, b)), 0)+(1 if a < b else -1)
    for (a, b), ns in at.items():
        for m in at.get((b, a), []): up[root(m)] = root(ns[0])
    groups, out = {}, []
    for n, f in enumerate(tri): groups.setdefault(root(n), []).append(f)
    for g in groups.values():
        ids = sorted({i for f in g for i in f}); re = {i: k for k, i in enumerate(ids)}; c = [co[i] for i in ids]
        out.append(dict(co=c, vol=sum(co[a].dot(co[b].cross(co[d])) for a, b, d in g)/6, bvh=BVHTree.FromPolygons(c, [[re[i] for i in f] for f in g]), lo=Vector([min(p[i] for p in c) for i in range(3)]), hi=Vector([max(p[i] for p in c) for i in range(3)])))
    return out, sum(v != 0 for v in net.values())
def inside(p, b, t): return all(b[2*i]-t <= p[i] <= b[2*i+1]+t for i in range(3))
def crosses(b, pts, tree):
    """Whether a point of the mesh lies in box b, or a face passes through it."""
    c = [(b[0]+b[1])/2, (b[2]+b[3])/2, (b[4]+b[5])/2]; e = [(b[1]-b[0])/2-.001, (b[3]-b[2])/2-.001, (b[5]-b[4])/2-.001]
    v = [Vector([c[i]+e[i]*k[i] for i in range(3)]) for k in ((-1, -1, -1), (1, -1, -1), (1, 1, -1), (-1, 1, -1), (-1, -1, 1), (1, -1, 1), (1, 1, 1), (-1, 1, 1))]
    return any(inside(p, b, -.001) for p in pts) or bool(BVHTree.FromPolygons(v, [(0, 1, 2, 3), (4, 5, 6, 7), (0, 1, 5, 4), (2, 3, 7, 6), (0, 3, 7, 4), (1, 2, 6, 5)]).overlap(tree))
def check(name, s):
    bpy.ops.wm.read_factory_settings(use_empty=True); bad = []
    if not (DIR/"output"/f"{name}.glb").exists(): return ["no such GLB"], 0
    objs = load(name); byname = {o.name: o for o in objs}; meshes = [o for o in objs if o.type == "MESH"]
    for n, at in s["nodes"].items():
        if n not in byname: bad.append(f"node {n} is missing"); continue
        got = gd(byname[n].matrix_world.translation)
        if (got-Vector(at)).length > .0015: bad.append(f"node {n} stands at {mm(got)}, not {mm(at)}")
        if n in s.get("own", []) and byname[n].type != "MESH": bad.append(f"node {n} has no mesh of its own")
    tris, pts, polys = 0, [], []
    for o in meshes:
        o.data.calc_loop_triangles(); tris += len(o.data.loop_triangles); base = len(pts); pts += [gd(o.matrix_world @ v.co) for v in o.data.vertices]; polys += [[base+i for i in t.vertices] for t in o.data.loop_triangles]
        for m in o.data.materials:
            if m.name.split(".")[0] not in MATS: bad.append(f"{o.name}: unknown material {m.name}")
        isl, open_ = islands(o)
        if open_: bad.append(f"{o.name}: {open_} open edges")
        for k in isl:
            if k["vol"] <= 0: bad.append(f"{o.name}: a solid near {mm(gd((k['lo']+k['hi'])/2))} faces inward")
        plain = [k for k in isl if len(k["co"]) == 8 and (e := sorted(k["hi"]-k["lo"]))[1] > .06 and e[0] > .021]
        if plain: bad.append(f"{o.name}: {len(plain)} plain boxes with sharp edges, first near {mm(gd((plain[0]['lo']+plain[0]['hi'])/2))}")
        if not s.get("loose"):
            left, grp = set(range(1, len(isl))), [0]
            while grp:
                a = grp.pop(); hit = [b for b in left if kit["touching"](isl[a], isl[b])]; left -= set(hit); grp += hit
            for b in list(left)[:6]: bad.append(f"{o.name}: a solid near {mm(gd((isl[b]['lo']+isl[b]['hi'])/2))} touches nothing")
    if tris > s["tris"]: bad.append(f"{tris} triangles, {s['tris']} allowed")
    if not pts: return bad+["no mesh"], 0
    out = [p for p in pts if not any(inside(p, b, .0015) for b in s["space"])]
    if out: bad.append(f"{len(out)} points outside its space, first {mm(out[0])}, last {mm(out[-1])}")
    lost = [b for b in s["space"] if not any(inside(p, b, .0015) for p in pts)]
    if lost: bad.append(f"nothing at all in {len(lost)} of its boxes, first {lost[0]}")
    tree = BVHTree.FromPolygons(pts, polys)
    for x, z, y in s["seats"]:
        h = tree.ray_cast(Vector((x, y+.05, z)), Vector((0, -1, 0)), .3)[0]
        if h is None or abs(h.y-y) > .0012: bad.append(f"seat at x {x:+.3f}, z {z:+.3f} should be at height {y:+.3f}, is {'open' if h is None else f'{h.y:+.3f}'}")
    for c in s.get("clear", []):
        (x, z), r, (y0, y1) = c["at"], c["r"], c["y"]
        rays = [Vector((x+dx*r*.99, y1, z+dz*r*.99)) for dx, dz in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1), (.7, .7), (-.7, .7), (.7, -.7), (-.7, -.7))]
        if any(tree.ray_cast(p, Vector((0, -1, 0)), y1-y0)[0] is not None for p in rays): bad.append(f"the hole at x {x:+.3f}, z {z:+.3f}, radius {r}, is not open")
    for y, r in s.get("round", []):
        got = [tree.ray_cast(Vector((cos(k*pi/4+.1)*.05, y, sin(k*pi/4+.1)*.05)), Vector((-cos(k*pi/4+.1), 0, -sin(k*pi/4+.1))), .05)[3] for k in range(8)]
        if any(t is None or abs(.05-t-r) > .0005 for t in got): bad.append(f"at height {y:.4f} the radius should be {r}, is "+("open" if None in got else f"{.05-max(got):.4f} to {.05-min(got):.4f}"))
    for b in s.get("empty", []):
        if crosses(b, pts, tree): bad.append(f"something stands in the way kept free, x {b[0]:.2f}..{b[1]:.2f}, z {b[4]:.2f}..{b[5]:.2f}")
    child = lambda o, n: o is not None and (o.name == n or child(o.parent, n)); of = lambda ns: [gd(o.matrix_world @ v.co) for o in meshes if any(child(o, n) for n in ns) for v in o.data.vertices]
    for n, up in s.get("parents", {}).items():
        if n in byname and (byname[n].parent.name if byname[n].parent else "") != up: bad.append(f"node {n} should be "+(f"a child of {up}" if up else "without a parent"))
    for n, b in s.get("within", {}).items():
        out = [p for p in of([n]) if not inside(p, b, .0005)]
        if out: bad.append(f"{n}: {len(out)} points outside the box it moves in, first {mm(out[0])}")
    if "sinks" in s:
        k = s["sinks"]; high = max([p.y-k["by"] for p in of(k["nodes"])]+[p.y for p in of([o.name for o in meshes if not any(child(o, n) for n in k["nodes"])])])
        if high > k["top"]: bad.append(f"with the stands down something still stands {high:.3f} high, {k['top']} allowed")
    if s.get("way", {}).get("node") in byname and byname[s["way"]["node"]].type == "MESH":
        w = s["way"]; o = byname[w["node"]]; gp = [gd(o.matrix_world @ v.co) for v in o.data.vertices]; gt = BVHTree.FromPolygons(gp, [list(t.vertices) for t in o.data.loop_triangles])
        for b in w["boxes"]:
            if crosses(b, gp, gt): bad.append(f"{w['node']}: something stands in a stand's way down, x {b[0]:.2f}..{b[1]:.2f}")
        for x, z in w["bores"]:
            if any(gt.ray_cast(Vector((x+cos(k*pi/8)*w["r"]*.99, w["y"][1], z+sin(k*pi/8)*w["r"]*.99)), Vector((0, -1, 0)), w["y"][1]-w["y"][0])[0] is not None for k in range(16)): bad.append(f"{w['node']}: the ram's way at x {x:+.3f}, z {z:+.3f}, radius {w['r']}, is not open")
    for x, z in s.get("rods", {}).get("at", []):
        for y in s["rods"]["y"]:
            r, far = s["rods"]["r"], .03; got = [tree.ray_cast(Vector((x+c*(r+far), y, z+q*(r+far))), Vector((-c, 0, -q)), r+far)[3] for c, q in ((cos(k*pi/4+.1), sin(k*pi/4+.1)) for k in range(8))]
            if any(d is None or abs(far-d) > .0007 for d in got): bad.append(f"the ram at x {x:+.3f}, z {z:+.3f} has not radius {r} at height {y}"); break
    return bad, tris

# --- pictures ---------------------------------------------------------------------------------
def scene():
    bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; sc.render.engine = "BLENDER_EEVEE"; sc.eevee.taa_render_samples = 24; sc.view_settings.view_transform = "Standard"
    w = sc.world = bpy.data.worlds.new("W"); w.use_nodes = True; w.node_tree.nodes["Background"].inputs[0].default_value = (.55, .57, .6, 1); w.node_tree.nodes["Background"].inputs[1].default_value = .8
    for e, r in ((3.2, (52, 0, 32)), (.8, (70, 0, -140))):
        o = bpy.data.objects.new("Sun", bpy.data.lights.new("Sun", "SUN")); o.data.energy = e; o.rotation_euler = [radians(a) for a in r]; sc.collection.objects.link(o)
    return sc
def shot(sc, path, eye, at, wide, res=(760, 600)):
    cam = bpy.data.objects.new("Cam", bpy.data.cameras.new("Cam")); sc.collection.objects.link(cam); cam.data.angle = radians(wide); cam.location = bl(eye); cam.rotation_euler = (bl(at)-bl(eye)).to_track_quat("-Z", "Y").to_euler(); sc.camera = cam
    sc.render.resolution_x, sc.render.resolution_y = res; sc.render.filepath = str(path); sc.render.image_settings.file_format = "PNG"; bpy.ops.render.render(write_still=True)
def solid(b, rgb):
    bpy.ops.mesh.primitive_cube_add(size=1, location=bl([(b[0]+b[1])/2, (b[2]+b[3])/2, (b[4]+b[5])/2])); o = bpy.context.object; o.scale = (b[1]-b[0], b[5]-b[4], b[3]-b[2]); m = bpy.data.materials.new("x"); m.use_nodes = True; m.node_tree.nodes["Principled BSDF"].inputs[0].default_value = (*rgb, 1); o.data.materials.append(m)
def sheet():
    shots, work = [], DIR/"work"; work.mkdir(exist_ok=True)
    for n in SPEC["parts"]:
        sc = scene(); P = [gd(o.matrix_world @ Vector(c)) for o in load(n) if o.type == "MESH" for c in o.bound_box]; lo, hi = [Vector([f(p[i] for p in P) for i in range(3)]) for f in (min, max)]; c = (lo+hi)/2; d = (hi-lo).length/2/tan(radians(15))
        for k, v in enumerate(((.62, .5, -.75), (-.7, .42, .7))): f = work/f"{n}{k}.png"; shot(sc, f, c+Vector(v).normalized()*d, c, 40); shots.append(f)
    for pose, places in SPEC["poses"].items():
        sc = scene(); floor = SPEC["floor"][pose]
        for n, at in places.items():
            for o in load(n):
                if o.parent is None and pose in SPEC["down"] and o.name.split(".")[0] in SPEC["parts"].get(n, {}).get("sinks", {}).get("nodes", []): o.matrix_world = Matrix.Translation(bl((0, -SPEC["rise"], 0))) @ o.matrix_world
                if o.parent is None: o.matrix_world = Matrix.Translation(bl(at)) @ Matrix.Rotation(radians(at[3] if len(at) > 3 else 0), 4, "Z") @ o.matrix_world
        x0, _, z0 = places["chest_stands"]; cut = [[h[0]+x0, h[1]+x0, h[2]+z0, h[3]+z0] for h in SPEC["holes"]]+([floor["hole"]] if floor["hole"] else [])
        xs, zs = [sorted({-9, 9, *(h[i] for h in cut for i in k)}) for k in ((0, 1), (2, 3))]          # the floor in tiles, open at the pit and the shafts
        for a, b in zip(xs, xs[1:]):
            for c, d in zip(zs, zs[1:]):
                if not any(h[0] < (a+b)/2 < h[1] and h[2] < (c+d)/2 < h[3] for h in cut): solid((a, b, -.02, 0, c, d), (.42, .43, .44))
        for b in SPEC["loads"].get(SPEC["ghost"].get(pose), []): solid(b, (.45, .47, .5))
        m = floor.get("man", [2.5, -2.2]); solid((m[0]-.2, m[0]+.2, 0, 1.45, m[1]-.12, m[1]+.12), (.12, .25, .42)); solid((m[0]-.11, m[0]+.11, 1.48, 1.75, m[1]-.11, m[1]+.11), (.12, .25, .42))
        for k, e in enumerate(floor["eyes"]): f = work/f"pose_{pose}{k}.png"; shot(sc, f, e, floor["at"], 52); shots.append(f)
    im = [bpy.data.images.load(str(f)) for f in shots]; w, h = im[0].size; cols = 3; rows = -(-len(im)//cols); import numpy as np; page = np.ones((rows*h, cols*w, 4), np.float32)
    for i, m in enumerate(im): a = np.empty(w*h*4, np.float32); m.pixels.foreach_get(a); r = rows-1-i//cols; page[r*h:(r+1)*h, i % cols*w:(i % cols+1)*w] = a.reshape(h, w, 4)
    o = bpy.data.images.new("sheet", cols*w, rows*h); o.pixels.foreach_set(page.ravel()); o.scale(1600, 1600*rows*h//(cols*w)); o.file_format = "JPEG"; o.filepath_raw = str(DIR/"output/contact-sheet.jpg"); o.save()
    for f in shots: f.unlink()

fails = 0
for n, s in SPEC["parts"].items():
    bad, tris = check(n, s); fails += len(bad); print(f"{'FAIL' if bad else 'PASS'} {n}: {tris} of {s['tris']} triangles")
    for b in bad: print("  NO", b)
if "nosheet" not in arg and all((DIR/"output"/f"{n}.glb").exists() for n in SPEC["parts"]): sheet(); print("wrote", DIR/"output/contact-sheet.jpg")
print("ALL PASS" if not fails else f"{fails} FAULTS"); sys.exit(1 if fails else 0)
