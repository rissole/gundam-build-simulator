"""The services' pictures: `python3 design/legs/services/pictures.py [cut apart pages]`. Cutaways are exact sections: every pixel asks every piece."""
import copy, math, os, sys, tempfile
from common import *
import block, manifolds, loop, hoses, harness
from PIL import Image, ImageDraw, ImageFont
INK, PAPER, GREY = (34, 38, 44), (246, 246, 244), (110, 114, 120); TMP = tempfile.mkdtemp()
def font(n, bold=True): return ImageFont.truetype(kit.FACE, n, index=1 if bold else 0)
def section(title, note, subs, box, point, names, k, labels_right=True):
    """box: u0, u1, v0, v1 in mm, v up; point(u, v) gives the place in leg or bench axes; k: mm for a pixel."""
    u0, u1, v0, v1 = box; W, H = int((u1-u0)/k), int((v1-v0)/k); im = Image.new("RGB", (W, H), PAPER); px = im.load(); own, spots = {}, {}; put = [q for s in subs for p in s.pieces for q in p.placed]
    for j in range(H):
        for i in range(W):
            p = P(*point(u0+(i+.37)*k, v1-(j+.41)*k))
            for q in put:
                if q.lo[0] <= p[0] <= q.hi[0] and q.lo[1] <= p[1] <= q.hi[1] and q.lo[2] <= p[2] <= q.hi[2] and q.depth(p) > 0: own[i, j] = q; px[i, j] = kit.COL[q.piece.mat]; spots.setdefault(kit.short(q.key), []).append((i, j)); break
    for (i, j), q in own.items():
        if any(own.get((i+a, j+b)) is not q for a, b in ((1, 0), (0, 1))): px[i, j] = tuple(int(c*.35) for c in px[i, j])
    z = 2; im = im.resize((W*z, H*z), Image.LANCZOS); side = 270; S = Image.new("RGB", (W*z+2*side, max(H*z, 40*((len(names)+1)//2))+110), PAPER); S.paste(im, (side, 90)); d = ImageDraw.Draw(S); d.text((20, 14), title, INK, font(30)); d.text((20, 52), note, GREY, font(20, False)); lab = []
    every = {kit.short(p.pn): p.name for s in subs for p in s.pieces}
    for pn in names:
        if pn not in spots: print("not in the cut:", pn); continue
        c = [sum(v)/len(spots[pn]) for v in zip(*spots[pn])]; a = min(spots[pn], key=lambda s: math.dist(s, c)); lab.append((a[0]*z+side, a[1]*z+90, every[pn]))
    lab.sort(); half = len(lab)//2
    for col, right in ((lab[:half], False), (lab[half:], True)):
        col.sort(key=lambda t: t[1]); step = (S.height-130)/max(1, len(col))
        for i, (x, y, t) in enumerate(col):
            ty = 100+step*(i+.4); w = d.textlength(t, font(20)); tx = S.width-side+14 if right else side-14-w; d.line([x, y, tx-6 if right else tx+w+6, ty+12], fill=INK, width=2); d.ellipse([x-4, y-4, x+4, y+4], fill=INK); d.text((tx, ty), t, INK, font(20))
    return S
def sheet(rows, path, width=2000):
    rows = [[im.resize((int(im.width*h/im.height), h), Image.LANCZOS) for im in r] for r in rows for h in [int(min(900, (width-20*len(r))/sum(im.width/im.height for im in r)))]]
    S = Image.new("RGB", (width, sum(r[0].height+24 for r in rows)), PAPER); y = 0
    for r in rows:
        x = 0
        for im in r: S.paste(im, (x, y)); x += im.width+20
        y += r[0].height+24
    S.save(path, quality=86)
def fuel(y, z):
    """Follow the fuel's way: valve, backbone, slide, outlet, pipe."""
    if z > 8173: return (-64.44 if y > 617 else -44+(y-532)*(-20.44/85) if y > 532 else -44, y, z)
    if z > 8115 or y < 532: return (-44, y, z)
    return (-44-16*min(1, (y-532)/28), y, z)
def cut():
    b = section("Service block, cut along the fuel's way", "The port is on the right; the leg's beam bolts on at the left", [block.SUB], (470, 705, 7985, 8365), fuel, ["LG-701", "LG-705", "LG-710", "LG-711", "LG-712", "LG-706", "LG-702", "LG-703", "LG-704", "LG-708", "LG-714", "LG-713", "LG-719", "OR-013", "G-10010"], .5)
    s = section("Shut-off slide, cut lengthways", "Pushed 8 mm on, its four grooves miss the four holes", [block.SUB], (-190, 30, 500, 690), lambda x, y: (x, y, 8144+(0 if y > 590 or abs(x+61) < 8 else 10)), ["LG-703", "B-08", "LG-721", "G-12012", "H-08165", "OR-026", "LG-707", "LG-702", "LG-701"], .5)
    m = section("Knee manifold, down the middle", "Relief valve above, shock damper below", [manifolds.KNEE], (-440, -355, 6745, 7100), lambda y, z: (0, y, z), ["LG-752", "LG-753", "W-20", "LG-756", "LG-754", "LG-755", "OR-040", "LG-750"], .4)
    f = section("Feed manifold, down the middle", "One flame trap for fuel, one for oxidiser", [manifolds.FEED], (-965, -695, 4455, 4585), lambda y, z: (0, y, z), ["LG-766", "LG-767", "R-16", "G-10002", "OR-016", "LG-765"], .4)
    c = math.sqrt(.5); L_ = lambda z, r: (r*c, r*c, z)
    n = section("Service loop, the end that plugs into the block", "Four hollow probes push the block's four valves open", [loop.LOOP], (-45, 130, -45, 45), L_, sorted({kit.short(p.pn) for p in loop.LOOP.pieces if p.label and p.pn.startswith("LG-7") and any(q.lo[2] < .1 for q in p.placed)}), .35)
    e = section("Service loop, the end the hip opens", "The same four valves again, under a cap", [loop.END, loop.LOOP], (1320, 1455, -45, 45), L_, sorted({kit.short(p.pn) for t in (loop.END, loop.LOOP) for p in t.pieces if p.label and p.pn.startswith("LG-7") and any(q.hi[2] > 1.36 for q in p.placed)}), .35)
    sheet([[b, m], [s, f], [n, e]], os.path.join(HERE, "services-cutaway.jpg"))
UNITS = [("Service block", [block.SUB]), ("Service loop", loop.SUBS), ("Knee manifold", [manifolds.KNEE]), ("Feed manifold", [manifolds.FEED]), ("Knee hoses", hoses.SUBS), ("Thigh harness", harness.SUBS)]
def shot(sub, apart, size, only=None, names=True, title=" ", view=None): f = os.path.join(TMP, "p.jpg"); kit.draw(sub, f, apart, only=only, names=names, size=size, title=title, view=view); im = Image.open(f); im.load(); return im
def apart():
    ims = [shot(s, 1, (1500, 1150), title=s.title) for _, ss in UNITS for s in ss]; sheet([ims[i:i+2] for i in range(0, len(ims), 2)], os.path.join(HERE, "services-apart.jpg"), 2200)
HIDE = {"b3": ["b1"], "b4": ["b1"], "b5": ["b1", "b3", "b4"], "b6": ["b1", "b3", "b4"]}      # each module is made up by itself; they meet on page 7
def pages():
    """Every page: what it adds in its colours and drawn apart, what is there already in grey."""
    every = [(u, s, p) for u, ss in UNITS for s in ss for p in s.pages]; w, h, cols = 400, 330, 6; S = Image.new("RGB", (cols*w, math.ceil(len(every)/cols)*(h+66)), PAPER); d = ImageDraw.Draw(S); count = {}
    for n, (u, s, pg) in enumerate(every):
        ids = [p.id for p in s.pages]; ps = []; count[u] = count.get(u, 0)+1
        for p in s.pieces:
            j = ids.index(p.page)
            if j > ids.index(pg.id) or p.page in HIDE.get(pg.id, ()): continue
            if j < ids.index(pg.id) and pg.kind != "test": p = copy.copy(p); p.mat = "ghost"; p.apart = (0, 0, 0); p.placed = [copy.copy(z) for z in p.placed]; [setattr(z, "piece", p) for z in p.placed]
            ps.append(p)
        t = copy.copy(s); t.pieces = ps; lying = s is loop.LOOP; im = shot(t, .8, (h, w+40) if lying else (w, h+40), names=False); im = im.crop((0, 40, *im.size)); im = im.rotate(90, expand=True) if lying else im; x, y = n % cols*w, n//cols*(h+66); S.paste(im, (x, y+62)); d.text((x+12, y+8), f"{u} {count[u]}: {pg.title}", INK, font(21)); d.text((x+12, y+36), pg.control, GREY, font(18, False))
    S.save(os.path.join(HERE, "services-pages.jpg"), quality=84)
if __name__ == "__main__":
    for f in (cut, apart, pages):
        if len(sys.argv) < 2 or f.__name__ in sys.argv: f()
