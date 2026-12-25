#!/usr/bin/env python3
"""Draws door-apart.svg and door-together.svg from the pieces in door_checks.py: real cuts through real shapes.
Run: python3 design/torso/core/door_pictures.py"""
import csv, math, os, sys
sys.dont_write_bytecode = True
import door_checks as D
HERE = os.path.dirname(os.path.abspath(__file__)); ROWS = {r["part_id"]: r for r in csv.DictReader(open(os.path.join(HERE, "rows-door.csv")))}
INK = {"gunmetal": "#6d747c", "dark steel": "#3c4148", "bright steel": "#c3cad1", "ochre": "#dd9a1c", "bronze": "#b87843", "black rubber": "#17191c", "dark amber glass": "#f0a63a"}
def loops(cells):
    """Outlines of a set of grid cells."""
    e = {}
    for i, j in cells:
        for a, b, n in (((i, j), (i+1, j), (i, j-1)), ((i+1, j), (i+1, j+1), (i+1, j)), ((i+1, j+1), (i, j+1), (i, j+1)), ((i, j+1), (i, j), (i-1, j))):
            if n not in cells: e.setdefault(a, []).append(b)
    out = []
    while e:
        a = next(iter(e)); path = [a]
        while a in e:
            b = e[a].pop(); e[a] or e.pop(a); a = b; path.append(a)
        out.append(path)
    return out
def thin(p, tol):
    if len(p) < 3: return p
    a, b = p[0], p[-1]; L = math.dist(a, b)
    f = (lambda q: math.dist(q, a)) if L == 0 else (lambda q: abs((b[0]-a[0])*(q[1]-a[1])-(b[1]-a[1])*(q[0]-a[0]))/L)
    k = max(range(1, len(p)-1), key=lambda i: f(p[i])); return [a, b] if f(p[k]) <= tol else thin(p[:k+1], tol)[:-1]+thin(p[k:], tol)
def cut(test, box, step, X, Y, scale):
    """Path of the cells where test(p, q) holds; X, Y place it on the page."""
    a0, a1, b0, b1 = box; cells = {(i, j) for i in range(int((a1-a0)/step)+1) for j in range(int((b1-b0)/step)+1) if test(a0+(i+.5)*step, b0+(j+.5)*step)}
    return "".join("M"+"L".join("%.1f %.1f" % (X+scale*(a0+i*step), Y-scale*(b0+j*step)) for i, j in thin(l, .8)[:-1])+"Z" for l in loops(cells) if len(l) > 6)
def ink(i): return INK[ROWS[i]["finish"]]
def shape(i, d): return '<path d="%s" fill="%s"/>' % (d, ink(i)) if d else ""
def text(x, y, s, size=13, anchor="middle", weight=400, fill="#1c2733"): return '<text x="%.0f" y="%.0f" font-size="%s" text-anchor="%s" font-weight="%d" fill="%s">%s</text>' % (x, y, size, anchor, weight, fill, s)
def save(name, w, h, body):
    s = '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 %d %d" font-family="Helvetica, Arial, sans-serif"><rect width="100%%" height="100%%" fill="#f4f1ea"/><g stroke="#14181d" stroke-width=".7" fill-rule="evenodd">%s</g></svg>' % (w, h, "\n".join(b for b in body if b).replace("<text", '<text stroke="none"'))
    open(os.path.join(HERE, name), "w").write(s); print(name, len(s)//1024, "KB")

def apart():
    P = {}; [P.setdefault(p[0], p) for p in D.pieces(0)]
    # row: title, scale, [(id, plane, fixed value)]: "f" looks along the axis at a depth, "s" is a cut on the piece's own line, "p" one across it
    rows = [("Lever, in the order it goes on", .62, [("PC-550", "s", 0), ("H-12050", "s", 0), ("PC-551", "s", 0), ("PC-552", "s", 0), ("PC-553", "s", 0), ("PC-554", "s", 0), ("PC-555", "f", 195), ("PC-556", "f", 210)]),
            ("Shaft and disc", .75, [("PC-530", "s", 0), ("PC-532", "s", 0), ("PC-531", "s", 0), ("PC-533", "f", 45), ("PC-534", "f", 52)]),
            ("One latch, of eight", .85, [("PC-520", "s", 0), ("PC-521", "s", 0), ("PC-522", "s", 0), ("PC-523", "s", 0), ("PC-524", "f", 24), ("PC-D12025", "f", 21), ("PC-525", "s", 0), ("PC-H8020", "s", 0)]),
            ("Snatch springs, under the front cover", .75, [("PC-540", "f", 10), ("PC-541", "f", 7), ("PC-F12025", "s", 0), ("PC-542", "s", 0), ("PC-544", "s", 0), ("PC-543", "s", 0), ("PC-545", "f", -3)]),
            ("One window, of eight", 1.1, [("PC-511", "f", 1), ("PC-512", "f", 10), ("PC-513", "f", 2), ("PC-F8016", "s", 0)]),
            ("One hinge, of two", 1.1, [("PC-507", "f", 60), ("PC-508", "f", 53), ("PC-509", "f", 60), ("PC-510", "s", -22), ("H-12040", "s", 0), ("W-12", "p", 348)]),
            ("Rim", .42, [("PC-502", "f", 50), ("PC-503", "f", 50), ("PC-504", "f", 58), ("PC-505", "f", 40), ("PC-506", "s", 0)]),
            ("Plate and rubbers", .28, [("PC-501", "f", 5), ("PC-514", "f", 5), ("PC-515", "f", 5)])]
    W, y, out, seen = 1500, 62, [text(30, 40, "PC-150 pressure door, apart: 208 pieces", 24, "start", 700)], set()
    for title, s, items in rows:
        cells = []
        for i, plane, at in items:
            b, f = P[i][4], P[i][5]
            if i == "PC-D12025": b, f = (-6, 6, -12.5, 12.5, 0, 0), lambda u, w, d: True
            elif i == "PC-508": f = lambda u, w, d, g=f: g(u, w, 60)
            if plane == "s" and i == "PC-510": box, test = (b[0], b[1], b[4], b[5]), lambda p, q, f=f, at=at: f(p, at, q)
            elif plane == "s": box, test = (b[0], b[1], b[4], b[5]), lambda p, q, f=f: f(p, .01, q)
            elif plane == "p": box, test = (b[2], b[3], b[4], b[5]), lambda p, q, f=f, at=at: f(at, p, q)
            else: box, test = (b[0], b[1], b[2], b[3]), lambda p, q, f=f, at=at: f(p, q, at)
            cells.append((i, box, test, max(s*(box[1]-box[0]), 7.0*max(len(D.S[i][0] if i in D.S else D.SHARED[i][0]), 11)+8)))
        H = max(s*(c[1][3]-c[1][2]) for c in cells); gap = min(46, (W-60-sum(c[3] for c in cells))/max(1, len(cells)-1)); x = 30
        if title == "Plate and rubbers": gap = 60
        out += [text(30, y+22, title, 16, "start", 700)]; mid = y+36+H/2
        out.append('<path d="M30 %.0fH%.0f" stroke="#9aa3ab" stroke-dasharray="9 5" fill="none"/>' % (mid, 30+sum(c[3] for c in cells)+gap*(len(cells)-1)))
        for i, b, test, w in cells:
            step = max(.7/s*.9, .35); out.append(shape(i, cut(test, b, step, x+w/2-s*(b[0]+b[1])/2, mid+s*(b[2]+b[3])/2, s)))
            n = D.S[i][:2] if i in D.S else D.SHARED[i]; out += [text(x+w/2, y+36+H+17, i, 13, weight=700), text(x+w/2, y+36+H+32, "%s%s" % (n[0], " ×%d" % n[1] if n[1] > 1 else ""), 12)]; seen.add(i); x += w+gap
        y += H+84
    assert seen == set(ROWS), set(ROWS)-seen
    save("door-apart.svg", W, y, out)

def together():
    P0, UPP, out, seen = D.pieces(0), D.pieces(D.TURN), [text(30, 40, "PC-150 pressure door, together", 24, "start", 700)], []
    corners = lambda p: [(*D.world(p, u, w), d) for u in p[4][:2] for w in p[4][2:4] for d in p[4][4:]]
    def panel(title, X, Y, s, step, box, to3, to2, P, names, left, right, top, pitch=30, only=None, order=None):
        """A cut. to3 turns page (p, q) into door (x, y, d), to2 does the reverse. Names go in columns at `left` and `right`."""
        out.append(text(left-150 if left else X+s*box[0], Y-s*box[3]-26, title, 16, "start", 700)); marks = {}
        for p in sorted(P, key=order) if order else P:
            if only and not only(p): continue
            c = [to2(*q) for q in corners(p)]; b = (max(box[0], min(q[0] for q in c)-1), min(box[1], max(q[0] for q in c)+1), max(box[2], min(q[1] for q in c)-1), min(box[3], max(q[1] for q in c)+1))
            if b[0] >= b[1] or b[2] >= b[3]: continue
            hit = []
            def test(u, v):
                g = D.within(p, *to3(u, v, p)); g and hit.append((u, v)); return g
            path = cut(test, b, step, X, Y, s); out.append(shape(p[0], path))
            if path and p[0] in names: m = hit[len(hit)//2]; marks.setdefault(p[0], []).append((X+s*m[0], Y-s*m[1]))
        for side, x in ((0, left), (1, right)):
            mine = [(names[i], i) for i in names if names[i][0] == side]
            for k, ((_, pick), i) in enumerate(sorted(((names[i], i) for _, i in mine), key=lambda v: 0)):
                assert i in marks, (title, i); m = sorted(marks[i], key=lambda q: q[0])[pick]; mine[k] = (m, i)
            for k, (m, i) in enumerate(sorted(mine, key=lambda v: v[0][1])):
                y = top+k*pitch; n = D.S[i][0] if i in D.S else D.SHARED[i][0]; e = x+(4 if side == 0 else -4)
                out.append('<path d="M%.0f %.0fL%.1f %.1f" stroke="#1d5fae" fill="none"/><circle cx="%.1f" cy="%.1f" r="2.4" fill="#1d5fae" stroke="#fff"/>' % (e, y-4, *m, *m))
                out.append(text(x, y, "<tspan font-weight=\"700\">%s</tspan> %s" % (i, n), 12, "end" if side == 0 else "start")); seen.append(i)
    # behind
    face = lambda u, v, p: (u, v, {"PC-551": 185, "PC-533": 45, "PC-555": 195, "PC-513": 1, "PC-511": 19, "PC-524": 30, "PC-520": 60}.get(p[0], (p[4][4]+p[4][5])/2))
    vis = ("PC-501", "PC-502", "PC-503", "PC-504", "PC-505", "PC-507", "PC-511", "PC-520", "PC-522", "PC-523", "PC-524", "PC-533", "PC-550", "PC-551", "PC-552", "PC-553", "PC-554", "PC-556", "PC-H8020", "PC-510")
    panel("From behind, latched", 480, 500, .72, 2.2, (-450, 450, -420, 420), lambda u, v, p: face(u, v, p) if p[0] != "PC-511" or p[5](130, 0, 19) else (0, 0, -99), lambda x, y, d: (x, y), P0,
          {"PC-502": (0, 0), "PC-501": (0, 0), "PC-H8020": (0, 0)}, 160, 0, 200, 120, lambda p: p[0] in vis, lambda p: p[4][5]+(9 if p[0] == "PC-520" else 0))
    # along the lever and two latches
    c, n = math.cos(math.radians(-22.5)), math.sin(math.radians(-22.5))
    panel("Cut along the lever, latched. Front face below, lever above", 780, 1185, 1.32, 1, (-440, 420, -12, 222), lambda u, v, p: (u*c, u*n, v), lambda x, y, d: (x*c+y*n, d), P0,
          {**{i: (0, 0) for i in ("PC-520", "PC-521", "PC-522", "PC-523", "PC-524", "PC-525", "PC-514", "PC-515", "PC-532", "PC-550", "PC-555")},
           **{i: (1, -1) for i in ("PC-556", "PC-552", "PC-553", "PC-554", "PC-551", "PC-534", "PC-533", "PC-531", "PC-530", "PC-F12025", "PC-541", "PC-545")}}, 175, 1365, 900, 30)
    # front works, lever up
    panel("Under the front cover, lever up", 1080, 330, 1.5, .8, (-108, 108, -108, 108), lambda u, v, p: (u, v, 8.2 if p[0] == "PC-540" else 4), lambda x, y, d: (x, y), UPP,
          {"PC-540": (1, 0), "PC-542": (1, 0), "PC-543": (1, 0), "PC-544": (1, 0), "PC-D12025": (1, 0)}, 0, 1275, 230, 45, lambda p: p[0] != "PC-515", lambda p: p[0] != "PC-540")
    # window and rim
    c2 = math.sqrt(.5)
    panel("Cut through a window and a rim block", 890, 690, 1.5, .8, (100, 400, -12, 84), lambda u, v, p: (u*c2, u*c2, v), lambda x, y, d: ((x+y)*c2, d), P0,
          {"PC-511": (1, 0), "PC-512": (1, 0), "PC-513": (1, 0), "PC-506": (1, 0)}, 0, 1505, 590, 30)
    # lever root, 14 aside; F8 screw
    panel("Lever's root, 14 mm aside", 1490, 440, 1.0, 1, (-5, 130, 50, 210), lambda u, v, p: (u*c-14*n, u*n+14*c, v), lambda x, y, d: (x*c+y*n, d), P0, {"H-12050": (1, 0)}, 0, 1500, 440, 30)
    c3, n3 = math.cos(math.radians(112.5)), math.sin(math.radians(112.5))
    # hinge, bar
    panel("Hinge, cut at the screws", 640, 1620, 1.35, .9, (-450, -320, -135, 135), lambda u, v, p: (u, v, 57.5), lambda x, y, d: (x, y), P0, {"PC-504": (1, 0), "PC-507": (1, 0), "PC-508": (1, 0), "PC-509": (1, 0), "PC-510": (1, 0), "W-12": (1, -1), "H-12040": (1, 0)}, 0, 260, 1520, 34, lambda p: D.turn(*D.world(p, 380, 0), 180)[0] > 0 or True)
    panel("Grab bar", 240, 1620, 1.35, .9, (300, 400, -135, 135), lambda u, v, p: (u, v, 40), lambda x, y, d: (x, y), P0, {"PC-503": (1, 0), "PC-505": (1, 0)}, 0, 800, 1600, 34)
    panel("Window screw", 780, 1590, 1.8, .7, (105, 155, -4, 22), lambda u, v, p: (u*c3, u*n3, v), lambda x, y, d: (x*c3+y*n3, d), P0, {"PC-F8016": (1, 0)}, 0, 1085, 1575, 30)
    assert sorted(seen) == sorted(ROWS), (set(ROWS)-set(seen), [i for i in seen if seen.count(i) > 1])
    save("door-together.svg", 1720, 1830, out)
if __name__ == "__main__": apart(); together()
