"""Build the rig hardware kit as one GLB per part.

Run from the repository root with Blender 5.2:

    blender -b --factory-startup --python-exit-code 1 --python models/rig-kit/build.py [-- name ...]

Coordinates are Godot's: metres, +Y up. A control faces +Z: the operator
stands on its local +Z side, so +X is the operator's right. Each GLB's origin
is its mount point; every moving node's origin is its pivot. NOTES.md lists
the mount, pivot and hand points. Materials are named by palette colour
(language.md B1). Nothing here is wired into the game.
"""
import sys
from contextlib import contextmanager
from math import acos, atan, atan2, cos, degrees, hypot, pi, radians, sin, sqrt, tan, tau
from pathlib import Path

import bmesh
import bpy
from mathutils import Matrix, Vector

HERE = Path(__file__).resolve().parent
OUT = HERE / "output"

# name: (hex, metallic, roughness, emission strength). language.md B1.
PALETTE = {
    "slate": ("58666b", .2, .5, 0),        # structure (gantry role: frame)
    "deep_slate": ("39464b", .2, .55, 0),  # base plates, valve blocks (foundation)
    "deck": ("465359", .25, .7, 0),        # treads, landing deck, grout pads (deck)
    "yellow": ("f6ad22", .05, .4, 0),      # moving members and nosings (moving)
    "ochre": ("bb893b", .15, .45, 0),      # fixed rails (rail)
    "steel": ("b3b9bf", .8, .32, 0),       # rods, screws, pins, bolts (metal)
    "graphite": ("31363e", .1, .55, 0),    # grips, knobs, cuffs
    "rubber": ("1c2025", 0, .85, 0),       # pads, boots, hoses
    "bronze": ("a8783a", .75, .4, 0),      # lead-screw nut
    "lamp": ("7fd47a", 0, .3, 1.2),        # pilot lens (game swaps green/red/dark)
    "steel_thread": ("b3b9bf", .8, .32, 0),  # lead screw, with a packed thread normal map
}
MATS = {}
C4 = Matrix(((1, 0, 0), (0, 0, -1), (0, 1, 0))).to_4x4()
C4I = C4.inverted()

# Post-mounted controls share one mount point and one hose hand-off.
POST_FACE = .05            # half of SHS 100
POST_TOP = .63             # top of the cap plate
POST_MOUNT_Y = .55         # Mount_Control height on the post's +Z face
PORT_X, PORT_Y, PORT_Z = .09, -.08, .08   # hose ends below each control, mount space


def xyz(p):
    return (p[0], -p[2], p[1])


def V(*a):
    return Vector(a)


def rot(axis, deg):
    return Matrix.Rotation(radians(deg), 4, Vector(axis))


def move(*v):
    return Matrix.Translation(Vector(v))


def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    MATS.clear()
    for name, (hx, metal, rough, glow) in PALETTE.items():
        mat = bpy.data.materials.new(name)
        rgba = tuple((int(hx[i:i+2], 16)/255)**2.2 for i in (0, 2, 4)) + (1,)
        mat.diffuse_color = rgba
        mat.metallic = metal
        mat.roughness = rough
        mat.use_backface_culling = True   # closed islands: export single-sided
        mat.use_nodes = True
        bsdf = mat.node_tree.nodes.get("Principled BSDF")
        bsdf.inputs["Base Color"].default_value = rgba
        bsdf.inputs["Metallic"].default_value = metal
        bsdf.inputs["Roughness"].default_value = rough
        bsdf.inputs["Emission Color"].default_value = rgba
        bsdf.inputs["Emission Strength"].default_value = glow
        MATS[name] = mat


def basis(axis):
    a = Vector(axis).normalized()
    u = a.orthogonal().normalized()
    return a, u, a.cross(u)


def fillet(points, radius, seg=4):
    """Round each interior corner of a polyline with an arc of `radius`."""
    pts = [Vector(p) for p in points]
    out = [pts[0]]
    for i in range(1, len(pts)-1):
        a, b, c = pts[i-1], pts[i], pts[i+1]
        d1, d2 = (a-b).normalized(), (c-b).normalized()
        ang = acos(max(-1, min(1, d1.dot(d2))))
        if ang > pi - 1e-3:
            out.append(b)
            continue
        t = min(radius/tan(ang/2), (a-b).length*.45, (c-b).length*.45)
        p0, p1 = b + d1*t, b + d2*t
        for k in range(seg+1):
            s = k/seg
            # Quadratic Bezier through the corner: close to an arc for these bends.
            out.append(p0*(1-s)**2 + b*2*s*(1-s) + p1*s*s)
    out.append(pts[-1])
    return out


def clip(poly, a, b, c):
    """Keep the part of a 2D polygon where a*u + b*v + c >= 0."""
    res = []
    for i in range(len(poly)):
        p, q = poly[i-1], poly[i]
        fp, fq = a*p[0]+b*p[1]+c, a*q[0]+b*q[1]+c
        if fq >= 0:
            if fp < 0:
                t = fp/(fp-fq)
                res.append((p[0]+t*(q[0]-p[0]), p[1]+t*(q[1]-p[1])))
            res.append(q)
        elif fp >= 0:
            t = fp/(fp-fq)
            res.append((p[0]+t*(q[0]-p[0]), p[1]+t*(q[1]-p[1])))
    return res


def hull_circles(circles, n=10):
    """Convex outline around (u, v, r) circles, for lever and link plates."""
    pts = []
    for u, v, r in circles:
        pts += [(u+r*cos(tau*k/n), v+r*sin(tau*k/n)) for k in range(n)]
    pts = sorted(set((round(x, 6), round(y, 6)) for x, y in pts))

    def cross(o, a, b):
        return (a[0]-o[0])*(b[1]-o[1]) - (a[1]-o[1])*(b[0]-o[0])
    lower, upper = [], []
    for p in pts:
        while len(lower) >= 2 and cross(lower[-2], lower[-1], p) <= 0:
            lower.pop()
        lower.append(p)
    for p in reversed(pts):
        while len(upper) >= 2 and cross(upper[-2], upper[-1], p) <= 0:
            upper.pop()
        upper.append(p)
    return lower[:-1] + upper[:-1]


class Part:
    """One mesh built from closed islands, written in Godot coordinates."""

    def __init__(self):
        self.bm = bmesh.new()
        self.slots = []
        self.stack = [Matrix.Identity(4)]

    @contextmanager
    def frame(self, m):
        self.stack.append(self.stack[-1] @ m)
        try:
            yield
        finally:
            self.stack.pop()

    def loft(self, rings, mat, smooth=False, closed=False, bevel=0):
        if mat not in self.slots:
            self.slots.append(mat)
        slot = self.slots.index(mat)
        m = self.stack[-1]
        vs = [[self.bm.verts.new(xyz(m @ Vector(p))) for p in ring] for ring in rings]
        faces = []
        pairs = list(zip(vs, vs[1:] + vs[:1])) if closed else list(zip(vs, vs[1:]))
        for a, b in pairs:
            for i in range(len(a)):
                f = self.bm.faces.new((a[i-1], a[i], b[i], b[i-1]))
                f.smooth = smooth
                faces.append(f)
        if not closed:
            faces += [self.bm.faces.new(vs[0][::-1]), self.bm.faces.new(vs[-1])]
        for f in faces:
            f.material_index = slot
        if bevel:
            bmesh.ops.recalc_face_normals(self.bm, faces=faces)
            self.bm.edges.index_update()
            edges = sorted({e for f in faces for e in f.edges}, key=lambda e: e.index)
            res = bmesh.ops.bevel(self.bm, geom=edges, offset=bevel, segments=1,
                                  affect='EDGES', clamp_overlap=True)
            for f in res["faces"]:
                f.material_index = slot

    def box(self, mat, center, size, bevel=0):
        x, y, z = (s/2 for s in size)
        c = Vector(center)
        ring = lambda d: [c+V(u, v, d) for u, v in [(-x, -y), (x, -y), (x, y), (-x, y)]]
        self.loft([ring(-z), ring(z)], mat, bevel=bevel)

    def span(self, mat, lo, hi, bevel=0):
        lo, hi = Vector(lo), Vector(hi)
        self.box(mat, (lo+hi)/2, hi-lo, bevel)

    def prism(self, mat, outline, axis, lo, hi, bevel=0):
        """Extrude a 2D outline: axis 'x' takes (z, y), 'y' takes (x, z), 'z' takes (x, y)."""
        def pt(u, v, d):
            return {'x': (d, v, u), 'y': (u, d, v), 'z': (u, v, d)}[axis]
        self.loft([[pt(u, v, d) for u, v in outline] for d in (lo, hi)], mat, bevel=bevel)

    def lathe(self, mat, base, axis, profile, n=12, smooth=True, phase=0):
        a, u, w = basis(axis)
        b = Vector(base)
        rings = [[b + a*t + r*(u*cos(tau*i/n+phase) + w*sin(tau*i/n+phase)) for i in range(n)]
                 for t, r in profile]
        self.loft(rings, mat, smooth=smooth and n > 6)

    def rod(self, mat, a, b, r, n=10, smooth=True):
        a, b = Vector(a), Vector(b)
        self.lathe(mat, a, b-a, [(0, r), ((b-a).length, r)], n, smooth)

    def hexa(self, mat, base, axis, r, h, embed=.001):
        """Hex head, nut or fitting standing on `base`, height h along axis."""
        a = Vector(axis).normalized()
        self.lathe(mat, Vector(base)-a*embed, a, [(0, r), (h+embed, r)], 6, False, pi/6)

    def bolt(self, base, axis, r=.011, h=.007):
        self.hexa("steel", base, axis, r, h)

    def anchor(self, x, y, z):
        """Washer, nut and stud end of an anchor bolt on a plate top at height y."""
        self.lathe("steel", (x, y-.001, z), (0, 1, 0), [(0, .024), (.005, .024)], 8, False)
        self.hexa("steel", (x, y+.004, z), (0, 1, 0), .019, .018)

    def sphere(self, mat, center, r, n=12, rings=7):
        prof = [(-r*cos(pi*k/rings), max(r*sin(pi*k/rings), r*.18)) for k in range(rings+1)]
        self.lathe(mat, center, (0, 1, 0), prof, n)

    def ring_solid(self, mat, base, axis, outer, inner_r, n=16):
        """Closed solid of revolution with a through hole: `outer` is the (t, r)
        profile from bottom to top, the hole a cylinder of radius inner_r."""
        a, u, w = basis(axis)
        b = Vector(base)
        ring = lambda t, r: [b + a*t + r*(u*cos(tau*i/n) + w*sin(tau*i/n)) for i in range(n)]
        t0, t1 = outer[0][0], outer[-1][0]
        rings = [ring(t, r) for t, r in outer] + [ring(t1, inner_r), ring(t0, inner_r)]
        self.loft(rings, mat, smooth=True, closed=True)

    def torus(self, mat, center, axis, R, r, nu=24, nv=8):
        a, u, w = basis(axis)
        c = Vector(center)
        rings = []
        for i in range(nu):
            t = tau*i/nu
            radial = u*cos(t) + w*sin(t)
            rings.append([c + radial*(R + r*cos(tau*j/nv)) + a*r*sin(tau*j/nv) for j in range(nv)])
        self.loft(rings, mat, smooth=True, closed=True)

    def sweep(self, mat, path, r, n=6):
        pts = [Vector(p) for p in path]
        t = (pts[1]-pts[0]).normalized()
        u = t.orthogonal().normalized()
        rings = []
        for i, p in enumerate(pts):
            t = (pts[min(i+1, len(pts)-1)] - pts[max(i-1, 0)]).normalized()
            u = (u - t*u.dot(t)).normalized()
            w = t.cross(u)
            rings.append([p + r*(u*cos(tau*j/n) + w*sin(tau*j/n)) for j in range(n)])
        self.loft(rings, mat, smooth=True)

    def lens(self, center, axis, r=.009):
        """Lamp bezel (graphite); the lens itself is a separate part (lens_part)."""
        a = Vector(axis).normalized()
        self.lathe("graphite", Vector(center) - a*.001, a, [(0, r+.004), (.004, r+.004)], lens_sides(r))

    def mesh(self, name):
        bm = self.bm
        bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
        bad = [e for e in bm.edges if not e.is_manifold]
        assert not bad, f"{name}: {len(bad)} non-manifold edges"
        me = bpy.data.meshes.new(name)
        for mat in self.slots:
            me.materials.append(MATS[mat])
        bm.to_mesh(me)
        bm.free()
        me.update()
        assert not me.validate(), name
        return me


def lens_sides(r):
    return 16 if r < .012 else 28


def lens_part(center, axis, r=.009):
    """The emissive lens, a separate node so the game can swap its material."""
    p = Part()
    a = Vector(axis).normalized()
    p.lathe("lamp", Vector(center) - a*.002, a,
            [(0, r), (.007, r), (.0085, r*.85), (.0098, r*.5)], lens_sides(r))
    return p


def obj(name, part=None, at=(0, 0, 0), parent=None, m=None):
    data = part.mesh(name) if part else None
    o = bpy.data.objects.new(name, data)
    bpy.context.scene.collection.objects.link(o)
    o.parent = parent
    mat = move(*at) @ (m if m is not None else Matrix.Identity(4))
    o.matrix_basis = C4 @ mat @ C4I
    if part is None:
        o.empty_display_type = 'PLAIN_AXES'
        o.empty_display_size = .03
    return o


# ---------------------------------------------------------------- shared bits

def base_plate(p, w, d, t=.02, grout=.02, ax=None, az=None, at=(0, 0)):
    x0, z0 = at
    p.span("deck", (x0-w/2-.01, 0, z0-d/2-.01), (x0+w/2+.01, grout, z0+d/2+.01))
    p.span("deep_slate", (x0-w/2, grout-.001, z0-d/2), (x0+w/2, grout+t, z0+d/2), .003)
    ax = w/2-.04 if ax is None else ax
    az = d/2-.04 if az is None else az
    for sx in (-1, 1):
        for sz in (-1, 1):
            p.anchor(x0+sx*ax, grout+t, z0+sz*az)
    return grout + t


def duct_cover(p, z0, z1, w=.22):
    p.span("deep_slate", (-w/2, 0, z1), (w/2, .045, z0))
    p.span("deep_slate", (-w/2-.02, 0, z1), (w/2+.02, .006, z0))


def gate_plate(p, pockets, back, size, w=.011, t=.006):
    """Gate plate in its own frame (u = X, v toward the operator, n = +Y up):
    strips around a main slot along u (half-width w across) and notch pockets
    toward -v, away from the operator, as the bars of the user's "|____|__|"
    gate. `pockets` lists (u, half-width in u); each pocket runs back to v = back."""
    (u0, u1), (v0, v1) = size
    cuts = sorted(pockets)
    a, b = cuts[0][0] - cuts[0][1], cuts[-1][0] + cuts[-1][1]
    p.span("steel", (u0, 0, w), (u1, t, v1))
    p.span("steel", (u0, 0, -w), (a, t, w))
    p.span("steel", (b, 0, -w), (u1, t, w))
    edges = [u0] + [c for u, h in cuts for c in (u-h, u+h)] + [u1]
    for k in range(0, len(edges), 2):
        p.span("steel", (edges[k], 0, back), (edges[k+1], t, -w))
    p.span("steel", (u0, 0, v0), (u1, t, back))
    # Dark floor seen through the slot.
    p.span("graphite", (a-.002, -.006, back-.002), (b+.002, .001, w+.002))


def arrow(p, u, v, length, head, along=True):
    """Double-headed arrow inlay along v (toward/away from the operator)."""
    L, hw, sw = length/2, head, head*.35
    outline = [(-sw, -L+head), (-hw, -L+head), (0, -L), (hw, -L+head), (sw, -L+head),
               (sw, L-head), (hw, L-head), (0, L), (-hw, L-head), (-sw, L-head)]
    if not along:
        outline = [(y, x) for x, y in outline]
    p.prism("graphite", [(u+x, v+y) for x, y in outline], 'y', .005, .0072)


def side_ports(p, half_width, y=-.02, z=PORT_Z):
    """Hex fittings on both sides of a valve body, turning down to the hose ends."""
    for s in (-1, 1):
        p.hexa("steel", (s*half_width, y, z), (s, 0, 0), .012, .017)
        p.rod("steel", (s*PORT_X, y+.012, z), (s*PORT_X, PORT_Y+.02, z), .008, 8)
        p.lathe("steel", (s*PORT_X, PORT_Y+.024, z), (0, -1, 0),
                [(0, .0115), (.022, .0115), (.025, .0125)], 6, False, pi/6)


def back_plate(p, w, y0, y1, bolts):
    p.span("slate", (-w/2, y0, 0), (w/2, y1, .012), .003)
    for bx, by in bolts:
        p.bolt((bx, by, .012), (0, 0, 1))


def knob_ball(p, y, r=.025):
    p.sphere("graphite", (0, y, 0), r, 14, 9)


def lever_shaft(p, y0, y1, r=.0105):
    p.lathe("yellow", (0, y0, 0), (0, 1, 0), [(0, r), (y1-y0, r)], 10)


def lever_knob(lever, hand, build):
    """A lever's knob as its own node at the hand, `Hand` at its origin: the
    game lights only the knob as the thing to hold, and stretches `Lever`
    (ball and shaft) along Y to each machine's own lever length."""
    k = Part()
    build(k)
    knob = obj("Knob", k, (0, hand, 0), lever)
    obj("Hand", None, (0, 0, 0), knob)


BOOT_MOUTH = .0145   # boot hole radius; the lever's ball (r .0135) turns inside it


def boot(p, base, r0, h):
    """Fixed rubber bellows standing on `base`, height h, with a hole for the lever."""
    k = (r0 - BOOT_MOUTH - .002)/3
    prof = [(0, r0), (h*.2, r0), (h*.42, r0-k*1.8), (h*.62, r0-k*1.4), (h*.84, r0-k*2.8),
            (h, BOOT_MOUTH+.0015)]
    p.ring_solid("rubber", Vector(base) - V(0, .001, 0), (0, 1, 0), prof, BOOT_MOUTH, 12)


# ------------------------------------------------------------- hand controls

def grab_handle():
    """Bolt-on pull handle for any member moved by hand (the kit's grab handle)."""
    p = Part()
    for s in (-1, 1):
        p.span("graphite", (s*.12-.026, -.026, 0), (s*.12+.026, .026, .012), .002)
        for k in (-1, 1):
            p.bolt((s*.12+k*.016, 0, .012), (0, 0, 1), .007, .005)
    path = fillet([(-.12, 0, .008), (-.12, 0, .095), (.12, 0, .095), (.12, 0, .008)], .035, 5)
    p.sweep("graphite", path, .014, 10)
    p.lathe("rubber", (-.075, 0, .095), (1, 0, 0),
            [(0, .015), (.006, .018), (.144, .018), (.15, .015)], 12)
    root = obj("GrabHandle", p)
    obj("Hand", None, (0, 0, .095), root)


def t_bar():
    """T-bar pull handle across the end of a pull arm (the hip keel drawer's):
    a clamp block on the arm's end and a 0.32 m bar through it with a rubber
    grip each side. The arm (50 square) comes from -Z and ends at the origin;
    you pull toward +Z. Scale X for another bar length."""
    p = Part()
    p.span("deep_slate", (-.04, -.036, -.05), (.04, .036, .026), .003)
    for s in (-1, 1):
        p.bolt((s*.024, .036, -.022), (0, 1, 0), .008, .005)
    p.lathe("graphite", (-.16, 0, 0), (1, 0, 0), [(0, .016), (.32, .016)], 12)
    for x0 in (-.15, .05):
        p.lathe("rubber", (x0, 0, 0), (1, 0, 0), [(0, .018), (.006, .021), (.094, .021), (.1, .018)], 12)
    for x0 in (-.164, .158):
        p.lathe("steel", (x0, 0, 0), (1, 0, 0), [(0, .02), (.006, .02)], 12)
    root = obj("TBar", p)
    obj("Hand", None, (0, 0, 0), root)


def lock_pin(parent=None, at=(0, 0, 0)):
    """Lock pin in a bored lug: the grab handle's pin form. Pull along +Z."""
    p = Part()
    p.span("deep_slate", (-.06, 0, -.045), (.06, .012, .035), .002)
    for sx in (-1, 1):
        for sz in (-.03, .022):
            p.bolt((sx*.045, .012, sz), (0, 1, 0), .008, .005)
    p.prism("slate", [(-.03, .011), (.012, .011), (.012, .06), (-.03, .06)], 'x', -.03, .03, .002)
    p.lathe("slate", (0, .07, -.032), (0, 0, 1), [(0, .028), (.046, .028)], 14)
    p.lathe("steel", (0, .07, .013), (0, 0, 1), [(0, .02), (.006, .02)], 12)
    base = obj("LockPinLug", p, at, parent)
    q = Part()
    q.lathe("steel", (0, 0, -.08), (0, 0, 1), [(0, .012), (.004, .015), (.095, .015)], 12)
    q.lathe("steel", (0, 0, .015), (0, 0, 1), [(0, .021), (.008, .021), (.01, .018)], 12)
    q.span("steel", (-.004, -.01, .024), (.004, .01, .046))
    # A steel ring: a dark one is lost against the robot's dark sockets.
    q.torus("steel", (0, 0, .06), (1, 0, 0), .024, .0055, 20, 6)
    pin = obj("Pin", q, (0, .07, .004), base)
    obj("Hand", None, (0, 0, .06), pin)
    return base


def lock_pin_glb():
    lock_pin()


def brace_slide():
    """T2's grab handle: a slide in a fixed sleeve, pulled by its handle and
    held by a lock pin. Sample mechanism; the handle node is reusable."""
    p = Part()
    y = .1
    p.span("slate", (-.23, y-.05, -.05), (.2, y+.05, .05), .006)
    p.span("slate", (.2, y-.06, -.06), (.235, y+.06, .06), .004)
    for x in (-.15, .1):
        p.span("slate", (x-.03, .01, -.045), (x+.03, y-.049, .045), .003)
        p.span("deep_slate", (x-.045, 0, -.075), (x+.045, .012, .075), .002)
        for sz in (-1, 1):
            p.bolt((x, .012, sz*.06), (0, 1, 0), .008, .005)
    p.lathe("steel", (.2175, y+.059, 0), (0, 1, 0), [(0, .018), (.022, .018)], 12)
    base = obj("Sleeve", p)
    q = Part()
    q.span("yellow", (-.44, -.038, -.038), (.12, .038, .038), .004)
    slide = obj("Slide", q, (.235, y, 0), base)
    # The end plates and pull handle are their own node, so the game can bolt
    # the handle to any slide (the leg braces' shoes).
    g = Part()
    g.span("yellow", (.12, -.048, -.048), (.132, .048, .048), .003)
    g.span("yellow", (.128, -.024, -.09), (.142, .024, .09), .003)
    path = fillet([(.138, 0, -.075), (.215, 0, -.075), (.215, 0, .075), (.138, 0, .075)], .03, 5)
    g.sweep("graphite", path, .014, 10)
    g.lathe("rubber", (.215, 0, -.05), (0, 0, 1), [(0, .015), (.006, .018), (.094, .018), (.1, .015)], 12)
    handle = obj("Handle", g, parent=slide)
    obj("Hand", None, (.215, 0, 0), handle)
    r = Part()
    r.lathe("steel", (0, -.06, 0), (0, 1, 0), [(0, .009), (.075, .009)], 10)
    r.lathe("steel", (0, .012, 0), (0, 1, 0), [(0, .014), (.006, .014)], 10)
    r.span("steel", (-.01, .015, -.003), (.01, .034, .003))
    r.torus("graphite", (0, .042, 0), (0, 0, 1), .022, .005, 20, 6)
    pin = obj("Pin", r, (.2175, y+.075, 0), base)
    obj("PinHand", None, (0, .042, 0), pin)


def jog_lever(console=False, side=False, top_lamp=False, name="JogLever"):
    """Spring-centred valve lever. Post version: valve block on a back plate
    bolted to a vertical face. Console version: gate plate on a sloped top with
    the block inside the cabinet and a shorter lever. `side`: the arrows run
    across (X), for a lever thrown along the face it is bolted to. `top_lamp`:
    the pilot lamp sits on the top plate behind the boot, for a lever that
    lies on its back plate or is raked toward the operator, whose top plate is
    the face the operator sees."""
    p = Part()
    if console:
        plate = .006
        p.span("deep_slate", (-.045, -.11, -.045), (.045, .0005, .045))
        p.span("steel", (-.05, 0, -.055), (.05, plate, .055))
        arrow(p, -.032, 0, .06, .009)
        arrow(p, .032, 0, .06, .009)
        c, h, r0, r_shaft, r_knob, knob = V(0, plate, 0), .026, .023, .0095, .024, .222
    else:
        back_plate(p, .15, -.115, .07, [(-.055, -.095), (.055, -.095)])
        # Slate, not deep slate: the block must stand out from the near-black faces it bolts to.
        p.span("slate", (-.07, -.05, .011), (.07, .07, .142), .004)
        for s in (-1, 1):
            p.prism("deep_slate", [(.011, -.05), (.011, -.1), (.1, -.05)], 'x', s*.05-.006, s*.05+.006)
        plate = .076
        p.span("steel", (-.058, .07, .017), (.058, plate, .137))
        with p.frame(move(0, .07, .077)):
            for s in (-1, 1):
                if side:
                    arrow(p, 0, s*.04, .075, .011, along=False)
                else:
                    arrow(p, s*.04, 0, .075, .011)
        side_ports(p, .07)
        lamp_c, lamp_a = (V(0, plate, .077 + .044), V(0, 1, 0)) if top_lamp else (V(-.035, .025, .142), V(0, 0, 1))
        p.lens(lamp_c, lamp_a)
        c, h, r0, r_shaft, r_knob, knob = V(0, plate, .077), .032, .027, .0105, .025, .496 - .076
    boot(p, c, r0, h)
    root = obj("JogLeverConsole" if console else name, p)
    if not console:
        obj("Lamp", lens_part(lamp_c, lamp_a), parent=root)
    # The pivot is the ball's centre, 2 mm under the boot's mouth. Knob height is
    # unchanged from the first build (post 0.496 m above the mount, console 0.228).
    pivot = c + V(0, h - .002, 0)
    knob -= h - .002
    q = Part()
    q.sphere("rubber", (0, 0, 0), BOOT_MOUTH - .001, 8, 4)
    lever_shaft(q, 0, knob - r_knob*.6, r_shaft)
    lever = obj("Lever", q, pivot, root)
    lever_knob(lever, knob, lambda k: knob_ball(k, 0, r_knob))


def jog_lever_console():
    jog_lever(True)


def jog_lever_side():
    jog_lever(side=True, name="JogLeverSide")


def jog_lever_top():
    jog_lever(top_lamp=True, name="JogLeverTop")


SEL_DEPTH = .12     # pivot depth under the gate plate
SEL_BOX = (.17, .08, .035)   # gate box: front face z, top edge y at the back and at the front
SEL_SLOPE = degrees(atan2(SEL_BOX[1]-SEL_BOX[2], SEL_BOX[0]-.012))   # the gate plate's tilt toward the operator, 15.9
# Degrees from the main slot into a notch (negative: away from the operator):
# the gate's own slope, so a lever seated in a notch stands upright.
SEL_POCKET = -SEL_SLOPE
SEL_SHAFT_R = .0105
# The game swings the lever in the upright plane (seated) and leans it out of
# the notch about its own swung axis, not in the gate's tilted plane: at the
# end notches it crosses the plate up to 3 mm off the true cut.
SEL_PLAY = .0035


def selector(notches, name):
    """Gated selector lever on a sloped gate box, bolted to a vertical face.
    Notch angles are degrees to the operator's right (+X)."""
    p = Part()
    back_plate(p, .17, -.115, .08, [(-.06, -.098), (.06, -.098)])
    zf, yb, yf = SEL_BOX
    slope = radians(SEL_SLOPE)
    p.prism("slate", [(.011, -.06), (zf, -.06), (zf, yf), (.011, yb)], 'x', -.08, .08, .004)
    side_ports(p, .08)
    p.lens((.045, -.02, zf), (0, 0, 1))
    mid = V(0, (yb+yf)/2, (zf+.012)/2)
    n = V(0, cos(slope), sin(slope))
    gate = move(*mid) @ rot((1, 0, 0), degrees(slope))
    # A shaft of radius r tilted by gamma crosses the plate as an ellipse r/cos(gamma)
    # wide in u, and its centre moves t*tan(gamma) through the plate's thickness t.
    r, t, clear = SEL_SHAFT_R, .006, SEL_PLAY
    tb = tan(radians(abs(SEL_POCKET)))
    pockets = [(SEL_DEPTH*tan(radians(g)), max(.011, r/cos(radians(g)) + t*abs(tan(radians(g))) + clear))
               for g in notches]
    back = -max((SEL_DEPTH+t)*tb/cos(radians(g)) + r*sqrt(1 + (tb/cos(radians(g)))**2) + clear
                for g in notches)
    with p.frame(gate):
        gate_plate(p, pockets, back, ((-.075, .075), (-.068, .05)), w=r+clear, t=t)
    root = obj(name, p)
    obj("Lamp", lens_part((.045, -.02, zf), (0, 0, 1)), parent=root)
    pivot_pt = mid - n*SEL_DEPTH
    piv = obj("Pivot", None, tuple(pivot_pt), root, rot((1, 0, 0), degrees(slope)))
    q = Part()
    q.sphere("steel", (0, 0, 0), .02, 10, 5)
    lever_shaft(q, .0, .5, SEL_SHAFT_R)
    g, b = notches[1], SEL_POCKET
    lever = obj("Lever", q, (0, 0, 0), piv, rot((0, 0, 1), -g) @ rot((1, 0, 0), b))

    def knob(k):
        k.lathe("steel", (0, -.045, 0), (0, 1, 0), [(0, .014), (.012, .014)], 10)
        k.lathe("graphite", (0, -.035, 0), (0, 1, 0),
                [(0, .017), (.01, .021), (.03, .0235), (.05, .024), (.06, .022), (.066, .018), (.07, .011)], 16)
    lever_knob(lever, .54, knob)


def selector_table():
    # The user's table gate seen from the stand: PARK, a long gap, BUILD, a short gap, LEFT HIP.
    selector([-25.0, 25.0/3, 25.0], "SelectorTable")


def selector_3way():
    selector([-25.0, 0.0, 25.0], "Selector3Way")


def hand_wheel(parent=None, at=(0, 0, 0), m=None):
    """Ø0.40 handwheel with a spinner on a flange bearing; bolts to a vertical face."""
    p = Part()
    p.span("deep_slate", (-.065, -.065, 0), (.065, .065, .016), .003)
    for sx in (-1, 1):
        for sy in (-1, 1):
            p.bolt((sx*.048, sy*.048, .016), (0, 0, 1))
    p.lathe("deep_slate", (0, 0, .014), (0, 0, 1), [(0, .046), (.034, .046), (.046, .036)], 16)
    p.span("deep_slate", (-.018, .06, .002), (.018, .214, .014), .002)
    p.bolt((0, .1, .014), (0, 0, 1), .007, .005)
    p.span("slate", (-.024, .2, 0), (.024, .246, .036), .003)
    lamp_c, lamp_a = V(0, .222, .036), V(0, sin(radians(15)), cos(radians(15)))
    p.lens(lamp_c, lamp_a, .0075)
    root = obj("HandWheel", p, at, parent, m)
    obj("Lamp", lens_part(lamp_c, lamp_a, .0075), parent=root)
    q = Part()
    q.lathe("steel", (0, 0, -.035), (0, 0, 1), [(0, .028), (.006, .036), (.05, .036), (.06, .028)], 12)
    q.hexa("steel", (0, 0, .025), (0, 0, 1), .017, .012)
    rim = .185
    for k in range(3):
        t = tau*k/3 + pi/2
        d = V(cos(t), sin(t), 0)
        q.sweep("steel", [d*.03 + V(0, 0, 0), d*.11 + V(0, 0, .012), d*(rim-.004) + V(0, 0, .02)], .0105, 8)
    q.torus("graphite", (0, 0, .02), (0, 0, 1), rim, .0175, 32, 8)
    q.lathe("steel", (rim, 0, .02), (0, 0, 1), [(0, .0075), (.05, .0075)], 8)
    q.lathe("graphite", (rim, 0, .052), (0, 0, 1),
            [(0, .012), (.008, .016), (.03, .0175), (.055, .017), (.063, .015), (.068, .01)], 14)
    wheel = obj("Wheel", q, (0, 0, .135), root)
    # The shaft into the bearing is its own node: a wheel set closer to its
    # face than the kit's 0.155 m (hub against the housing) leaves it out.
    sh = Part()
    sh.lathe("steel", (0, 0, -.1), (0, 0, 1), [(0, .018), (.11, .018)], 10)
    obj("Shaft", sh, parent=wheel)
    obj("Hand", None, (rim, 0, .085), wheel)
    return root


def hand_wheel_glb():
    hand_wheel()


# Toggle clamps: handle open = straight up, closed = 110° toward the operator,
# 20° below horizontal (foot.md H4/H5). Angles below are atan2(y, z) in the
# clamp's side plane.
# HANDLE_LEN puts the hand (the grip's middle) 0.30 m from the pivot, where the
# game's foot cradle toggles have it.
HANDLE_CLOSED, HANDLE_OPEN, HANDLE_LEN = -20.0, 90.0, .35
PUSH = dict(A=(0.0, .10), axis_y=.05, r=.04, l=.12)
HOLD = dict(A=(.05, .10), D=(0.0, .18), b=(.06, .03), r=.06)


def push_kinematics(psi):
    """Push clamp: handle rotation psi (deg, 0 = closed) -> crank pin C, plunger pin B."""
    A, yp, r, l = PUSH["A"], PUSH["axis_y"], PUSH["r"], PUSH["l"]
    dy = yp - A[1]
    c0 = pi + atan2(-dy, sqrt((r+l)**2 - dy*dy))  # crank toward -Z, collinear with the link
    phi = c0 + radians(psi)
    C = (A[0] + r*cos(phi), A[1] + r*sin(phi))
    B = (C[0] - sqrt(l*l - (C[1]-yp)**2), yp)
    return C, B, degrees(c0)


def hold_kinematics(psi):
    """Hold-down clamp: handle rotation psi -> C, B and arm opening (deg)."""
    A, D, b, r = HOLD["A"], HOLD["D"], HOLD["b"], HOLD["r"]
    B0 = (D[0]+b[0], D[1]+b[1])
    l = hypot(B0[0]-A[0], B0[1]-A[1]) - r
    c0 = atan2(B0[1]-A[1], B0[0]-A[0])
    phi = c0 + radians(psi)
    C = (A[0] + r*cos(phi), A[1] + r*sin(phi))
    # B on its circle about D at distance l from C: circle-circle intersection.
    rb = hypot(*b)
    dx, dy = C[0]-D[0], C[1]-D[1]
    d = hypot(dx, dy)
    a = (rb*rb - l*l + d*d)/(2*d)
    h = sqrt(max(rb*rb - a*a, 0))
    mx, my = D[0] + a*dx/d, D[1] + a*dy/d
    cands = [(mx + h*dy/d, my - h*dx/d), (mx - h*dy/d, my + h*dx/d)]
    B = min(cands, key=lambda q: (q[0]-B0[0])**2 + (q[1]-B0[1])**2) if psi < 1 else \
        min(cands, key=lambda q: (q[0]-hold_kinematics.prev[0])**2 + (q[1]-hold_kinematics.prev[1])**2)
    hold_kinematics.prev = B
    th = degrees(atan2(B[1]-D[1], B[0]-D[0]) - atan2(b[1], b[0]))
    return C, B, -th, l, degrees(c0)


hold_kinematics.prev = (0, 0)


def handle_plates(q, A, C, x0, x1, grip_dir):
    """Handle as a pair of yellow plates (A to C) yoked into one round bar."""
    gd = V(0, sin(radians(grip_dir)), cos(radians(grip_dir)))
    h1 = gd*.075
    circles = [(0, 0, .018), (C[0]-A[0], C[1]-A[1], .013), (h1.z, h1.y, .015)]
    outline = hull_circles(circles)
    for s in (-1, 1):
        q.prism("yellow", outline, 'x', s*x0 if s > 0 else -x1, s*x1 if s > 0 else -x0)
    q.lathe("yellow", h1 - gd*.012, gd, [(0, .015), (.02, .015), (.03, .012), (HANDLE_LEN-.06, .012)], 10)
    q.lathe("yellow", h1 + V(-x1, 0, 0), (1, 0, 0), [(0, .016), (2*x1, .016)], 10)
    q.lathe("graphite", gd*(HANDLE_LEN-.11), gd,
            [(0, .015), (.005, .018), (.115, .018), (.122, .015)], 10)
    return gd*(HANDLE_LEN-.05)


def pin_x(p, z, y, half, r=.0065, head=True):
    """Pin along X through (y, z), with a head on each end."""
    p.lathe("steel", (-half, y, z), (1, 0, 0), [(0, r), (2*half, r)], 8)
    if head:
        for s in (-1, 1):
            p.lathe("steel", (s*half, y, z), (s, 0, 0), [(-.001, r*1.7), (.004, r*1.7)], 8, False)


def toggle_push():
    """Push toggle clamp: the handle drives a plunger toward -Z through an
    over-centre link (foot.md H4/H5: its plunger pushes the jaw)."""
    A, yp = PUSH["A"], PUSH["axis_y"]
    C0, B0, c0 = push_kinematics(0)
    p = Part()
    p.span("deep_slate", (-.06, 0, -.25), (.06, .015, .045), .003)
    for sx in (-1, 1):
        for sz in (-.225, .02):
            p.bolt((sx*.045, .015, sz), (0, 1, 0), .009, .006)
    cheek = [(-.25, .014), (.035, .014), (.035, A[1]), (.02, A[1]+.03), (-.02, A[1]+.032),
             (-.06, A[1]+.012), (-.25, .085)]
    for s in (-1, 1):
        p.prism("slate", cheek, 'x', .022 if s > 0 else -.032, .032 if s > 0 else -.022, .002)
    p.span("slate", (-.022, .014, -.25), (.022, .085, -.19), .003)
    p.lathe("slate", (0, yp, -.262), (0, 0, 1), [(0, .02), (.015, .024), (.03, .024)], 12)
    pin_x(p, A[0], A[1], .036)
    p.span("slate", (.034, .014, -.02), (.058, .04, .02), .002)
    p.lens((.046, .027, .02), (0, 0, 1), .006)
    root = obj("ToggleClamp", p)
    obj("Lamp", lens_part((.046, .027, .02), (0, 0, 1), .006), parent=root)
    q = Part()
    hand = handle_plates(q, A, C0, .016, .021, HANDLE_CLOSED)
    pin_x(q, C0[0]-A[0], C0[1]-A[1], .021, .005, head=False)
    handle = obj("Handle", q, (0, A[1], A[0]), root)
    obj("Hand", None, tuple(hand), handle)
    r = Part()
    outline = hull_circles([(0, 0, .011), (B0[0]-C0[0], B0[1]-C0[1], .011)])
    for s in (-1, 1):
        r.prism("yellow", outline, 'x', .010 if s > 0 else -.015, .015 if s > 0 else -.010)
    obj("Link", r, (0, C0[1], C0[0]), root)
    s_ = Part()
    s_.span("yellow", (-.009, -.012, -.012), (.009, .012, .016))
    pin_x(s_, 0, 0, .016, .005, head=False)
    s_.lathe("steel", (0, 0, -.01), (0, 0, -1), [(0, .011), (.205, .011)], 10)
    s_.hexa("steel", (0, 0, -.19), (0, 0, -1), .016, .012)
    s_.lathe("rubber", (0, 0, -.2), (0, 0, -1), [(0, .026), (.018, .026), (.022, .022)], 10)
    obj("Plunger", s_, (0, B0[1], B0[0]), root)


def toggle_hold():
    """Hold-down toggle clamp (T2): the handle swings an arm with a pad."""
    A, D, b = HOLD["A"], HOLD["D"], HOLD["b"]
    C0, B0, _, l, c0 = hold_kinematics(0)
    p = Part()
    p.span("deep_slate", (-.06, 0, -.07), (.06, .015, .13), .003)
    for sx in (-1, 1):
        for sz in (-.05, .11):
            p.bolt((sx*.045, .015, sz), (0, 1, 0), .009, .006)
    p.span("slate", (-.04, .014, -.055), (.04, .06, .105), .003)
    cheek = [(-.045, .058), (.105, .058), (.105, .1), (.075, .13), (.03, .2), (.0, .21),
             (-.03, .2), (-.045, .17)]
    for s in (-1, 1):
        p.prism("slate", cheek, 'x', .024 if s > 0 else -.036, .036 if s > 0 else -.024, .002)
    pin_x(p, A[0], A[1], .04)
    pin_x(p, D[0], D[1], .04)
    p.lens((.0, .037, .105), (0, 0, 1), .006)
    root = obj("ToggleClampHold", p)
    obj("Lamp", lens_part((0, .037, .105), (0, 0, 1), .006), parent=root)
    q = Part()
    hand = handle_plates(q, A, C0, .015, .021, HANDLE_CLOSED)
    pin_x(q, C0[0]-A[0], C0[1]-A[1], .021, .005, head=False)
    handle = obj("Handle", q, (0, A[1], A[0]), root)
    obj("Hand", None, tuple(hand), handle)
    r = Part()
    outline = hull_circles([(0, 0, .01), (B0[0]-C0[0], B0[1]-C0[1], .01)])
    for s in (-1, 1):
        r.prism("yellow", outline, 'x', .009 if s > 0 else -.014, .014 if s > 0 else -.009)
    obj("Link", r, (0, C0[1], C0[0]), root)
    a = Part()
    a.prism("yellow", hull_circles([(0, 0, .02), (b[0], b[1], .015)]), 'x', -.008, .008)
    a.prism("yellow", [(.0, -.016), (-.265, -.016), (-.275, -.006), (-.275, .012), (-.26, .018), (0, .018)],
            'x', -.008, .008, .002)
    pin_x(a, b[0], b[1], .014, .005, head=False)
    tip = -.25
    a.lathe("steel", (0, .045, tip), (0, -1, 0), [(0, .008), (.155, .008)], 8)
    a.hexa("steel", (0, .018, tip), (0, 1, 0), .013, .01)
    a.hexa("steel", (0, -.016, tip), (0, -1, 0), .013, .01)
    a.lathe("rubber", (0, -.094, tip), (0, -1, 0), [(0, .022), (.018, .022), (.022, .018)], 10)
    obj("Arm", a, (0, D[1], D[0]), root)


PALM_HOUSING = (.34, .10)      # square housing: width, height
PALM_SKIRT = .028              # the cap's skirt over the housing at rest; it sinks .025


def palm_button():
    """Hold-to-run palm button: a slate housing with a yellow guard ring round
    a big graphite mushroom cap, and its pilot lamp in a far corner. The
    machine rakes the housing toward the operator on its own post."""
    p = Part()
    w, h = PALM_HOUSING
    p.span("deep_slate", (-w/2, 0, -w/2), (w/2, .014, w/2), .002)
    p.span("slate", (-w/2+.006, .013, -w/2+.006), (w/2-.006, h, w/2-.006), .008)
    p.ring_solid("yellow", (0, h-.002, 0), (0, 1, 0), [(0, .15), (.013, .15), (.02, .143)], .122, 24)
    p.lathe("deep_slate", (0, h-.004, 0), (0, 1, 0), [(0, .1235), (.006, .1235)], 24)
    k = w/2-.03
    for x, z in ((-k, -k), (-k, k), (k, k)):
        p.bolt((x, h, z), (0, 1, 0), .010, .006)
    lamp = V(k-.002, h, -k+.002)
    p.lens(lamp, (0, 1, 0), .0118)
    root = obj("PalmButton", p)
    obj("Lamp", lens_part(lamp, (0, 1, 0), .0118), parent=root)
    c = Part()
    c.lathe("steel", (0, -.03, 0), (0, 1, 0), [(0, .04), (PALM_SKIRT+.034, .04)], 14)
    c.lathe("graphite", (0, PALM_SKIRT, 0), (0, 1, 0),
            [(0, .108), (.006, .115), (.018, .115), (.031, .102), (.040, .070), (.044, .012)], 24)
    cap = obj("Cap", c, (0, h, 0), root)
    obj("Hand", None, (0, PALM_SKIRT+.044, 0), cap)


LIFT_BOX = (.23, .46, .07)     # width, length along the rake, height
LIFT_CAP = .115                # each cap's centre from the box's middle
LIFT_SKIRT = .026


def lift_buttons():
    """A lift's two palm buttons in one slate box: Up away from the operator
    (the raked box's top end), Down below it, each a graphite cap with its own
    yellow arrow. One pilot lamp between them. The caps sink .02, unpowered."""
    p = Part()
    w, d, h = LIFT_BOX
    p.span("deep_slate", (-w/2, 0, -d/2), (w/2, .012, d/2), .002)
    p.span("slate", (-w/2+.006, .011, -d/2+.006), (w/2-.006, h, d/2-.006), .008)
    for z in (-LIFT_CAP, LIFT_CAP):
        p.ring_solid("yellow", (0, h-.002, z), (0, 1, 0), [(0, .098), (.012, .098), (.018, .092)], .079, 20)
        p.lathe("deep_slate", (0, h-.004, z), (0, 1, 0), [(0, .0805), (.006, .0805)], 20)
    for x in (-w/2+.022, w/2-.022):
        for z in (-d/2+.02, d/2-.02):
            p.bolt((x, h, z), (0, 1, 0), .009, .005)
    lamp = V(w/2-.027, h, 0)
    p.lens(lamp, (0, 1, 0), .0118)
    root = obj("LiftButtons", p)
    obj("Lamp", lens_part(lamp, (0, 1, 0), .0118), parent=root)
    for name, way in (("Up", -1), ("Down", 1)):
        c = Part()
        c.lathe("steel", (0, -.025, 0), (0, 1, 0), [(0, .028), (LIFT_SKIRT+.030, .028)], 10)
        c.lathe("graphite", (0, LIFT_SKIRT, 0), (0, 1, 0),
                [(0, .068), (.005, .072), (.018, .072), (.028, .066), (.032, .056)], 20)
        arrow_out = [(0, .042), (.036, .002), (.014, .002), (.014, -.036), (-.014, -.036), (-.014, .002), (-.036, .002)]
        c.prism("yellow", [(x, way*v) for x, v in arrow_out], 'y', LIFT_SKIRT+.031, LIFT_SKIRT+.0355)
        cap = obj("Cap"+name, c, (0, h, way*LIFT_CAP), root)
        obj("Hand"+name, None, (0, LIFT_SKIRT+.0355, 0), cap)


RIDE_AXLE = .755               # the bar's axle over the mount
RIDE_GRIP = (.115, .07)        # the grip above and in front of the axle


def ride_bar():
    """Drive bar of a machine you ride: a post, a brake head and a yellow yoke
    with a black grip for each hand. Tipping the bar toward you lifts the
    brake. The pilot lamp stands behind the bar, over it."""
    p = Part()
    p.span("deep_slate", (-.09, 0, -.065), (.09, .014, .065), .002)
    for sx in (-1, 1):
        for sz in (-1, 1):
            p.bolt((sx*.07, .014, sz*.047), (0, 1, 0), .009, .006)
    p.span("slate", (-.035, .013, -.03), (.035, RIDE_AXLE-.06, .03), .004)
    for s in (-1, 1):
        p.prism("slate", [(s*.029, .013), (s*.06, .013), (s*.029, .10)], 'x', -.005, .005)
    y = RIDE_AXLE
    p.span("slate", (-.065, y-.065, -.05), (.065, y+.05, .045), .006)
    p.rod("steel", (-.098, y, 0), (.098, y, 0), .016, 12)
    # The lamp's plate stands up off the head's back, clear of the tipped bar.
    p.span("slate", (-.022, y+.03, -.05), (.022, y+.17, -.038), .002)
    c = V(0, y+.185, -.036)
    a = V(0, sin(radians(35)), cos(radians(35)))
    p.span("slate", (-.03, y+.155, -.066), (.03, y+.213, -.038), .004)
    p.lathe("graphite", c - a*.012, a, [(0, .024), (.014, .024), (.016, .021)], 20)
    root = obj("RideBar", p)
    obj("Lamp", lens_part(c + a*.003, a, .017), parent=root)
    b = Part()
    gy, gz = RIDE_GRIP
    plate = hull_circles([(0, 0, .03), (gz, gy, .02)], 14)
    for s in (-1, 1):
        b.prism("yellow", plate, 'x', s*.077-.006, s*.077+.006)
        b.hexa("steel", (s*.083, 0, 0), (s, 0, 0), .017, .010)
        b.lathe("rubber", (s*.105, gy, gz), (s, 0, 0), [(0, .016), (.006, .0195), (.139, .0195), (.145, .016)], 14)
    b.rod("graphite", (-.255, gy, gz), (.255, gy, gz), .0125, 14)
    bar = obj("Bar", b, (0, y, 0), root)
    obj("Hand", None, (0, gy, gz), bar)


# Throw handle: hung under a beam's end, its pivot THROW_DROP below the face
# it bolts to. Open it hangs along the beam (-Y), closed it stands out behind
# (+Z). THROW_CRANK is the crank pin's circle and THROW_SPRING the spring's
# upper pin over the pivot: the pin passes under it half way, where the spring
# is shortest, so it holds the handle home at both ends.
THROW_DROP, THROW_LEN = .35, .33
THROW_CRANK, THROW_SPRING = .06, .235


def throw_handle():
    """Two-handed over-centre handle: a slate bracket with a compression
    spring between its cheeks, a yellow bell crank with a black grip for each
    hand, and the valve it works on the side away from the operator. Its pilot
    lamp is under the valve, seen from below and from the foot end."""
    P = -THROW_DROP
    p = Part()
    p.span("deep_slate", (-.08, -.016, -.09), (.08, 0, .09))
    for sx in (-1, 1):
        for sz in (-1, 1):
            p.bolt((sx*.066, -.016, sz*.066), (0, -1, 0), .010, .007)
    cheek = hull_circles([(-.055, -.02, .012), (.055, -.02, .012), (-.066, P+.035, .02),
                          (.066, P+.035, .02), (0, P, .045)], 8)
    for s in (-1, 1):
        p.prism("slate", cheek, 'x', .034 if s > 0 else -.046, .046 if s > 0 else -.034)
    pin_x(p, 0, P, .05, .013)
    pin_x(p, 0, P+THROW_SPRING, .05, .009)
    for s in (-1, 1):
        p.lathe("steel", (-.04, P+.035, s*.068), (1, 0, 0), [(0, .0105), (.08, .0105)], 8)
    # The valve on the cheeks' far edge, its hose pair up to the beam's couplings.
    p.span("slate", (-.046, -.15, -.085), (.046, -.07, -.05))
    p.span("graphite", (-.062, -.165, -.165), (.062, -.062, -.08))
    for s in (-1, 1):
        p.hexa("steel", (s*.045, -.063, -.14), (0, 1, 0), .017, .012)
        p.rod("rubber", (s*.045, -.053, -.14), (s*.045, -.016, -.14), .011, 8)
    lamp = V(0, -.165, -.125)
    p.lens(lamp, (0, -1, 0), .0118)
    root = obj("ThrowHandle", p)
    obj("Lamp", lens_part(lamp, (0, -1, 0), .0118), parent=root)
    # The bell crank, open: the arm hangs down, the crank pin stands up and out.
    k = THROW_CRANK*sin(radians(45))
    q = Part()
    plate = hull_circles([(0, 0, .030), (k, k, .015), (0, -.12, .019)], 10)
    for s in (-1, 1):
        q.prism("yellow", plate, 'x', .013 if s > 0 else -.024, .024 if s > 0 else -.013)
    q.lathe("yellow", (-.032, 0, 0), (1, 0, 0), [(0, .024), (.064, .024)], 12)
    pin_x(q, k, k, .027, .007, head=False)
    q.lathe("yellow", (0, -.085, 0), (0, -1, 0), [(0, .0135), (.02, .019), (THROW_LEN-.085, .016)], 12)
    q.lathe("yellow", (-.036, -THROW_LEN, 0), (1, 0, 0), [(0, .021), (.006, .025), (.066, .025), (.072, .021)], 14)
    for s in (-1, 1):
        q.lathe("rubber", (s*.032, -THROW_LEN, 0), (s, 0, 0),
                [(0, .0185), (.082, .0185), (.084, .024), (.092, .024), (.098, .019)], 12)
    handle = obj("Handle", q, (0, P, 0), root)
    obj("Hand", None, (0, -THROW_LEN, 0), handle)
    # Both reach along -Y from their pins; the game turns and slides them.
    b = Part()
    b.lathe("yellow", (-.012, 0, 0), (1, 0, 0), [(0, .017), (.024, .017)], 10)
    b.lathe("graphite", (0, -.012, 0), (0, -1, 0), [(0, .014), (.012, .023), (.10, .023), (.104, .018)], 12)
    obj("Spring", b, (0, P+THROW_SPRING, 0), root)
    r = Part()
    r.lathe("yellow", (-.012, 0, 0), (1, 0, 0), [(0, .015), (.024, .015)], 10)
    r.lathe("steel", (0, .010, 0), (0, 1, 0), [(0, .010), (.105, .010)], 8)
    obj("Rod", r, (0, P+k, k), root)


# Swinging ram: a trolley on a davit's arm, four steel slings and a heavy bar
# hung level under them. The origin is the slings' top pins, half way between
# the pairs; the bar strikes toward -Z and the operator stands on +Z.
RAM_R = 1.30                # top pins to the bar's axis
RAM_LUG = 1.24              # the slings' own length: they end in the bar's lugs
RAM_SLING = (.12, .22)      # each sling, across and along
RAM_NOSE, RAM_TAIL = -.40, .30
RAM_ARM = (.10, .10, .20)   # the arm it runs on: width, underside, top


def swing_ram():
    """A hand ram: steel head, bronze nose, yellow body, a black grip for each
    hand across its tail. The trolley's drums wind the slings up to stow it."""
    p = Part()
    w, y0, y1 = RAM_ARM
    sx, sz = RAM_SLING
    cheek = [(-.265, -.045), (.265, -.045), (.265, .03), (.235, y1+.045), (-.235, y1+.045), (-.265, .03)]
    for s in (-1, 1):
        a, b = sorted((s*(w/2+.006), s*(w/2+.018)))
        p.prism("yellow", cheek, 'x', a, b)
    for z in (-.18, .18):
        # Rollers on the arm's top, winding drums under it.
        p.lathe("steel", (-w/2-.022, y1+.021, z), (1, 0, 0), [(0, .0205), (w+.044, .0205)], 10)
    for z in (-sz, sz):
        p.lathe("graphite", (-sx-.018, 0, z), (1, 0, 0),
                [(0, .040), (.008, .040), (.008, .024), (2*sx+.028, .024), (2*sx+.028, .040), (2*sx+.036, .040)], 10)
    p.span("deep_slate", (-w/2-.007, -.038, -sz+.02), (w/2+.007, .060, sz-.05), .004)
    # The pilot lamp on a hooded plate at the operator's end.
    p.span("slate", (-.03, -.045, .185), (.03, .045, .285), .003)
    lamp, look = V(0, -.012, .288), V(0, -.55, .84)
    p.lathe("graphite", lamp - look*.012, look, [(0, .019), (.014, .019)], 16)
    root = obj("Trolley", p)
    obj("Lamp", lens_part(lamp + look*.003, look, .0118), parent=root)
    # The slings, one mesh: the game leans and shortens them together.
    q = Part()
    for x in (-sx, sx):
        for z in (-sz, sz):
            q.rod("steel", (x, 0, z), (x, -RAM_LUG, z), .0065, 6)
    obj("Slings", q, parent=root)
    b = Part()
    b.lathe("bronze", (0, 0, RAM_NOSE), (0, 0, 1), [(0, .048), (.010, .062), (.024, .068), (.105, .068)], 16)
    b.lathe("steel", (0, 0, -.30), (0, 0, 1), [(0, .086), (.012, .098), (.170, .098), (.182, .088)], 16)
    b.lathe("yellow", (0, 0, -.12), (0, 0, 1), [(0, .082), (.36, .082)], 16)
    b.lathe("steel", (0, 0, .235), (0, 0, 1), [(0, .088), (.045, .088), (.065, .060)], 16)
    for z in (-sz, sz):
        b.lathe("graphite", (0, 0, z-.020), (0, 0, 1), [(0, .104), (.040, .104)], 16, False)
        for s in (-1, 1):
            a, c = sorted((s*.088, s*(sx+.012)))
            b.span("graphite", (a, .0, z-.016), (c, .078, z+.016))
    # A push bar across the tail, up out of the bar's own way.
    y, z = RAM_BAR
    for s in (-1, 1):
        b.prism("yellow", [(z-.030, .03), (z+.018, .03), (z+.018, y+.016), (z-.018, y+.016)], 'x', s*.052-.007, s*.052+.007)
        b.lathe("rubber", (s*.064, y, z), (s, 0, 0), [(0, .0195), (.100, .0195), (.106, .015)], 10)
    b.rod("graphite", (-.168, y, z), (.168, y, z), .0125, 12)
    ram = obj("Ram", b, (0, -RAM_R, 0), root)
    obj("Hand", None, (0, y, z), ram)


RAM_BAR = (.135, .262)      # the push bar over the tail, above and along the axis

# The davit that carries it: a mast clamped to a deck's edge beam and an arm
# that turns on its head. The origin is on the deck's walking surface on the
# mast's axis; the arm's rest pose reaches toward -Z, over the work.
DAVIT_FACE = -.040          # the edge beam's outer face
DAVIT_HEAD = 2.16
DAVIT_ARM = (2.25, 2.35)    # the arm's underside and top
DAVIT_REACH = 2.374


def ram_davit():
    """Slate mast on a bolted side clamp, a yellow arm with its king post and
    tie rods on a slewing head."""
    p = Part()
    p.span("deep_slate", (-.15, -.165, DAVIT_FACE), (.15, -.012, DAVIT_FACE+.016), .002)
    for x in (-.132, -.090, .090, .132):
        for y in (-.140, -.040):
            p.bolt((x, y, DAVIT_FACE+.016), (0, 0, 1), .013, .009)
    # Wide enough to stand where the railing's middle post does, clamp and all.
    p.span("slate", (-.06, -.150, DAVIT_FACE+.0025), (.06, DAVIT_HEAD, .054), .005)
    for s in (-1, 1):
        p.prism("slate", [(s*.059, -.150), (s*.125, -.150), (s*.059, -.014)], 'z', -.002, .012)
    p.span("deep_slate", (-.075, DAVIT_HEAD-.002, DAVIT_FACE), (.075, DAVIT_HEAD+.014, .062), .002)
    p.lathe("steel", (0, DAVIT_HEAD+.012, 0), (0, 1, 0), [(0, .039), (.045, .039)], 16)
    # The slewing drive on the mast's side, along the deck.
    p.span("deep_slate", (.058, DAVIT_HEAD-.16, -.030), (.132, DAVIT_HEAD-.05, .040), .004)
    p.lathe("graphite", (.095, DAVIT_HEAD-.155, .005), (0, -1, 0), [(0, .032), (.12, .032), (.132, .024)], 12)
    p.lathe("steel", (.095, DAVIT_HEAD-.055, .005), (0, 1, 0), [(0, .016), (.095, .016)], 10)
    root = obj("Mast", p)
    q = Part()
    y0, y1 = DAVIT_ARM
    q.lathe("yellow", (0, DAVIT_HEAD+.052, 0), (0, 1, 0), [(0, .074), (.036, .074), (.040, .066), (y1+.02-DAVIT_HEAD-.052, .066)], 16)
    q.span("yellow", (-.05, y0, -DAVIT_REACH), (.05, y1, -.02), .006)
    q.span("graphite", (-.062, y0-.012, -DAVIT_REACH-.014), (.062, y1+.030, -DAVIT_REACH+.002), .002)
    q.span("graphite", (-.062, y0-.012, -1.488), (-.049, y1+.028, -1.468))
    q.span("graphite", (.049, y0-.012, -1.488), (.062, y1+.028, -1.468))
    top = y1 + .43
    q.lathe("yellow", (0, y1, 0), (0, 1, 0), [(0, .036), (.45, .030), (.46, .022)], 12)
    pin_x(q, 0, top-.03, .040, .010)
    q.prism("yellow", [(-1.46, y1-.004), (-1.36, y1-.004), (-1.39, y1+.05), (-1.43, y1+.05)], 'x', -.030, .030)
    pin_x(q, -1.41, y1+.030, .040, .008)
    for s in (-1, 1):
        q.rod("steel", (s*.036, top-.03, 0), (s*.036, y1+.030, -1.41), .009, 8)
        q.prism("yellow", [(-.02, y0+.004), (-.30, y0+.004), (-.02, y0-.035)], 'x', s*.030-.005, s*.030+.005)
    obj("Arm", q, parent=root)


# The clatter bar: a steel bar on two brackets, a sliding grip, and a sprung
# latch per clamp under it. The origin is on the brackets' back face, midway.
CLATTER_BAR = (0, .105)     # the bar's axis: height and distance off the face
CLATTER_HALF = .72
CLATTER_LATCHES = (-.45, -.15, .15, .45)
CLATTER_PIVOT = (-.075, .066)
CLATTER_GRIP = -.62         # where the grip starts


def clatter_bar():
    p = Part()
    y, z = CLATTER_BAR
    p.span("slate", (-.70, -.115, 0), (.70, -.040, .014), .003)
    for s in (-1, 1):
        a, b = sorted((s*.692, s*.716))
        p.span("deep_slate", (a+.002, -.115, .002), (b-.002, .034, .012))
        p.prism("yellow", [(0, -.045), (0, .030), (z-.012, y+.024), (z+.022, y+.024), (z+.022, y-.024), (z-.012, y-.024)], 'x', a, b)
        p.bolt((s*.66, -.060, .014), (0, 0, 1), .009, .006)
        p.bolt((s*.66, -.096, .014), (0, 0, 1), .009, .006)
        p.lathe("rubber", (s*.692, y, z), (-s, 0, 0), [(0, .022), (.018, .022)], 12)
    p.rod("steel", (-CLATTER_HALF, y, z), (CLATTER_HALF, y, z), .012, 12)
    py, pz = CLATTER_PIVOT
    for x in CLATTER_LATCHES:
        # A latch's two cheeks, and the rest its arm lands on.
        p.span("deep_slate", (x-.018, py-.022, .012), (x+.018, py-.016, .096))
        for a in (pz-.026, pz+.018):
            p.span("deep_slate", (x-.018, py-.018, a), (x+.018, py+.014, a+.008))
        p.span("graphite", (x+.070, py-.022, .012), (x+.094, py-.011, .080))
    p.span("slate", (.575, -.106, .012), (.625, -.050, .030))
    root = obj("ClatterBar", p)
    lamp = V(.60, -.078, .031)
    obj("Lamp", lens_part(lamp, V(0, 0, 1), .0118), parent=root)
    # One latch, standing open, at the first pivot; the game draws the row.
    q = Part()
    q.lathe("steel", (0, 0, -.029), (0, 0, 1), [(0, .011), (.058, .011)], 8)
    q.prism("yellow", [(-.012, -.010), (.012, -.010), (.008, .098), (-.008, .098)], 'z', -.011, .011)
    q.lathe("graphite", (0, .096, -.013), (0, 0, 1), [(0, .013), (.026, .013)], 8)
    obj("Latch", q, (CLATTER_LATCHES[0], py, pz), root)
    # The grip: a bronze shoe on the bar, its finger under it, a rubber handle out.
    g = Part()
    g.lathe("bronze", (-.040, 0, 0), (1, 0, 0), [(0, .020), (.006, .024), (.074, .024), (.080, .020)], 14)
    g.span("steel", (-.010, -.058, pz-z-.010), (.010, -.010, pz-z+.012))
    g.span("steel", (-.010, -.022, pz-z), (.010, -.010, 0))
    g.lathe("yellow", (0, 0, .020), (0, 0, 1), [(0, .017), (.030, .014)], 12)
    g.lathe("rubber", (0, 0, .048), (0, 0, 1), [(0, .0185), (.006, .0205), (.104, .0205), (.112, .015)], 14)
    grip = obj("Grip", g, (CLATTER_GRIP, y, z), root)
    obj("Hand", None, (0, 0, .105), grip)


# -------------------------------------------------------------------- mounts

def control_post():
    """P1 post for one lever (jog or selector) with its hose pair to a floor duct."""
    p = Part()
    top = base_plate(p, .3, .3, ax=.11, az=.11)
    p.span("slate", (-.05, top-.001, -.05), (.05, POST_TOP-.011, .05), .006)
    p.span("slate", (-.062, POST_TOP-.012, -.062), (.062, POST_TOP, .062))
    for s in (-1, 1):
        p.prism("slate", [(s*.049, top-.001), (s*.13, top-.001), (s*.049, top+.1)], 'x', -.006, .006)
    root = obj("ControlPost", p)
    d = Part()
    duct_cover(d, -.16, -.55)
    obj("Duct", d, parent=root)
    h = Part()
    for y in (.2,):  # the hose clamps go with the hoses
        for s in (-1, 1):
            h.span("steel", (s*.049 if s > 0 else -.088, y-.011, -.017), (.088 if s > 0 else -.049, y+.011, .017))
    for s in (-1, 1):
        x = s*PORT_X
        path = fillet([(x, POST_MOUNT_Y+PORT_Y+.003, POST_FACE+PORT_Z), (x, .41, POST_FACE+PORT_Z),
                       (s*.07, .29, .0), (s*.07, .11, 0), (s*.07, .062, -.06), (s*.07, .062, -.15),
                       (s*.07, .025, -.22)], .05, 2)
        h.sweep("rubber", path, .012, 6)
    obj("Hoses", h, parent=root)
    obj("Mount_Control", None, (0, POST_MOUNT_Y, POST_FACE), root)


CONSOLE_TILT = 15.0
CONSOLE_TOP = .90
CONSOLE_SLOTS = (-.17, 0.0, .17)


def console_pedestal(name="ConsolePedestal", top=CONSOLE_TOP, riser=.05, lamps=None, slots=None, gland=None):
    """P2 console for up to three console jog levers, one lamp each. `slots`
    lists each lever's seat: a float is a place on the lid (u); ("pod", u, z, y)
    is a raked pod whose panel carries the gate plate centred at (z, y), its
    shaft POD_RAKE from vertical toward the operator; ("boss", u, v, h) is a
    boss on the lid with the gate plate centred at lid (u, v), h above it.
    `gland` (x, y, out, end): the machine has its own floor duct, so the cable
    gland sits at (x, y) on the back and the conduit drops `out` behind the
    cabinet to height `end` (the node `Conduit`), and there is no `Duct`."""
    p = Part()
    w, d = .6, .35
    slots = CONSOLE_SLOTS if slots is None else slots
    lamps = [u+.07 for u in slots] if lamps is None else lamps
    k = tan(radians(CONSOLE_TILT))
    yf = top - d/2*k
    yb = top + d/2*k
    p.span("deep_slate", (-w/2+.02, 0, -d/2+.02), (w/2-.02, .1, d/2-.06), .004)
    for sx in (-1, 1):
        for sz in (-.1, .06):
            p.span("deep_slate", (sx*(w/2-.03)-.035, 0, sz-.035), (sx*(w/2-.03)+.035, .012, sz+.035), .002)
            p.anchor(sx*(w/2-.005), .012, sz)
    p.prism("slate", [(-d/2, .099), (d/2, .099), (d/2, yf), (-d/2, yb)], 'x', -w/2, w/2, .006)
    lid = move(0, top, 0) @ rot((1, 0, 0), CONSOLE_TILT)
    mounts = []
    with p.frame(lid):
        p.span("slate", (-w/2-.01, -.004, -d/2-.012), (w/2+.01, .012, d/2+.012), .003)
        p.span("slate", (-w/2+.01, .011, -d/2), (w/2-.01, .05, -d/2+riser), .003)
        for u in lamps:
            p.lens((u, .03, -d/2+riser), (0, 0, 1), .009)
        for su in (-w/2+.02, w/2-.02):
            for sv in (-d/2+.075, d/2-.01):
                p.lathe("steel", (su, .011, sv), (0, 1, 0), [(0, .006), (.003, .006)], 6, False)
        for slot in slots:
            if isinstance(slot, tuple) and slot[0] == "boss":
                _, u, v, h = slot
                p.span("slate", (u-.054, .010, v-.058), (u+.054, h, v+.058), .003)
                mounts.append((tuple(lid @ V(u, h, v)), CONSOLE_TILT))
            elif not isinstance(slot, tuple):
                mounts.append((tuple(lid @ V(slot, .012, .02)), CONSOLE_TILT))
            else:
                mounts.append(None)
    # Raked pods: a wedge standing on the lid, its panel square to the shaft.
    s0 = top + .012/cos(radians(CONSOLE_TILT))   # the lid's top surface is y = s0 - k z
    ez, ey = -cos(radians(POD_RAKE)), sin(radians(POD_RAKE))
    for i, slot in enumerate(slots):
        if not (isinstance(slot, tuple) and slot[0] == "pod"):
            continue
        _, u, zc, yc = slot
        t0 = (s0 - k*zc - yc)/(ey + k*ez)
        front = (zc + ez*t0, yc + ey*t0 - .006)
        crest = (zc + ez*.068, yc + ey*.068)
        back = (crest[0], s0 - k*crest[0] - .006)
        p.prism("slate", [front, crest, back], 'x', u-.058, u+.058, .003)
        mounts[i] = ((u, yc, zc), POD_RAKE)
    # Side door with hinges and latch on +X.
    p.span("slate", (w/2-.001, .17, -.135), (w/2+.004, .78, .135), .002)
    for y in (.25, .7):
        p.lathe("steel", (w/2+.008, y-.03, -.14), (0, 1, 0), [(0, .009), (.06, .009)], 8)
        p.span("steel", (w/2-.001, y-.022, -.14), (w/2+.006, y+.022, -.12))
    p.span("graphite", (w/2+.003, .45, .09), (w/2+.016, .53, .112), .002)
    p.span("graphite", (w/2+.014, .485, .07), (w/2+.026, .497, .112), .002)
    # Cable gland at the base, conduit down into the floor duct.
    gx, gy = (.06, .18) if gland is None else gland[:2]
    p.hexa("steel", (gx, gy, -d/2), (0, 0, -1), .022, .016)
    p.lathe("steel", (gx, gy, -d/2-.015), (0, 0, -1), [(0, .016), (.012, .014), (.016, .01)], 10)
    if gland is None:
        p.sweep("rubber", fillet([(gx, gy, -d/2-.02), (gx, gy, -.25), (gx, .02, -.25)], .05, 5), .011, 8)
    else:
        out, end = gland[2:]
        p.sweep("rubber", fillet([(gx, gy, -d/2-.02), (gx, gy, -d/2-out), (gx, end, -d/2-out)], out-.022, 5), .011, 8)
    root = obj(name, p)
    if gland is None:
        dp = Part()
        duct_cover(dp, -d/2+.02, -.55)
        obj("Duct", dp, parent=root)
    else:
        obj("Conduit", None, (gx, gland[3], -d/2-gland[2]), root)
    for i, u in enumerate(lamps, 1):
        obj(f"Lamp_{i}", lens_part(lid @ V(u, .03, -d/2+riser), lid.to_3x3() @ V(0, 0, 1), .009), parent=root)
    for i, (at, tilt) in enumerate(mounts, 1):
        obj(f"Mount_{i}", None, at, root, rot((1, 0, 0), tilt))


POD_RAKE = 60.0


# ------------------------------------------------------------ shared fittings

def clevis_bracket(p, pin_y, gap=.05, t=.016, plate=(.16, .016, .13)):
    """Fixed clevis (T1): base plate, two cheeks, pin and bolted keeper plate.
    The base plate's underside is y = 0; the pin axis is X at pin_y."""
    pw, pt, pd = plate
    p.span("deep_slate", (-pw/2, 0, -pd/2), (pw/2, pt, pd/2), .003)
    for sx in (-1, 1):
        for sz in (-1, 1):
            p.bolt((sx*(pw/2-.018), pt, sz*(pd/2-.018)), (0, 1, 0), .01, .007)
    R = .045
    outline = [(-R, pt-.001), (R, pt-.001)] + [(R*cos(pi*k/8), pin_y + R*sin(pi*k/8)) for k in range(9)]
    for s in (-1, 1):
        x0 = gap/2 if s > 0 else -gap/2-t
        p.prism("slate", outline, 'x', x0, x0+t, .002)
    half = gap/2 + t
    p.lathe("steel", (-half-.006, pin_y, 0), (1, 0, 0), [(0, .016), (2*half+.012, .016)], 12)
    p.lathe("steel", (-half-.006, pin_y, 0), (-1, 0, 0), [(-.001, .025), (.006, .025)], 12)
    p.span("steel", (half-.001, pin_y-.045, -.016), (half+.006, pin_y+.02, .016), .001)
    p.bolt((half+.006, pin_y-.032, 0), (1, 0, 0), .007, .005)


def clevis_bracket_glb():
    p = Part()
    clevis_bracket(p, .075)
    root = obj("ClevisBracket", p)
    obj("Pin", None, (0, .075, 0), root)


CYL_L0, CYL_STROKE = .66, .25
CYL_PIN = .10       # pin above the base clevis's underside: room to swing 15 degrees down


def cylinder():
    """Hydraulic cylinder: base pin at the origin, rod toward -Z.
    BaseClevis is fixed; Barrel pivots about X; Barrel/Rod slides along -Z."""
    p = Part()
    with p.frame(move(0, -CYL_PIN, 0)):
        clevis_bracket(p, CYL_PIN)
    obj("BaseClevis", p)
    q = Part()
    q.lathe("yellow", (-.022, 0, 0), (1, 0, 0), [(0, .03), (.044, .03)], 14)
    # The head starts 0.085 from the pin so its tie-rod nuts clear the cheeks at 15 degrees down.
    h0 = -.085
    q.span("yellow", (-.022, -.024, h0-.005), (.022, .024, -.012), .003)
    q.span("yellow", (-.056, -.056, h0-.055), (.056, .056, h0), .005)
    q.lathe("yellow", (0, 0, h0-.056), (0, 0, -1), [(0, .046), (.272, .046)], 20)
    q.span("yellow", (-.056, -.056, h0-.375), (.056, .056, h0-.325), .005)
    q.hexa("steel", (0, 0, h0-.375), (0, 0, -1), .034, .015)
    q.lathe("rubber", (0, 0, h0-.389), (0, 0, -1), [(0, .026), (.006, .026)], 12)
    for sx in (-1, 1):
        for sy in (-1, 1):
            q.lathe("steel", (sx*.046, sy*.046, h0-.003), (0, 0, -1), [(0, .006), (.37, .006)], 6)
            q.hexa("steel", (sx*.046, sy*.046, h0), (0, 0, 1), .009, .008)
            q.hexa("steel", (sx*.046, sy*.046, h0-.375), (0, 0, -1), .009, .008)
    for z in (h0-.0275, h0-.35):
        q.hexa("steel", (0, .056, z), (0, 1, 0), .011, .014)
        q.lathe("steel", (-.004, .066, z), (1, 0, 0), [(0, .008), (.036, .008)], 8)
        q.hexa("steel", (.03, .066, z), (1, 0, 0), .0105, .02)
    barrel = obj("Barrel", q)
    r = Part()
    r.lathe("steel", (0, 0, .03), (0, 0, 1), [(0, .022), (.52, .022)], 14)
    r.span("yellow", (-.02, -.024, .012), (.02, .024, .055), .003)
    r.lathe("yellow", (-.022, 0, 0), (1, 0, 0), [(0, .03), (.044, .03)], 14)
    rod = obj("Rod", r, (0, 0, -CYL_L0), barrel)
    obj("RodPin", None, (0, 0, 0), rod)


THREAD_PITCH = .012


def thread_map(o):
    """Thread look on the lead screw without modelling threads (B8): a packed
    16 x 64 normal map of V-ridges, UV u along the axis at one pitch per tile."""
    img = bpy.data.images.new("Thread", width=64, height=4)
    img.colorspace_settings.name = 'Non-Color'   # before the pixels: changing it reloads the image
    px = []
    for j in range(4):
        for i in range(64):
            u = i/64
            slope = 1.6 if u < .5 else -1.6       # flank of a V thread
            n = Vector((-slope, 0, 1)).normalized()
            px += [n.x*.5+.5, n.y*.5+.5, n.z*.5+.5, 1]
    img.pixels[:] = px
    img.update()
    img.file_format = 'PNG'
    img.pack()
    mat = MATS["steel_thread"]
    nt = mat.node_tree
    tex = nt.nodes.new("ShaderNodeTexImage")
    tex.image = img
    nm = nt.nodes.new("ShaderNodeNormalMap")
    nm.inputs["Strength"].default_value = .8
    nt.links.new(tex.outputs["Color"], nm.inputs["Color"])
    nt.links.new(nm.outputs["Normal"], nt.nodes["Principled BSDF"].inputs["Normal"])
    me = o.data
    uv = me.uv_layers.new(name="UVMap")
    for loop in me.loops:
        co = me.vertices[loop.vertex_index].co
        uv.data[loop.index].uv = (co.x/THREAD_PITCH, (atan2(co.z, co.y)/tau) % 1)


def lead_screw(parent=None, at=(0, 0, 0)):
    """Lead screw, bronze nut block with a yellow carriage plate, two bearing
    blocks on a slate bed. Screw along X at y = 0.075."""
    p = Part()
    ya = .075
    p.span("slate", (-.43, 0, -.08), (.43, .02, .08), .004)
    for x in (-.38, .38):
        p.span("deep_slate", (x-.03, .019, -.07), (x+.03, .035, .07), .002)
        p.prism("deep_slate", [(-.05, .034), (.05, .034), (.05, ya), (.035, ya+.035), (-.035, ya+.035), (-.05, ya)],
                'x', x-.028, x+.028, .003)
        p.lathe("deep_slate", (x-.034, ya, 0), (1, 0, 0), [(0, .034), (.068, .034)], 14)
        for sz in (-1, 1):
            p.bolt((x, .035, sz*.058), (0, 1, 0), .009, .006)
    for x in (-.25, -.08, .08, .25):
        for sz in (-1, 1):
            p.lathe("graphite", (x, .019, sz*.06), (0, 1, 0), [(0, .007), (.002, .007)], 6, False)
    root = obj("LeadScrew", p, at, parent)
    q = Part()
    q.lathe("steel_thread", (-.44, 0, 0), (1, 0, 0), [(0, .016), (.01, .019), (.87, .019), (.88, .016)], 12)
    screw = obj("Screw", q, (0, ya, 0), root)
    thread_map(screw)
    r = Part()
    r.span("bronze", (-.04, -.035, -.035), (.04, .035, .035), .004)
    r.span("yellow", (-.07, .034, -.07), (.07, .048, .07), .003)
    for sx in (-1, 1):
        for sz in (-1, 1):
            r.bolt((sx*.05, .048, sz*.05), (0, 1, 0), .008, .006)
    obj("Nut", r, (0, ya, 0), root)
    obj("Mount_Wheel", None, (.414, ya, 0), root, rot((0, 1, 0), 90))
    return root


def lead_screw_glb():
    lead_screw()


def slewing_ring():
    """Slewing ring with an external gear on the yellow rotor, driven by a
    pinion from a motor and gearbox on the fixed ring. Axis +Z, mount face z = 0."""
    p = Part()
    n = 36
    outer = [(.47*cos(tau*k/n), .47*sin(tau*k/n)) for k in range(n)]
    inner = [(.30*cos(tau*k/n), .30*sin(tau*k/n)) for k in range(n)]
    ring_rings = [[V(x, y, 0) for x, y in outer], [V(x, y, .05) for x, y in outer],
                  [V(x, y, .05) for x, y in inner], [V(x, y, 0) for x, y in inner]]
    p.loft(ring_rings, "slate", closed=True)
    for k in range(8):
        t = tau*(k+.5)/8
        if abs(t - pi/2) < .5:
            continue
        p.bolt((.44*cos(t), .44*sin(t), .05), (0, 0, 1), .012, .008)
    # Motor bracket at the top of the fixed ring.
    for s in (-1, 1):
        p.span("slate", (min(s*.045, s*.062), .40, .049), (max(s*.045, s*.062), .52, .136), .003)
    p.span("slate", (-.075, .39, .135), (.075, .52, .235), .006)
    p.lathe("graphite", (0, .455, .234), (0, 0, 1), [(0, .055), (.17, .055), (.18, .045)], 16)
    p.span("graphite", (-.03, .505, .28), (.03, .54, .34), .004)
    root = obj("SlewingRing", p)
    q = Part()
    ro, ri = .37, .24
    rr = [[V(ro*cos(tau*k/n), ro*sin(tau*k/n), z) for k in range(n)] for z in (.05, .1)]
    ri_ = [[V(ri*cos(tau*k/n), ri*sin(tau*k/n), z) for k in range(n)] for z in (.1, .02)]
    q.loft(rr + ri_, "yellow", closed=True)
    for k in range(n):
        t = tau*k/n
        m = move(0, 0, 0) @ rot((0, 0, 1), degrees(t))
        with q.frame(m):
            q.prism("yellow", [(ro-.002, -.011), (ro+.022, -.006), (ro+.022, .006), (ro-.002, .011)], 'z', .055, .095)
    for k in range(6):
        t = tau*k/6
        q.bolt((.305*cos(t), .305*sin(t), .1), (0, 0, 1), .012, .008)
    rotor = obj("Rotor", q, (0, 0, 0), root)
    r = Part()
    r.lathe("steel", (0, 0, .045), (0, 0, 1), [(0, .028), (.06, .028)], 12)
    for k in range(12):
        with r.frame(rot((0, 0, 1), 30*k)):
            r.prism("steel", [(.026, -.006), (.039, -.004), (.039, .004), (.026, .006)], 'z', .05, .1)
    r.lathe("steel", (0, 0, .1), (0, 0, 1), [(0, .014), (.04, .014)], 8)
    obj("Pinion", r, (0, .37+.022+.034, 0), root)


# Hand controls you haul on ----------------------------------------------------
# The roll ring's angles are the model's own: 0 along +X, counter-clockwise as
# the operator sees it. In the game it is turned to face the toe end, so its
# pins stand at 120, 90 and 60 degrees there.
RING_R = .86               # the pins' circle
RING_IN, RING_OUT = .825, .895
RING_Z = (.066, .106)      # the arc, ahead of the hub's back face (z = 0)
RING_ARC = (45, 150)
RING_PINS = (60, 90, 120)
RING_TEETH = (50, 140)     # what the detent reads through a 90 degree roll


def polar(r, deg, z=0):
    return V(r*cos(radians(deg)), r*sin(radians(deg)), z)


def arc_bar(p, mat, r0, r1, z0, z1, a0, a1, n):
    """A flat bar bent round the axis: a closed loft of n sections."""
    p.loft([[polar(r, a0+(a1-a0)*k/n, z) for r, z in ((r0, z0), (r1, z0), (r1, z1), (r0, z1))]
            for k in range(n+1)], mat)


def bar_between(p, mat, a, b, w, z0, z1):
    """A flat bar `w` wide from a to b (both in the XY plane)."""
    a, b = V(a[0], a[1], 0), V(b[0], b[1], 0)
    n = (b-a).normalized().cross(V(0, 0, 1))*(w/2)
    p.loft([[V(q.x, q.y, z) for q in (a-n, b-n, b+n, a+n)] for z in (z0, z1)], mat, bevel=.003)


def roll_ring():
    """An arc of three hand pins on two spokes and a strut, bolted to the back
    face of a turning hub (z = 0, r 0.34). The pins point at the operator."""
    p = Part()
    arc_bar(p, "yellow", RING_IN, RING_OUT, *RING_Z, *RING_ARC, 21)
    # The detent's teeth, one every ten degrees along the inner edge.
    for k in range(RING_TEETH[0], RING_TEETH[1]+1, 10):
        with p.frame(rot((0, 0, 1), k)):
            p.prism("steel", [(RING_IN+.002, -.03), (RING_IN+.002, .03), (RING_IN-.014, 0)], 'z', RING_Z[0]+.006, RING_Z[1]-.006)
    # Spokes: a flange plate on the hub, a bar out to the arc, a stand-off block.
    p.prism("deep_slate", [tuple(polar(r, a)[:2]) for r, a in ((.10, 130), (.33, 104), (.335, 118), (.335, 143), (.33, 157))], 'z', -.016, 0, .002)
    for a in (110, 118, 143, 151):
        p.bolt(polar(.27, a, -.016), (0, 0, -1), .013, .009)
    for a in (115, 146):
        bar_between(p, "yellow", polar(.20, a), polar(RING_OUT-.004, a), .06, -.044, -.015)
        with p.frame(rot((0, 0, 1), a)):
            p.span("yellow", (RING_IN+.004, -.034, -.016), (RING_OUT-.004, .034, RING_Z[0]+.001), .002)
    # The strut clears the ring drive's motor (0.54 m up from the axis).
    bar_between(p, "yellow", polar(.60, 115), polar(RING_OUT-.012, 65), .045, -.040, -.019)
    with p.frame(rot((0, 0, 1), 65)):
        p.span("yellow", (RING_IN+.004, -.034, -.041), (RING_OUT-.004, .034, RING_Z[0]+.001), .002)
    root = obj("RollRing", p)
    q = Part()
    for a in RING_PINS:
        c = polar(RING_R, a, RING_Z[1])
        q.lathe("steel", c - V(0, 0, .004), (0, 0, 1), [(0, .034), (.018, .034)], 10)
        q.lathe("graphite", c + V(0, 0, .012), (0, 0, 1), [(0, .0235), (.14, .0245), (.148, .029), (.166, .025)], 10)
    pins = obj("Pins", q, parent=root)
    for i, a in enumerate(RING_PINS):
        obj(f"Hand_{i+1}", None, polar(RING_R, a, RING_Z[1]+.085), pins)


# A 60 degree piece of the roll ring, for a machine with no room for the whole
# arc: the foot rig's cradle. Its shaft comes out between the lane and the
# pit's edge, so it is .125 deep, pins and all. Tipped, one end of the arc comes
# up under the foot clamp's arm and the other down to the floor.
TIP_R = .80
TIP_IN, TIP_OUT = .772, .828
TIP_Z = (.010, .042)
TIP_ARC = (70, 135)
TIP_PINS = (74, 103, 131)


def tip_ring():
    """Three hand pins on a short arc and two spokes, keyed on the end of a
    shaft: z = 0 is the hub's back, the axis is Z and the pins point at the
    operator. The pilot lamp is on the hub's face."""
    p = Part()
    p.lathe("deep_slate", (0, 0, 0), (0, 0, 1), [(0, .062), (.004, .066), (.046, .066), (.050, .062)], 16)
    for k in range(4):
        p.bolt(polar(.046, 45+90*k, .050), (0, 0, 1), .010, .006)
    p.lens((0, 0, .050), (0, 0, 1), .0118)
    arc_bar(p, "yellow", TIP_IN, TIP_OUT, *TIP_Z, *TIP_ARC, 14)
    for a in (80, 120):
        bar_between(p, "yellow", polar(.045, a), polar(TIP_OUT-.006, a), .05, .014, .034)
    # The tie between the spokes, a third of the way in.
    bar_between(p, "yellow", polar(.52, 81), polar(.52, 119), .04, .016, .032)
    root = obj("TipRing", p)
    obj("Lamp", lens_part((0, 0, .050), (0, 0, 1), .0118), parent=root)
    q = Part()
    for a in TIP_PINS:
        c = polar(TIP_R, a, TIP_Z[1])
        q.lathe("steel", c - V(0, 0, .004), (0, 0, 1), [(0, .030), (.014, .030)], 10)
        q.lathe("graphite", c + V(0, 0, .008), (0, 0, 1), [(0, .0225), (.058, .0235), (.063, .028), (.075, .024)], 10)
    pins = obj("Pins", q, parent=root)
    for i, a in enumerate(TIP_PINS):
        obj(f"Hand_{i+1}", None, polar(TIP_R, a, TIP_Z[1]+.042), pins)


def ring_pawl():
    """The roll ring's spring detent and its lamp, on a bracket off the corner
    of the fixed head plate. The origin is on the plate's back face (z = 0),
    0.43 m out and 0.47 m up from the ring's axis; the nose points along 140
    degrees (the ring's own angles) and reads the teeth."""
    ox, oy = -.43, .47
    p = Part()
    p.prism("deep_slate", [(.07, -.07), (.07, .065), (-.07, .065), (-.10, .055), (-.215, -.01), (-.215, -.085), (-.10, -.085)], 'z', -.03, 0, .003)
    for x, y in ((.045, -.045), (.045, .04), (-.04, .04)):
        p.bolt((x, y, -.03), (0, 0, -1), .012, .008)
    d = polar(1, 140)
    at = lambda r: V(d.x*r-ox, d.y*r-oy, -.05)
    p.rod("slate", at(.69), at(.785), .021, 12)
    p.rod("steel", at(.784), at(.813), .0095, 8)
    p.lathe("graphite", at(.691), -d, [(0, .013), (.012, .013), (.018, .009)], 10)
    c, a = V(-.165, -.045, 0), V(0, 0, 1)
    p.lens(c, a, .0118)
    root = obj("RingPawl", p)
    obj("Lamp", lens_part(c, a, .0118), parent=root)


# Hand chain: links of one pitch, ten to a turn of the wheel's five pockets.
CHAIN_PITCH = .09
CHAIN_R = 10*CHAIN_PITCH/tau       # 0.143 m: the strands hang 0.286 m apart
CHAIN_OUT = .30                    # the wheel's plane ahead of its mount


def chain_wheel():
    """A hand chain's pocket wheel on its bearing arm, under a strap guard with
    an eye for each strand; the flange bolts to a vertical face (z = 0)."""
    p = Part()
    p.span("deep_slate", (-.075, -.075, 0), (.075, .075, .016), .003)
    for sx in (-1, 1):
        for sy in (-1, 1):
            p.bolt((sx*.055, sy*.055, .016), (0, 0, 1))
    p.lathe("slate", (0, 0, .015), (0, 0, 1), [(0, .056), (.03, .046), (.235, .046)], 12)
    p.prism("slate", [(.015, -.07), (.015, -.03), (.20, -.03), (.20, -.044)], 'x', -.007, .007)
    # The guard: a strap over the wheel on two arms, an eye at each end.
    z0, z1 = CHAIN_OUT-.032, CHAIN_OUT+.032
    arc_bar(p, "slate", .196, .203, z0, z1, -8, 188, 14)
    for s in (-1, 1):
        p.span("slate", (min(s*.04, s*.20), -.012, .215), (max(s*.04, s*.20), .012, .227), .002)
        p.span("slate", (min(s*.186, s*.198), -.012, .216), (max(s*.186, s*.198), .012, z0+.004))
        p.span("slate", (min(s*.168, s*.202), -.034, CHAIN_OUT-.014), (max(s*.168, s*.202), -.022, CHAIN_OUT+.014))
        p.ring_solid("steel", (s*CHAIN_R, -.038, CHAIN_OUT), (0, 1, 0), [(0, .036), (.02, .036)], .027, 8)
    root = obj("ChainWheel", p)
    q = Part()
    q.ring_solid("yellow", (0, 0, -.026), (0, 0, 1), [(0, .151), (.012, .151), (.021, .126), (.031, .126), (.040, .151), (.052, .151)], .110, 18)
    for k in range(5):
        with q.frame(rot((0, 0, 1), 72*k)):
            q.span("yellow", (.026, -.013, -.009), (.112, .013, .009))
        with q.frame(rot((0, 0, 1), 72*k+36)):
            q.span("yellow", (.120, -.012, -.022), (.146, .012, .022))
    q.lathe("steel", (0, 0, -.075), (0, 0, 1), [(0, .022), (.045, .022), (.05, .034), (.106, .032)], 10)
    obj("Wheel", q, (0, 0, CHAIN_OUT), root)


def link_loop(path):
    """A closed wire of three sides through `path`, in the XY plane."""
    p = Part()
    rings = []
    for i, (x, y) in enumerate(path):
        a, b = V(*path[i-1], 0), V(*path[(i+1) % len(path)], 0)
        t = (b-a).normalized()
        n = V(t.y, -t.x, 0)
        rings.append([V(x, y, 0) + .0086*(n*cos(tau*j/3) + V(0, 0, 1)*sin(tau*j/3)) for j in range(3)])
    p.loft(rings, "steel", smooth=True, closed=True)
    return p


def chain_link():
    """One link, upright in the XY plane, its middle at the origin; LinkFar is
    the plainer one for the run out of the hands' reach."""
    w, e, h = .021, CHAIN_PITCH/2+.0075, .026
    root = obj("Link", link_loop([(w, -h), (w, h), (0, e), (-w, h), (-w, -h), (0, -e)]))
    obj("LinkFar", link_loop([(w, -e+.008), (w, e-.008), (-w, e-.008), (-w, -e+.008)]), parent=root)


def wall_lamp():
    """The status lamp for an upright face: its plate on the face (z = 0), the
    hooded lens looking straight out of it."""
    p = Part()
    p.span("deep_slate", (-.046, -.07, 0), (.046, .07, .008), .002)
    for sy in (-1, 1):
        p.bolt((0, sy*.056, .008), (0, 0, 1), .007, .004)
    p.span("slate", (-.040, -.042, .007), (.040, .042, .045), .004)
    p.prism("slate", [(.02, .036), (.078, .036), (.078, .043), (.05, .05), (.02, .05)], 'x', -.046, .046, .002)
    c, a = V(0, -.004, .045), V(0, 0, 1)
    p.lathe("graphite", c - a*.004, a, [(0, .027), (.009, .027)], 16)
    root = obj("WallLamp", p)
    q = Part()
    q.lathe("lamp", c + a*.004, a, [(0, .020), (.007, .020), (.012, .010)], 16)
    obj("Lens", q, parent=root)


def rail_carriage():
    """Linear rail on a slate base with a carriage of two blocks and a yellow plate."""
    p = Part()
    p.span("slate", (-.5, 0, -.045), (.5, .03, .045), .004)
    p.prism("steel", [(-.0125, .029), (.0125, .029), (.0125, .038), (.009, .042), (.0125, .046),
                      (.0125, .055), (-.0125, .055), (-.0125, .046), (-.009, .042), (-.0125, .038)],
            'x', -.48, .48)
    for k in range(4):
        x = -.36 + k*.24
        p.lathe("graphite", (x, .054, 0), (0, 1, 0), [(0, .005), (.0015, .005)], 6, False)
    for s in (-1, 1):
        p.span("deep_slate", (min(s*.48, s*.5), .029, -.03), (max(s*.48, s*.5), .07, .03), .003)
        p.lathe("rubber", (s*.48, .055, 0), (-s, 0, 0), [(0, .012), (.014, .012)], 8)
        p.bolt((s*.49, .07, 0), (0, 1, 0), .006, .004)
    root = obj("RailCarriage", p)
    q = Part()
    for x in (-.09, .09):
        q.span("slate", (x-.035, -.017, -.035), (x+.035, .016, .035), .003)
        q.span("graphite", (x-.04, -.012, -.03), (x-.034, .012, .03))
        q.span("graphite", (x+.034, -.012, -.03), (x+.04, .012, .03))
    q.span("yellow", (-.15, .015, -.045), (.15, .029, .045), .003)
    for x in (-.09, .09):
        for sz in (-1, 1):
            q.bolt((x, .029, sz*.025), (0, 1, 0), .006, .004)
    car = obj("Carriage", q, (0, .055, 0), root)
    obj("Mount_Member", None, (0, .029, 0), car)


def valve_block():
    """Standalone valve block (manifold) with two port pairs, on a foot plate."""
    p = Part()
    p.span("deep_slate", (-.11, 0, -.07), (.11, .012, .07), .002)
    for sx in (-1, 1):
        for sz in (-1, 1):
            p.bolt((sx*.095, .012, sz*.055), (0, 1, 0), .008, .005)
    p.span("deep_slate", (-.08, .011, -.05), (.08, .11, .05), .004)
    for sx in (-.06, .06):
        for sz in (-.032, .032):
            p.lathe("steel", (sx, .109, sz), (0, 1, 0), [(0, .007), (.003, .007)], 6, False)
    for x in (-.05, -.016, .016, .05):
        p.hexa("steel", (x, .07, .05), (0, 0, 1), .011, .015)
        p.lathe("steel", (x, .07, .064), (0, 0, 1), [(0, .008), (.02, .008), (.022, .0105)], 8)
    p.lathe("graphite", (-.081, .06, 0), (-1, 0, 0), [(0, .022), (.04, .022), (.044, .018)], 12)
    root = obj("ValveBlock", p)
    obj("Ports", None, (0, .07, .086), root)


def status_lamp():
    """Pilot lamp under a hood (T1), on a small foot plate."""
    p = Part()
    p.span("deep_slate", (-.06, 0, -.05), (.06, .008, .05), .002)
    for sx in (-1, 1):
        p.bolt((sx*.045, .008, -.03), (0, 1, 0), .007, .004)
    p.prism("slate", [(-.04, .007), (.03, .007), (.04, .06), (.04, .085), (-.04, .085)], 'x', -.04, .04, .004)
    p.prism("slate", [(.02, .087), (.062, .087), (.062, .081), (.04, .072), (.02, .072)], 'x', -.05, .05, .002)
    for s in (-1, 1):
        p.prism("slate", [(.039, .086), (.062, .086), (.039, .045)], 'x', s*.044-.006, s*.044+.006)
    c = V(0, .047, .039)
    a = V(0, sin(radians(18)), cos(radians(18)))
    p.lathe("graphite", c - a*.004, a, [(0, .03), (.008, .03), (.01, .027)], 28)
    root = obj("StatusLamp", p)
    obj("Lens", lens_part(c + a*.006, a, .022), parent=root)


# ---------------------------------------------------------- platform fittings

RAIL_R = .024
RAIL_TOP, RAIL_MID = 1.10, .55
POST_OFF = .035     # rail post centre from the edge beam's outer face


def cuff(p, center, axis, length=.05):
    a = Vector(axis).normalized()
    p.lathe("graphite", Vector(center) - a*length/2, a, [(0, RAIL_R+.004), (length, RAIL_R+.004)], 8)


def rail_post(p, x=0.0, top=RAIL_TOP, mid=RAIL_MID, rails=(1, 0, 0)):
    """Ø48 post on a side clamp bolted to an edge beam's outer face (z = 0,
    walking surface y = 0); tees at mid and top rail."""
    z = POST_OFF
    p.span("slate", (x-.045, -.14, -.001), (x+.045, -.01, .01))
    for by, bx in ((-.03, -.033), (-.12, .033)):
        p.bolt((x+bx, by, .01), (0, 0, 1), .008, .005)
    for y in (-.05, -.10):
        p.span("slate", (x-.032, y-.012, .005), (x+.032, y+.012, z+.034))
    p.lathe("ochre", (x, -.13, z), (0, 1, 0), [(0, RAIL_R), (top+.13, RAIL_R)], 8)
    p.lathe("graphite", (x, top-.02, z), (0, 1, 0), [(0, RAIL_R+.004), (.03, RAIL_R+.004), (.04, RAIL_R*.6)], 8)
    for y in (mid, top):
        cuff(p, (x, y, z), rails, .07)


def rail_post_glb():
    p = Part()
    rail_post(p)
    root = obj("RailPost", p)
    obj("TopRail", None, (0, RAIL_TOP, POST_OFF), root)
    obj("MidRail", None, (0, RAIL_MID, POST_OFF), root)


def handrail_bay():
    """One 1.5 m R1 bay: two posts, top and mid rails, toe board."""
    p = Part()
    for x in (-.75, .75):
        rail_post(p, x)
        p.span("slate", (x-.02, .04, -.009), (x+.02, .1, POST_OFF-RAIL_R+.002), .001)
    for y in (RAIL_TOP, RAIL_MID):
        p.lathe("ochre", (-.78, y, POST_OFF), (1, 0, 0), [(0, RAIL_R), (1.56, RAIL_R)], 8)
    p.span("slate", (-.78, 0, -.008), (.78, .15, 0))
    root = obj("HandrailBay", p)
    obj("Mount_Beam", None, (0, 0, 0), root)


# Stair S1: riser 0.17, going 0.30, C200 stringers, 0.90 between webs.
RISE, GOING, STEPS = .17, .30, 6
WEB_X, WEB_T, FLANGE = .45, .008, .075
TREAD_T = .03
SLOPE = RISE/GOING
STR_TOP = .025                 # stringer top edge above the nosing line (vertical)
STR_DEPTH = .20/cos(atan(SLOPE))


def nosing_y(z):
    return RISE + SLOPE*(-z)


def stair_tread(p, x0=0, y0=0, z0=0):
    """Open grating tread with a yellow nosing, on two angle cleats; local
    origin at the nosing's top front edge, centre of width."""
    with p.frame(move(x0, y0, z0)):
        p.span("deck", (-WEB_X, -TREAD_T, -GOING), (WEB_X, 0, -.05))
        p.span("yellow", (-WEB_X, -TREAD_T, -.05), (WEB_X, .001, 0))
        for s in (-1, 1):
            xi = s*WEB_X
            p.span("slate", (min(xi, xi-s*.006), -.1, -.27), (max(xi, xi-s*.006), -TREAD_T, -.03))
            p.span("slate", (min(xi, xi-s*.06), -TREAD_T-.006, -.27), (max(xi, xi-s*.06), -TREAD_T, -.03))
            p.bolt((xi-s*.006, -.065, -.15), (-s, 0, 0), .009, .006)


def stair_tread_glb():
    p = Part()
    stair_tread(p)
    obj("StairTread", p)


def foot_plate(p, x):
    """Stringer foot plate 200 x 150 x 15 with two anchors and a cleat."""
    s = 1 if x > 0 else -1
    xc = x
    p.span("deep_slate", (xc-.08, 0, -.095), (xc+.08, .015, .115), .002)
    for dx in (-.055, .055):
        p.anchor(xc+dx, .015, .065)
    p.span("slate", (xc-s*.004-(.012 if s > 0 else 0), .014, -.06), (xc-s*.004+(0 if s > 0 else .012), .08, -.0), .001)
    p.bolt((xc-s*.016, .05, -.03), (-s, 0, 0), .008, .005)


def stringer_foot_plate_glb():
    p = Part()
    foot_plate(p, 0.0)
    obj("StringerFootPlate", p)


def stringer(p, s, z_top_end):
    """One C200 stringer: web against the treads, flanges outward."""
    top = lambda z: nosing_y(z) + STR_TOP
    band = lambda off0, off1: [(.6, top(.6)-off0), (-2.0, top(-2.0)-off0), (-2.0, top(-2.0)-off1), (.6, top(.6)-off1)]
    cuts = [(0, 1, -.015), (1, 0, -z_top_end), (0, -1, STEPS*RISE-.04), (-1, 0, .12)]

    def clipped(poly):
        for c in cuts:
            poly = clip(poly, *c)
        return poly
    web = clipped(band(0, STR_DEPTH))
    x0 = s*WEB_X
    p.prism("slate", web, 'x', min(x0, x0+s*WEB_T), max(x0, x0+s*WEB_T))
    ft = .008/cos(atan(SLOPE))
    xo = x0 + s*WEB_T
    for o0, o1 in ((0, ft), (STR_DEPTH-ft, STR_DEPTH)):
        poly = clipped(band(o0, o1))
        if len(poly) >= 3:
            p.prism("slate", poly, 'x', min(xo, xo+s*FLANGE), max(xo, xo+s*FLANGE))
    return web


def stair_rail_side(p, s):
    """R3 rail on one side: posts on brackets off the stringer web, top rail
    0.95 over the nosing line running 0.3 m past the bottom nosing with a
    downturn, mid rail at 0.50."""
    x = s*(WEB_X + WEB_T + FLANGE + .035)
    posts = [-.02, -.74, -1.42]
    for z in posts:
        yb = nosing_y(z) + STR_TOP - STR_DEPTH/2
        xw = s*(WEB_X+WEB_T)
        p.span("slate", (min(xw, x+s*.03)-.0, yb-.03, z-.035), (max(xw, x+s*.03), yb+.03, z+.035), .003)
        p.lathe("ochre", (x, yb-.02, z), (0, 1, 0), [(0, RAIL_R), (nosing_y(z)+.95-yb+.02+.01, RAIL_R)], 8)
        for h in (.50, .95):
            cuff(p, (x, nosing_y(z)+h, z), (0, SLOPE, -1), .06)
    yb0 = nosing_y(0) + .95
    path = fillet([(x, yb0-.12, .32), (x, yb0, .32), (x, yb0, 0), (x, nosing_y(-1.55)+.95, -1.55)], .08, 5)
    p.sweep("ochre", path, RAIL_R, 8)
    p.lathe("graphite", (x, yb0-.12, .32), (0, -1, 0), [(-.001, RAIL_R+.003), (.012, RAIL_R+.003)], 8)
    cuff(p, (x, nosing_y(-1.55)+.95, -1.55), (0, SLOPE, -1), .03)
    p.lathe("ochre", (x, nosing_y(posts[0])+.5, posts[0]), (0, SLOPE, -1),
            [(0, RAIL_R), ((posts[0]-posts[-1])*sqrt(1+SLOPE*SLOPE), RAIL_R)], 8)


def stair_flight():
    """Reference S1 flight: 6 risers (1.02 m) at 0.30 goings, rising toward -Z.
    Origin on the floor at the bottom nosing line, centre of width; the top
    nosing (the landing edge) is at (0, 1.02, -1.50)."""
    p = Part()
    z_top = -(STEPS-1)*GOING
    for s in (-1, 1):
        stringer(p, s, z_top)
        foot_plate(p, s*(WEB_X+WEB_T/2))
        xo = s*(WEB_X+WEB_T)
        p.span("slate", (min(xo, xo+s*.008), .84, z_top+.002), (max(xo, xo+s*.008), .96, z_top+.08), .001)
        p.span("slate", (min(xo, xo+s*.07), .84, z_top), (max(xo, xo+s*.07), .96, z_top+.008), .001)
        for y in (.87, .93):
            p.bolt((xo+s*.045, y, z_top+.008), (0, 0, 1), .008, .005)
        stair_rail_side(p, s)
    for k in range(1, STEPS):
        stair_tread(p, 0, k*RISE, -(k-1)*GOING)
    root = obj("StairFlight", p)
    obj("Mount_Landing", None, (0, STEPS*RISE, z_top), root)


def landing():
    """Landing L: 1.05 x 1.0 deck at 1.02 m on four SHS 100 posts; front
    (stair) edge at z = 0 with a yellow nosing, R1 rails on the other sides."""
    p = Part()
    top, w, d = STEPS*RISE, .525, 1.0
    beam_bot = top - .04 - .15
    p.span("deck", (-w, top-.04, -d), (w, top, -.05), .002)
    p.span("yellow", (-w, top-.04, -.05), (w, top+.001, 0), .002)

    def channel(axis, lo, hi, web_at, flange_dir):
        # C150: web plane at web_at on the cross axis, flanges toward flange_dir.
        if axis == 'x':
            z0, z1 = sorted((web_at, web_at+flange_dir*.008))
            p.span("slate", (lo, beam_bot, z0), (hi, top-.04, z1))
            z2 = web_at + flange_dir*.075
            for y0, y1 in ((beam_bot, beam_bot+.009), (top-.049, top-.04)):
                p.span("slate", (lo, y0, min(web_at, z2)), (hi, y1, max(web_at, z2)))
        else:
            x0, x1 = sorted((web_at, web_at+flange_dir*.008))
            p.span("slate", (x0, beam_bot, lo), (x1, top-.04, hi))
            x2 = web_at + flange_dir*.075
            for y0, y1 in ((beam_bot, beam_bot+.009), (top-.049, top-.04)):
                p.span("slate", (min(web_at, x2), y0, lo), (max(web_at, x2), y1, hi))
    channel('x', -w-.008, w+.008, 0, -1)
    channel('x', -w-.008, w+.008, -d, 1)
    for s in (-1, 1):
        channel('z', -d+.008, -.008, s*(w+.008), -s)
    for x in (-.45, .45):
        for z in (-.07, -.93):
            p.span("slate", (x-.05, .039, z-.05), (x+.05, beam_bot-.011, z+.05), .006)
            p.span("slate", (x-.06, beam_bot-.012, z-.06), (x+.06, beam_bot+.001, z+.06), .002)
            base_plate(p, .3, .3, at=(x, z), ax=.11, az=.11)
    # Rails on the open sides: posts on the side beams, corner posts on brackets.
    for s in (-1, 1):
        xb = s*(w+.008)
        for z, corner in ((-.05, False), (-1.04, True)):
            with p.frame(move(xb, top, z) @ rot((0, 1, 0), 90*s)):
                rail_post(p, 0, rails=(1, 0, 0))
            p.span("slate", (min(xb, xb+s*.013), top+.05, z-.02), (max(xb, xb+s*.013), top+.1, z+.02), .001)
            if corner:
                p.span("slate", (min(xb, xb+s*.07), top-.18, -1.07), (max(xb, xb+s*.07), top-.06, -.95), .002)
        xp = s*(w+.008+POST_OFF)
        for y in (RAIL_TOP, RAIL_MID):
            path = fillet([(xp, top+y, -.03), (xp, top+y, -1.04), (0, top+y, -1.04)], .08, 4)
            p.sweep("ochre", path, RAIL_R, 8)
        p.span("slate", (min(xb, xb-s*.008), top-.04, -d), (max(xb, xb-s*.008), top+.15, -.05))
    p.span("slate", (-w-.008, top-.04, -d-.008), (w+.008, top+.15, -d))
    root = obj("Landing", p)
    obj("Mount_Stair", None, (0, top, 0), root)


# ------------------------------------------------------------------ registry

PARTS = [
    ("grab_handle", grab_handle),
    ("t_bar", t_bar),
    ("lock_pin", lock_pin_glb),
    ("brace_slide", brace_slide),
    ("jog_lever", jog_lever),
    ("jog_lever_console", jog_lever_console),
    ("jog_lever_side", jog_lever_side),
    ("jog_lever_top", jog_lever_top),
    ("selector_table", selector_table),
    ("selector_3way", selector_3way),
    ("hand_wheel", hand_wheel_glb),
    ("toggle_clamp", toggle_push),
    ("toggle_clamp_hold", toggle_hold),
    ("palm_button", palm_button),
    ("lift_buttons", lift_buttons),
    ("ride_bar", ride_bar),
    ("throw_handle", throw_handle),
    ("swing_ram", swing_ram),
    ("clatter_bar", clatter_bar),
    ("ram_davit", ram_davit),
    ("control_post", control_post),
    ("console_pedestal", console_pedestal),
    ("cylinder", cylinder),
    ("clevis_bracket", clevis_bracket_glb),
    ("lead_screw", lead_screw_glb),
    ("slewing_ring", slewing_ring),
    ("rail_carriage", rail_carriage),
    ("valve_block", valve_block),
    ("status_lamp", status_lamp),
    ("wall_lamp", wall_lamp),
    ("roll_ring", roll_ring),
    ("ring_pawl", ring_pawl),
    ("tip_ring", tip_ring),
    ("chain_wheel", chain_wheel),
    ("chain_link", chain_link),
    ("rail_post", rail_post_glb),
    ("handrail_bay", handrail_bay),
    ("stair_tread", stair_tread_glb),
    ("stringer_foot_plate", stringer_foot_plate_glb),
    ("stair_flight", stair_flight),
    ("landing", landing),
]


def export(name):
    OUT.mkdir(exist_ok=True)
    bpy.ops.export_scene.gltf(filepath=str(OUT/f"{name}.glb"), export_format='GLB', export_yup=True,
                              export_animations=False, export_cameras=False, export_lights=False,
                              export_extras=False)


def triangles():
    total = 0
    for o in bpy.context.scene.objects:
        if o.type == 'MESH':
            o.data.calc_loop_triangles()
            total += len(o.data.loop_triangles)
    return total


def kinematics_tables():
    rows = ["Push toggle (toggle_clamp): handle psi -> plunger z offset from closed (m), link angle (deg)"]
    C0, B0, c0 = push_kinematics(0)
    for psi in range(0, 111, 10):
        C, B, _ = push_kinematics(psi)
        link = degrees(atan2(B[1]-C[1], B[0]-C[0]) - atan2(B0[1]-C0[1], B0[0]-C0[0]))
        rows.append(f"  psi {psi:3d}: plunger dz {B[0]-B0[0]:+.4f}, link rot.x {-link:+.2f}")
    rows.append("Hold toggle (toggle_clamp_hold): handle psi -> arm rot.x (deg), link rot.x (deg)")
    hold_kinematics(0)
    _, B0h, _, _, _ = hold_kinematics(0)
    C0h = hold_kinematics(0)[0]
    for psi in range(0, 111, 10):
        C, B, arm, l, _ = hold_kinematics(psi)
        link = degrees(atan2(B[1]-C[1], B[0]-C[0]) - atan2(B0h[1]-C0h[1], B0h[0]-C0h[0]))
        rows.append(f"  psi {psi:3d}: arm rot.x {arm:+.2f}, link rot.x {-link:+.2f}")
    return rows


def main():
    argv = sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else []
    for name, build in PARTS:
        if argv and name not in argv:
            continue
        reset()
        build()
        bpy.context.view_layer.update()
        tris = triangles()
        export(name)
        print(f"BUILT {name:22s} {tris:6d} tris")
    for row in kinematics_tables():
        print(row)


if __name__ == "__main__":
    main()
