#!/usr/bin/env python3
"""Draws PC-140 pulled apart and put together from heart_checks.py's solids. Run: python3 design/torso/core/heart_pictures.py"""
import math, os
import core_pictures as C, heart_checks as H
C.trail = lambda q: (lambda p: "M%d %dl" % p[0]+" ".join("%d %d" % (b[0]-a[0], b[1]-a[1]) for a, b in zip(p, p[1:])))([(round(2*x), round(2*y)) for x, y in q])       # half pixels, whole numbers: half the file
HERE = os.path.dirname(os.path.abspath(__file__)); INK, BG = C.INK, "#f8f6f1"
HUE = {"gunmetal": "#7f8992", "copper": "#d08a4c", "bright steel": "#ccd3d8", "red": "#c9402c", "dark steel": "#565c63", "white ceramic": "#f3efe4", "amber glass": "#ffc04d", "black rubber": "#2c2e31", "ochre": "#e0a100"}
hue = lambda t: HUE.get(H.INFO[t][1], HUE["dark steel"]); P = H.pieces(); COUNT = {}
for p in P: COUNT[p["part"]] = COUNT.get(p["part"], 0)+1
def words(x, y, t, size=13, anchor="middle", bold=False, colour=INK): return '<text x="%.0f" y="%.0f" font-size="%d" text-anchor="%s" fill="%s"%s>%s</text>' % (x, y, size, anchor, colour, ' font-weight="700"' if bold else "", t)
def tag(x, y, t, count=None, anchor="middle"): n = count or COUNT[t]; return words(x, y, H.INFO[t][0].replace(" x ", " × "), 13, anchor, True)+words(x, y+14, t+(" ×%d" % n if n > 1 else ""), 12, anchor)
def lead(x, y, a, b): return '<path d="M%.0f %.0fL%.0f %.0f" stroke="#5a6068" stroke-width="1"/><circle cx="%.0f" cy="%.0f" r="2.6"/>' % (x, y, a, b, x, y)
def save(name, w, h, body):
    s = '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 %d %d" width="%d" height="%d" font-family="Helvetica,Arial,sans-serif"><rect width="%d" height="%d" fill="%s"/>%s</svg>' % (w, h, w, h, w, h, BG, body)
    open(os.path.join(HERE, name), "w").write(s); print("%s %.0f KB" % (name, len(s.encode())/1024))

# ---- put together: a cut along the plane through 30 and 210 degrees ------------------------
def band(s, a):
    """What a solid shows on the half plane at angle a: (radius from, to, y0, y1)."""
    if isinstance(s, H.X): return []
    if isinstance(s, H.D): return [(s.r0, s.r1, s.y-s.r, s.y+s.r)] if s.a == a else []
    if s.at: return [(s.at[0]-s.r1, s.at[0]-s.r0, s.y0, s.y1), (s.at[0]+s.r0, s.at[0]+s.r1, s.y0, s.y1)] if s.at[1] == a else []
    return [(s.r0, s.r1, s.y0, s.y1)] if s.mid is None or abs((a-s.mid+180) % 360-180) < s.half else []
def cut(p, a, xy):
    add = [b for s in p["add"] for b in band(s, a)]; off = [b for s in p["cut"] if not isinstance(s, H.D) for b in band(s, a)]
    if not add: return ""
    ys = sorted({v for b in add+off for v in b[2:]}); rs = sorted({max(0, v) for b in add+off for v in b[:2]}); on = lambda i, j: 0 <= i < len(ys)-1 and 0 <= j < len(rs)-1 and any(b[0] <= (rs[j]+rs[j+1])/2 <= b[1] and b[2] <= (ys[i]+ys[i+1])/2 <= b[3] for b in add) and not any(b[0] <= (rs[j]+rs[j+1])/2 <= b[1] and b[2] <= (ys[i]+ys[i+1])/2 <= b[3] for b in off)
    fill, line = "", ""
    for i in range(len(ys)-1):
        j = 0
        while j < len(rs)-1:
            if on(i, j):
                k = j
                while on(i, k): k += 1
                (x0, y0), (x1, y1) = xy(ys[i], rs[j]), xy(ys[i+1], rs[k]); fill += "M%.1f %.1fH%.1fV%.1fH%.1fz" % (x0, y0, x1, y1, x0); j = k
            else: j += 1
    for i in range(len(ys)):
        for j in range(len(rs)):
            if j < len(rs)-1 and on(i, j) != on(i-1, j): (x, y), (_, v) = xy(ys[i], rs[j]), xy(ys[i], rs[j+1]); line += "M%.1f %.1fV%.1f" % (x, y, v)
            if i < len(ys)-1 and on(i, j) != on(i, j-1) and rs[j] > 0: (x, y), (u, _) = xy(ys[i], rs[j]), xy(ys[i+1], rs[j]); line += "M%.1f %.1fH%.1f" % (x, y, u)
    c = hue(p["part"]); return '<path d="%s" fill="%s" stroke="%s" stroke-width=".4"/><path d="%s" stroke="#33373c" stroke-width=".9" fill="none"/>' % (fill, c, c, line)
def together():
    W, Hh, k, cy = 1760, 860, 1.22, 445; x0 = 100; px = lambda y: x0+(y+1055)*k
    up = lambda y, r: (px(y), cy-r*k); dn = lambda y, r: (px(y), cy+r*k); o = []
    o.append('<rect x="%.0f" y="%.0f" width="%.0f" height="%.0f" fill="#ffe9b8"/>' % (px(-955), cy-140*k, (955+30)*k, 280*k))
    for p in P:
        if p["part"] in ("PC-429",): continue
        for a, f in ((30, up), (210, dn)): o.append(cut(p, a, f))
    arc = px(-600), px(-140); o.append('<path d="M%.0f %.0fC%.0f %.0f %.0f %.0f %.0f %.0fS%.0f %.0f %.0f %.0f" stroke="#ff8a00" stroke-width="13" stroke-linecap="round" fill="none" opacity=".55"/><path d="M%.0f %.0fH%.0f" stroke="#fff6d8" stroke-width="4"/>' % (arc[0]+6, cy, arc[0]+120, cy-9, arc[0]+190, cy+9, arc[0]+280, cy, arc[1]-90, cy+7, arc[1]-6, cy, arc[0]+6, cy, arc[1]-6))
    g = lambda x, y, w, h, c: '<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" fill="%s" stroke="#33373c" stroke-width=".9"/>' % (x, y, w, h, c)
    bx = px(-1048); w = 26*k; o.append(g(bx, cy-149*k, w, 298*k, HUE["ochre"]))                        # grab bar and its screws, turned into the cut
    for s in (1, -1):
        for r0, r1, c, h in ((134.5, 164.5, "dark steel", 6), (162, 164.5, "black rubber", 12), (164.5, 176.5, "dark steel", 9)): y0, y1 = sorted((cy-s*r0*k, cy-s*r1*k)); o.append(g(px(-1035)-h*k, y0, 2*h*k, y1-y0, HUE[c]))
    top = [("PC-429", -1036, 60), ("PC-428", -979, 144), ("PC-401", -905, 168), ("PC-402", -735, 100), ("PC-406", -700, 80), ("PC-403", -683, 45), ("PC-404", -620, 6), ("PC-407", -585, 91), ("PC-408", -540, 112), ("PC-421", -375, 176), ("PC-F8016", -220, 177), ("PC-409", -380, 97), ("PC-420", -300, 172), ("PC-413", -270, 40),
           ("PC-416", -140, 145), ("PC-410", -60, 60), ("PC-411", -35, 91), ("PC-412", -13, 91), ("PC-418", 20, 91), ("PC-419", 42, 140), ("PC-430", 130, 118), ("PC-432", 170, 170), ("PC-435", 215, 15), ("PC-434", 240, 122)]
    low = [("PC-427", -964, 80), ("PC-415", -792.5, 144), ("PC-405", -674, 40), ("H-12030", -755, 118), ("PC-414", -100, 20), ("PC-417", -25, 15), ("W-12", -761.7, 109), ("H-12050", 68, 164), ("PC-423", 57, 59), ("PC-422", 72, 85), ("PC-425", 94, 30), ("PC-424", 130, 35), ("PC-426", 181.5, 41), ("PC-431", 200, 110), ("PC-433", 228, 145), ("PC-F12025", 241, 110)]
    for L, f, side in ((sorted(top, key=lambda t: t[1]), up, -1), (sorted(low, key=lambda t: t[1]), dn, 1)):
        rows = 3; step = 72 if side < 0 else 0; n = len(L); xs = []
        for i, (t, y, r) in enumerate(L): xs.append(f(y, r)[0])
        want = [70+i*(W-140)/(n-1) for i in range(n)] if side < 0 else [130, 300, 430, 570, 700]+[950+i*(W-1020)/(n-6) for i in range(n-5)]
        for i, ((t, y, r), w) in enumerate(zip(L, want)):
            yy = (cy-side*0-300-(i % 3)*36) if side < 0 else cy+300+(i % 3)*36; x, v = f(y, r); k0, k1 = (yy+20, 170) if side < 0 else (yy-13, 733); o.append('<path d="M%.0f %.0fV%.0fL%.0f %.0f" fill="none" stroke="#5a6068"/><circle cx="%.0f" cy="%.0f" r="2.6"/>' % (w, k0, k1, x, v, x, v)); o.append(tag(w, yy, t))
    o.append(words(20, 30, "PC-140 Heart: cut along its length, lit", 19, "start", True)); o.append(words(20, 50, "Grab bar drawn turned into the cut. Rear at the left, front contacts at the right. 1.30 m long, 0.36 across.", 13, "start"))
    save("heart-together.svg", W, Hh, "".join(o))

# ---- pulled apart: five rows, rear at the left -----------------------------------------------
def draw(v, p, dy):
    """One piece moved dy along Y. Notches and windows that matter to the look are drawn as separate blocks."""
    t, c = p["part"], hue(p["part"]); L = p["add"]
    if t == "PC-420": b = L[0]; ys = [b.y0]+[e for y in H.RINGS[::-1] for e in (y-12, y+12)]+[b.y1]; L = [H.R(164, 172, b.y0, b.y1, b.mid, 7)]+[H.R(172, 180, u, w, b.mid, 7) for u, w in zip(ys[::2], ys[1::2])]+L[1:]
    if t in ("PC-402", "PC-409"): h = L[-1] if t == "PC-409" else L[1]; r0, r1 = (56, 92) if t == "PC-409" else (42, 94); L = [s for s in L if s is not h]+[H.R(h.r0, r0, h.y0, h.y1), H.R(r1, h.r1, h.y0, h.y1)]+[H.R(r0, r1, h.y0, h.y1, a, 28) for a in H.POSTS]
    if t == "PC-401": L = L[:4]
    for s in L:
        if isinstance(s, H.D): u, w = H.cs(s.a); g = lambda r: (C.AX+(r*u-s.off*w)/1000, C.AY+(r*w+s.off*u)/1000, 13-(s.y+dy)/1000); C.rod(v, g(s.r0+60), g(s.r1+60), max(s.r, 4)/1000, c, 5); continue
        if isinstance(s, H.X):
            out = 45 if s.x0 > 0 else -45
            if s.r: C.rod(v, *((C.AX+(x+(out if t != "PC-429" else 0))/1000, C.AY+s.z/1000, 13-(s.y+dy)/1000) for x in (s.x0, s.x1)), s.r/1000, c, 5)
            else: v.box((C.AX+(s.x0+s.x1)/2000, C.AY, 13-(s.y+dy)/1000), ((s.x1-s.x0)/2000, s.h[1]/1000, s.h[0]/1000), c)
            continue
        v.arc = 18 if t == "PC-416" else 24 if s.r1 > 60 else 45 if s.r1 > 25 else 72; a0, a1 = (0, 360) if s.mid is None else (s.mid-s.half, s.mid+s.half)
        if s.mid is not None: v.arc = 24
        v.ring(s.r0/1000 if s.r1 > 13.4 else 0, s.r1/1000, 13-(s.y1+dy)/1000, 13-(s.y0+dy)/1000, c, a0, a1, (s.c[0]/1000, s.c[1]/1000, 0), lines=s.r1 > 125 and s.mid is None and t not in ("PC-401", "PC-402", "PC-415", "PC-428"))
    if t == "PC-435": v.arc = 30; v.ring(0, .030, 13-(246+dy)/1000, 13-(238+dy)/1000, HUE["copper"], lines=False)
ROWS = [[("PC-429 W-12 H-12030", 14), ("PC-428", 11), ("PC-427", 11), ("PC-415", 11), ("PC-401", 1), ("PC-402", 1), ("W-12", 1), ("H-12030", 1), ("PC-403", 2), ("PC-404", 2), ("PC-405", 2)],
        [("PC-406", 3), ("PC-407", "4a"), ("PC-408", "4a"), ("PC-407", "4b"), ("PC-409", 4), ("PC-407", "4c"), ("PC-408", "4b"), ("PC-407", "4d"), ("PC-410", 5), ("PC-411", 5), ("PC-412", 5), ("PC-418", 7)],
        [("PC-413", 6), ("PC-405", 7), ("PC-414", 7), ("PC-417", 7), ("PC-415", "8a"), ("PC-416", 8), ("PC-415", "8b")],
        [("PC-420", 9), ("PC-421 PC-F8016", 10), ("PC-419", 8), ("W-12", 9), ("H-12050", 9)],
        [("PC-423", 12), ("PC-422", 12), ("W-12", 12), ("H-12030", 12), ("PC-425", 13), ("PC-424", 13), ("PC-426", 13)],
        [("PC-431", 15), ("PC-432", 15), ("PC-430", 16), ("PC-433", 17), ("PC-434", 17), ("PC-F12025", 17), ("PC-435", 18)]]
def pick(names, page):
    n = int(str(page).rstrip("abcd")); q = [p for p in P if p["part"] in names.split() and p["page"] == n]
    if str(page) != str(n): j = "abcd".index(str(page)[-1]); each = 3 if names == "PC-407" else 1; q = q[j*each:(j+1)*each]
    return q
def apart():
    W, RH, sc = 1760, 345, .58; o = []; named = set(); Hh = 80+RH*len(ROWS)
    for i, row in enumerate(ROWS):
        G = [pick(*g) for g in row]; size = [max(p["y"][1] for p in g)-min(p["y"][0] for p in g) for g in G]
        gap = min(170, (2600-sum(size))/(len(G)-1)); y = -(sum(size)+gap*(len(G)-1))/2; v = C.View(W/2, 80+RH*i+RH/2, sc*1000, (C.AX, C.AY, 13), -24, 9, step=.9); spots = []
        for g, l in zip(G, size):
            lo = min(p["y"][0] for p in g)
            for p in g: draw(v, p, y-lo)
            e = lambda s: 45*(1 if s.x0 > 0 else -1) if isinstance(s, H.X) and s.r and g[0]["part"] == "PC-429" else 0
            spots.append({t: [v.p((C.AX+(q[0]+e(s))/1000, C.AY+q[2]/1000, 13-(q[1]+y-lo)/1000)) for p in g if p["part"] == t for s in p["add"] for q in s.points(60)] for t in {p["part"] for p in g}}); y += l+gap
        o.append('<g transform="scale(.5)" stroke-width="2">%s</g>' % v.svg()); every = [q for d in spots for c in d.values() for q in c]; shown = 0
        for (names, _), d in zip(row, spots):
            for t in names.split():
                if t in named or (names.startswith("PC-429") and t != "PC-429"): continue
                named.add(t); s = -1 if shown % 2 == 0 else 1; shown += 1; x, e = min(d[t], key=lambda q: s*-q[1]); x = min(W-75, max(75, x))
                near = [q[1] for q in every if abs(q[0]-x) < 75]; far = min(near)-42 if s < 0 else max(near)+34; o.append(lead(x, e, x, far+18 if s < 0 else far-13)); o.append(tag(x, far, t))
    o.append(words(20, 30, "PC-140 Heart: pulled apart", 19, "start", True)); o.append(words(20, 50, "Rear at the left. Top to bottom: rear end, stack, arc and glass, cage, feed-through, front end. Each part is named where it first shows; the count is for the whole heart.", 13, "start"))
    print("named %d of %d" % (len(named), len(COUNT)), sorted(set(COUNT)-named)); save("heart-apart.svg", W, Hh, "".join(o))
if __name__ == "__main__": apart(); together()
