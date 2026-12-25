#!/usr/bin/env python3
"""finished-back.jpg: the chest from behind with the core frame, at the lift and finished, drawn from the real pieces and the core's real door.
Run: python3 design/torso/chest/parts/back_picture.py"""
import math, os, sys
import kit
sys.path[:0] = [os.path.join(kit.HERE, "..", "..", "images"), os.path.join(kit.HERE, ".."), os.path.join(kit.HERE, "..", "..", "core")]
import ch01_guides as G, chest_pictures as C, core_checks as K, door_checks as D, door_pictures as DP
import coreframe as F
from PIL import Image

OTHERS = ("base", "dock", "skeleton", "sockets", "backs", "top", "belly", "neck")
CORNERS = ("k1", "k2", "k3", "k4")                            # the core frame's pages for the two corner covers
CZ, DARK, SCALE = F.ZC, (30, 31, 34), 4                      # SCALE: the renderer lets an edge show through .03 of its units
W, H = 788, 640

def real(sub, pages=None): return [f for p in sub.pieces if pages is None or p.page in pages for q in p.placed for f in q.faces()]
def every(sub): return real(sub)+([f for q in kit.across(sub) for f in q.faces()] if sub.units > 1 else [])      # the shoulder sockets are built twice

# --- holes: the kit cuts none, so they are dark patches, as front.mouth() does ---
def patch(pts, y): return ([(x, y, z) for x, z in pts], DARK, "soft")
def windows(k, y): x, z = F.WIN[k]; return [patch([(s*x+.090*math.cos(a*math.pi/16), z+.090*math.sin(a*math.pi/16)) for a in range(32)], y) for s in (1, -1)]
def inside():
    """Behind the dock's ring: the dark inside of the eight-sided opening."""
    r = (F.F+.045)/math.cos(math.pi/8); return [patch([(r*math.cos((a+.5)*math.pi/4), CZ+r*math.sin((a+.5)*math.pi/4)) for a in range(8)], -.945)]

# --- the core: its ring as a plain tube, its door from door_checks.py's own shapes ---
def ring(): return [f for f in real(kit.Sub("x", "x", (0, 0), (), [], [kit.Piece("x", "ring", "", [kit.rod((0, -1.14, CZ), (0, 1, 0), .11, K.RF, K.WELL, m=48)], "", "", "", mat="dark")]))]

def door(step=3.0):
    """Each piece of the shut door as a slab per 3 mm cell: its rear face, the walls down from it, and its outline."""
    out = []; at = lambda i, j, d: (i*step/1000, -1.06-d/1000, CZ+j*step/1000)
    for p in D.pieces(0):
        b, shape, col = p[4], p[5], tuple(int(DP.ink(p[0])[k:k+2], 16) for k in (1, 3, 5))
        if b[5] <= 3: continue                                # on the door's front face, never seen from behind
        xs, ys = zip(*(D.world(p, u, w) for u in b[:2] for w in b[2:4])); cells = {}
        for i in range(math.floor(min(xs)/step), math.ceil(max(xs)/step)):
            for j in range(math.floor(min(ys)/step), math.ceil(max(ys)/step)):
                u, w = D.local(p, (i+.5)*step, (j+.5)*step)
                if not (b[0] <= u <= b[1] and b[2] <= w <= b[3]): continue
                d = b[5]-.25
                while d >= b[4] and not shape(u, w, d): d -= 1.5
                if d < b[4]: continue
                e = b[4]+.25
                while e < d and not shape(u, w, e): e += 1.5
                cells[i, j] = (round(d), round(e))
        for i, j in sorted(cells, key=lambda c: (c[1], c[0])):       # rear faces, joined along each row
            d = cells[i, j][0]
            if cells.get((i-1, j), (None,))[0] == d: continue
            n = i+1
            while cells.get((n, j), (None,))[0] == d: n += 1
            out.append(([at(i, j, d), at(n, j, d), at(n, j+1, d), at(i, j+1, d)], col, "soft"))
        for (i, j), (d, e) in cells.items():
            for di, dj, a, c in ((1, 0, (i+1, j), (i+1, j+1)), (-1, 0, (i, j), (i, j+1)), (0, 1, (i, j+1), (i+1, j+1)), (0, -1, (i, j), (i+1, j))):
                o = cells.get((i+di, j+dj))
                if o and o[0] >= d: continue
                low = max(o[0], e) if o else e
                out.append(([at(*a, low), at(*c, low), at(*c, d), at(*a, d)], col, "soft"))
                if not o or d-o[0] > 4: out.append(([at(*a, d+.5), at(*c, d+.5)], col))      # two points: a line only
    return out

# --- panels ---
class Rope(C.Eye):
    """The player's eye on the rope; depth scaled so that hidden edges stay hidden."""
    def __call__(s, p): x, y, z = C.Eye.__call__(s, p); return x, y, 30*z
def scaled(fs): return [([(x*SCALE, y*SCALE, z*SCALE) for x, y, z in f[0]], *f[1:]) for f in fs]
def panel(title, fs, view):
    p = C.Panel(W, H, (255, 255, 255)); p.draw(fs, view); p.d.rectangle([0, 0, W*G.SS, 44*G.SS], fill=(255, 255, 255)); p.say(14, 10, title, 24, bold=True)
    return p.im.resize((W, H), Image.LANCZOS)
def square(title, fs): return panel(title, scaled(fs), G.View(180, 0, 232/SCALE, (W/2, H/2+56), (0, 0, CZ*SCALE)))
def fitted(title, fs, az, el):
    fs = scaled(fs); probe = G.View(az, el, 1, (0, 0), (0, 0, 0)); P = [probe(v) for f in fs for v in f[0]]
    xs, ys = [p[0]/G.SS for p in P], [p[1]/G.SS for p in P]; s = min((W-24)/(max(xs)-min(xs)), (H-68)/(max(ys)-min(ys)))
    return panel(title, fs, G.View(az, el, s, (W/2-s*(max(xs)+min(xs))/2, H/2+22-s*(max(ys)+min(ys))/2), (0, 0, 0)))

def main():
    chest = [f for n in OTHERS for f in every(__import__(n).SUB)]
    lift = chest+real(F.SUB, {p.id for p in F.SUB.pages}-set(CORNERS))+windows(0, F.BK-.001)+inside()
    done = lift+real(F.SUB, CORNERS)+windows(1, F.CY[0]-.001)+ring()+door()
    rope = Rope((1.45, -3.25, 11.20), (.08, -1.15, 11.95), 560, (W/2, H/2+22))
    shots = [square("At the lift", lift), square("Finished", done), panel("From the rear rope", rope.clip(done), rope), fitted("The whole back", done, 180, 16)]
    page = Image.new("RGB", (3*8+2*W, 3*8+2*H), C.BG)
    for i, im in enumerate(shots): page.paste(im, (8+i % 2*(W+8), 8+i//2*(H+8)))
    path = os.path.join(kit.HERE, "finished-back.jpg"); page.save(path, quality=88); print(os.path.basename(path), page.size, os.path.getsize(path)//1024, "KB")
if __name__ == "__main__": main()
