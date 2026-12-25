"""S1 storage. Run with Blender from the repository root."""
import sys
from math import cos, pi, sin
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from workshop import *


def outline(a, b, z, cut=0, cy=0):
    """Closed corners of a pressing, starting along the bottom edge."""
    if not cut:
        return [(-a, cy-b, z), (a, cy-b, z), (a, cy+b, z), (-a, cy+b, z)]
    return [(-a+cut, cy-b, z), (a-cut, cy-b, z), (a, cy-b+cut, z), (a, cy+b-cut, z),
            (a-cut, cy+b, z), (-a+cut, cy+b, z), (-a, cy+b-cut, z), (-a, cy-b+cut, z)]


def pressing(p, a, b, rim, wide, compact):
    # Fold the skirt back from the field. The small die has a narrower
    # shoulder to clear the printing at the top of the hardware drawers.
    shoulder = min(.0045, rim*.54)
    corner = min(.004, rim*.68)
    rings = [outline(a-.005, b-.005, .011, corner*.65)]
    if not compact:
        rings.append(outline(a-.003, b-.003, 0, corner*.75))
    rings.extend([outline(a, b, 0, corner), outline(a, b, .021, corner),
                  outline(a-shoulder, b-shoulder, .025, corner*.48),
                  outline(a-rim, b-rim, .025, corner*.48),
                  outline(a-rim-shoulder, b-rim-shoulder, .020, corner*.70)])
    if wide:
        rings.extend([outline(a-.040, .093, .020, .015, -.092),
                      outline(a-.051, .082, .014, .011, -.092)])
    p.loft(rings, "slate")


def holder(p, w, h, y, border, bevel):
    """A single steel bezel. The two sides carry the screw heads."""
    a, b = w/2, h/2
    lip = min(.005, border)
    face = .0245 if border > .006 else .027
    rings = [outline(a+border, b+lip, .019, cy=y)]
    if bevel:
        rings.append(outline(a+border, b+lip, face-.0013, cy=y))
    rings.extend([outline(a+border-.0013, b+lip-.0013, face, cy=y),
                  outline(a, b, face, cy=y), outline(a, b, CARD_Z, cy=y)])
    p.loft(rings, "steel")
    # Paint the recessed plate directly on the bottom of the stamping.
    p.slots.append("deep_slate")
    p.bm.faces.ensure_lookup_table()
    p.bm.faces[-1].material_index = p.slots.index("deep_slate")
    if border > .006:
        for s in (-1, 1):
            # A broad bearing face and a chamfer up to the wrench flats.
            p.lathe("steel", (s*(a+border*.47), y, face-.0005), (0, 0, 1),
                    [(0, border*.45), (.0035, border*.29)], 6, False, pi/6)


def handle(p, width, y, r, reach, seat):
    """Draw the grip and both radiused elbows as one continuous tube."""
    bend = 1.28*r
    foot = width/2 - r*1.2
    z = reach-r
    rings = []
    for s in (-1, 1):
        # Start each foot in the pressing and sweep a quarter circle inwards.
        sections = [(foot, seat-.001, 0, r*1.2)]
        for t in ((pi/6, pi/2) if r < .006 else (0, pi/4, pi/2)):
            sections.append((foot-bend*(1-cos(t)), z-bend*(1-sin(t)), t, r))
        for x, depth, t, radius in sections[::-s]:
            ring = []
            for i in range(8):
                u, v = radius*cos(i*pi/4), radius*sin(i*pi/4)
                ring.append((s*(x+u*cos(t)), y+v, depth+u*sin(t)))
            rings.append(ring)
    p.loft(rings, "graphite", smooth=True)


def front(name):
    w, h, (cw, ch), cy, width = FRONTS[name]
    p = Part()
    wide = name == "front_d"
    small = name in ("front_h", "front_b3")
    rim = min(.010, h*.042)
    pressing(p, w/2, h/2, rim, wide, name not in ("front_c", "front_b1"))
    border = .004 if small else min(.014, (w-cw)/2-rim-.004)
    holder(p, cw, ch, cy, border, name not in ("front_m", "front_h", "front_b3"))
    low, high = -h/2+rim, cy-ch/2-.004
    r = min(.0105, (high-low)*.28, width*.12)
    y, seat = (-.077, .014) if wide else ((low+high)/2, .020)
    if name in ("front_d", "front_b1"):
        # Flare the mounting feet to a half-width pull. Only the middle
        # grip can project beyond the 27.5 mm clearance at the ends.
        width += .010
        for s in (-1, 1):
            inner = width/2-.026
            p.loft([[(s*x, y+v, z) for x, v in
                     ((inner, -h), (outer, -h), (outer, h), (inner, h))]
                    for z, outer, h in ((seat-.001, w/4, .014), (.026, w/4-.006, .011))],
                   "graphite")
        seat = .026
    handle(p, width, y, r, min(.052, .034+1.75*r), seat)
    return p


def upright():
    p = Part()
    # Two returns on the channel, a punched centre strip and a recessed
    # spine. Each bridge stops 20 mm either side of a hook centre.
    for s in (-1, 1):
        cheek = [(.0065, .300), (.021, .300), (POST, .296), (POST, .288),
                 (.022, FACE), (.012, FACE), (.012, .288), (.021, .288),
                 (.021, .295), (.019, .297), (.0065, .297)]
        p.prism("slate", [(s*x, z) for x, z in cheek], "y", .012, HIGH)
    p.span("deep_slate", (-.016, .012, FACE+.0006), (.016, HIGH, .2886))
    ends = [.012] + [y+d for y in SLOTS for d in (-.020, .020)] + [HIGH]
    for lo, hi in zip(ends[::2], ends[1::2]):
        p.span("slate", (-.0065, lo, .297), (.0065, hi, .300))

    # Hem both ends of the thin partition inside the five millimetre web.
    edge = [(-WEB, .286), (WEB, .286), (WEB, .261), (.001, .259),
            (.001, BACK+.024), (WEB, BACK+.022), (WEB, BACK+.002),
            (.0005, BACK), (-.0005, BACK), (-WEB, BACK+.002),
            (-WEB, BACK+.022), (-.001, BACK+.024), (-.001, .259), (-WEB, .261)]
    p.prism("slate", edge, "y", LOW, HIGH)

    # The folded shoe spreads the load onto two anchors. The centre rib
    # stays within the partition so the bottom shelf can sit on the sill.
    p.span("deep_slate", (-.045, 0, .205), (.045, .012, .300), .002)
    p.prism("slate", [(.218, .011), (.293, .011), (.293, .031), (.284, .031),
                      (.284, .021), (.280, .018), (.218, .018)], "x", -.016, .016)
    p.prism("slate", [(.224, .017), (.286, .017), (.286, LOW+.002),
                      (.269, LOW+.002), (.224, .034)], "x", -WEB, WEB)
    for s in (-1, 1):
        x = s*.030
        p.rod("steel", (x, .011, .251), (x, .015, .251), .012, 8)
        p.bolt((x, .015, .251), (0, 1, 0), .0095, .010)
    return p


def deck(name):
    n, p = DECKS[name], Part()
    half = n*PITCH/4
    a, b = half-WEB-.002, half-POST-.002
    # Bend both sides out of the same blank. The narrower apron projects
    # past the ends of these folds and fits between the two posts.
    side = [(a, -.0015), (a, -DECK), (a-.016, -DECK),
            (a-.016, -.056), (a-.004, -.056), (a-.004, -.0055)]
    p.prism("slate", side+[(-x, y) for x, y in reversed(side)], "z", BACK+.002, .281)
    p.prism("slate", [(BACK, -.002), (BACK, -DECK),
                      (BACK+.016, -DECK), (BACK+.016, -.056),
                      (BACK+.004, -.056), (BACK+.004, -.002)], "x", -a, a)
    p.prism("slate", [(.265, -DECK), (.288, -DECK), (.292, -.056),
                      (.292, -.005), (.288, -.001), (.279, -.001),
                      (.279, -.006), (.287, -.006), (.287, -.055),
                      (.265, -.055)], "x", -b, b)
    p.span("rubber", (-a+.018, -.0035, -.270), (a-.018, 0, .270))
    for s in (-1, 1):
        # The forward tongue also closes the notch behind the post.
        # Its top and bottom edges tuck under the two folds of the tray.
        p.prism("steel", [(s*(b-.001), -.004), (s*(a+.002), -.013),
                          (s*(a+.002), -.048), (s*(b-.001), -.058)],
                "z", .266, .280)
        p.prism("steel", [(s*(a-.003), -.016), (s*(a+.002), -.019),
                          (s*(a+.002), -.047), (s*(a-.003), -.040)],
                "z", -.283, -.265)
    for i in range(n):
        x = -half+(i+.5)*PITCH/2
        hat = [(-.044, -.005), (.044, -.005), (.044, -.010), (.029, -.010),
               (.018, -.043), (-.018, -.043), (-.029, -.010), (-.044, -.010)]
        p.prism("deep_slate", [(x+u, y) for u, y in hat], "z", BACK+.003, .288)
    return p


def plinth(p, half, back, height, sill, nose, inset):
    # A recessed toe board with a proud kick strip and a shadow under
    # the sill. Leave the ends square so adjacent bays share one line.
    p.prism("deep_slate", [(back, 0), (.188, 0), (.188, .011), (.197, .011),
                           (.200, .014), (.200, .046), (.196, .050), (.192, .050),
                           (.192, height), (back, height)], "x", -half, half)
    p.prism("slate", [(back, height), (nose-.032, height),
                      (nose-.029, height+.003), (nose-.004, height+.003),
                      (nose, height+.007), (nose, sill-.003),
                      (nose-.003, sill), (back, sill)], "x", -half+inset, half-inset)


def cap(p, half, back, base):
    # Fold the two edges out over the name plate. The underside steps up
    # behind the lower hem, where the cabinet rails end.
    p.prism("slate", [(back, base), (.256, base), (.261, base+.005),
                      (.278, base+.005), (.282, base), (.297, base),
                      (.300, base+.003), (.300, base+.012), (.298, base+.015),
                      (.298, TOP-.019), (.300, TOP-.016), (.300, TOP-.006),
                      (.294, TOP), (back+.005, TOP), (back, TOP-.005)], "x", -half, half)


def bay_shell():
    p, a = Part(), PITCH/2
    b, y = (HIGH-LOW)/2, (HIGH+LOW)/2
    # The shallow perimeter trough leaves a full flat up to the racks.
    profile = [(0, -.300), (0, -.291), (.009, -.291), (.014, -.295),
               (.034, -.295), (.045, BACK)]
    p.loft([outline(a-d, b-d, z, cy=y) for d, z in profile], "slate")
    plinth(p, a, -.300, .135, LOW, SHELF, WEB)
    cap(p, a, -.300, HIGH)
    return p


def end_panel_60():
    p, a = Part(), .585/2
    # A deeper kick panel below the flat letter field. Both pressings
    # return to the same screw flange and meet across the waist.
    for lo, hi, depth in ((.035, .730, .008), (.730, TOP, .015)):
        b, y = (hi-lo)/2, (hi+lo)/2
        profile = [(.004, 0), (0, .004), (0, .016), (.032, .016),
                   (.038, .021), (.054, depth)]
        p.loft([outline(a-d, b-d, z, cy=y) for d, z in profile], "slate")
    # Leave the full 435 by 1100 mm letter seat clear inside the frame.
    p.loft([outline(x, h, z, cy=1.350) for x, h, z in
            ((.233, .564, .014), (.231, .562, .020),
             (.222, .553, .020), (.221, .552, .014))], "steel", closed=True)
    p.loft([outline(.199, .031, .007, cy=.200),
            outline(.180, .016, .017, cy=.200)], "slate")
    for s in (-1, 1):
        for level in (.135, TOP-.100):
            p.bolt((s*(a-.015), level, .016), (0, 0, 1), .0085, .005)
    return p


def bank_body():
    p = Part()
    p.prism("deep_slate", [(-.150, 0), (.188, 0), (.200, .012),
                           (.200, .108), (-.150, .108)], "x", -.600, .600)
    p.span("slate", (-.600, .108, -.150), (.600, .138, .300))
    for s in (-1, 1):
        with p.frame(move(0, 0, .075) @ rot((0, 1, 0), s*90)):
            for lo, hi in ((.138, .730), (.730, 1.828)):
                b, y = (hi-lo)/2, (hi+lo)/2
                p.loft([outline(.225-d, b-d, x, cy=y) for d, x in
                        ((0, .580), (0, .600), (.038, .600), (.054, .592))], "slate")
    p.span("deep_slate", (-.587, .138, .236), (.587, 1.828, .243))
    # Roll the fascia into a continuous rim above the recessed tray.
    def cap_ring(y, half, back, front):
        return [(-half, y, back), (half, y, back), (half, y, front), (-half, y, front)]

    p.loft([cap_ring(y, .600, -.150, front) for y, front in
            ((1.828, .290), (1.834, .300), (1.842, .298), (2.055, .298),
             (2.062, .300), (TOP-.006, .300), (TOP, .294))] +
           [cap_ring(TOP, .584, -.134, .282),
            cap_ring(TOP-.015, .582, -.132, .280)], "slate")
    return p


def frame(kind):
    p = Part()
    n = {"d": 4, "c": 6, "m": 8, "h": 12}[kind]
    for s in (-1, 1):
        stile = [(.373, .205), (.395, .205), (.395, .243), (.373, .243)]
        if n != 8:
            stile[-1:] = [(.377, .243), (.373, .239), (.373, .231)]
            stile[0] = (.381, .205)
        p.prism("slate", [(s*x, z) for x, z in stile], "y", LOW, HIGH)
    for i in range(n+1):
        y = LOW+(HIGH-LOW)*i/n
        lo, hi = max(LOW, y-.008), min(HIGH, y+.008)
        # Turn the top edge down into the six millimetre reveal.
        profile = [(.213, lo), (.243, lo), (.243, hi-.006), (.239, hi), (.213, hi)]
        if kind == "h":
            profile = [(.213, lo), (.243, lo), (.241, hi), (.213, hi)]
        elif i in (0, n):
            profile = [(.213, lo), (.243, lo), (.243, hi-.002), (.213, hi)]
        p.prism("deep_slate", profile, "x", -.374, .374)

    def post(x, low, high):
        p.span("deep_slate", (x-.005, low, .219), (x+.005, high, .241))

    if kind == "m":
        post(0, LOW, LOW+.225)
        for x in (-.125, .125):
            post(x, LOW+.225, HIGH)
    else:
        count = {"d": 1, "c": 2, "h": 5}[kind]
        for i in range(1, count):
            post(-.375+.75*i/count, LOW, HIGH)
    return p


def clip(name):
    p = Part()
    w, h, up = CLIPS[name]
    a, b = w/2, h/2
    p.span("deep_slate", (-a-.0015, -b-.0015, .0006), (a+.0015, b+.002, .002))

    # A U-shaped pocket, open across the top for changing the card.
    def pocket(d, z):
        x = a+.0045-d
        return [(-x, b+.002-d, z), (-x, -b-.004+d, z), (x, -b-.004+d, z),
                (x, b+.002-d, z), (a, b+.002-d, z), (a, -b, z),
                (-a, -b, z), (-a, b+.002-d, z)]

    p.loft([pocket(0, 0), pocket(0, .0045), pocket(.0015, .006)], "steel")
    # The long card needs a broad spring clip bearing against the apron
    # below the deck's bevel, with the return resting over the top fold.
    seat, face, half = (up-.0004, 0, .042) if name == "clip_200" else (up, .0001, .016)
    p.prism("steel", [(-.019, seat), (face, seat), (face, b+.0005),
                      (.003, b+.0005), (.003, up+.001), (.0005, up+.0035),
                      (-.017, up+.0035), (-.019, up+.002)], "x", -half, half)
    return p


S1 = {n: (lambda n=n: front(n)) for n in FRONTS}
S1.update({f.__name__: f for f in (upright, bay_shell, end_panel_60, bank_body)})
S1.update({f"cabinet_{k}": (lambda k=k: frame(k)) for k in DRAWERS})
S1.update({n: (lambda n=n: deck(n)) for n in DECKS})
S1.update({n: (lambda n=n: clip(n)) for n in CLIPS})
sys.exit(not finish("S1", S1))
