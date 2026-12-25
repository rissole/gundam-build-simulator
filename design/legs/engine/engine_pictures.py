"""The engine's four pictures: cutaway, pulled apart, how it works, and a strip with every page. `python3 design/legs/engine/engine_pictures.py [cut apart strip crank]`"""
import copy, math, os, sys
import kit, engine as E
from PIL import Image, ImageDraw, ImageFont
INK, PAPER = (34, 38, 44), (246, 246, 244)
def font(n, bold=False): return ImageFont.truetype(kit.FACE, n, index=1 if bold else 0)
TURN = {"LG-625": 15, "LG-606": 10, "D-12025": 15, "LG-638": 30, "H-16040": 30, "H-10050": 15}      # as in a workshop drawing, pieces set round the axis are turned into the cut
def inside(q, x, y, z):
    t = TURN.get(q.piece.pn)
    if t: x, y = y*math.sin(math.radians(t)), y*math.cos(math.radians(t))
    return all(l <= v <= h for l, v, h in zip(q.lo, (x, y, z), q.hi)) and q.depth((x, y, z)) > 0
def squeezed(q, z, deg): return z if q.piece.pn != "LG-620" or not deg else -.098+(z+.098)*180/157.2      # the spring between guide (w -98) and plug (w 82, 59 when open)
def rows(put, y): return [q for q in put if q.lo[1] <= y <= q.hi[1] or q.piece.pn in TURN]
ALL = [p for p in E.SUB.pieces if p.page != "x"]+E.bell
def cutaway(path, k=1.25):
    """An exact section: every pixel asks every piece whether it is inside it, holes and all. Bell to the right."""
    z0, z1, h0, h1 = -335, 712, -436, 436; W, H = int((z1-z0)/k), int((h1-h0)/k); im = Image.new("RGB", (W, H), PAPER); px = im.load(); spots = {}; own = {}
    put = [q for p in ALL for q in p.placed]
    for j in range(H):
        y = (h1-j*k-.29)/1000; row = rows(put, y)
        for i in range(W):
            z = (z0+i*k+.31)/1000; x = .032 if (y > .062 and z < -.166 and not (.150 < y < .2835 and -.2165 < z < -.1935)) else .0004      # up the leg, through a valve, its needle and feed pipe; else the middle
            for q in row:
                if q.lo[2] <= z <= q.hi[2] and inside(q, x, y, z):
                    own[i, j] = q; px[i, j] = kit.COL[q.piece.mat]; spots.setdefault(q.piece.pn, []).append((i, j)); break
    for (i, j), q in own.items():
        if any(own.get((i+a, j+b)) is not q for a, b in ((1, 0), (0, 1))): px[i, j] = tuple(int(c*.35) for c in px[i, j])
    im = im.resize((W*2, H*2), Image.LANCZOS); S = Image.new("RGB", (W*2+640, H*2+240), PAPER); S.paste(im, (320, 130)); d = ImageDraw.Draw(S)
    d.text((30, 24), "Calf engine, cut open, throat shut. The leg is on the left, the bell opens to the right.", INK, font(34, True))
    want = ["LG-639", "LG-616", "LG-618", "LG-640", "LG-454", "LG-612", "LG-610", "LG-630", "LG-608", "LG-607", "LG-601", "LG-602", "LG-620", "LG-606", "LG-605", "LG-625", "LG-621", "LG-623", "LG-627", "LG-628", "LG-441", "LG-453", "LG-642", "LG-643", "LG-644", "LG-629", "LG-615", "LG-645", "LG-624", "LG-622", "LG-455-B"]
    lab = []
    for pn in want:
        if pn not in spots: continue
        up = pn not in ("LG-630", "LG-602", "LG-620", "LG-627", "LG-644", "LG-621", "LG-629", "LG-625", "LG-605", "LG-453", "LG-645", "LG-615", "LG-601", "LG-622"); half = [s for s in spots[pn] if (s[1] < H/2) == up] or spots[pn]
        c = (sum(a for a, _ in half)/len(half), sum(b for _, b in half)/len(half)); a = min(half, key=lambda s: (s[0]-c[0])**2+(s[1]-c[1])**2); lab.append((a[0]*2+320, a[1]*2+130, E.place(pn).name, up))
    for up in (True, False):
        L = sorted([l for l in lab if l[3] == up]); n = len(L); step = (S.width-120)/max(1, n)
        for i, (x, y, t, _) in enumerate(L):
            tx = 60+step*(i+.5); ty = (76 if i % 2 else 104) if up else (S.height-88 if i % 2 else S.height-60); w = d.textlength(t, font(21, True)); d.line([x, y, tx, ty+(24 if up else -2)], fill=INK, width=2); d.ellipse([x-5, y-5, x+5, y+5], fill=INK); d.text((max(6, min(S.width-w-6, tx-w/2)), ty), t, INK, font(21, True))
    S.save(path, quality=88)
def sub(ps, title=""): return kit.Sub("x", title, E.NUM, E.ROOM, E.SUB.pages, ps, view=(-60, 18))
def apart(path):
    """Everything drawn out along the engine's axis, in two columns: bell end left, head end right."""
    gap = 14; done = []; pages = {p.id: i for i, p in enumerate(E.SUB.pages)}
    def column(pns, title, el, f, size, sign=1):
        ps, lvl = [], 0
        for e in pns:
            group = e if isinstance(e, tuple) else (e,); P = [E.place(x) for x in group]; lo = min(q.lo[2] for p in P for q in p.placed); hi = max(q.hi[2] for p in P for q in p.placed); r = max(max(abs(v) for v in (*q.lo[:2], *q.hi[:2])) for p in P for q in p.placed); s, c = math.sin(math.radians(abs(el))), math.cos(math.radians(el))
            rise = (hi-lo)+(2*min(r, .30)*s)/c+gap/1000; off = lvl-lo if sign > 0 else lvl-hi; lvl += sign*rise
            for p in P: q = copy.copy(p); q.placed = [copy.copy(z) for z in p.placed]; q.apart = (0, 0, off); [setattr(z, "piece", q) for z in q.placed]; ps.append(q)
        kit.draw(sub(ps, title), f, 1, view=(-60, el), size=size, fit=.56)
    S = os.environ.get("SCRATCH", "/tmp"); a, b, c = (os.path.join(S, f"engine-{x}.jpg") for x in "abc")
    column(["LG-601", ("LG-602", "LG-603"), "H-10025@guide", ("OR-412", "OR-470", "OR-536"), "LG-604", "LG-605", "H-10050", "LG-606", "LG-620", "LG-622", "LG-621", "N-36", "LG-623", "H-24050", "LG-624"], "1  The fire's floor and the plug", 16, a, (1060, 2500))
    column(["LG-625", "LG-626", "LG-627", "OR-590", "LG-628", "D-12025", "LG-441", "LG-645", ("LG-453", "W-12@clamp", "H-12040@clamp"), "LG-642", "LG-643", "LG-644", ("LG-455-A", "LG-455-B", "W-12", "H-12030")], "2  Lining, chamber and bell", 16, b, (1060, 2500))
    column([("LG-631", "LG-629"), ("LG-607", "R-44"), "LG-608", ("OR-024", "LG-617"), ("LG-609", "D-06018", "W-10@stand", "H-10030@stand", "LG-610", "LG-611", "R-12"), ("LG-616",), ("LG-612", "B-20042", "LG-615", "H-08025@knob", "LG-630", "H-08025@motor"), ("LG-613", "LG-614"), ("H-08030@cap", "H-08025@rod", "H-08140"), "LG-618", "LG-619", ("LG-632", "LG-633", "H-06016@box", "LG-634", "H-06050", "LG-635"), ("LG-638", "OR-374"), "LG-639", ("LG-640", "OR-026", "OR-026@block", "LG-641", "LG-454", "W-12@block", "H-12040@block"), "H-16040"], "3  Crank, valves and head (head end down)", -14, c, (1060, 2500), -1)
    page = Image.new("RGB", (3180, 2500), PAPER); [page.paste(Image.open(f), (i*1060, 0)) for i, f in enumerate((a, b, c))]; page.resize((2385, 1875), Image.LANCZOS).save(path, quality=86)
def strip(path):
    """Every page in order: what it adds in its colours, what stands already in grey. Head up or bell up as the bench holds it."""
    order = [(p, E.SUB) for p in E.SUB.pages]; i = next(n for n, (p, _) in enumerate(order) if p.id == "e10"); order[i:i] = [(p, E.BELL) for p in E.BELL.pages]; S = os.environ.get("SCRATCH", "/tmp"); w, h = 470, 470; cols = 5; rows = math.ceil(len(order)/cols); page = Image.new("RGB", (cols*w, rows*(h+64)), PAPER); d = ImageDraw.Draw(page)
    for n, (pg, su) in enumerate(order):
        ids = [p.id for p in su.pages]; ps = []
        for p in su.pieces+(E.bell if su is E.SUB and ids.index(pg.id) >= ids.index("e10") else []):
            j = ids.index(p.page) if p.page in ids else -1
            if j <= ids.index(pg.id):
                if j != ids.index(pg.id) and pg.kind != "test" and not (p.page not in ids and pg.id == "e10"): p = copy.copy(p); p.mat = "ghost"; p.placed = [copy.copy(z) for z in p.placed]; [setattr(z, "piece", p) for z in p.placed]
                ps.append(p)
        head = pg.where == "head up"; f = os.path.join(S, "engine-page.jpg"); kit.draw(sub(ps, " "), f, 0, view=(-55, -34 if head else 34), size=(w, h), names=False, fit=.80); im = Image.open(f); im = im.crop((0, 40, w, h)); im = im.rotate(180) if head else im
        x, y = n % cols*w, n//cols*(h+64); page.paste(im, (x, y+70)); d.text((x+16, y+12), f"{n+1}  {pg.title}", INK, font(27, True)); d.text((x+16, y+44), pg.control, (110, 114, 120), font(20))
    page.save(path, quality=84)
def crank(path):
    """How it works: crank, rod, plug and needles shut and open, cut through the middle."""
    k = 1.0; z0, z1, h0, h1 = -330, 215, -300, 300; W, H = int((z1-z0)/k), int((h1-h0)/k); S = Image.new("RGB", (W*2*2+60, H*2+90), PAPER); d = ImageDraw.Draw(S)
    for n, deg in enumerate((0, E.OPEN)):
        c, r, s = E.pose(deg); put = [q.moved(c if p.pn in E.CRANK else r if p.pn in E.CON else s) if p.pn in E.CRANK+E.CON+E.SLIDE else q for p in ALL for q in p.placed]; im = Image.new("RGB", (W, H), PAPER); px = im.load(); own = {}
        for j in range(H):
            y = (h1-j*k-.29)/1000; row = [q for q in rows(put, y) if q.piece.pn != "LG-635"]
            for i in range(W):
                z = (z0+i*k+.31)/1000; x = .032 if y > .062 and z < -.166 else .0004
                q = next((q for q in row if q.lo[2] <= z <= q.hi[2] and inside(q, x, y, squeezed(q, z, deg))), None)
                if q: own[i, j] = q; mv = q.piece.pn in E.CRANK+E.CON+E.SLIDE; b = kit.COL[q.piece.mat]; px[i, j] = (242, 183, 5) if mv else tuple(int(a*.35+150) for a in b)
        for (i, j), q in own.items():
            if any(own.get((i+a, j+b)) is not q for a, b in ((1, 0), (0, 1))): px[i, j] = (70, 74, 80)
        S.paste(im.resize((W*2, H*2), Image.LANCZOS), (n*(W*2+60), 90)); d.text((n*(W*2+60)+24, 24), ("Shut: the plug stands in the throat, both needles on their seats", "Full throttle: 150° later, 23 mm back, the fire comes out all round")[n], INK, font(32, True))
    S.save(path, quality=88)
def main(which=("cut", "apart", "strip", "crank")):
    p = lambda n: os.path.join(kit.HERE, n)
    for n, f, o in (("cut", cutaway, "engine-cutaway.jpg"), ("apart", apart, "engine-apart.jpg"), ("strip", strip, "engine-pages.jpg"), ("crank", crank, "engine-works.jpg")):
        if n in which: f(p(o))
if __name__ == "__main__": main([a for a in sys.argv[1:]] or ("cut", "apart", "strip", "crank"))
