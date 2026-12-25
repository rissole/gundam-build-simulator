#!/usr/bin/env python3
"""The brow: a folded ivory plate under the spine's lower cross piece, the top of the armour frame round the core's door. Page: brow.md. Run: see kit.py. Robot axes; the right side is written, mirror "x" makes the left."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit
from kit import box, rod, Piece, Page, Sub

X, Y, Z, O = (1, 0, 0), (0, 1, 0), (0, 0, 1), (0, 0, 0)
W, F, B, LOW, TOP, LIP = 1.02, -1.47, -1.74, 12.63, 12.70, 12.715      # half width; front, rear; under side, the cross piece's under side, the rear lip's top
T = .004                                                               # sheet
HX, HY, SLIDE = (.30, .88), -1.605, .020                               # the hangers; the brow goes up this far behind its place, then slides forward
BY = (-1.715, -1.495)                                                  # the screws at a hat bar's two ends
LX, LY = 0, (-1.690, -1.560)                                           # the catch: its spring's screws at the rear, its pin in front
P = []
def add(*a, **k): q = Piece(*a, **k); P.append(q); return q
both = lambda *sh: [kit._put(s, (((k, 0, 0), (0, 1, 0), (0, 0, 1)), O)) for s in sh for k in (1, -1)]

# ==== 1 the brow, upside down on the bench ====
FEET = [(x+t*.0275, y) for x in HX for y in BY for t in (1, -1)]
skin = add("BP-691", "Brow skin", "brow", [box(-W, W, B, F, LOW, LOW+T), box(-W, W, F-T, F, LOW+T, TOP-.001), box(-W, W, B, B+T, LOW+T, LIP), *both(box(W-T, W, B+T, F-T, LOW+T, TOP-.001)), *both(*[rod((*p, LOW+T), Z, .006, .009, m=16) for p in FEET]), *[rod((LX+t*.012, LY[0], LOW+T), Z, .0085, .008, m=16) for t in (1, -1)]],
    "the ivory edge over the core's door; hides the cross piece's seams and slots", "four hat bars inside it", "lies on the bench on its front face", mat="ivory", made="aluminium", carry="two-hand", way=[(0, 0, .3)], apart=(0, 0, -.22),
    cut=both(*[rod((*p, LOW+.003), Z, .02, .003, m=10) for p in FEET])+[rod((LX+t*.012, LY[0], LOW+.003), Z, .02, .0025, m=10) for t in (1, -1)]+[rod((LX, LY[1], LOW-.01), Z, .03, .0065, m=16)])
hat = add("BP-692", "Hat bar", "brow", [box(-.020, .020, -1.705, -1.505, TOP-.006, TOP), *[box(*sorted((t*.016, t*.020)), -1.705, -1.505, LOW+T+.006, TOP-.006) for t in (1, -1)], *[box(*sorted((t*.020, t*.036)), -1.728, -1.482, LOW+T+.006, LOW+T+.010) for t in (1, -1)], *[box(*sorted((t*.016, t*.020)), -1.728, -1.482, LOW+T+.006, LOW+T+.020) for t in (1, -1)]],
    "keeps the thin plate straight and hangs it on a stud: a round hole that runs out in a slot", "four small screws into the skin's pads", "stands on the skin's pads", way=[(0, 0, .2)], at=[(x, 0, 0) for x in HX], mirror="x", mat="dark", made="aluminium", apart=(0, 0, 0),
    cut=[rod((0, HY+SLIDE, TOP-.01), Z, .02, .0125), box(-.0055, .0055, HY, HY+SLIDE, TOP-.01, TOP+.01), rod((0, HY, TOP-.01), Z, .02, .0055)]+[rod((t*.0275, y, LOW), Z, .03, .0032, m=10) for t in (1, -1) for y in BY])
add("H-06012@hat", "Screw M6×12", "brow", [rod((FEET[0][0], FEET[0][1], LOW+T+.010), Z, .0045, .0045, m=12), rod((FEET[0][0], FEET[0][1], LOW+T+.010), (0, 0, -1), .0105, .003, m=10)], "holds a hat bar in the skin, from inside, so nothing shows", "M6 thread in the skin's pad", "its thread, turned in by hand", way=[(0, 0, .06)], at=[(x-FEET[0][0], y-FEET[0][1], 0) for x, y in FEET], mirror="x", tool="torque wrench", mat="yellow", carry="pocket", apart=(0, 0, .14))
add("BP-693", "Catch spring", "catch", [box(LX-.022, LX+.022, LY[0]-.012, LY[0]+.012, LOW+T+.0085, LOW+T+.010), box(LX-.010, LX+.010, LY[0]+.012, LY[1]+.012, LOW+T+.0085, LOW+T+.010)], "a flat strip that pushes the catch pin up", "two small screws into the skin's pads", "one hand on its two pads, until the screws are in", way=[(0, 0, .15)], mat="copper", made="spring steel", carry="pocket", apart=(0, 0, .02),
    cut=[rod((LX+t*.012, LY[0], LOW), Z, .03, .0032, m=10) for t in (1, -1)]+[rod((LX, LY[1], LOW), Z, .03, .0032, m=12)])
add("H-06012@catch", "Screw M6×12", "catch", [rod((LX+.012, LY[0], LOW+T+.010), Z, .0045, .0045, m=12), rod((LX+.012, LY[0], LOW+T+.010), (0, 0, -1), .0105, .0025, m=10)], "holds the catch spring", "M6 thread in the skin's pad", "its thread, turned in by hand", way=[(0, 0, .06)], at=[O, (-.024, 0, 0)], tool="torque wrench", mat="yellow", carry="pocket", apart=(0, 0, .14))
add("BP-694", "Catch pin", "catch", [rod((LX, LY[1], LOW+T+.010), Z, .069, .006, m=16), rod((LX, LY[1], LOW-.003), Z, .0145, .003, m=12), rod((LX, LY[1], LOW-.004), Z, .0065, .006, m=16)], "springs up into the cross piece when the brow has slid home; press its end from below and slide the brow back to take it off", "riveted through the end of its spring", "its spring", way=[(0, 0, .12)], mat="steel", carry="pocket", apart=(0, 0, .20))
# ==== 2 on the robot ====
add("BP-695", "Hanger stud", "browon", [rod((0, HY, TOP-.0125), Z, .006, .011, m=20), rod((0, HY, TOP-.0065), Z, .0065, .0050, m=14), rod((0, HY, TOP), Z, .012, .005, m=14)], "a short stud with a flat head; the brow hangs on four of them", "M10 thread in the cross piece's under side, tight against its smooth neck", "its thread, turned in by hand", way=[(0, 0, -.06)], at=[(x, 0, 0) for x in HX], mirror="x", tool="torque wrench", mat="yellow", carry="pocket", apart=(0, 0, .34))

pages = [
    Page("brow", "Brow", "small screws", "bench", "Screw the four hat bars into the brow first.", "A long shallow ivory tray, two metres wide; four bars stiffen it.", waits=[]),
    Page("catch", "Brow catch", "mallet", "bench", "Fit the catch pin on its spring in the brow first.", "In the middle a pin stands on a flat spring and bobs when you press it."),
    Page("browon", "Brow on", "lift and slide", "robot", "Turn the four hanger studs into the cross piece, then hang the brow.", "Four yellow heads look down from the cross piece. Lift the brow over them, slide it forward, and the pin clicks up.", waits=["catch"], extra=20),
]
fits = [("BP-694", "BP-693", "the pin's thin neck is riveted through the spring"), ("BP-694", "BP-691", "its end goes through the skin's hole from inside, before the rivet head is set"), ("BP-695", "BP-691", "the studs are in before the brow comes; own check"), ("BP-695", "BP-692", "the stud goes through the bar's round hole and along its slot; own check")]
SUB = Sub("brow", "Brow over the core's door", (691, 706), (-1.03, 1.03, -1.745, -1.465, 12.62, 12.72), pages, P, fits=fits, view=(28, 24), units=1)
FIXED = {p.pn for p in P}
# what the spine's lower plate needs for it: four M10 threads and the catch's hole, all from below
def holes(): return [rod((s*x, HY, TOP-.001), Z, .0135, .005, m=14) for x in HX for s in (1, -1)]+[rod((LX, LY[1], TOP-.001), Z, .0135, .0068, m=16)]

def own():
    import spine
    bad = []; low = [q for p in spine.SUB.pieces for q in p.placed if q.lo[2] < 13.05]; mine = [q for p in P if p.page != "browon" for q in p.placed]; studs = [q for p in P if p.pn == "BP-695" for q in p.placed]; pin = next(q for q in mine if q.key == "BP-694")
    chest = [kit._Wall(box(*sorted((s*.76, s*1.00)), -1.46, -1.36, 12.72, 12.98), "the chest's pad") for s in (1, -1)]+[kit._Wall(box(*sorted((s*1.002, s*1.04)), -1.476, -1.41, 12.80, 12.90), "the chest's rubber buffer") for s in (1, -1)]
    path = [(0, -SLIDE, -.30+.02*i) for i in range(16)]+[(0, -SLIDE+.002*i, 0) for i in range(11)]
    for o in path:
        for q in mine:
            down = (o[0], o[1], o[2]-.0135) if q is pin and o[1] else o     # the pin is pressed down by the cross piece until it finds its hole
            for b in low+chest+studs:
                if kit.meet(q, b, down, 400) and (m := f"brow {[round(1000*v) for v in o]} mm from its place: {q.key} meets {b.key}") not in bad: bad.append(m)
    for q in studs:
        h = next(b for b in mine if b.key == "BP-692" and abs(b.off[0]-q.off[0]) < .01)
        if not kit.meet(h, q, (0, 0, -.004), 3000): bad.append("a hat bar isn't held up by its stud")
    plate = next(q for q in low if q.key == "BP-321")
    if not kit.meet(pin, plate, (0, -.004, 0), 3000): bad.append("the catch pin doesn't stop the brow sliding back")
    print("  Goes up 20 mm behind its place, past the four heads, and slides home clear of cross piece, tubes, chest pads and buffers; hangs on all four studs; the pin holds it." if not bad else "", *(f"  FAIL own {b}" for b in dict.fromkeys(bad)), sep="\n"); return bad
def pictures():
    kit.draw(SUB, os.path.join(kit.HERE, "brow-apart.jpg"), view=(24, 30), size=(1700, 900), fit=.66)
    import spine
    seen = type("S", (), {})(); seen.pieces = P+[p for p in spine.SUB.pieces if p.pn.startswith("BP") and all(q.hi[2] < 13.45 for q in p.placed)]; seen.title = "Under the lower cross piece, from behind and below"; seen.view = (205, -16)
    kit.draw(seen, os.path.join(kit.HERE, "brow-together.jpg"), 0, names=False, view=(205, -16), size=(1500, 760), fit=.9)
if __name__ == "__main__":
    if "pictures" in sys.argv: pictures(); sys.exit()
    turn = kit._turn(); bad = own()+kit.check(SUB); kit.table(SUB)
    if "draw" in sys.argv: pictures()
    print("All checks pass." if not bad else f"{len(bad)} FAILED"); sys.exit(bool(bad))
