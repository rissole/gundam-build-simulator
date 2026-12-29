"""Outlines of three head directions at true size, on the finished chest's collar. Metres, robot axes: X out, Y forward, Z up.
python3 -B design/head/head_outlines.py          checks
python3 -B design/head/head_outlines.py --write  also draws images/guide-a.jpg .. guide-c.jpg, the proportion guides for the pictures"""
import sys, pathlib
from PIL import Image, ImageDraw, ImageFont
HERE = pathlib.Path(__file__).parent
IVORY, IVORY2, DARK, DARK2, OCHRE, AMBER = "#d2c8bc", "#bdb3a7", "#4c4c4b", "#383838", "#d4861d", "#ffc23a"
EYE, RANGE = (.30, 16.36), (0, 16.74)                       # cameras and range sensor: heights from the approved turnaround
COLLAR = dict(x=1.05, back=-.80, front=.90, top=15.62)      # finished chest
# Front: (x, z) for x >= 0, mirrored. Side: (y, z). Each list is drawn back to front.
H = {
 "A": dict(name="A  Close guard", front=[
   ("bowl", IVORY, [(0,17.40),(.42,17.40),(.76,17.20),(.90,16.86),(.90,16.40),(0,16.40)]),
   ("guard", IVORY2, [(.84,16.98),(.96,16.92),(.99,16.50),(.84,16.50)]), ("guard", IVORY, [(.84,16.54),(1.03,16.52),(1.03,16.10),(.84,16.10)]), ("guard", IVORY2, [(.82,16.14),(1.05,16.12),(1.20,15.70),(.82,15.70)]),
   ("mask", DARK, [(0,16.50),(.66,16.50),(.68,16.20),(.50,15.86),(.28,15.76),(0,15.76)]), ("cheek", IVORY, [(.44,16.18),(.74,16.30),(.78,15.98),(.56,15.78),(.42,15.94)]),
   ("brow", IVORY, [(0,16.92),(.62,16.86),(.94,16.68),(.94,16.50),(.55,16.46),(0,16.52)]),
   ("crest", OCHRE, [(.08,17.12),(.14,16.88),(.32,16.92),(1.30,17.78),(1.30,18.00),(1.10,18.00)]), ("mount", OCHRE, [(0,17.16),(.17,17.10),(.17,16.92),(0,16.86)])],
  side=[
   ("bowl", IVORY, [(-.98,16.40),(-1.00,16.86),(-.80,17.24),(-.52,17.40),(.32,17.40),(.66,17.20),(.78,16.86),(.78,16.40)]),
   ("mask", DARK, [(.20,16.50),(.84,16.50),(.88,16.30),(.98,16.14),(.92,15.92),(.86,15.76),(.45,15.76),(.20,15.90)]), ("cheek", IVORY, [(.30,16.28),(.70,16.16),(.76,15.94),(.62,15.78),(.30,15.80)]),
   ("guard", IVORY2, [(-1.04,16.96),(.44,16.96),(.50,16.50),(-1.08,16.50)]), ("guard", IVORY, [(-1.08,16.52),(.46,16.52),(.40,16.10),(-1.12,16.10)]), ("guard", IVORY2, [(-1.12,16.12),(.38,16.12),(.24,15.70),(-1.20,15.70)]),
   ("brow", IVORY, [(.40,16.96),(.80,16.92),(1.02,16.60),(1.00,16.48),(.44,16.52)]),
   ("crest", OCHRE, [(.74,17.00),(1.00,16.84),(1.04,17.00),(.84,17.40),(.70,18.00),(.60,18.00),(.68,17.40)])]),
 "B": dict(name="B  Great neck guard", front=[
   ("bowl", IVORY, [(0,17.40),(.24,17.38),(.60,17.22),(.86,16.92),(.92,16.56),(0,16.56)]),
   *[("guard", (IVORY, IVORY2)[i % 2], [(.82,t),(a,t-.02),(b,u),(.82,u)]) for i, (t,u,a,b) in enumerate(((16.72,16.42,.98,1.06),(16.46,16.18,1.02,1.14),(16.22,15.94,1.10,1.22),(15.98,15.70,1.18,1.30)))],
   ("mask", DARK, [(0,16.54),(.68,16.54),(.70,16.22),(.54,15.88),(.30,15.76),(0,15.76)]), ("cheek", IVORY, [(.16,16.10),(.40,16.16),(.76,16.32),(.78,16.08),(.50,15.94),(.24,15.98)]),
   ("wing", IVORY, [(.90,16.96),(1.16,17.04),(1.22,16.74),(1.06,16.52),(.92,16.58)]), ("edge", OCHRE, [(1.10,17.02),(1.16,17.04),(1.22,16.74),(1.06,16.52),(1.02,16.57),(1.14,16.74)]),
   ("brow", IVORY, [(0,16.84),(.70,16.74),(1.00,16.56),(.98,16.46),(.60,16.46),(0,16.54)]),
   ("crest", OCHRE, [(.10,17.18),(.14,16.88),(.36,16.90),(.84,17.04),(1.18,17.38),(1.30,18.00),(1.06,17.60),(.72,17.34)]), ("mount", OCHRE, [(0,17.20),(.18,17.12),(.18,16.92),(0,16.86)])],
  side=[
   ("bowl", IVORY, [(-.98,16.56),(-.92,16.92),(-.62,17.24),(-.20,17.40),(.12,17.40),(.52,17.22),(.76,16.92),(.80,16.56)]),
   ("mask", DARK, [(.20,16.54),(.84,16.54),(.88,16.30),(1.00,16.14),(.92,15.92),(.86,15.76),(.45,15.76),(.20,15.90)]), ("cheek", IVORY, [(.30,16.34),(.92,16.12),(.88,15.98),(.60,15.90),(.30,15.98)]),
   *[("guard", (IVORY, IVORY2)[i % 2], [(a,t),(f,t),(f-.04,u),(b,u)]) for i, (t,u,a,b,f) in enumerate(((16.72,16.42,-.96,-1.02,.52),(16.46,16.18,-1.00,-1.08,.48),(16.22,15.94,-1.05,-1.14,.44),(15.98,15.70,-1.10,-1.20,.40)))],
   ("wing", IVORY, [(.24,17.00),(.50,17.04),(.64,16.80),(.52,16.52),(.26,16.58)]), ("edge", OCHRE, [(.24,17.00),(.30,17.01),(.32,16.58),(.26,16.58)]),
   ("brow", IVORY, [(.46,16.86),(.78,16.86),(1.08,16.58),(1.06,16.48),(.50,16.52)]),
   ("crest", OCHRE, [(.74,17.04),(1.00,16.86),(1.04,17.02),(1.00,17.30),(.80,17.66),(.62,18.00),(.70,17.60),(.78,17.30)])]),
 "C": dict(name="C  Prow brow", front=[
   ("bowl", IVORY, [(0,17.40),(.12,17.38),(.62,17.12),(.84,16.82),(.88,16.40),(0,16.40)]),
   ("guard", IVORY2, [(.80,16.70),(.98,16.62),(1.06,16.26),(.80,16.36)]), ("guard", IVORY, [(.80,16.40),(1.04,16.30),(1.13,15.96),(.80,16.06)]), ("guard", IVORY2, [(.78,16.10),(1.10,15.98),(1.20,15.70),(.78,15.72)]),
   ("mask", DARK2, [(0,16.54),(.74,16.54),(.74,16.20),(0,16.20)]), ("mask", IVORY, [(0,16.36),(.10,16.24),(.72,16.26),(.70,16.00),(.46,15.76),(0,15.76)]), ("mouth", DARK, [(0,16.02),(.34,16.00),(.28,15.90),(0,15.90)]),
   ("brow", IVORY, [(0,17.00),(.50,16.92),(.98,16.74),(1.06,16.58),(.52,16.44),(.14,16.40),(0,16.32)]),
   ("crest", OCHRE, [(.08,17.10),(.14,16.88),(.40,16.92),(1.24,17.72),(1.30,18.00),(.96,17.84),(.38,17.36)]), ("mount", OCHRE, [(0,17.14),(.16,17.08),(.16,16.92),(0,16.86)])],
  side=[
   ("bowl", IVORY, [(-.98,16.40),(-1.04,16.74),(-.80,17.14),(-.26,17.40),(.32,17.24),(.70,16.92),(.74,16.40)]),
   ("mask", DARK2, [(.10,16.54),(.80,16.54),(.80,16.20),(.10,16.20)]), ("mask", IVORY, [(.02,16.26),(.80,16.26),(.92,16.36),(1.00,16.16),(.96,15.90),(.88,15.76),(.40,15.76),(.02,15.96)]),
   ("guard", IVORY2, [(-1.02,15.94),(.02,16.08),(-.10,15.74),(-1.20,15.70)]), ("guard", IVORY, [(-1.02,16.26),(.30,16.38),(.14,16.02),(-1.16,15.92)]), ("guard", IVORY2, [(-1.02,16.62),(.54,16.70),(.40,16.32),(-1.12,16.22)]),
   ("brow", IVORY, [(.06,17.04),(.66,17.00),(1.12,16.60),(1.06,16.48),(.62,16.44),(.10,16.62)]),
   ("crest", OCHRE, [(.96,16.84),(.92,17.04),(.42,17.54),(-.42,18.00),(-.54,17.94),(.04,17.36),(.60,16.98)])]),
}
def inside(p, poly):
    x, y = p; r = False
    for (a, b), (c, d) in zip(poly, poly[1:]+poly[:1]):
        if (b > y) != (d > y) and x < (c-a)*(y-b)/(d-b)+a: r = not r
    return r
def checks(k):
    d = H[k]; F = [p for n, _, q in d["front"] if n != "crest" for p in q]; S = [p for n, _, q in d["side"] if n != "crest" for p in q]
    C = [p for n, _, q in d["front"] if n == "crest" for p in q]; bad = []
    def want(ok, say): None if ok else bad.append(say)
    low = min(z for _, z in F+S); want(low >= COLLAR["top"]+.06, f"lower edge Z{low} is under 0.06 off the collar")
    want(max(z for _, z in F+S) == 17.40, "roof isn't Z17.40"); want((max(x for x, _ in C), max(z for _, z in C)) == (1.30, 18.0), "crest tips aren't X1.30, Z18.00")
    want(min(y for y, _ in S) >= -1.20, "behind Y-1.20, the room the boosters leave")
    for n, c, q in d["front"]:                                # nothing in front of the cameras or the range sensor's port
        if n in ("cheek", "crest", "mount", "wing", "mouth") or (n == "brow"):
            for dx in (-.10, 0, .10):
                want(not inside((EYE[0]+dx, EYE[1]-.03), q), f"{n} covers a camera")
            if n in ("crest", "mount"): want(not inside((.02, RANGE[1]), q), f"{n} covers the range sensor")
    want(max(y for n, _, q in d["side"] if n == "brow" for y, _ in q) > max(y for n, _, q in d["side"] if n == "mask" for y, _ in q), "the brow doesn't overhang the face")
    side = [max(x for n, _, q in d["front"] if n == "guard" for (x, z) in q if abs(z-16.3) < .25)]
    print(f"{d['name']}: {2*max(x for x, _ in F):.2f} wide, {max(y for y, _ in S)-min(y for y, _ in S):.2f} deep (Y{min(y for y, _ in S):+.2f}..{max(y for y, _ in S):+.2f}), side at palm height |X| {side[0]:.2f}; "+("ok" if not bad else "; ".join(bad)))
    return not bad
def font(n):
    try: return ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", n)
    except OSError: return ImageFont.load_default()
def draw(k):
    s, W, T = 330, 1800, 1000; im = Image.new("RGB", (W, T), "white"); g = ImageDraw.Draw(im); z0 = 18.12
    fx, sx = 500, 1330; fr = lambda q, m=1: [(fx+m*x*s, 40+(z0-z)*s) for x, z in q]; sd = lambda q: [(sx+y*s, 40+(z0-z)*s) for y, z in q]
    for m in (1, -1):                                         # chest deck, collar and the pauldrons' inner ends, front
        g.polygon(fr([(0,15.42),(1.05,15.42),(1.56,15.22),(1.56,15.10),(0,15.10)], m), DARK, "black"); g.polygon(fr([(1.95,15.36),(2.2,15.42),(2.2,15.10),(1.95,15.10)], m) if 0 else fr([(0,15.10),(1.40,15.10),(1.45,15.05),(0,15.05)], m), IVORY)
        g.polygon(fr([(0,15.62),(.80,15.62),(1.05,15.54),(1.05,15.42),(0,15.42)], m), DARK2, "black")
        for n, c, q in H[k]["front"]: g.polygon(fr(q, m), c, "black")
        x, z = EYE; g.polygon(fr([(x-.16,z-.05),(x+.15,z+.04),(x+.15,z-.04),(x-.10,z-.08)], m), AMBER, "black")
    x, z = RANGE; g.rectangle([fx-.09*s, 40+(z0-z-.05)*s, fx+.09*s, 40+(z0-z+.05)*s], DARK2, "black")
    g.polygon(sd([(-1.0,15.42),(1.02,15.42),(1.30,15.20),(1.30,15.05),(-1.0,15.05)]), DARK, "black"); g.polygon(sd([(-.80,15.42),(-.80,15.56),(-.72,15.62),(.80,15.62),(.90,15.54),(.90,15.42)]), DARK2, "black")
    for n, c, q in H[k]["side"]: g.polygon(sd(q), c, "black")
    y = .86; g.polygon(sd([(y-.16,16.39),(y,16.42),(y,16.32),(y-.14,16.33)]), AMBER, "black")
    g.text((30, 24), H[k]["name"], "black", font(34)); g.text((fx-60, T-44), "FRONT", "black", font(28)); g.text((sx-40, T-44), "SIDE", "black", font(28))
    im.save(HERE/"images"/f"guide-{k.lower()}.jpg", quality=88)
ok = [checks(k) for k in H]
if "--write" in sys.argv: [draw(k) for k in H]
sys.exit(not all(ok))
