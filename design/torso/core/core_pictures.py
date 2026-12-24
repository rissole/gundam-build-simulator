#!/usr/bin/env python3
"""Draws the power core direction pictures from core_checks.py's sizes. Run: python3 design/torso/core/core_pictures.py"""
import math, os
import core_checks as K
HERE = os.path.dirname(os.path.abspath(__file__))
AX, AY = K.AX, K.AY
SHELL, METAL, COPPER, GLOW, LEAD, RIG, MOVE, PAD = "#ece6d8", "#8d969e", "#cf8a4e", "#ffc861", "#3b3f45", "#7d8f9d", "#f2b705", "#2b2e33"
INK, RED, BG, WEB = "#22262b", "#c43c2a", "#f8f6f1", "#b98a05"
STEEL, GLASS = "#c3c9ce", "#8a6a3a"

def trail(q):
    """A short relative SVG path, a tenth of a unit fine."""
    q = [(round(10*x), round(10*y)) for x, y in q]; n = lambda k: ("%g" % (k/10)).replace("0.", ".") if abs(k) < 10 else "%g" % (k/10)
    return "M%s %sl" % (n(q[0][0]), n(q[0][1]))+" ".join(n(b[i]-a[i]) for a, b in zip(q, q[1:]) for i in (0, 1))

class View:
    """Orthographic camera on the open (east) side, turned towards the flange end; painter's order."""
    def __init__(s, cx, cy, scale, at=(AX, AY, 13.3), az=38, el=24, arc=9, step=.2):
        s.arc, s.step = arc, step
        a, e = math.radians(az), math.radians(el)
        s.f = (math.cos(e)*math.cos(a), math.sin(e), math.cos(e)*math.sin(a))      # towards the camera
        s.r = (math.sin(a), 0, -math.cos(a)); f, r = s.f, s.r
        s.u = (f[1]*r[2]-f[2]*r[1], f[2]*r[0]-f[0]*r[2], f[0]*r[1]-f[1]*r[0])
        s.cx, s.cy, s.k, s.at, s.items = cx, cy, scale, at, []
    def p(s, q):
        d = [q[i]-s.at[i] for i in range(3)]
        return s.cx+s.k*sum(a*b for a, b in zip(d, s.r)), s.cy-s.k*sum(a*b for a, b in zip(d, s.u))
    def depth(s, q): return sum(a*b for a, b in zip(q, s.f))
    def face(s, pts, colour, glow=False):
        a, b, c = pts[0], pts[1], pts[2]; u = [b[i]-a[i] for i in range(3)]; v = [c[i]-a[i] for i in range(3)]
        n = (u[1]*v[2]-u[2]*v[1], u[2]*v[0]-u[0]*v[2], u[0]*v[1]-u[1]*v[0]); l = math.sqrt(sum(k*k for k in n)) or 1
        if sum(a*b for a, b in zip(n, s.f)) <= 0: return
        lit = 1 if glow else .62+.38*max(0, (n[0]*.45+n[1]*.8+n[2]*.4)/l)
        rgb = "#%02x%02x%02x" % tuple(min(255, int(int(colour[i:i+2], 16)*lit)) for i in (1, 3, 5))
        s.items.append((sum(s.depth(q) for q in pts)/len(pts), 'fill="%s"' % rgb, trail([s.p(q) for q in pts])))
    def edge(s, pts, w=1.1, colour="#4a4d50"):
        for a, b in zip(pts, pts[1:]): s.items.append((max(s.depth(a), s.depth(b))+.012, 'stroke="%s"' % colour, trail([s.p(a), s.p(b)])))
    def ring(s, r0, r1, z0, z1, colour, a0=0, a1=360, d=(0, 0, 0), glow=False, lines=True):
        n = max(2, round((a1-a0)/s.arc)); m = max(1, round((z1-z0)/s.step)); full = a1-a0 >= 360
        q = lambda r, a, z: (AX+d[0]+r*math.cos(math.radians(a)), AY+d[1]+r*math.sin(math.radians(a)), z+d[2])
        A = [a0+(a1-a0)*i/n for i in range(n+1)]; Z = [z0+(z1-z0)*i/m for i in range(m+1)]
        for a, b in zip(A, A[1:]):
            for z, y in zip(Z, Z[1:]):
                s.face([q(r1, a, z), q(r1, b, z), q(r1, b, y), q(r1, a, y)], colour, glow)
                if r0: s.face([q(r0, b, z), q(r0, a, z), q(r0, a, y), q(r0, b, y)], colour, glow)
            s.face([q(r0, a, z1), q(r1, a, z1), q(r1, b, z1), q(r0, b, z1)][0 if r0 else 1:] if r0 else [q(0, a, z1), q(r1, a, z1), q(r1, b, z1)], colour, glow)
            s.face([q(r0, b, z0), q(r1, b, z0), q(r1, a, z0), q(r0, a, z0)] if r0 else [q(0, b, z0), q(r1, b, z0), q(r1, a, z0)], colour, glow)
        for r in (r0, r1) if lines else ():
            if r:
                for z in (z0, z1): s.edge([q(r, a, z) for a in A])
        if not full:
            for a, flip in ((a0, 0), (a1, 1)):
                for z, y in zip(Z, Z[1:]):
                    f = [q(r0, a, z), q(r1, a, z), q(r1, a, y), q(r0, a, y)]; s.face(f[::-1] if flip else f, colour, glow)
                for r in (r0, r1) if lines else (): s.edge([q(r, a, z) for z in Z])
    def box(s, c, h, colour, roll=0):
        co, si = math.cos(roll), math.sin(roll); m = [max(1, round(v/s.step*1.2)) for v in h]
        w = lambda x, y, z: (c[0]+co*x*h[0]-si*y*h[1], c[1]+si*x*h[0]+co*y*h[1], c[2]+z*h[2])
        for ax in range(3):
            i, j = [k for k in range(3) if k != ax]
            for sg in (-1, 1):
                for a in range(m[i]):
                    for b in range(m[j]):
                        f = []
                        for u, v in ((a, b), (a+1, b), (a+1, b+1), (a, b+1)):
                            t = [0, 0, 0]; t[ax], t[i], t[j] = sg, -1+2*u/m[i], -1+2*v/m[j]; f.append(w(*t))
                        s.face(f if (sg > 0) == (ax != 1) else f[::-1], colour)
    def svg(s):
        o, last = [], None
        for _, look, d in sorted(s.items, key=lambda t: t[0]):                                               # neighbours in one colour share a path
            o.append((d if last == look else ('"/>' if last else "")+"<path %s d=\"%s" % (look, d))+("z" if look[0] == "f" else "")); last = look
        return '<g shape-rendering="crispEdges">'+"".join(o)+'"/></g>'

B, T, L = K.BOTTOM, K.SEAM_TOP, K.SEAM_LOW
def bottom(v, d=(0, 0, 0)):
    v.ring(K.RI, K.R, K.Z0, K.Z1, SHELL, 270-B, 270+B, d); v.ring(.0, K.LIP, K.Z0, K.Z0+.03, SHELL, 150, 390, d); v.ring(0, .09, 12.35, K.Z0, METAL, d=d); v.ring(K.LIP, K.RI, K.Z1-.03, K.Z1, SHELL, 270-B, 270+B, d)
    for z in K.COILS: v.ring(K.LIP, K.RI, z-.07, z+.07, SHELL, 232, 308, d)
    for a, w in ((225, 2.6), (315, 3.9)): v.ring(K.R, .447, K.Z0, K.Z1, METAL, a-w, a+w, d, lines=False)
def panel(v, a0, a1, d=(0, 0, 0)): v.ring(K.RI, K.R, K.Z0, K.Z1, SHELL, a0, a1, d); [v.ring(K.LIP, K.RI, z, z+.03, SHELL, a0, a1, d) for z in (K.Z0, K.Z1-.03)]
def quarters(v, d=(0, 0, 0), apart=0, bolts=True):
    """The rear ring: a floor with the heart's bore and a wall round the door's well, with hinge pockets and bolt sockets cut in it."""
    P, S = [math.degrees(math.asin(k/.435)) for k in K.BARREL[:2]], (21.4, 23.6); plain = v.arc > 12
    for a in (0, 90, 180, 270):
        c, n = math.cos(math.radians(a)), math.sin(math.radians(a)); o = (d[0]+apart*c, d[1]+apart*n, d[2])
        v.ring(K.BORE, K.WELL, K.Z1, K.SEAT, METAL, a-45, a+45, o)
        if plain: v.ring(K.WELL, .42, K.Z1, K.Z2, METAL, a-45, a+45, o, lines=False); v.ring(.42, K.RF, K.Z1, K.Z2, METAL, a-38, a+38, o, lines=False)
        for s in () if plain else (-1, 1):
            cut = lambda r0, r1, b0, b1, top: v.ring(r0, r1, K.Z1, top, METAL, *sorted((a+s*b0, a+s*b1)), o, lines=False)
            cut(K.WELL, K.RF, P[0], P[1], K.HZ-K.BARREL[2]-.003); cut(K.WELL, K.RF, P[1], S[0], K.Z2)
            cut(K.WELL, K.TIP, *S, K.LZ-K.LR); cut(K.TIP, K.RF, *S, K.Z2); cut(K.WELL, K.RF, S[1], 38, K.Z2); cut(K.WELL, .42, 38, 45, K.Z2)
            v.ring(K.WELL-.002, K.WELL, K.LZ-K.LR, K.LZ+K.LR, PAD, a+s*22.5-2.6, a+s*22.5+2.6, o, lines=False)     # the mouth of a bolt's socket
        if not plain: v.ring(K.WELL, K.RF, K.Z1, K.Z2, METAL, a-P[0], a+P[0], o, lines=False)
        arc = lambda r, b0, b1, z: [(AX+o[0]+r*math.cos(math.radians(b0+(b1-b0)*i/20)), AY+o[1]+r*math.sin(math.radians(b0+(b1-b0)*i/20)), z+o[2]) for i in range(21)]
        for z in (K.Z1, K.Z2):
            for r, b0, b1 in ((K.RF, -38, 38), (.42, -45, -38), (.42, 38, 45), (K.WELL, -45, 45)): v.edge(arc(r, a+b0, a+b1, z))
        if bolts: v.ring(0, .02, K.Z2, K.Z2+.006, PAD, d=(o[0]+.445*c, o[1]+.445*n, o[2]))
def coil(v, z, d=(0, 0, 0)): v.ring(*K.COIL[:2], z-.06, z+.06, COPPER, d=d)
def leads(v, d=(0, 0, 0)):
    for z in K.COILS: v.ring(.30, .36, z-.25 if z > 12.95 else K.Z0+.05, z+.02, LEAD, 41, 49, d)
def heart(v, back=K.HEART_IN, d=(0, 0, 0), apart=0):
    """Contact end, cell, hollow back end with the glass at the bottom of its dish and a grab bar across it."""
    z = back-K.HEART[1]; R, r = K.HEART[0], K.DISH[0]; e = (d[0], d[1], d[2]+apart)
    v.ring(0, R, z, z+.24, METAL, d=(d[0], d[1], d[2]-apart)); v.ring(0, .175, z+.24, z+1.02, GLOW, d=d, glow=True)
    v.ring(r, R, z+1.02, back, METAL, d=e); v.ring(0, r, back-K.DISH[1]-.01, back-K.DISH[1], GLOW, d=e, glow=True); v.box((AX+e[0], AY+e[1], back-.02+e[2]), (r, .013, .013), MOVE)
def rod(v, a, b, r, colour, n=10):
    """A round bar from a to b."""
    n = n if v.arc < 12 else 6
    d = [q-p for p, q in zip(a, b)]; m = math.sqrt(sum(k*k for k in d)); d = [k/m for k in d]; h = (0, 1, 0) if abs(d[1]) < .9 else (1, 0, 0)
    e = (d[1]*h[2]-d[2]*h[1], d[2]*h[0]-d[0]*h[2], d[0]*h[1]-d[1]*h[0]); m = math.sqrt(sum(k*k for k in e)); e = [k/m for k in e]
    g = (d[1]*e[2]-d[2]*e[1], d[2]*e[0]-d[0]*e[2], d[0]*e[1]-d[1]*e[0])
    P = [[tuple(o[i]+r*(math.cos(t)*e[i]+math.sin(t)*g[i]) for i in range(3)) for t in (2*math.pi*k/n for k in range(n+1))] for o in (a, b)]
    for i in range(n): v.face([P[0][i], P[0][i+1], P[1][i+1], P[1][i]], colour)
    v.face(P[1][:-1], colour); v.face(P[0][:-1][::-1], colour); v.edge(P[0]); v.edge(P[1])
def slot():
    """One slot of the cam disc: degrees along it and radius, for a bolt whose pin starts at 0."""
    return [(u, K.CAM[1]-K.bolt(K.UP-K.SHUT-u)) for u in [7.5*i for i in range(16)]]
def door(v, deg=0, lever=K.UP, home=False, d=(0, 0, 0), glow=None):
    """The pressure door, `deg` open, its lever at an angle, its latch bolts home or back."""
    F, E = v.face, v.edge; put = lambda q: tuple(a+b for a, b in zip(K.swing(q, deg), d))
    v.face = lambda pts, colour, lit=False: F([put(q) for q in pts], colour, lit)
    v.edge = lambda pts, *k: E([put(q) for q in pts], *k)
    at = lambda r, a, z: (AX+r*math.cos(math.radians(a)), AY+r*math.sin(math.radians(a)), z); box = getattr(v, "cube", v.box); block = lambda r, a, z, h, c: box(at(r, a, z), h, c, math.radians(a))
    n = math.degrees(math.asin(K.NOTCH[1]/.37)); v.ring(0, K.NOTCH[0], K.SEAT, K.PAN, METAL); v.ring(K.NOTCH[0], K.DOOR, K.SEAT, K.PAN, METAL, n, 360-n, lines=False); v.ring(.24, .27, K.SEAT-.006, K.SEAT, PAD); v.ring(*K.BUFFER[:2], K.SEAT-K.BUFFER[2], K.SEAT, PAD)     # plate, its seal and the ring that presses the heart
    for k in range(8):
        a = K.LATCH[k]
        for a0, a1 in ((a+3.2, a+41.8),) if k < 7 else ((a+3.2, 360-n), (360+n, a+41.8)): v.ring(K.RIM, K.DOOR, K.PAN, K.Z2, METAL, a0, a1)
        for z in (K.SEAT-.003, K.PAN): v.ring(*K.PORT[:2], z, z+.003, glow or GLASS, a+22.5-K.PORT[2], a+22.5+K.PORT[2], glow=bool(glow))
        back = 0 if home else K.bolt(K.UP-K.SHUT); tip, inner, pin = K.TIP-back, K.BODY_IN-back, K.CAM[1]-back
        rod(v, at(inner, a, K.LZ), at(tip, a, K.LZ), K.LR, STEEL); block((inner+pin)/2, a, K.PAN+.008, ((inner-pin)/2+.006, K.TANG/2, .006), STEEL); rod(v, at(pin, a, 14.094), at(pin, a, 14.114), .004, STEEL, 6); block(.31, a, K.LZ+.002, (.022, .032, .022), LEAD)
    v.ring(0, K.CAM[2], 14.096, 14.110, METAL)                                                                # the cam disc and its eight slots, which turn with the lever
    for k in K.LATCH if v.arc < 12 else ():
        q = [at(r+w, k+u-(K.UP-lever), 14.1106) for w in (-K.WIDE/2, K.WIDE/2) for u, r in slot()]; m = len(q)//2
        for i in range(m-1): v.face([q[i], q[m+i], q[m+i+1], q[i+1]], PAD)
    c, n_ = math.cos(math.radians(lever)), math.sin(math.radians(lever)); on = lambda u, w, z: (AX+u*c-w*n_, AY+u*n_+w*c, z); z0, z1 = K.LEVER[2:]; g = K.GRIP
    slab = lambda q, a, b, col: (v.face([on(u, w, b) for u, w in q], col), v.face([on(u, w, a) for u, w in q[::-1]], col), [v.face([on(*q[i-1], a), on(*q[i], a), on(*q[i], b), on(*q[i-1], b)], col) for i in range(len(q))])
    wide = lambda u, less=0: K.arm(u)-less; slab([(0, -wide(0)), (.262, -wide(.249)), (.262, wide(.249)), (0, wide(0))], z0, z1, MOVE)          # the forged arm, its back hollowed like a girder's
    v.face([on(u, w, z1+.0008) for u, w in ((.092, -wide(.09, .016)), (.225, -wide(.225, .016)), (.225, wide(.225, .016)), (.092, wide(.09, .016)))], WEB)
    rod(v, on(.255, 0, g[2]), on(.393, 0, g[2]), g[1], MOVE, 14); rod(v, on(.393, 0, g[2]), on(K.LEVER[0], 0, g[2]), g[1]+.004, MOVE, 14)
    for u in (.285, .305, .325, .345, .365): rod(v, on(u, 0, g[2]), on(u+.007, 0, g[2]), g[1]+.0015, WEB, 14)
    rod(v, at(0, 0, 14.118), at(0, 0, z1+.014), K.BOSS, LEAD, 24); rod(v, at(0, 0, z1+.014), at(0, 0, K.BACK), .044, STEEL, 6)          # its big boss and the nut that holds it
    rod(v, (AX+K.GRAB[0], AY-K.NOTCH[1], K.GRAB[1]), (AX+K.GRAB[0], AY+K.NOTCH[1], K.GRAB[1]), .014, MOVE, 8)     # grab bar in the free edge
    for s in (-1, 1):
        y = sorted(AY+s*k for k in K.BARREL[:2]); rod(v, (K.HX, y[0], K.HZ), (K.HX, y[1], K.HZ), K.BARREL[2], STEEL, 12); box(((K.HX+AX-.33)/2, sum(y)/2, K.Z2), ((AX-.33-K.HX)/2, .03, .012), METAL)
    del v.face, v.edge
def pads(v, d=(0, 0, 0)):
    for a in (T, 180-T): v.ring(K.R, .455, 12.75, 12.95, PAD, a-7.5, a+7.5, d)
def yoke(v):
    """The crane's yoke, its magnet and its line."""
    f0, f1, a0, a1, z0, z1, z2, r0, r1 = K.YOKE; h, s, z3 = K.MAGNET
    for b0, b1 in ((a0, a1), (180-a1, 180-a0)): v.ring(f0, f1, z0, z1, MOVE, b0, b1); v.ring(f0, r0, z1, z2, MOVE, b0, b1, lines=False)
    v.ring(r0, r1, z1, z2, MOVE, a0, 180-a0); v.box((AX, AY+h, (z2+z3)/2), (s, s, (z3-z2)/2), LEAD); rod(v, (AX, AY+h+s, (z2+z3)/2), (AX, AY+1.25, (z2+z3)/2), .012, INK, 6)
def rig(v, jaws, core_only=False):
    for i, c, h, a in K.rig(jaws):
        if core_only and "jaw" not in i: continue
        v.box(c, h, MOVE if "jaw" in i else PAD if "pad" in i else RIG, a)

def text(x, y, t, size=17, anchor="start", colour=INK, bold=False): return '<text x="%.0f" y="%.0f" font-size="%d" text-anchor="%s" fill="%s"%s>%s</text>' % (x, y, size, anchor, colour, ' font-weight="700"' if bold else "", t)
def arrow(a, b, colour=RED, w=5):
    t = math.atan2(b[1]-a[1], b[0]-a[0]); q = lambda k: "%.1f %.1f" % (b[0]-18*math.cos(t+k), b[1]-18*math.sin(t+k))
    return '<path d="M%.1f %.1fL%.1f %.1f" stroke="%s" stroke-width="%d"/><path d="M%.1f %.1fL%sL%sZ" fill="%s"/>' % (*a, b[0]-12*math.cos(t), b[1]-12*math.sin(t), colour, w, *b, q(.45), q(-.45), colour)
def person(v, x, z, hand=None):
    f, h = v.p((x, 0, z)), v.p((x, 1.75, z)); k = (f[1]-h[1])/1.75; o = '<g fill="#39566e" stroke="#39566e" stroke-linecap="round"><circle cx="%.1f" cy="%.1f" r="%.1f"/>' % (h[0], h[1]+.12*k, .11*k)
    o += '<path d="M%.1f %.1fV%.1f" stroke-width="%.1f"/><path d="M%.1f %.1fL%.1f %.1fM%.1f %.1fL%.1f %.1f" stroke-width="%.1f"/>' % (h[0], h[1]+.42*k, h[1]+.80*k, .30*k, h[0]-.05*k, f[1]-.8*k, f[0]-.09*k, f[1], h[0]+.05*k, f[1]-.8*k, f[0]+.09*k, f[1], .12*k)
    if hand: o += '<path d="M%.1f %.1fL%.1f %.1f" stroke-width="%.1f"/>' % (h[0], h[1]+.38*k, *v.p(hand), .09*k)
    return o+"</g>"
def save(name, w, h, body):
    with open(os.path.join(HERE, name), "w") as f: f.write('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 %d %d" font-family="Helvetica, Arial, sans-serif" fill="none"><rect width="%d" height="%d" fill="%s"/>%s</svg>\n' % (w, h, w, h, BG, body))
def label(v, at, x, y, name, does, anchor="start"):
    a = v.p(at); return '<path d="M%.1f %.1fL%.1f %.1f" stroke="%s" stroke-width="1.3"/><circle cx="%.1f" cy="%.1f" r="3.5" fill="%s"/>' % (*a, x+(-8 if anchor == "start" else 8), y-4, INK, *a, INK)+text(x, y, name, 19, anchor, bold=True)+text(x, y+21, does, 16, anchor, "#50565d")

def apart():
    v = View(660, 470, 205, el=22)
    bottom(v, (0, -.35, 0)); panel(v, 180-T, 180-L, (-1.15, .30, 0)); panel(v, T, 180-T, (0, 1.05, 0)); panel(v, L, T, (1.35, -.65, 0))
    for z in K.COILS: coil(v, z, (0, .28, 0))
    leads(v, (.16, .42, 0)); quarters(v, (0, -.05, .45), .09); heart(v, 15.75, (0, -.05, .55), .16); pads(v, (0, 1.22, 0)); v.ring(.0, K.LIP, K.Z0, K.Z0+.03, SHELL, 30, 150, (0, .05, -.42))
    door(v, 0, K.SHUT, True, (0, -.05, 3.05))
    o = v.svg()
    o += label(v, (AX, AY+1.05+.42, 13.7), 640, 44, "Lid", "same part as the two side panels", "end")
    o += label(v, (AX+.30, AY+1.22+.31, 12.85), 1010, 70, "Front lifting pads ×2", "lock the lid; the crane holds here")
    o += label(v, (AX-1.15-.36, AY+.30+.2, 13.85), 300, 185, "Far panel", "goes on first, as the back wall", "end")
    o += label(v, (AX+.2, AY+.28+.22, 12.85), 1010, 230, "Coils ×4", "hold the heart in the middle")
    o += label(v, (AX+.16+.24, AY+.42+.24, 12.75), 1010, 310, "Leads ×4", "carry its power to the nose")
    o += label(v, (AX, AY+.05+.2, 12.03), 1010, 390, "Nose cover", "closes over the leads")
    o += label(v, (AX, AY-.35, 12.36), 1010, 470, "Bottom shell", "rails underneath, nose plug in front")
    o += label(v, (AX+1.35+.42, AY-.65, 12.9), 1000, 775, "Near panel", "closes your side")
    o += label(v, (AX+.3, AY-.05-.3, 14.60), 720, 790, "Rear ring, four quarters", "a deep well for the door", "end")
    o += label(v, (AX+.1, AY-.05-.16, 15.6), 330, 690, "Heart", "makes the power")
    o += label(v, (AX+.2, AY-.05-.36, 17.2), 35, 800, "Pressure door", "one lever, eight bolts", "end")
    save("core-apart.svg", 1430, 840, '<g transform="translate(130)">'+o+"</g>")

def build():
    cards = o = ""; R, W = 14.62, 14.20
    names = ["1–2  Bottom shell, far panel, rear ring", "3  Hang the door", "5  Coils and leads", "6  Push the heart in", "7  Swing the door shut", "8  Throw the lever", "10–11  Lid on, clamps over", "12  Press it home", "13–16  Pads on, clamps aside, crane on"]
    for i, name in enumerate(names):
        cx, cy = 225+i%3*430, 210+i//3*375; behind = i in (3, 4, 5)
        v = View(cx-(0 if i == 3 else 20 if behind else 45 if i in (6, 7) else 25), cy+(12 if behind else -14), 112 if behind else 100, at=(AX, AY, 13.9) if behind else (AX, AY, 13.3), az=66 if behind else 40, el=20 if behind else 24, arc=18, step=.4); top = ""
        rig(v, {6: "up", 7: "down"}.get(i, "aside")); bottom(v); panel(v, 180-T, 180-L); quarters(v)
        if i: door(v, {4: 55}.get(i, K.OPEN if i < 5 else 0), K.UP if i < 5 else K.SHUT, i > 4)
        if i > 1: v.ring(0, K.LIP, K.Z0, K.Z0+.03, SHELL, 30, 150); leads(v); [coil(v, z) for z in K.COILS]
        if i > 2: heart(v, K.HEART_IN+.50 if i == 3 else K.HEART_IN)
        if i > 5: panel(v, L, T); v.ring(K.RI, K.R, K.Z0, K.Z1, SHELL, T, 180-T, (0, K.PROUD if i == 6 else 0, 0))
        curve = lambda q: '<path d="M%s" stroke="%s" stroke-width="5"/>' % ("L".join("%.1f %.1f" % k for k in q[:-1]), RED)+arrow(q[-3], q[-1])
        if i == 1: top = arrow(v.p((AX-.55, 2.25, 15.0)), v.p((AX-.55, 1.80, 14.75)))
        if i == 3: top = person(v, 3.95, 15.6, (AX+.1, AY, K.HEART_IN+.48))+arrow(v.p((AX+.62, .75, 15.0)), v.p((AX+.62, .75, 14.2)))
        if i == 4: top = curve([v.p(K.swing((AX+DR, .72, W), t)) for t in range(100, 44, -8)])+person(v, 3.85, 15.4, K.swing((AX+.38, AY, W), 55))
        if i == 5: top = curve([v.p((AX+.56*math.cos(math.radians(a)), AY+.56*math.sin(math.radians(a)), W)) for a in range(84, -26, -8)])
        if i == 6: top = curve([v.p((2.70+.55*math.sin(math.radians(a)), 2.36, 12.65-.29-.55*math.cos(math.radians(a)))) for a in range(0, 91, 10)])+person(v, 4.55, 12.15, (AX+.02, 1.80, 12.36))
        if i == 7: v.box((4.15, .62, 12.20), (.05, .42, .05), RIG); v.box((4.15, 1.06, 12.20), (.10, .05, .06), MOVE); top = person(v, 4.6, 12.1, (4.15, 1.08, 12.2))+arrow(v.p((AX, 2.45, 12.65)), v.p((AX, 2.10, 12.65)))+arrow(v.p((AX, 2.45, 13.75)), v.p((AX, 2.10, 13.75)))
        if i == 8: pads(v); yoke(v)
        frame = '<rect x="%d" y="%d" width="418" height="363" rx="8"' % (cx-209, cy-196); cards += frame+' fill="#fff"/>'
        o += '<clipPath id="c%d">%s/></clipPath><g clip-path="url(#c%d)">%s%s</g>' % (i, frame, i, v.svg(), top)+text(cx-195, cy-168, name, 18, bold=True)
    save("core-build.svg", 1300, 1141, cards+o)

DR = K.DOOR
def pressure_door():
    """The door to scale: from behind with the lever up and shut, and two plans from above."""
    o = ""; k = 480; card = lambda x, y, w, h: '<rect x="%d" y="%d" width="%d" height="%d" rx="8" fill="#fff"/>' % (x, y, w, h); edge = 'stroke="#4a4d50" stroke-width="1.2"'
    for i, (lever, home, name, note) in enumerate(((K.UP, False, "Lever up: bolts back", "The door can swing"), (K.SHUT, True, "Lever down: bolts home", "Each shows through a slot in the ring"))):
        cx, cy = 260+i*500, 318; P = lambda r, a: "%.1f %.1f" % (cx+k*r*math.cos(math.radians(a)), cy-k*r*math.sin(math.radians(a))); o += card(cx-244, 14, 488, 566)+text(cx-228, 44, name, 20, bold=True)+text(cx-228, 68, note, 16, colour="#50565d")
        circle = lambda r, c, x=0, y=0, e=edge: '<circle cx="%.1f" cy="%.1f" r="%.1f" fill="%s" %s/>' % (cx+k*x, cy-k*y, k*r, c, e)
        sector = lambda r0, r1, a0, a1, c: '<path d="M%sA%.1f %.1f 0 0 0 %sL%sA%.1f %.1f 0 0 1 %sZ" fill="%s" %s/>' % (P(r1, a0), k*r1, k*r1, P(r1, a1), P(r0, a1), k*r0, k*r0, P(r0, a0), c, edge)
        bar = lambda r0, r1, w, a, c: '<path d="M%sL%s" stroke="#4a4d50" stroke-width="%.1f"/><path d="M%sL%s" stroke="%s" stroke-width="%.1f"/>' % (P(r0, a), P(r1, a), 2*w*k+2.4, P(r0+.002, a), P(r1-.002, a), c, 2*w*k)
        for q in (0, 90, 180, 270):
            o += sector(K.WELL, K.RF, q-38, q+38, METAL)+sector(K.WELL, .42, q+38, q+52, METAL)
            for s in (-1, 1): o += sector(K.WELL, K.RF, *sorted(q+s*math.degrees(math.asin(b/.435)) for b in K.BARREL[:2]), "#6d757c")+sector(K.WELL, K.TIP, q+s*22.5-1.1, q+s*22.5+1.1, "#4d545a")
            o += circle(.02, PAD, .445*math.cos(math.radians(q)), .445*math.sin(math.radians(q)))
        o += circle(K.DOOR, "#7c858d")+circle(K.RIM, "#9aa3aa"); back = 0 if home else K.bolt(K.UP-K.SHUT); tip, inner, pin = K.TIP-back, K.BODY_IN-back, K.CAM[1]-back
        for a in K.LATCH: o += bar(K.RIM-.004, K.DOOR+.001, K.LR+.004, a, "#9aa3aa")+sector(*K.PORT[:2], a+22.5-K.PORT[2], a+22.5+K.PORT[2], GLOW)
        for a in K.LATCH: o += bar(pin-.006, inner+.01, K.TANG/2, a, STEEL)+bar(inner, min(tip, K.WELL), K.LR, a, STEEL)+bar(.29, .33, .032, a, LEAD)+(bar(K.WELL, K.TIP, K.SLOT, a, STEEL) if home else "")
        o += circle(K.CAM[2], METAL)
        for a in K.LATCH:
            o += '<path d="M%s" stroke="#3b3f45" stroke-width="%.1f" stroke-linecap="round" stroke-linejoin="round"/>' % ("L".join(P(r, a+u-(K.UP-lever)) for u, r in slot()), K.WIDE*k)+'<circle cx="%s" cy="%s" r="%.1f" fill="#fff"/>' % (*P(pin, a).split(), .0042*k)
        o += "".join('<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" fill="%s" %s/>' % (cx+k*(K.HX-AX-w), cy-k*(s*.0835)-k*h, k*(w+t), 2*k*h, c, edge) for s in (-1, 1) for w, t, h, c in ((0, .09, .03, METAL), (.025, .025, .0385, STEEL)))
        for x, w, h, c in ((K.NOTCH[0], .054, K.NOTCH[1], "#5d656c"), (K.GRAB[0]-.014, .028, K.NOTCH[1], MOVE)): o += '<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" fill="%s" %s/>' % (cx+k*x, cy-k*h, k*w, 2*k*h, c, edge)
        c, s = math.cos(math.radians(lever)), math.sin(math.radians(lever)); flat = lambda q, col: '<path d="M%sZ" fill="%s" %s/>' % ("L".join("%.1f %.1f" % (cx+k*(u*c-w*s), cy-k*(u*s+w*c)) for u, w in q), col, edge)
        both = lambda us, less=0: [(u, less-K.arm(u)) for u in us]+[(u, K.arm(u)-less) for u in us[::-1]]
        o += flat(both((.25, .395)), MOVE)+flat([(.393, -.035), (K.LEVER[0], -.035), (K.LEVER[0], .035), (.393, .035)], MOVE)+"".join(flat([(u, -.032), (u+.007, -.032), (u+.007, .032), (u, .032)], WEB) for u in (.285, .305, .325, .345, .365))
        o += flat(both((0, .13, .2499)), MOVE)+flat(both((.092, .225), .016), WEB)+circle(K.BOSS, LEAD)+flat([(.044*math.cos(math.radians(a)), .044*math.sin(math.radians(a))) for a in range(0, 360, 60)], STEEL)
        if home: q = [(cx+k*.50*math.cos(math.radians(a)), cy-k*.50*math.sin(math.radians(a))) for a in range(84, -25, -6)]; o += '<path d="M%s" stroke="%s" stroke-width="5"/>' % ("L".join("%.1f %.1f" % t for t in q[:-1]), RED)+arrow(q[-3], q[-1])
        tag = lambda x, y, s, tx, ty, anchor="start": '<path d="M%.1f %.1fL%.1f %.1f" stroke="%s" stroke-width="1.3"/><circle cx="%.1f" cy="%.1f" r="3.5" fill="%s"/>' % (cx+k*x, cy-k*y, tx, ty-6, INK, cx+k*x, cy-k*y, INK)+text(tx+(5 if anchor == "start" else -5), ty, s, 17, anchor)
        if not home: o += tag(-.42, -.085, "hinge", cx-205, 570)+tag(-.092, -.092, "windows", cx-70, 570)+tag(.37, -.05, "grab bar", cx+158, 570)
        else: o += tag(.155, -.375, "latch bolt", cx+110, 570)+tag(0, -.445, "dock bolt", cx-70, 570, "end")
    # plan section through the axis, looking down: robot rear is to the right
    x0, y0, k = 1036, 318, 480; X = lambda z: x0+k*(z-13.88); Y = lambda x: y0+k*x; box = lambda z0, z1, a, b, c, e=edge: '<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" fill="%s" %s/>' % (X(z0), Y(min(a, b)), k*(z1-z0), k*abs(b-a), c, e)
    o += card(1016, 14, 418, 566)+text(1032, 44, "Shut, seen from above", 20, bold=True)+text(1032, 68, "Cut through the middle", 16, colour="#50565d")
    for s in (-1, 1):
        o += box(13.88, K.Z1, s*K.RI, s*K.R, SHELL)+box(K.Z1, K.SEAT, s*K.BORE, s*K.RF, METAL)+box(K.SEAT, K.Z2, s*K.WELL, s*K.RF, METAL)+box(13.88, K.HEART_IN, s*K.DISH[0], s*K.HEART[0], METAL)
        o += box(K.SEAT, K.PAN, s*K.PORT[1], s*K.DOOR, "#7c858d")+box(K.SEAT, K.PAN, 0, s*K.PORT[0], "#7c858d")+box(K.SEAT+.004, K.PAN-.004, s*K.PORT[0], s*K.PORT[1], GLOW)+box(K.PAN, K.Z2, s*K.RIM, s*K.DOOR, "#7c858d")
        o += box(K.LZ-K.LR, K.LZ+K.LR, s*K.BODY_IN, s*K.TIP, STEEL)+box(K.PAN+.002, K.PAN+.014, s*K.CAM[1], s*K.BODY_IN, STEEL)+box(14.096, 14.110, 0, s*K.CAM[2], METAL)+box(K.SEAT-K.BUFFER[2], K.SEAT, s*K.BUFFER[0], s*K.BUFFER[1], PAD)+box(K.SEAT-.005, K.SEAT, s*.24, s*.27, PAD)
    o += box(13.88, K.HEART_IN-K.DISH[1], -K.DISH[0], K.DISH[0], GLOW)+box(K.HEART_IN-.033, K.HEART_IN-.007, -K.DISH[0], K.DISH[0], MOVE)+box(K.PAN, 14.118, -K.HUB, K.HUB, METAL)+box(K.GRIP[2]-K.GRIP[1], K.GRIP[2]+K.GRIP[1], K.GRIP[0], K.LEVER[0], MOVE)+box(K.LEVER[2], K.LEVER[3], 0, K.GRIP[0]+.01, MOVE)+box(14.118, K.LEVER[3]+.014, -K.BOSS, K.BOSS, LEAD)+box(K.LEVER[3]+.014, K.BACK, -.044, .044, STEEL)
    o += '<circle cx="%.1f" cy="%.1f" r="%.1f" fill="%s" %s/>' % (X(K.HZ), Y(K.HX-AX), k*K.BARREL[2], STEEL, edge)
    line = lambda z, c, dash: '<path d="M%.1f %.1fV%.1f" stroke="%s" stroke-width="2" stroke-dasharray="%s"/>' % (X(z), Y(-.50), Y(.505), c, dash)
    o += line(K.Z2, "#50565d", "3 4")+line(K.BACK, "#50565d", "3 4")+line(K.PACK, RED, "9 5")
    dim = lambda a, b, y, s, dx: '<path d="M%.1f %.1fH%.1f" stroke="%s" stroke-width="2"/>' % (X(a), y, X(b), INK)+text(X(b)+dx, y+6, s, 17, bold=True)
    o += dim(K.Z2, K.BACK, Y(-.46), "%.2f" % (K.BACK-K.Z2), 8)+dim(K.BACK, K.PACK, Y(.47), "", 0)+text(X((K.BACK+K.PACK)/2), Y(.47)-9, "%.2f free" % (K.PACK-K.BACK), 17, "middle", bold=True)+text(X(K.PACK)+8, Y(-.20), "backpack", 17, colour=RED)
    # plan of the floor
    o += card(16, 594, 1418, 440)+text(32, 624, "Standing at the core, seen from above", 20, bold=True); k = 130; X = lambda z: 640+k*(z-13.2); Y = lambda x: 634+k*(x-2.15)
    fl = lambda z0, z1, a, b, c, e=edge: '<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" fill="%s" %s/>' % (X(z0), Y(a), k*(z1-z0), k*(b-a), c, e)
    for n, c, h, _ in K.rig("aside"):
        if "bulky_foot" in n or "crossbeam" in n: o += fl(c[2]-h[2], c[2]+h[2], c[0]-h[0], c[0]+h[0], "#d5dade")
    o += fl(K.Z0, K.Z1, AX-K.R, AX+K.R, SHELL)+fl(K.Z1, K.Z2, AX-K.RF, AX+K.RF, METAL)+fl(12.35, K.Z0, AX-.09, AX+.09, METAL)+"".join(fl(z-.06, z+.06, AX-.30, AX+.30, COPPER) for z in K.COILS)
    o += fl(K.HEART_IN+.845-1.3, K.HEART_IN+.845, AX-.18, AX+.18, "none", 'stroke="%s" stroke-width="2" stroke-dasharray="6 4"' % INK)+fl(K.HEART_IN-1.3, K.HEART_IN, AX-.18, AX+.18, GLOW)
    for n, c, h, _ in K.rig("aside"):
        if "jaw" in n: o += fl(c[2]-h[2], c[2]+h[2], c[0]-h[0], c[0]+h[0], MOVE)
    for z in (12.65, 13.75): o += '<path d="M%.1f %.1fA%.1f %.1f 0 0 0 %.1f %.1f" stroke="%s" stroke-width="2.5" stroke-dasharray="6 5"/>' % (X(z-.55), Y(2.70), k*.55, k*.55, X(z), Y(3.25), RED)
    c = lambda x, z, t: K.swing((x, AY, z), t); quad = lambda t, e: '<path d="M%sZ" %s/>' % ("L".join("%.1f %.1f" % (X(q[2]), Y(q[0])) for q in (c(AX-DR, K.SEAT, t), c(AX+DR, K.SEAT, t), c(AX+DR, K.Z2, t), c(AX-DR, K.Z2, t))), e)
    o += quad(K.OPEN, 'fill="#7c858d" '+edge)+quad(0, 'stroke="%s" stroke-width="2" stroke-dasharray="6 4"' % INK); q = [(X(p[2]), Y(p[0])) for p in (c(AX+DR, K.Z2, t) for t in range(96, 2, -5))]
    o += '<path d="M%s" stroke="%s" stroke-width="4"/>' % ("L".join("%.1f %.1f" % t for t in q[:-1]), RED)+arrow(q[-3], q[-1])
    man = lambda x, z, n, t, dx, dy: '<circle cx="%.1f" cy="%.1f" r="%.1f" fill="#39566e"/>' % (X(z), Y(x), k*.22)+text(X(z), Y(x)+6, n, 17, "middle", "#fff", True)+text(X(z)+dx, Y(x)+dy, t, 17)
    o += man(3.95, 15.6, "6", "push the heart", 46, 6)+man(3.65, 15.25, "7–8", "swing the door, throw the lever", 40, -12)+man(4.55, 12.15, "11–12", "clamps over, then Down", -225, 8)
    o += fl(12.15, 12.25, 4.10, 4.20, RIG)+text(X(15.05), Y(2.72), "door, open 100°", 17)
    save("core-door.svg", 1450, 1050, o)

def tag_(x, y, tx, ty, s): return '<path d="M%.1f %.1fL%.1f %.1f" stroke="%s" stroke-width="1.3"/><circle cx="%.1f" cy="%.1f" r="3.5" fill="%s"/>' % (x, y, tx+18, ty+6, INK, x, y, INK)+text(tx, ty, s, 16)
def install():
    o = ""
    for i, (name, note, t) in enumerate([("16  Ride it to the robot's back", "You ride beside it, as today", 1.75), ("17  Hold C: it slides in", "The front hook lets go once the rails hold", .55), ("18–19  Four bolts, then connect", "The backpack waits until all five are done", 0)]):
        X = 20+i*427; k = 92; px = lambda y: X+(300 if i == 0 else 262)+k*y; pz = lambda z: 330-k*(z-11.95); r = lambda y0, y1, z0, z1, c, e="": '<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" fill="%s" %s/>' % (px(y0), pz(z1), k*(y1-y0), k*(z1-z0), c, e)
        edge = 'stroke="#4a4d50"'; o += '<rect x="%d" y="14" width="418" height="452" rx="8" fill="#fff"/>' % (X-6)+text(X+8, 44, name, 19, bold=True)+text(X+8, 68, note, 16, colour="#50565d")
        o += r(-1.5, -1.2, 12.62, 14.3, "none", 'stroke="#8b939a" stroke-width="2" stroke-dasharray="6 5"')+r(-1.2, 1.12, 12.62, 14.3, "#d9dde0", edge)+r(-.55, 1.0, 12.68, 14.2, "#c3ccd2", edge)+text(px(.22), pz(13.4), "cockpit", 16, "middle", "#50565d")+r(-1.2, 1.12, 10.95, 11.30, "#d9dde0", edge)
        o += r(-1.10, .55, 11.40, 11.47, RIG, edge)+r(-1.03, -.95, 12.40, 12.50, RIG, edge)+r(-1.03, -.95, 11.40, 11.52, RIG, edge)+r(.58, .72, 11.72, 11.84, RIG, edge)+r(.58, .72, 12.06, 12.18, RIG, edge)
        d = -t; o += r(-1.03+d, .57+d, 11.53, 12.37, SHELL, edge)+r(-1.14+d, -1.03+d, 11.48, 12.42, METAL, edge)+r(.57+d, .65+d, 11.86, 12.04, METAL, edge)+r(-1.25+d, -1.19+d, 11.79, 11.95, MOVE, edge)+r(-1.28+d, -1.14+d, 11.875, 12.025, LEAD, edge)
        top = 13.55 if i == 0 else 13.35; a, b = (-1.245+d, .15+d)
        if i < 2: o += r(d-1.05, d-.15, 10.98, 11.05, MOVE, edge)+'<g fill="#39566e" stroke="#39566e" stroke-linecap="round" opacity=".92"><circle cx="%.1f" cy="%.1f" r="10"/><path d="M%.1f %.1fV%.1f" stroke-width="27"/><path d="M%.1f %.1fV%.1f" stroke-width="20"/></g>' % (px(d-.6), pz(12.68), px(d-.6), pz(12.36), pz(12.0), px(d-.6), pz(11.8), pz(11.16))
        if i < 2: o += r(a-.03, (b if i == 0 else a+.2)+.03, top, top+.14, MOVE, edge)+"".join('<path d="M%.1f %.1fV%.1f" stroke="%s" stroke-width="3"/>' % (px(y), pz(top), pz(z), INK) for y, z in (((a, 12.55), (b, 12.42)) if i == 0 else ((a, 12.55),)))+'<path d="M%.1f %.1fV84" stroke="%s" stroke-width="4"/>' % (px((a+b)/2 if i == 0 else a+.05), pz(top+.14), INK)
        if i < 2: o += r(-1.20+d, -1.16+d, 12.27, 12.54, MOVE, edge)+r(-1.29+d, -1.20+d, 12.435, 12.555, LEAD, edge)
        if i == 0: o += tag_(px(-1.18+d), pz(12.33), X+42, 236, "yoke")
        if i < 2: o += arrow((px(.0+d), pz(11.12)), (px(.75+d), pz(11.12)))
        if i == 2:
            o += text(px(-1.56), pz(13.55), "back plates,", 16, "end", "#50565d")+text(px(-1.56), pz(13.55)+19, "fitted later", 16, "end", "#50565d")
            for z in (12.395, 11.95, 11.505): o += '<circle cx="%.1f" cy="%.1f" r="6" fill="%s"/>' % (px(-1.17), pz(z), RED)
            o += '<circle cx="%.1f" cy="%.1f" r="9" stroke="%s" stroke-width="4"/>' % (px(-1.17), pz(12.18), "#2f8f4e")
    save("core-install.svg", 1300, 480, o)

if __name__ == "__main__":
    for f in (apart, build, pressure_door, install): f()
