#!/usr/bin/env python3
"""Draws the coil, lead and earth cap pulled apart and put together from coil_checks.py's solids. Run: python3 design/torso/core/coil_pictures.py"""
import math
import core_pictures as C, coil_checks as K, heart_pictures as Q
from heart_checks import R, D, cs
from heart_pictures import words, save
HUE = {**Q.HUE, "dark board": "#4d4a47", "off-white": "#ece6d8"}; hue = lambda t: HUE[K.INFO[t][1]]
COIL, LEAD, CAP = K.coil(), K.lead(), K.cap(); COUNT = K.qty(); named = set(); INK = C.INK
def get(t, P=None): return [p for p in (P or COIL+LEAD+CAP) if p["part"] == t]
def tag(x, y, t, anchor="middle", each=None):
    named.add(t); n = COUNT[t]; return words(x, y, K.INFO[t][0].replace(" x ", " × "), 13, anchor, True)+words(x, y+15, t+" ×%d" % n, 12, anchor)
at = lambda x, y, z: (C.AX+x/1000, C.AY+z/1000, 13-y/1000)
def block(v, b, colour, dy=0, du=0, n=1, edge=True):
    c, d = cs(b.a); q = lambda u, w, y: at((u+du)*c-w*d, y+dy, (u+du)*d+w*c)
    u1 = min(b.u1, b.rmax); p = [[[q(u, w, y) for y in (b.y0, b.y1)] for w in (b.v0, b.v1)] for u in (b.u0, u1)]; mid = [sum(p[i][j][k][m] for i in (0, 1) for j in (0, 1) for k in (0, 1))/8 for m in range(3)]
    for f in ([p[0][0][0], p[0][0][1], p[0][1][1], p[0][1][0]], [p[1][0][0], p[1][0][1], p[1][1][1], p[1][1][0]], [p[0][0][0], p[0][0][1], p[1][0][1], p[1][0][0]], [p[0][1][0], p[0][1][1], p[1][1][1], p[1][1][0]], [p[0][0][0], p[0][1][0], p[1][1][0], p[1][0][0]], [p[0][0][1], p[0][1][1], p[1][1][1], p[1][0][1]]):
        g = [sum(h[m] for h in f)/4 for m in range(3)]; a, b2, c2 = f[0], f[1], f[2]; e = [b2[i]-a[i] for i in range(3)]; h = [c2[i]-a[i] for i in range(3)]; m = (e[1]*h[2]-e[2]*h[1], e[2]*h[0]-e[0]*h[2], e[0]*h[1]-e[1]*h[0])
        f = f if sum(m[i]*(g[i]-mid[i]) for i in range(3)) > 0 else f[::-1]
        for i in range(n):
            for j in range(n):
                w = lambda s, t: tuple((f[0][k]*(1-s)+f[1][k]*s)*(1-t)+(f[3][k]*(1-s)+f[2][k]*s)*t for k in range(3)); v.face([w(i/n, j/n), w((i+1)/n, j/n), w((i+1)/n, (j+1)/n), w(i/n, (j+1)/n)], colour)
        if edge: v.edge(f+[f[0]], colour="#25282c")
def sectors(marks, base):
    """Angles round a ring split at the marks (angle, half width, radius there)."""
    e = sorted({x for a, h, _ in marks for x in (a-h, a+h)}|{0, 360}); return [(a, b, next((r for m, h, r in marks if m-h < (a+b)/2 < m+h), base)) for a, b in zip(e, e[1:])]
def ringed(v, r0, y0, y1, colour, marks, base, lines=(), r_edge=None):
    for a, b, r in sectors(marks, base): v.arc = max(v.arc, 12); v.ring(r0/1000, r/1000, 13-y1/1000, 13-y0/1000, colour, a, b, lines=False)
    for y in lines:
        for a, b, r in sectors(marks, base):
            m = max(1, round((b-a)/12))
            for i in range(m):
                c0, c1, cm = cs(a+(b-a)*i/m), cs(a+(b-a)*(i+1)/m), cs(a+(b-a)*(i+.5)/m)
                if cm[0]*v.f[0]+cm[1]*v.f[1] > 0: v.edge([at((r+.3)*c0[0], y, (r+.3)*c0[1]), at((r+.3)*c1[0], y, (r+.3)*c1[1])], colour="#6d421c")   # only the side that shows
    for r in (r0,)+((base,) if not marks else ()):
        for y in (y0, y1): v.edge([at(r*cs(10*i)[0], y, r*cs(10*i)[1]) for i in range(0, 37, 1)], colour="#33373c")
def draw(v, p, dy=0, du=0, bar=False):
    t, c = p["part"], hue(p["part"])
    if t in ("PC-302", "PC-303"):
        s = -1 if t == "PC-302" else 1; y0, y1 = sorted((54*s, 60*s)); ringed(v, 195, y0, y1, c, [], 212)
        for a, w in ((45, 38), (105, 20), (225, 20), (345, 20), (270, 40)): block(v, K.B(a, 208, 297, -w, w, y0, y1), c, n=4)
        if s < 0 and not bar: block(v, K.B(45, 212, 262, -15, 15, -60.6, -59.9), "#22201e", n=2); block(v, K.B(45, 262, 297, -34, 8, -60.6, -59.9), "#22201e", n=2)
        for a in K.STRAPS: block(v, K.B(a, 284, 298, -15, 15, *sorted((s*59.9, s*60.6))), "#26282b")
    elif t == "PC-307": ringed(v, 201, -54, -50 if bar else 54, c, [], 246, () if bar else [-54+9*i for i in range(13)])
    elif t == "PC-309":
        for y0, y1, foot in ((-54, -27, 300), (-27, 27, 284), (27, 54, 300)): ringed(v, 255, y0, y1, c, [(45, 7, 274), (270, 3.4, foot)]+[(a, 3, 298) for a in K.STRAPS], 300, [y0+9*i for i in range(round((y1-y0)/9)+1)])
    elif t == "PC-308":
        v.arc = 15; v.ring(.246, .250, 12.946, 13.054, c, 50, 400)
        for a in range(67, 384, 15): v.arc = 1; v.ring(.250, .255, 12.946, 13.054, "#cfc8b8", a-.8, a+.8, lines=False)
    elif t == "PC-301": v.arc = 15; v.ring(.190, .198, 12.946, 13.054, c, 226.6, 583.4); [v.ring(.190, .195, a, b, "#b9c0c6", 226.6, 583.4) for a, b in ((12.940, 12.946), (13.054, 13.060))]
    elif t == "PC-304": v.arc = 10; s = p["add"][0]; v.ring(.1925, .199, 13-s.y1/1000, 13-s.y0/1000, c, 228, 582)
    elif t == "PC-313":
        for s in p["add"]:
            if isinstance(s, R): v.arc = 3; v.ring(.298, .300, 12.94, 13.06, c, s.mid-s.half, s.mid+s.half)
            else: block(v, s, c)
    elif t == "PC-314": [block(v, b, c) for b in (K.B(270, 284, 288, -17, 17, -27, 27), K.B(270, 288, 299, -17, -13, -27, 27), K.B(270, 288, 299, 13, 17, -27, 27), K.B(270, 288, 299, -13, 13, -27, -22), K.B(270, 288, 299, -13, 13, 22, 27))]
    elif t == "PC-312":
        block(v, K.B(45, 276, 298, -33, 33, -53.5, 53.5), c, dy, du, 6)
        for y in (-35, 35): disc(v, 298.4+du, y, 16.3, "#1d1f22")
    elif t == "PC-322":
        for s in p["add"][1:]: block(v, s, c, edge=False)
        s = p["add"][0]; v.arc = 24; u, w = cs(45); C.rod(v, *((C.AX+q*u/1000, C.AY+q*w/1000, 13-s.y/1000) for q in (s.r0, s.r1)), s.r1 and .017, c, 14); disc(v, 307.9, -35, 12.2, "#5d3513")
    else:
        for s in p["add"]:
            if isinstance(s, K.B): block(v, s, c, dy, du, 2)
            elif isinstance(s, D):
                u, w = cs(s.a); v.arc = 24; C.rod(v, *((C.AX+(r+du)*u/1000, C.AY+(r+du)*w/1000, 13-(s.y+dy)/1000) for r in (s.r0, s.r1)), s.r/1000, c, 14)
            else: v.arc = 24 if s.r1 > 25 else 30; v.ring(s.r0/1000, s.r1/1000, 13-(s.y1+dy)/1000, 13-(s.y0+dy)/1000, c, d=(s.c[0]/1000, s.c[1]/1000, 0))
        if t in ("PC-310", "PC-311"): y = -35 if t == "PC-310" else 35; disc(v, 300.4+du, y, 13, "#5d3513")
        if t == "PC-316": [disc(v, 346.3+du, y, 22, "#17181a") for y in K.PLUGS]
        if t == "PC-321": disc(v, 346.3+du, -35, 22, "#17181a")
        if t == "PC-315": [disc(v, 327.3+du, y, 12, "#5d3513") for y in K.PLUGS]
        if t == "PC-317": [disc(v, 309.3+du, y, 12, "#0c0d0e") for y in K.PLUGS]
def front(v, p):
    """In the finished coil: cheeks, straps, tube and screws win over the copper just behind them."""
    k = len(v.items); draw(v, p, bar=True); up = {"PC-301": .04, "PC-302": .05, "PC-304": .07, "PC-306": .06, "PC-312": .02, "PC-313": .07, "PC-320": .12}.get(p["part"], 0); v.items[k:] = [(i[0]+up, *i[1:]) for i in v.items[k:]]
def disc(v, u, y, r, colour):
    c, d = cs(45); k = len(v.items); v.face([at(u*c-r*cs(20*i)[0]*d, y+r*cs(20*i)[1], u*d+r*cs(20*i)[0]*c) for i in range(18)][::-1], colour); v.edge([at(u*c-r*cs(20*i)[0]*d, y+r*cs(20*i)[1], u*d+r*cs(20*i)[0]*c) for i in range(19)]); v.items[k:] = [(i[0]+.05, *i[1:]) for i in v.items[k:]]
def small(v): v.items = [(round(i[0]/.008), *i[1:]) for i in v.items]; v.items.sort(key=lambda i: (i[0], i[1][0] == 's', i[1])); return v.svg()      # near-equal depths share a path: a smaller file
def item(cx, cy, k, parts, mid, az, el): v = C.View(cx, cy, k*1000, at(*mid), az, el, arc=15, step=.12); [draw(v, p) for p in parts]; return '<g transform="scale(.5)" stroke-width="2">%s</g>' % small(v)
C.trail = Q.C.trail

def apart():
    W, Hh = 1760, 1330; o = [words(20, 30, "PC-130 Coil, PC-131 Lead and earth cap: pulled apart", 19, "start", True), words(20, 50, "Rear cheek at the left, then in the order they go on. Counts are for all four coils, four leads and the cap.", 13, "start")]
    row = [("PC-304", 0), ("PC-302", 0), ("PC-306", 0), ("PC-301", 0), ("PC-305", 0)], [("PC-307", 0), ("PC-308", 0), ("PC-309", 0), ("PC-303", 0)]
    for j, L in enumerate(row):
        for i, (t, k) in enumerate(L):
            x = W*(i+.5)/len(L); y = 215+j*325; small = t == "PC-306"; o.append(item(x, y, .95 if small else .42, [get(t)[0]], (180, -57, 180) if small else (0, 0, 0), -128 if t in ("PC-302", "PC-306", "PC-304") else -52, 16)); o.append(tag(x, y+158, t))
    small = [("PC-310", 1.5, (206, -35, 206)), ("PC-311", 1.5, (203, 0, 203)), ("PC-F8X16", 3, None), ("PC-312", 1.2, (204, 0, 204)), ("PC-314", 1.7, (0, 0, -292)), ("PC-313", 1.1, None), ("PC-320", 1.5, (249, 35, 249)), ("PC-319", 1.5, (224, 35, 224)), ("PC-318", 1.6, (214, 35, 214))]
    for i, (t, k, m) in enumerate(small):
        x = W*(i+.5)/len(small); y = 825; p = get(t)[0]
        if t == "PC-313": p = get(t)[2]; c, d = cs(345); m = (292*c, 0, 292*d)
        if t == "PC-F8X16": s = p["add"][0]; m = (s.c[0], -52, s.c[1])
        o.append(item(x, y, k, [p], m, 10 if t in ("PC-312", "PC-310", "PC-311") else 35, -30 if t == "PC-314" else 25)); o.append(tag(x, 935, t))
    for i, (t, k, m) in enumerate([("PC-317", .95, (215, 160, 215)), ("PC-315", .95, (225, 160, 225)), ("PC-316", .95, (230, 160, 230)), ("PC-321", .95, (230, -35, 230)), ("PC-322", 1.1, (224, -85, 224))]):
        x = (210, 590, 980, 1330, 1590)[i]; o.append(item(x, 1130, k*1.1, [get(t)[0]], m, 14, 26)); o.append(tag(x, 1290, t))
    save("coil-apart.svg", W, Hh, "".join(o)); print("named %d of %d" % (len(named), len(COUNT)), sorted(set(COUNT)-named))

def band(s, a):
    if isinstance(s, K.B): return [(s.u0, min(s.u1, s.rmax), s.y0, s.y1)] if s.a == a and s.v0 < 0 < s.v1 else []
    if isinstance(s, D): return [(s.r0, s.r1, s.y-s.r, s.y+s.r)] if s.a == a else []
    if s.at: return [(s.at[0]-s.r1, s.at[0]-s.r0, s.y0, s.y1), (s.at[0]+s.r0, s.at[0]+s.r1, s.y0, s.y1)] if s.at[1] == a else []
    return [(s.r0, s.r1, s.y0, s.y1)] if s.mid is None or abs((a-s.mid+180) % 360-180) < s.half else []
def section(p, a, xy):
    """heart_pictures' cut, with round holes along the line kept."""
    q = dict(p, add=[R(s.r0, s.r1, s.y-s.r, s.y+s.r) if isinstance(s, D) else s for s in p["add"]], cut=[R(s.r0, s.r1, s.y-s.r, s.y+s.r) if isinstance(s, D) else s for s in p["cut"]]) if a == 45 else dict(p, add=[s for s in p["add"] if not isinstance(s, D)], cut=[s for s in p["cut"] if not isinstance(s, D)])
    return Q.cut(q, a, xy)
def together():
    global named; named = set(); W, Hh = 1880, 1010; Q.band = band; Q.hue = hue
    o = [words(20, 30, "PC-130 Coil, PC-131 Lead and earth cap: put together", 19, "start", True), words(20, 50, "Left: from the rear, near side. Middle: cut through both sockets (45° up, 225° down). Right: the rear face.", 13, "start")]
    v = C.View(268, 425, 860, at(0, 60, 0), 50, 24, arc=12, step=.1); [front(v, p) for p in COIL if p["part"] in ("PC-301", "PC-302", "PC-304", "PC-306", "PC-307", "PC-309", "PC-312", "PC-313", "PC-314")]; [front(v, p) for p in LEAD if p["part"] in ("PC-316", "PC-320")]; [front(v, p) for p in CAP if p["part"] in ("PC-321", "PC-320", "PC-322")]
    o.append('<g transform="scale(.5)" stroke-width="2">%s</g>' % small(v)); o.append(words(290, 860, "The rearmost coil: lead forward, earth cap behind", 13))
    k, x0, cu, cd = 2.0, 870, 830, 330; up = lambda y, r: (x0+(y+60)*k, cu-(r-180)*k*1.75); dn = lambda y, r: (x0+(y+60)*k, 700+(r-190)*k)
    for p in COIL+LEAD+CAP:
        o.append(section(p, 45, lambda y, r: (x0+(y+60)*k, 640-(r-190)*k*1.6)))
        if p["part"] not in ("PC-316", "PC-315"): o.append(section(p, 225, dn))
    o.append(words(x0+120, 672, "bore, r 190", 12)); X = lambda y: x0+(y+60)*k; U = lambda r: 640-(r-190)*k*1.6; V = lambda r: 700+(r-190)*k
    left = [("PC-321", -52, 340, 100), ("PC-322", -143, 316, 215), ("PC-310", -48, 285, 290), ("PC-312", -4, 288, 340), ("PC-309", -40, 262, 390), ("PC-307", -40, 225, 510), ("PC-306", -57, 240, 570)]
    for t, y, r, ty in left: o.append(Q.lead(X(y), U(r), x0-184, ty+4)); o.append(tag(x0-190, ty, t, "end"))
    o.append(Q.lead(X(-30), V(248), x0-184, 820)); o.append(tag(x0-190, 816, "PC-308", "end"))
    top = [("PC-320", 35, 353, 130), ("PC-319", 35, 330, 290), ("PC-316", 130, 340, 440), ("PC-315", 180, 318, 590)]
    for t, y, r, dx in top: o.append(Q.lead(X(y), U(r), x0+dx, 98)); o.append(tag(x0+dx, 78, t))
    right = [("PC-317", 80, 304, 330), ("PC-318", 46, 303, 385), ("PC-311", 49, 292, 440), ("PC-303", 57, 250, 495), ("PC-305", 30, 199.5, 550), ("PC-301", 20, 194, 605), ("PC-304", 58, 196, 660)]
    for t, y, r, ty in right: o.append(Q.lead(X(y), U(r), x0+355, ty+4)); o.append(tag(x0+361, ty, t, "start"))
    o.append(Q.lead(X(0), V(299), x0+120, 945)); o.append(tag(x0+120, 962, "PC-313"))
    cx, cy, f = 1640, 640, .72; pt = lambda r, a: (cx+r*f*cs(a)[0], cy-r*f*cs(a)[1])
    def sector(r0, r1, a0, a1, c): L = 1 if a1-a0 > 180 else 0; (a, b), (d, e), (g, h), (i, j) = pt(r1, a0), pt(r1, a1), pt(r0, a1), pt(r0, a0); return '<path d="M%.1f %.1fA%.1f %.1f 0 %d 0 %.1f %.1fL%.1f %.1fA%.1f %.1f 0 %d 1 %.1f %.1fz" fill="%s" stroke="#33373c"/>' % (a, b, r1*f, r1*f, L, d, e, g, h, r0*f, r0*f, L, i, j, c)
    def poly(a, u0, u1, v0, v1, c): d, e = cs(a); return '<path d="M%sz" fill="%s" stroke="#1d1f22"/>' % ("L".join("%.1f %.1f" % (cx+f*(u*d-w*e), cy-f*(u*e+w*d)) for u, w in ((u0, v0), (u1, v0), (u1, v1), (u0, v1))), c)
    cu2 = hue("PC-309"); o += [sector(201, 246, 0, 359.9, cu2), sector(246, 255, 0, 359.9, hue("PC-308")), sector(255, 300, 0, 359.9, cu2), sector(190, 195, 0, 359.9, "#7f8992")]
    for a, w in ((45, 38), (105, 20), (225, 20), (345, 20), (270, 40)): o.append(poly(a, 205, 297.5, -w, w, hue("PC-302")))
    o += [sector(195, 212, 0, 359.9, hue("PC-302")), sector(193, 198.5, 228, 582, hue("PC-304")), poly(45, 212, 262, -15, 15, hue("PC-306")), poly(45, 262, 297, -34, 8, hue("PC-306")), poly(270, 284, 288, -17, 17, hue("PC-314"))]
    for a in K.STRAPS: o.append(poly(a, 284, 300, -15, 15, hue("PC-313")))
    o += [poly(270, 288, 300, -13, 13, C.BG), poly(45, 300.5, 346, -35, 35, hue("PC-321")), poly(45, 347, 359, -5, 5, hue("PC-320"))]; d, e = cs(45)
    for w in (-25, 25): o.append('<circle cx="%.1f" cy="%.1f" r="%.1f" fill="#565c63" stroke="#111"/><circle cx="%.1f" cy="%.1f" r="2" fill="#111"/>' % (cx+f*(286*d-w*e), cy-f*(286*e+w*d), 8*f, cx+f*(286*d-w*e), cy-f*(286*e+w*d)))
    # labels on the rear face
    for t, (u, w, a), (tx, ty) in (("PC-F8X16", (286, 25, 45), (1795, 330)), ("PC-302", (250, 10, 105), (1510, 375)), ("PC-314", (286, 0, 270), (1640, 900)),):
        g, h = cs(a); o.append(Q.lead(cx+f*(u*g-w*h), cy-f*(u*h+w*g), tx, ty+18 if ty < cy else ty-14)); o.append(tag(tx, ty, t))
    save("coil-together.svg", W, Hh, "".join(o)); print("named %d of %d" % (len(named), len(COUNT)), sorted(set(COUNT)-named))
if __name__ == "__main__": apart(); together()
