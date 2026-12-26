"""Rough block-outs of the workshop's furniture. They prove that the sizes and limits in workshop.py can be met; they are not the models.

    blender -b --factory-startup --python-exit-code 1 --python models/workshop/rough.py -- S1      # writes work/rough/

A run may copy from here. Same axes and helpers as models/rig-kit/build.py.
"""
import sys
from math import cos, pi, sin
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from workshop import *                                                                 # noqa: F403


def rings(p, paint, steps, cx=0, cy=0):
    """A pressed sheet facing +z: (half width, half height, z) from its back outline round to its middle."""
    p.loft([[(cx-a, cy-b, z), (cx+a, cy-b, z), (cx+a, cy+b, z), (cx-a, cy+b, z)] for a, b, z in steps], paint)


def slots(p, x, low, high, back, front, middles, tall=.040, wide=.012):
    """A post's face with one row of slots: two strips, the lands between the slots, a dark wall behind them."""
    for s in (-1, 1):
        outer, inner = x+s*POST, x+s*wide/2
        p.prism("slate", [(inner, back), (outer, back), (outer, front-.003), (outer-s*.003, front), (inner, front)], "y", low, high)
    p.span("deep_slate", (x-wide/2-.002, low, back), (x+wide/2+.002, high, back+.004))
    edges = [low]+[y+s*tall/2 for y in middles for s in (-1, 1)]+[high]
    for a, b in zip(edges[::2], edges[1::2]):
        if b-a > .0005:
            p.span("slate", (x-wide/2-.0005, a, back+.003), (x+wide/2+.0005, b, front))


def upright():
    p = Part()
    slots(p, 0, .008, HIGH, FACE, DEPTH/2, SLOTS)
    p.span("slate", (-WEB, LOW, BACK), (WEB, HIGH, FACE))
    p.span("deep_slate", (-.045, 0, .205), (.045, .012, DEPTH/2), .002)
    p.prism("slate", [(.215, .011), (FACE, .011), (FACE, LOW+.001), (.270, LOW+.001)], "x", -WEB, WEB)
    for s in (-1, 1):
        p.bolt((s*.030, .012, .240), (0, 1, 0), .011, .010)
    return p


def bay_shell():
    p, h = Part(), PITCH/2
    y, t = (LOW+HIGH)/2, (HIGH-LOW)/2
    rings(p, "slate", [(h, t, -.300), (h, t, BACK-.006), (h-.036, t-.036, BACK-.006), (h-.044, t-.044, BACK)], 0, y)
    p.prism("deep_slate", [(-.300, 0), (.192, 0), (.192, .018), (.200, .026), (.200, .135), (-.300, .135)], "x", -h, h)
    p.prism("slate", [(-.300, .135), (.278, .135), (SHELF, .139), (SHELF, LOW), (-.300, LOW)], "x", -h+WEB, h-WEB)
    p.prism("slate", [(-.300, HIGH), (.268, HIGH), (.268, 1.962), (.300, 1.962-.012), (.300, 1.964), (.298, 1.966), (.298, 2.084),
                      (.300, 2.086), (.300, 2.092), (.292, TOP), (-.300, TOP)], "x", -h, h)
    return p


def bank_body():
    """The screw cabinet at the aisle's mouth: plinth, sides, cap, and one dark sheet right behind the fronts."""
    p = Part()
    p.span("deep_slate", (-.582, .136, -.140), (.582, 1.832, .243))
    p.prism("deep_slate", [(-.150, 0), (.192, 0), (.200, .010), (.200, .110), (-.150, .110)], "x", -.6, .6)
    p.prism("slate", [(-.150, .108), (.296, .108), (.300, .112), (.300, .138), (-.150, .138)], "x", -.6, .6)
    for s in (-1, 1):
        p.prism("slate", [(-.150, .137), (.300, .137), (.300, 1.840), (-.150, 1.840)], "x", min(s*.580, s*.6), max(s*.580, s*.6))
    p.prism("slate", [(-.150, 1.828), (.300, 1.828), (.300, 1.842), (.298, 1.844), (.298, 2.062), (.300, 2.064), (.300, 2.092), (.292, TOP), (-.150, TOP)], "x", -.6, .6)
    return p


def end_panel(deep):
    p = Part()
    a, b, y = deep/2, (TOP-.035)/2, (TOP+.035)/2
    rings(p, "slate", [(a-.004, b-.004, 0), (a, b, .004), (a, b, .017), (a-.004, b-.004, .021), (a-.026, b-.026, .021), (a-.034, b-.034, .015)], 0, y)
    for s in (-1, 1):
        for u in (.10, .5, .90):
            p.bolt((s*(a-.015), .035+2*b*u, .021-.0045), (0, 0, 1), .008, .0044)
    return p


def frame(kind):
    """Stiles, rails and posts right behind the fronts: they close the gaps between them."""
    p, z0, z1 = Part(), .205, .243
    for s in (-1, 1):
        p.span("slate", (min(s*.373, s*.395), LOW, z0), (max(s*.373, s*.395), HIGH, z1))
    n = {"d": 4, "c": 6, "m": 8, "h": 12}[kind]
    for i in range(n+1):
        y = LOW+(HIGH-LOW)*i/n
        p.span("deep_slate", (-.374, max(LOW, y-.008), z1-.030), (.374, min(HIGH, y+.008), z1))
    def post(x, low, high):
        p.span("deep_slate", (x-.005, low, z1-.024), (x+.005, high, z1-.001))
    if kind == "m":
        post(0, LOW, LOW+.225)
        for x in (-.125, .125):
            post(x, LOW+.225, HIGH)
    else:
        for i in range(1, {"d": 1, "c": 2, "h": 5}[kind]):
            post(-.375+.75*i/{"d": 1, "c": 2, "h": 5}[kind], LOW, HIGH)
    return p


def card_holder(p, w, h, y, z):
    """A pressed frame whose plate lies at z; the card's own space stays free."""
    p.span("deep_slate", (-w/2-.001, y-h/2-.001, z-.003), (w/2+.001, y+h/2+.001, z))
    t = .003
    for s in (-1, 1):
        p.span("steel", (-w/2-t, min(y+s*h/2, y+s*(h/2+t)), z-.003), (w/2+t, max(y+s*h/2, y+s*(h/2+t)), z+.0035))
        p.span("steel", (min(s*w/2, s*(w/2+t)), y-h/2-.0005, z-.003), (max(s*w/2, s*(w/2+t)), y+h/2+.0005, z+.0035))


def pull(p, width, y, r, z):
    """A bar pull with rounded ends on two feet."""
    p.lathe("graphite", (-width/2, y, z), (1, 0, 0), [(0, .55*r), (.4*r, r), (width-.4*r, r), (width, .55*r)], 8)
    for s in (-1, 1):
        x = s*(width/2-1.6*r)
        p.span("graphite", (x-.7*r, y-.7*r, .019), (x+.7*r, y+.7*r, z))


def front(name):
    w, h, (cw, ch), cy, wide = FRONTS[name]
    p, a, b = Part(), w/2, h/2
    lip = min(.012, h*.07)
    rings(p, "slate", [(a-.002, b-.002, 0), (a, b, .002), (a, b, .021), (a-.004, b-.004, .025), (a-lip, b-lip, .025), (a-lip-.003, b-lip-.003, .020)])
    card_holder(p, cw, ch, cy, CARD_Z)
    if a-lip-cw/2 > .016:                                                               # a screw on either side of the card, where there is room
        for s in (-1, 1):
            p.span("steel", (min(s*(cw/2+.002), s*(cw/2+.013)), cy-.011, .019), (max(s*(cw/2+.002), s*(cw/2+.013)), cy+.011, .0235))
            p.hexa("steel", (s*(cw/2+.0080), cy, .0235), (0, 0, 1), .0040, .0025)
    low, high = -b+lip, cy-ch/2-.0045
    r = min(.0110, (high-low)*.34)
    pull(p, wide, (low+high)/2, r, min(.040, .051-r))
    return p


def deck(name):
    n, p = DECKS[name], Part()
    half = n*PITCH/4
    a = half-WEB-.002
    b = half-POST-.002
    top = [(-a, BACK), (a, BACK), (a, SHELF-.004), (b, SHELF-.004), (b, .288), (-b, .288), (-b, SHELF-.004), (-a, SHELF-.004)]
    p.prism("slate", top, "y", -.007, -.0015)
    p.span("rubber", (-a+.018, -.004, -.270), (a-.018, 0, .270))
    p.prism("slate", [(.262, -DECK), (.289, -DECK), (.292, -.057), (.292, -.0035), (.289, -.0005), (.284, -.0005), (.284, -.052), (.262, -.052)], "x", -b, b)
    for s in (-1, 1):
        p.span("slate", (min(s*a, s*(a-.004)), -DECK, BACK+.002), (max(s*a, s*(a-.004)), -.002, SHELF-.006))
        for z in (-.24, .24):
            p.span("steel", (min(s*(a-.003), s*(a+.002)), -.046, z-.012), (max(s*(a-.003), s*(a+.002)), -.020, z+.012))
    p.span("slate", (-a, -DECK, BACK), (a, -.002, BACK+.004))
    for i in range(max(1, n//2)):
        for u in ((-1, 1) if n > 1 else (0,)):
            x = -half+PITCH/2*(i*2+1)*(n > 1)+u*.18+(half if n == 1 else 0)
            p.prism("deep_slate", [(x-.03, -.005), (x+.03, -.005), (x+.018, -.042), (x-.018, -.042)], "z", BACK+.002, .2855)
    return p


def clip(name):
    p, (w, h, up) = Part(), CLIPS[name]
    p.span("deep_slate", (-w/2-.0015, -h/2-.0015, 0), (w/2+.0015, h/2+.0015, .002))
    for s in (-1, 1):
        y0, y1, x0, x1 = h/2, h/2+.004, w/2, w/2+.0045
        p.prism("steel", [(-x1, s*y0), (x1, s*y0), (x1, s*y1), (-x1, s*y1)][::s], "z", 0, .006)
        p.prism("steel", [(s*x0, -y0-.0002), (s*x1, -y0-.0002), (s*x1, y0+.0002), (s*x0, y0+.0002)][::s], "z", 0, .006)
    p.prism("steel", [(-.019, up-.0002), (.0002, up-.0002), (.0002, y0+.001), (.0030, y0+.001), (.0030, up+.003), (-.019, up+.003)], "x", -.016, .016)
    return p


def divider(name):
    """A sheet with a rolled front corner, windows, a rubber edge."""
    p, h, t = Part(), DIVIDERS[name], .0025
    c = .060
    arc = [(.276-c+c*sin(pi/2*i/4), h-c+c*cos(pi/2*i/4)) for i in range(5)]
    n = {.480: 1, .800: 2, 1.660: 4}[h]
    # rails and stiles rather than holes: every piece a plain bar
    p.prism("slate", [(BACK, 0), (BACK+.060, 0), (BACK+.060, h), (BACK, h)], "x", -t, t)
    p.prism("slate", [(.200, 0), (.276, 0), (.276, h-c), (.200, h-c)], "x", -t, t)
    p.prism("slate", [(BACK+.059, h-.090)]+[(.276-c, h-.090), (.276, h-.090)]+arc[::-1]+[(BACK+.059, h)], "x", -t, t)
    for i in range(n):
        y = (h-.05)*i/n
        p.prism("slate", [(BACK+.059, y), (.201, y), (.201, y+.075), (BACK+.059, y+.075)], "x", -t+.0002, t-.0002)
    p.prism("rubber", [(.273, .0), (.280, .0), (.280, h-c-.01), (.273, h-c-.01)], "x", -.0035, .0035)
    return p


def bar(name):
    p, half = Part(), BARS[name]*PITCH/4-POST
    p.prism("slate", [(.2895, -.016), (.297, -.016), (.300, -.013), (.300, .013), (.297, .016), (.2895, .016)], "x", -half+.004, half-.004)
    p.span("rubber", (-half+.020, -.018, FACE), (half-.020, .018, .290))
    for s in (-1, 1):
        p.span("steel", (min(s*half, s*(half-.014)), -.021, .286), (max(s*half, s*(half-.014)), .021, DEPTH/2))
        p.span("steel", (min(s*(half-.010), s*(half+.024)), -.016, .2998), (max(s*(half-.010), s*(half+.024)), .016, .3055))
        p.span("steel", (min(s*(half+.0205), s*(half+.024)), -.015, .290), (max(s*(half+.0205), s*(half+.024)), .015, .301))
    return p


def rack_strip():
    p = Part()
    slots(p, 0, LOW, HIGH, BACK, STRIP, ARM_SLOTS, tall=.024)
    return p


def rack_arm():
    p, L = Part(), ARM
    for s in (-1, 1):
        p.prism("slate", [(.004, -.002), (.004, -.056), (.060, -.056), (L-.02, -.020), (L-.002, -.018), (L-.002, -.002)], "x", min(s*.018, s*.022), max(s*.018, s*.022))
    p.span("slate", (-.0185, -.006, .004), (.0185, -.0015, L-.002))
    p.span("steel", (-.022, -DECK, 0), (.022, -.0015, .005))
    for y in (-.010, -.050):
        p.span("steel", (-.005, y-.0095, -.0095), (.005, y+.0095, .0005))
    p.span("rubber", (-.017, -.003, .015), (.017, 0, L-.016))
    p.prism("slate", [(L-.013, -.004), (L, -.004), (L, .009), (L-.003, .012), (L-.010, .012), (L-.013, .009)], "x", -.022, .022)
    return p


def clip_arm():
    """The card of a long-arm place: it hangs over the arm's turned-up tip."""
    p = Part()
    p.span("deep_slate", (-.0575, -.0455, 0), (.0575, -.0065, .002))
    for s in (-1, 1):
        p.span("steel", (min(s*.057, s*.0615), -.049, 0), (max(s*.057, s*.0615), -.003, .006))
    for y0, y1 in ((-.049, -.045), (-.007, -.003)):
        p.span("steel", (-.0580, y0, 0), (.0580, y1, .0058))
    p.span("steel", (-.018, -.004, .0002), (.018, .0160, .0030))
    p.span("steel", (-.018, .0125, -.018), (.018, .0160, .0020))
    p.span("steel", (-.018, .003, -.018), (.018, .0150, -.0148))
    return p


def saddle(name):
    p, (r, y, wide, high, deep) = Part(), SADDLES[name]
    a, d, low = wide/2, deep/2, y-r*2**.5                                              # the V's point, two 45 degree faces
    top = min(d-.012, high-low-.006)
    for s in (-1, 1):
        p.prism("slate", [(0, .008), (s*d, .008), (s*(top+.010), high), (s*(top+.004), low+top-.002), (0, low-.004)][::s], "x", -a+.004, a-.004)
        k = .004
        p.prism("rubber", [(s*.35*r, low+.35*r), (s*top, low+top), (s*(top+k), low+top-k), (s*(.35*r+k), low+.35*r-k)][::-s], "x", -a+.002, a-.002)
    p.span("deep_slate", (-a, 0, -d), (a, .009, d), .0015)
    return p


def stand_foot():
    p = Part()
    p.span("deck", (-.16, 0, -.16), (.16, .015, .16))
    p.span("deep_slate", (-.15, .014, -.15), (.15, .040, .15), .003)
    for sx in (-1, 1):
        for sz in (-1, 1):
            p.anchor(sx*.120, .040, sz*.120)
    for i in range(4):
        with p.frame(rot((0, 1, 0), 90*i)):
            p.prism("slate", [(.060, .039), (.142, .039), (.142, .052), (.068, .150), (.060, .150)], "x", -.006, .006)
            p.span("slate", (-.070, .039, .060), (.070, .075, .068))
    return p


def stand_post():
    p, a, c = Part(), .06, .010
    p.prism("slate", [(-a+c, -a), (a-c, -a), (a, -a+c), (a, a-c), (a-c, a), (-a+c, a), (-a, a-c), (-a, -a+c)], "y", 0, 1)
    return p


def stand_head():
    p = Part()
    p.loft([[(x*a, y, z*a) for x, z in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for a, y in ((.066, -.070), (.066, -.050), (.112, -.040), (.112, -.024))], "slate")
    p.span("rubber", (-.12, -.026, -.12), (.12, 0, .12), .006)
    for s in (-1, 1):
        p.bolt((s*.066, -.060, 0), (s, 0, 0), .010, .006)
    return p


def stand_lip():
    """A pad with a stop on its outer side (+x), so that four of them hold a part between them."""
    p = stand_head()
    p.prism("slate", [(-.105, -.030), (.105, -.030), (.105, .045), (.080, .070), (-.080, .070), (-.105, .045)][::-1], "x", .104, .1195)
    p.span("rubber", (.090, -.004, -.095), (.105, .040, .095), .003)
    p.prism("slate", [(.1135, -.07), (.120, -.07), (.120, .07), (.1135, .07)], "y", -.045, .030)
    return p


def stand_cup():
    """A socket for a pad that leans. Its ball turns 50 below the part."""
    p = Part()
    p.loft([[(x*a, y, z*a) for x, z in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for a, y in ((.066, -.110), (.066, -.094))], "slate")
    p.ring_solid("slate", (0, -.095, 0), (0, 1, 0), [(0, .056), (.020, .054), (.032, .046)], .0365, 14)
    return p


def stand_tilt():
    """The leaning pad; its origin is the ball's middle, and the game turns it about that."""
    p = Part()
    p.sphere("steel", (0, 0, 0), .0335, 12, 7)
    p.loft([[(x*a, y, z*a) for x, z in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for a, y in ((.026, .0145), (.098, .024), (.098, .036))], "slate")
    p.span("rubber", (-.105, .034, -.105), (.105, .050, .105), .006)
    return p


def stand_beam():
    p = Part()
    half = [(.045, 0), (.045, -.012), (.008, -.018), (.008, -.122), (.045, -.128), (.045, -.140)]
    p.prism("slate", half+[(-z, y) for z, y in reversed(half)], "x", 0, 1)
    return p


def stand_end():
    p = Part()
    p.span("slate", (0, -.165, -.0595), (.014, .025, .0595), .002)
    for z in (-.044, .044):
        for y in (-.150, .010):
            p.bolt((.014, y, z), (1, 0, 0), .010, .008)
    return p


S1 = {"upright": upright, "bay_shell": bay_shell, "end_panel_60": lambda: end_panel(.585), "bank_body": bank_body, **{n: (lambda n=n: clip(n)) for n in CLIPS},
      **{f"cabinet_{k}": (lambda k=k: frame(k)) for k in DRAWERS}, **{n: (lambda n=n: front(n)) for n in FRONTS}, **{n: (lambda n=n: deck(n)) for n in DECKS}}

S2 = {**{n: (lambda n=n: divider(n)) for n in DIVIDERS}, **{n: (lambda n=n: bar(n)) for n in BARS}, **{n: (lambda n=n: saddle(n)) for n in SADDLES},
      **{f.__name__: f for f in (rack_strip, rack_arm, clip_arm, stand_foot, stand_post, stand_head, stand_lip, stand_cup, stand_tilt, stand_beam, stand_end)}}

if __name__ == "__main__":
    run = next((a for a in sys.argv[sys.argv.index("--")+1:] if a in SHEETS), "S1") if "--" in sys.argv else "S1"
    sys.exit(not (fits() & finish(run, {"S1": S1, "S2": S2}[run], HERE/"work"/"rough")))
