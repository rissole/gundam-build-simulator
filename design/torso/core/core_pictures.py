#!/usr/bin/env python3
"""Draws the power core direction pictures from core_checks.py's sizes. Run: python3 design/torso/core/core_pictures.py"""
import math, os
import core_checks as K
HERE = os.path.dirname(os.path.abspath(__file__))
AX, AY = K.AX, K.AY
SHELL, METAL, COPPER, GLOW, LEAD, RIG, MOVE, PAD = "#ece6d8", "#8d969e", "#cf8a4e", "#ffc861", "#3b3f45", "#7d8f9d", "#f2b705", "#2b2e33"
INK, RED, BG = "#22262b", "#c43c2a", "#f8f6f1"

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
        s.items.append((sum(s.depth(q) for q in pts)/len(pts), '<path d="M%s" fill="%s"/>' % ("L".join("%.1f %.1f" % s.p(q) for q in pts), rgb)))
    def edge(s, pts, w=1.1, colour="#4a4d50"):
        for a, b in zip(pts, pts[1:]): s.items.append((max(s.depth(a), s.depth(b))+.012, '<path d="M%.1f %.1fL%.1f %.1f" stroke="%s"/>' % (*s.p(a), *s.p(b), colour)))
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
    def svg(s): return '<g shape-rendering="crispEdges">'+"".join(i for _, i in sorted(s.items, key=lambda t: t[0]))+"</g>"

B, T, L = K.BOTTOM, K.SEAM_TOP, K.SEAM_LOW
def bottom(v, d=(0, 0, 0)):
    v.ring(K.RI, K.R, K.Z0, K.Z1, SHELL, 270-B, 270+B, d); v.ring(.0, K.LIP, K.Z0, K.Z0+.03, SHELL, 150, 390, d); v.ring(0, .09, 12.35, K.Z0, METAL, d=d); v.ring(K.LIP, K.RI, K.Z1-.03, K.Z1, SHELL, 270-B, 270+B, d)
    for z in K.COILS: v.ring(K.LIP, K.RI, z-.07, z+.07, SHELL, 232, 308, d)
    for a, w in ((225, 2.6), (315, 3.9)): v.ring(K.R, .447, K.Z0, K.Z1, METAL, a-w, a+w, d, lines=False)
def panel(v, a0, a1, d=(0, 0, 0)): v.ring(K.RI, K.R, K.Z0, K.Z1, SHELL, a0, a1, d); [v.ring(K.LIP, K.RI, z, z+.03, SHELL, a0, a1, d) for z in (K.Z0, K.Z1-.03)]
def quarters(v, d=(0, 0, 0), apart=0):
    for a in (0, 90, 180, 270):
        o = (d[0]+apart*math.cos(math.radians(a)), d[1]+apart*math.sin(math.radians(a)), d[2])
        v.ring(K.BORE, .42, K.Z1, K.Z2, METAL, a-45, a+45, o); v.ring(.42, K.RF, K.Z1, K.Z2, METAL, a-38, a+38, o)
        x, y = .445*math.cos(math.radians(a)), .445*math.sin(math.radians(a)); v.ring(0, .016, K.Z2, K.Z2+.015, PAD, d=(o[0]+x, o[1]+y, o[2]))
def coil(v, z, d=(0, 0, 0)): v.ring(*K.COIL[:2], z-.06, z+.06, COPPER, d=d)
def leads(v, d=(0, 0, 0)):
    for z in K.COILS: v.ring(.30, .36, z-.25 if z > 12.95 else K.Z0+.05, z+.02, LEAD, 41, 49, d)
def heart(v, back=K.HEART_IN, d=(0, 0, 0), apart=0, pins=True, turn=0):
    z = back-K.HEART[1]; v.ring(0, .18, z, z+.22, METAL, d=(d[0], d[1], d[2]-apart)); v.ring(0, .175, z+.22, z+1.02, GLOW, d=d, glow=True)
    e = (d[0], d[1], d[2]+apart); v.ring(0, .18, z+1.02, back, METAL, d=e)
    for a in range(0, 360, 60) if pins else (): v.ring(.05, .40, back, back+.03, MOVE, a+turn-(3), a+turn+3, e)
    if not pins: v.ring(.0, .15, back, back+.035, MOVE, d=e)
def pads(v, d=(0, 0, 0)):
    for a in (T, 180-T): v.ring(K.R, .455, 12.75, 12.95, PAD, a-7.5, a+7.5, d)
def rearpad(v, d=(0, 0, 0)): v.box((AX+d[0], AY+.255+d[1], K.Z2+.02+d[2]), (.08, .105, .01), PAD)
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
    leads(v, (.16, .42, 0)); quarters(v, (0, -.05, .55), .09); heart(v, 15.95, (0, -.05, .55), .16); pads(v, (0, 1.22, 0)); rearpad(v, (0, .62, .62)); v.ring(.0, K.LIP, K.Z0, K.Z0+.03, SHELL, 30, 150, (0, .05, -.42))
    o = v.svg()
    o += label(v, (AX, AY+1.05+.42, 13.7), 640, 44, "Lid", "same part as the two side panels", "end")
    o += label(v, (AX+.30, AY+1.22+.31, 12.85), 1010, 70, "Front lifting pads ×2", "lock the lid; the crane holds here")
    o += label(v, (AX-1.15-.36, AY+.30+.2, 13.85), 300, 185, "Far panel", "goes on first, as the back wall", "end")
    o += label(v, (AX+.2, AY+.28+.22, 12.85), 1010, 230, "Coils ×4", "hold the heart in the middle")
    o += label(v, (AX+.16+.24, AY+.42+.24, 12.75), 1010, 310, "Leads ×4", "carry its power to the nose")
    o += label(v, (AX, AY+.05+.2, 12.03), 1010, 390, "Nose cover", "closes over the leads")
    o += label(v, (AX, AY-.35, 12.36), 1010, 470, "Bottom shell", "rails underneath, nose plug in front")
    o += label(v, (AX+1.35+.42, AY-.65, 12.9), 1000, 775, "Near panel", "closes your side")
    o += label(v, (AX, AY+.60+.25, 14.77), 300, 95, "Rear lifting pad", "stops the lock ring turning back", "end")
    o += label(v, (AX+.3, AY-.05-.3, 14.70), 640, 755, "Rear ring, four quarters", "bolts the core to the chest", "end")
    o += label(v, (AX, AY+.13, 15.7), 300, 285, "Heart", "makes the power", "end")
    o += label(v, (AX+.15, AY-.30, 16.68), 150, 755, "Lock ring", "part of the heart; a quarter turn")
    save("core-apart.svg", 1300, 815, o)

def build():
    cards = o = ""; names = ["1–2  Bottom shell, far panel, rear ring", "3  Coils and leads", "5  Push the heart in", "6  Turn it to lock", "8–9  Lid on, then press it home", "10  Pads on: ready to lift"]
    for i, name in enumerate(names):
        cx, cy = 225+i%3*430, 210+i//3*375; v = View(cx-(45 if i == 4 else -35 if i == 3 else 0), cy-22, 106, az=40, el=24, arc=15, step=.3); top = ""
        rig(v, "down" if i >= 4 else "aside"); 
        if i == 4: v.items.clear(); rig(v, "up")
        bottom(v); panel(v, 180-T, 180-L); quarters(v)
        if i in (1, 2, 3):
            for z in K.COILS: coil(v, z)
            leads(v)
        if i: v.ring(0, K.LIP, K.Z0, K.Z0+.03, SHELL, 30, 150)
        if i == 2: heart(v, 14.62); top = person(v, 4.6, 14.35, (AX+.4, AY, 14.64))+arrow(v.p((3.9, .62, 15.1)), v.p((3.9, .62, 14.2)))
        if i == 3:
            heart(v, 14.12, turn=20); top = person(v, 3.6, 15.15, (AX+.2, AY+.34, 14.2)); q = [v.p((AX+.52*math.cos(math.radians(a)), AY+.52*math.sin(math.radians(a)), 14.2)) for a in range(200, 100, -8)]
            top += '<path d="M%s" stroke="%s" stroke-width="5"/>' % ("L".join("%.1f %.1f" % k for k in q[:-1]), RED)+arrow(q[-3], q[-1])
        if i >= 4: heart(v, 14.10, pins=False); rearpad(v); panel(v, L, T); v.ring(K.RI, K.R, K.Z0, K.Z1, SHELL, T, 180-T, (0, K.PROUD if i == 4 else 0, 0))
        if i == 4:
            v.box((4.15, .62, 12.20), (.05, .42, .05), RIG); v.box((4.15, 1.06, 12.20), (.07, .07, .05), MOVE)
            top = person(v, 4.6, 12.1, (4.15, 1.08, 12.2))+arrow(v.p((AX, 2.45, 12.65)), v.p((AX, 2.10, 12.65)))+arrow(v.p((AX, 2.45, 13.75)), v.p((AX, 2.10, 13.75)))
        if i == 5: pads(v)
        cards += '<rect x="%d" y="%d" width="418" height="363" rx="8" fill="#fff"/>' % (cx-209, cy-196); o += v.svg()+top+text(cx-195, cy-168, name, 18, bold=True)
    save("core-build.svg", 1300, 766, cards+o)

def choices():
    o = ""; sets = [(0, "A  Clamps turn aside (recommended)", "Nothing over the core; the lid drops straight in"), (1, "B  Clamps only rise, as today", "Lid slides in below; the lifted core passes through the arms"),
                    (2, "A  The core stays still (recommended)", "You turn the heart to lock it"), (3, "B  The core rolls", "Ring and rollers added to the rig; every bolt turns to you")]
    for i, name, note in sets:
        cx, cy = 330+i%2*640, 270+i//2*450; v = View(cx-20, cy+22, 124, az=40, el=24, arc=15, step=.3); top = ""
        rig(v, "aside" if i != 1 else "up"); bottom(v); panel(v, 180-T, 180-L); quarters(v)
        for z in K.COILS: coil(v, z)
        leads(v); heart(v, 14.12, turn=20, pins=i == 2)
        if i != 2: panel(v, L, T)
        if i == 0: v.ring(K.RI, K.R, K.Z0, K.Z1, SHELL, T, 180-T, (0, .62, 0)); top = arrow(v.p((AX, 1.62, 13.2)), v.p((AX, 1.42, 13.2)))
        if i == 1: v.ring(K.RI, K.R, K.Z0, K.Z1, SHELL, T, 180-T, (1.0, .10, 0)); top = arrow(v.p((AX+.95, 1.95, 13.2)), v.p((AX+.30, 1.95, 13.2)))
        if i == 2:
            q = [v.p((AX+.52*math.cos(math.radians(a)), AY+.52*math.sin(math.radians(a)), 14.2)) for a in range(200, 100, -8)]; top = '<path d="M%s" stroke="%s" stroke-width="5"/>' % ("L".join("%.1f %.1f" % k for k in q[:-1]), RED)+arrow(q[-3], q[-1])
        if i == 3:
            v.ring(.80, .86, 12.12, 12.18, MOVE)
            for a in range(0, 360, 30): v.ring(.78, .88, 12.18, 12.30, PAD, a-3, a+3)
            for z in (12.75, 13.85):
                for a in (230, 310): v.ring(0, .09, z-.05, z+.05, PAD, d=(.53*math.cos(math.radians(a)), .53*math.sin(math.radians(a)), 0))
            q = [v.p((AX+.98*math.cos(math.radians(a)), AY+.98*math.sin(math.radians(a)), 12.2)) for a in range(75, 5, -6)]; top = '<path d="M%s" stroke="%s" stroke-width="5"/>' % ("L".join("%.1f %.1f" % k for k in q[:-1]), RED)+arrow(q[-3], q[-1])
        o += '<rect x="%d" y="%d" width="628" height="%d" rx="8" fill="#fff"/>' % (cx-314, cy-212, 436)+v.svg()+top+text(cx-298, cy-182, name, 20, bold=True)+text(cx-298, cy-158, note, 17, colour="#50565d")
    o += text(16, 40, "Top: how the rig's clamps get out of the way. Bottom: whether the core rolls.", 21, bold=True)
    save("core-choices.svg", 1300, 960, o)

def install():
    o = ""
    for i, (name, note, t) in enumerate([("11  Ride it to the robot's back", "You ride beside it, as today", 1.75), ("12  Hold C: it slides in", "The front hook lets go once the rails hold", .55), ("13–14  Four bolts, then connect", "The backpack waits until all five are done", 0)]):
        X = 20+i*427; k = 92; px = lambda y: X+(300 if i == 0 else 262)+k*y; pz = lambda z: 330-k*(z-11.95); r = lambda y0, y1, z0, z1, c, e="": '<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" fill="%s" %s/>' % (px(y0), pz(z1), k*(y1-y0), k*(z1-z0), c, e)
        edge = 'stroke="#4a4d50"'; o += '<rect x="%d" y="14" width="418" height="452" rx="8" fill="#fff"/>' % (X-6)+text(X+8, 44, name, 19, bold=True)+text(X+8, 68, note, 16, colour="#50565d")
        o += r(-1.2, 1.12, 12.62, 14.3, "#d9dde0", edge)+r(-.55, 1.0, 12.68, 14.2, "#c3ccd2", edge)+text(px(.22), pz(13.4), "cockpit", 16, "middle", "#50565d")+r(-1.2, 1.12, 10.95, 11.30, "#d9dde0", edge)
        o += r(-1.10, .55, 11.40, 11.47, RIG, edge)+r(-1.03, -.95, 12.40, 12.50, RIG, edge)+r(-1.03, -.95, 11.40, 11.52, RIG, edge)+r(.58, .72, 11.72, 11.84, RIG, edge)+r(.58, .72, 12.06, 12.18, RIG, edge)
        d = -t; o += r(-1.03+d, .57+d, 11.53, 12.37, SHELL, edge)+r(-1.14+d, -1.03+d, 11.48, 12.42, METAL, edge)+r(.57+d, .65+d, 11.86, 12.04, METAL, edge)
        top = 13.55 if i == 0 else 13.35; a, b = (-1.16+d, .15+d)
        if i < 2: o += r(d-1.05, d-.15, 10.98, 11.05, MOVE, edge)+'<g fill="#39566e" stroke="#39566e" stroke-linecap="round" opacity=".92"><circle cx="%.1f" cy="%.1f" r="10"/><path d="M%.1f %.1fV%.1f" stroke-width="27"/><path d="M%.1f %.1fV%.1f" stroke-width="20"/></g>' % (px(d-.6), pz(12.68), px(d-.6), pz(12.36), pz(12.0), px(d-.6), pz(11.8), pz(11.16))
        if i < 2: o += r(a-.03, (b if i == 0 else a+.2)+.03, top, top+.14, MOVE, edge)+"".join('<path d="M%.1f %.1fV%.1f" stroke="%s" stroke-width="3"/>' % (px(y), pz(top), pz(z), INK) for y, z in (((a, 12.2), (b, 12.42)) if i == 0 else ((a, 12.2),)))+'<path d="M%.1f %.1fV84" stroke="%s" stroke-width="4"/>' % (px((a+b)/2 if i == 0 else a+.05), pz(top+.14), INK)
        if i < 2: o += arrow((px(.0+d), pz(11.12)), (px(.75+d), pz(11.12)))
        if i == 2:
            for z in (12.395, 11.95, 11.505): o += '<circle cx="%.1f" cy="%.1f" r="6" fill="%s"/>' % (px(-1.17), pz(z), RED)
            o += '<circle cx="%.1f" cy="%.1f" r="9" stroke="%s" stroke-width="4"/>' % (px(-1.17), pz(12.18), "#2f8f4e")
    save("core-install.svg", 1300, 480, o)

if __name__ == "__main__":
    for f in (apart, build, choices, install): f()
