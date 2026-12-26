"""Cockpit mount: rubber feet with a latch that shuts by itself on the stud under the cockpit's ear. One of four, drawn at the right rear corner. See mounts.md."""
import kit
from kit import Page, Piece, Placed, Sub, ball, bar, box, prism, rod
CX, CY, CZ = .82, -.30, 12.40                                 # the stud's line on the deck; all sizes below are millimetres from here: x away from the cockpit, z up
at = lambda x, y, z: (CX+x/1000, CY+y/1000, CZ+z/1000)
def B(x0, x1, y0, y1, z0, z1): a, b = at(x0, y0, z0), at(x1, y1, z1); return box(a[0], b[0], a[1], b[1], a[2], b[2])
def R(x, y, z, n, r, r0=0, d=(0, 0, 1), r2=None): return rod(at(x, y, z), d, n/1000, r/1000, r0/1000, None if r2 is None else r2/1000)
def screw(x, y, z, d, n, m): return [R(x, y, z, n, m/2, d=d), R(*(a-m*b for a, b in zip((x, y, z), d)), m, .75*m, d=d)]
def hole(x, y, z, d, n, m, back=12): return [R(x, y, z, n+1, m/2, d=d), R(*(a-back*b for a, b in zip((x, y, z), d)), back, .75*m+.3, d=d)]
DN, IN = (0, 0, -1), (-1, 0, 0)
P = []
def add(pn, *a, twin=False, apart=(0, 0, 0), way=(), **k):
    p = Piece(pn, *a, apart=[v/1000 for v in apart], way=[[v/1000 for v in w] for w in way], **{"carry": "pocket", **k}); P.append(p)
    if twin: p.placed.append(Placed(p, (0, 2*CY, 0), (1, -1, 1)))      # its mirror image across the stud's line; every twin part is the same from both sides
    return p
OPEN, PULL = 7, 14                                            # how far a jaw opens, and how far the ring pulls for it
SEAT = [(0, s*55) for s in (1, -1)]                           # the two M12 screws into the deck
COVER = [(x, y, 93.5) for x in (-62, 62) for y in (-50, 50)]

add("CH-301", "Mount base", "base", [B(-80, 80, -80, 80, 0, 10), R(0, 0, 10, 20, 20)], "Stands on the deck; its boss is the last stop if the rubber is squashed flat", "two screws into the deck", "own weight", carry="hand", mat="steel", apart=(0, 0, -30),
    cut=[R(0, 0, 6, 25, 12)]+[R(x, y, -1, 12, 6.3) for x, y in SEAT]+[R(s*60, 0, 4, 7, 4) for s in (1, -1)])
add("D-08040", "Ø8 × 40 pin", "base", [R(60, 0, 4, 40, 4)], "Stops the latch body turning; loose in the body, so the rubber can still move", "tapped into a tight hole", "tight in its hole", way=[(0, 0, 80)], at=((0, 0, 0), (-.12, 0, 0)), tool="mallet", mat="steel", apart=(60, 0, 40))
PAD = 28/3
add("CH-302", "Rubber pad", "rubber", [R(0, 0, 10, PAD, 40, 21)], "Carries a quarter of the cockpit and swallows the shaking", "squeezed by the centre bolt", "threaded on the boss", way=[(0, 0, 80)], at=[(0, 0, PAD*i/1000) for i in range(3)], mat="rubber", made="rubber bonded to a thin steel ring", apart=(0, 0, 45))
add("CH-303", "Dust skirt", "rubber", [R(0, 0, 10, 28, 42.5, 40.2)], "Keeps grit out of the rubber", "caught between base and body", "stands round the pads", way=[(0, 0, 80)], mat="ochre", made="soft rubber", apart=(-125, 0, 60))
CAV = B(-46, 70, -41.5, 41.5, 69.3, 78.5)
add("CH-304", "Latch body", "body", [B(-78, 68, -62, 62, 38, 90)], "Holds the whole latch; it floats on the rubber", "the centre bolt catches it from inside", "sits on the pads, over the two pins", way=[(0, 0, 90)], carry="hand", apart=(0, 0, 120),
    cut=[CAV, R(0, 0, 37, 10, 15), R(0, 0, 46, 60, 22), B(-15.2, 15.2, -43.2, 43.2, 78.5, 91), R(30, 30, 55, 36, 3.6)]+[R(x, y, 37, 60, 12.5) for x, y in SEAT]+[R(s*60, 0, 37, 18, 6) for s in (1, -1)]+[c for s in (1, -1) for c in hole(71.5, s*50, 66, IN, 16, 6)]+[c for o in COVER for c in hole(*o, DN, 16, 6)])
add("CH-305", "Centre bolt", "centre", [R(0, 0, 8, 22, 12), R(0, 0, 30, 18, 14), R(0, 0, 48, 6, 20)], "Lets the body sink and shake, but never lift more than 2 mm", "thread in the boss, tight on its own shoulder", "thread", way=[(0, 0, 90)], carry="hand", tool="torque wrench", mat="yellow", made="steel, M24", apart=(0, 0, 185))
add("CH-306", "Click spring", "click", [R(30, 30, 55.3, 7.3, 3.2, 1.8)], "Pushes the click ball up", "caught in its pocket under the ball", "drops into its pocket", way=[(0, 0, 60)], mat="steel", made="spring steel", apart=(150, 70, 175))
add("CH-307", "Click ball", "click", [ball(at(30, 30, 66.1), .0034)], "Snaps into a dimple and holds the latch open once the ring is pulled right out", "caught under the slide", "sits on its spring", way=[(0, 0, 60)], mat="steel", made="bearing steel", ready="a bearing ball, bought ground", apart=(150, 70, 205))
SLOT = [bar(at(3, s*24.5, 74), at(-17, s*34.5, 74), .0064, .03) for s in (1, -1)]
add("CH-308", "Cam slide", "slide", [B(-44, 42, -41, 41, 69.5, 78.3), B(42, 54, -11, 11, 69.5, 78.3), B(54, 118, -7, 7, 71, 77)], "Its two slanting slots move both jaws at once", "runs in its slot in the body; the end cap keeps it in", "in its slot", way=[(150, 0, 0)], carry="hand", mat="steel", apart=(190, 0, 100),
    cut=[*SLOT, B(-31, 17, -17, 17, 69, 79), ball(at(16, 30, 67.5), .0034), R(110, 0, 70, 9, 3)])
add("CH-309", "Jaw", "jaws", [prism([(at(0, y, z)[1], at(0, y, z)[2]) for y, z in ((10, 78.6), (10, 83), (16.5, 89.5), (36, 89.5), (36, 78.6))], "x", at(-15, 0, 0)[0], at(15, 0, 0)[0])], "Hooks over the stud's head; its sloped nose is pushed aside when the stud comes down", "in its groove, under the guide cone", "lies on the slide in its groove", twin=True, way=[(0, 0, 60)], mat="steel", made="hardened steel", apart=(0, 28, 215), cut=[R(0, 26, 78, 13, 3)])
add("D-06020", "Ø6 × 20 pin", "jaws", [R(0, 26, 69.5, 20, 3)], "Joins a jaw to its slot in the slide", "tight in the jaw, free in the slot", "tight in the jaw", twin=True, way=[(0, 0, 70)], tool="mallet", mat="yellow", apart=(0, 28, 255))
add("CH-310", "Flag sleeve", "flag", [B(54, 78, -7, 7, 69.6, 71), B(54, 78, -7, 7, 77, 78.2), B(54, 78, -11, -7, 69.6, 78.2), B(54, 78, 7, 11, 69.6, 78.2)], "Red shows outside the end cap when the latch is open; nothing shows when it is shut", "pressed on up to the slide's shoulder", "tight on the slide", way=[(120, 0, 0)], mat="red", apart=(210, 0, 100))
add("CH-311", "Return spring", "flag", [R(42, 27, 74, 26, 4.2, 2.6, d=(1, 0, 0))], "Shuts the latch by itself", "squeezed between slide and end cap", "in the end of the slide's slot", twin=True, way=[(100, 0, 0)], mat="steel", made="spring steel", apart=(165, 40, 100))
add("CH-312", "End cap", "cap", [B(68, 78, -58, 58, 60, 89.8)], "Closes the slot and pushes on both springs", "two screws", "pushed by hand against the springs until a screw bites", way=[(110, 0, 0)], apart=(265, 0, 100), mat="steel", cut=[B(60, 80, -11.4, 11.4, 69.3, 78.5)]+[c for s in (1, -1) for c in hole(71.5, s*50, 66, IN, 16, 6)])
add("H-06016", "M6 × 16 screw", "cap", screw(71.5, 50, 66, IN, 16, 6), "Holds the end cap", "thread in the body", "thread", twin=True, way=[(80, 0, 0)], tool="torque wrench", mat="yellow", apart=(300, 0, 100))
add("CH-313", "Pull ring", "ring", [B(100, 126, -12, 12, 64, 84), B(120, 126, -35, 35, 68, 80), B(126, 152, 29, 35, 68, 80), B(126, 152, -35, -29, 68, 80), B(152, 160, -35, 35, 68, 80)], "The one handle that opens the latch", "a pin through ring and slide", "slides on the end of the slide", way=[(70, 0, 0)], carry="hand", mat="yellow", apart=(335, 0, 100), cut=[B(99, 118.5, -7, 7, 71, 77), R(110, 0, 63, 22, 3)])
add("D-06020@ring", "Ø6 × 20 pin", "ring", [R(110, 0, 64, 20, 3)], "Holds the ring on the slide", "tight in the ring", "tight in its hole", way=[(0, 0, 60)], tool="mallet", mat="steel", apart=(335, 0, 165), label=False)
add("CH-314", "Guide cone", "cone", [B(-78, 78, -62, 62, 90, 100)], "Its funnel leads the stud in; the cockpit's ear rests on its flat top; it keeps the jaws and their pins down", "four screws", "sits on the body", way=[(0, 0, 60)], carry="hand", mat="steel", apart=(0, 0, 300),
    cut=[R(0, 0, 89.9, 10.2, 17, r2=26)]+[R(x, y, 89, 12, 12.5) for x, y in SEAT]+[c for o in COVER for c in hole(*o, DN, 16, 6)])
add("H-06016@cone", "M6 × 16 screw", "cone", screw(*COVER[0], DN, 16, 6), "Holds the guide cone", "thread in the body", "thread", at=[(x*.124, y*.1, 0) for x in (0, 1) for y in (0, 1)], way=[(0, 0, 50)], tool="torque wrench", mat="yellow", apart=(0, 0, 340), label=False)
add("W-12", "M12 washer", "deck", [R(0, 55, 10, 2.5, 12, 6.2)], "Spreads the screw's load", "under the screw", "on the screw", twin=True, way=[(0, 0, 140)], mat="steel", apart=(0, 90, 60))
add("C-12040", "M12 × 40 screw", "deck", screw(0, 55, 12.5, DN, 40, 12), "Holds the mount on the deck", "thread in the deck", "thread", twin=True, way=[(0, 0, 140)], tool="torque wrench", mat="yellow", apart=(0, 90, 100))

PAGES = [
 Page("base", "Base", "tap in", "bench", "Tap both pins into the mount base first.", "A plate with a stub in the middle and two pins", waits=[]),
 Page("rubber", "Rubber", "stack", "bench", "Stack the three rubber pads first.", "Three black rings, then an ochre skirt round them"),
 Page("body", "Latch body", "lower over", "bench", "Set the latch body on the rubber first.", "The block gives a little when you lean on it"),
 Page("centre", "Centre bolt", "torque wrench", "bench", "Tighten the centre bolt first.", "It goes in down the middle and stops dead: the body still gives, but can't lift off"),
 Page("click", "Click ball", "drop in", "bench", "Drop in the click spring and ball first.", "A ball bobs in a small hole"),
 Page("slide", "Cam slide", "push in from the side", "bench", "Slide in the cam slide first.", "The ball ducks as the plate runs over it; two slanting slots show from above"),
 Page("jaws", "Jaws", "drop in, tap", "bench", "Fit both jaws and their pins first.", "Push the slide by hand: both jaws move, opposite ways"),
 Page("flag", "Flag and springs", "slide on", "bench", "Slide on the red sleeve and both springs first.", "Red all round the stem"),
 Page("cap", "End cap", "push and screw", "bench", "Screw on the end cap first.", "The springs push back; the red goes in"),
 Page("ring", "Pull ring", "tap in", "bench", "Pin on the pull ring first.", "A handle to pull"),
 Page("try", "First pull", "pull", "bench", "Pull the ring once first.", "Jaws open, red comes out, click: it stays. Push: snap, shut", kind="test", extra=10),
 Page("cone", "Guide cone", "torque wrench", "bench", "Screw on the guide cone first.", "The works close; a funnel is left, with two jaws at the bottom"),
 Page("stud", "Test stud", "push down, then lift", "bench", "Try the latch with the test stud first.", "Push: the ring jumps out and back. Lift: the whole mount comes up with the stud. Pull the ring: it drops free", kind="test", extra=15),
 Page("carry", "Onto the deck", "carry", "lift down", "Carry the four mounts to the deck first.", "Ring outwards, away from the track", kind="carry", extra=25),
 Page("deck", "Deck screws", "torque wrench", "lift down", "Screw all four mounts to the deck first.", "Two screws, down through the wells in the cone"),
]
hx = lambda y: [(.70, .8135, y-.0065, y+.0065), (.8265, 1.02, y-.0065, y+.0065)]                 # the deck round its two threads
DECK = [box(*r, 12.36, 12.40) for r in [(.70, 1.02, -.60, -.3615), *hx(-.355), (.70, 1.02, -.3485, -.2515), *hx(-.245), (.70, 1.02, -.2385, .33)]]
FIXED = DECK+[box(.58, .69, -.50, .33, 12.22, 12.40), box(1.02, 1.28, -.60, .33, 12.38, 12.52)]
mm = lambda x, y: (x/1000, y/1000, 0)
SUB = Sub("mounts", "Cockpit mount (one of four)", (301, 320), (.74, 1.00, -.38, -.22, 12.37, 12.50), PAGES, P, fixed=FIXED, mount=[(0, 0, .15)], view=(38, 24), units=4, second="same", moves=[
    ("jaws open", ["CH-309", "D-06020"], lambda t: mm(0, OPEN*t), ["CH-308"]),
    ("ring pulled", ["CH-308", "CH-310", "CH-313", "D-06020@ring"], lambda t: mm(PULL*t, 0), ["CH-311", "CH-309", "D-06020"])])

def latch():
    """The stud under the cockpit's ear, going in and out, with the jaws and slide where it or the ring puts them."""
    head = [R(0, 0, 70, 8, 15), R(0, 0, 78, 22, 9), box(.70, .92, -.40, .82, 12.50, 12.60)]; bad = set(); walls = [kit._Wall(s, n) for s, n in zip(head, ("head", "shank", "ear"))]
    jaw, slide = {"CH-309", "D-06020"}, {"CH-308", "CH-310", "CH-313", "D-06020@ring"}; every = [q for p in P for q in p.placed]
    def look(what, h, o):                                     # h: stud above its seat, o: jaws opened by, slide out by twice that; all mm
        off = lambda q: mm(0, o*q.flip[1]) if q.key in jaw else mm(2*o, 0) if q.key in slide else (0, 0, 0)
        for q in every:
            for w in walls:
                if kit.meet(q, w, [a-b for a, b in zip(off(q), (0, 0, h/1000))], 400): bad.add(f"{what}: stud's {w.key} meets {q.key}, {h:.0f} mm above its seat")
        for a in every:
            if a.key in jaw:
                for b in every:
                    if b.key == "CH-308" and kit.meet(a, b, [i-j for i, j in zip(off(a), off(b))], 400): bad.add(f"{what}: {a.key} jams in the slide, {o:.1f} mm open")
    need = lambda h: 0 if 78+h <= 78.6 or 70+h >= 89.5 else min(5, max(0, 5-(70+h-83)))                # the head's edge, 15 out, against the jaw's sloped nose
    most = 0
    for i in range(0, 31): o = need(60-2*i); most = max(most, o); look("going in", 60-2*i, o+(.2 if o else 0))
    for i in range(0, 16): look("let go", 4*i, OPEN)
    held = min((h/10 for h in range(0, 60) if kit.meet(next(q for q in every if q.key == "CH-309"), walls[0], (0, 0, -h/10000), 700)), default=None)
    print(f"Going in, the jaws open {most:.0f} mm by themselves and the ring jumps out {2*most:.0f} mm; pulled right out it is {PULL} mm and they open {OPEN} mm. Shut, the stud's head reaches 5 mm under each jaw and stops {'there: 0.6 mm of play, then 2 mm until the centre bolt catches the body' if held else 'NEVER'}.")
    print(*(f"  FAIL {b}" for b in sorted(bad)), sep="\n") if bad else print("The stud goes in, is held and comes out clear."); return bad or not held
def openings(apart):
    """The kit draws solids without their holes; these dark patches show the ones that matter."""
    import math
    off = {p.pn: p.apart for p in P}; ring = lambda x, y, z, r: [(x+r*math.cos(a*math.pi/16), y+r*math.sin(a*math.pi/16), z) for a in range(32)]; dark, mid = (38, 40, 43), (120, 126, 131)
    flat = lambda x0, x1, y0, y1, z: [(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)]; wells = lambda z: [(ring(x, y, z, 12.5), dark) for x, y in SEAT]
    slant = lambda s: [(x, s*y, 78.5) for x, y in ((4, 22), (4.6, 29), (-15, 38.8), (-18, 31))]
    L = {"CH-314": [(ring(0, 0, 100.2, 26), mid), (ring(0, 0, 100.4, 17), dark), *wells(100.2)], "CH-304": [(flat(-15.2, 15.2, -43, 43, 90.2), dark), (ring(0, 0, 90.3, 22), dark), *wells(90.2), (ring(30, 30, 90.2, 3.8), dark), ([(68.3, -41.5, 69.3), (68.3, 41.5, 69.3), (68.3, 41.5, 78.5), (68.3, -41.5, 78.5)], dark)],
         "CH-308": [(flat(-31, 17, -17, 17, 78.5), dark), (slant(1), dark), (slant(-1), dark), (ring(16, 30, 78.5, 3), dark)], "CH-301": [(ring(0, 0, 30.2, 12), dark), *[(ring(x, y, 10.2, 6.5), dark) for x, y in SEAT]], "CH-312": [([(78.3, -11.4, 69.3), (78.3, 11.4, 69.3), (78.3, 11.4, 78.5), (78.3, -11.4, 78.5)], dark)] if apart else []}
    return [([tuple(a+b*apart for a, b in zip(at(*q), off[pn])) for q in pts], c) for pn, fs in L.items() for pts, c in fs if apart or pn in ("CH-314", "CH-312")]
if __name__ == "__main__":
    draw = kit.draw; kit.draw = lambda sub, path, apart=1.0, **k: draw(sub, path, apart, extra=openings(apart), **k)
    latch(); kit.main(SUB)
