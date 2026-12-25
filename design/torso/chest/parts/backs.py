"""The two back plates: a frame, a catch that drops into the shoulder beam, three armour skins each. Both sides are built the same. See armour.md. Run: see kit.py."""
import math, kit
from kit import Page, Piece, Placed, Sub, box, prism, rod
from front import cell, plane, deep, thin, less, square, screw, hole, neg, hung, X, Y, Z

P = []; T, U = .020, .023                                     # skin; skin and rubber
LEFT = {"b1": "e1", "b2": "e1", "b5": "e2", "b3": "e4", "b4": "e4", "b8": "e5", "b6": "e3", "b7": "e3"}
def add(pn, name, page, solids, job, joint, holds, way, cut=(), at=((0, 0, 0),), handed=False, **k):
    k = {"mat": "frame", **k}; base, _, use = pn.partition("@"); P.append(Piece(base+("-R" if handed else "")+(f"@{use}" if use else ""), name, page, solids, job, joint, holds, way, cut, at, **k))
    l = Piece(base+"-L" if handed else f"{base}@l{use}", name, LEFT[page], solids, job, joint, holds, way, cut, at, **{**k, "label": False}); l.placed = [Placed(l, (-o[0], o[1], o[2]), (-1, 1, 1)) for o in at]; P.append(l)
IN = (1.5, -1.45, 13.9); q = lambda *a: plane(*a, IN)
FLAT, LEAN = ((0, 1, 0), 1.50), q((1, -1.36, 14.80), (2, -1.36, 14.80), (1, -1.36+.6545*.3, 15.10))      # rear face: upright, then leaning in from Z14.586
edge = lambda z0, x0, z1, x1: q((x0, -1.4, z0), (x1, -1.4, z1), (x0, -1.3, z0))
E0, E1, E2, E3 = edge(12.60, 1.62, 13.10, 2.05), edge(13.10, 2.05, 14.50, 2.34), edge(14.50, 2.34, 14.80, 2.40), edge(14.80, 2.40, 15.05, 2.25)
OUT = [E0, E1, E2, E3]; bis = less(FLAT, LEAN); SEAMS = (13.60, 14.40); front = ((LEAN[0][0], -LEAN[0][1], -LEAN[0][2]), 0)
flatfront = ((0, -1, 0), -1.40); leanfront = (tuple(-v for v in LEAN[0]), -(LEAN[1]-.10*LEAN[0][1]))     # the inside face, 0.10 further forward
k_ = math.sqrt(.5); INNER, FOOT = ((k_, k_, 0), k_*(1.50-1.04-.015)), ((0, k_, k_), k_*(1.50-12.60-.015))      # the edges that show beside the core frame are cut back 15 mm
def skin(z0, z1): return [cell((1.04, 2.45, -1.6, -1.1, z0, z1), *OUT, FLAT, LEAN, thin(FLAT, T), less(FLAT, LEAN), INNER, FOOT)]
RIBS = {"A": 12.64, "B": 13.10, "C": 13.60, "D": 14.50}; DEEP = (-1.50+U, -1.437); RY = -1.457; HX = (1.10, 1.35)
off = lambda z, t=0: min((h[0][2]*z+h[1]-t)/-h[0][0] for h in OUT)     # the outline's |X| at height z, t inside it
# frame: two outer posts, one inner post, four ribs, all 40 mm deep and flat, so the left plate's are the same ones turned over
add("CH-935", "Inner post", "b1", [box(1.04, 1.08, *DEEP, 12.60, 14.55)], "Straight edge beside the backpack", "One screw into each rib", "Lies on the stand", [(0, .3, 0)], [c for z in RIBS.values() for c in hole((1.052, RY, z), X, .06, 10, .02)]+[rod((1.03, RY, 12.85), X, .06, .0084)], carry="two-hand", mat="ivory", made="aluminium bar, painted ivory: it shows beside the core", apart=(-.35, 0, 0))
for pn, name, es, zs in (("CH-936-A", "Lower outer post", [E0], (12.60, 13.075)), ("CH-936-B", "Upper outer post", [E1, E2], (13.125, 14.55))):
    add(pn, name, "b1", [cell((1.3, 2.45, *DEEP, *zs), *OUT, thin(es[0], .045))], "Slanted edge of the frame", "Screws into the ribs' ends", "Lies on the stand", [(0, .3, 0)], [c for z in RIBS.values() if zs[0] < z < zs[1] for c in hole((off(z)-.012, RY, z), neg(X), .08, 10, .03)], carry="hand" if zs[0] < 13 else "two-hand", made="aluminium bar", apart=(.35, 0, 0))
for n, (k, z) in enumerate(RIBS.items()):
    s = [box(1.08, off(z)-.02, *DEEP, z-.02, z+.02)] if k == "B" else [cell((1.08, 2.45, *DEEP, z-.02, z+.02), *[deep(h, .0455) for h in OUT])]
    add(f"CH-937-{k}", ["Foot rib", "Knee rib", "Middle rib", "Top rib"][n], "b1", s, "Ties the posts and carries the armour's screws"+("; its end keeps both outer posts apart" if k == "B" else ""), "A screw into each end", "Lies between the posts", [(0, .3, 0)], [rod((1.07, RY, z), X, .05, .0051), *([rod((off(z)-.13, RY, z), X, .13, .0051)] if k != "B" else [])]+([rod((1.20, -1.40, z), neg(Y), .0765, .0101)] if k == "A" else [])+([rod((x, -1.40, z), neg(Y), .09, .0061) for x in (1.16, 1.29)] if k == "D" else []), **({"mat": "ivory", "made": "aluminium bar, painted ivory: it shows over the core"} if k == "A" else {"made": "aluminium bar"}), apart=(0, 0, 0))
add("H-10060", "Screw", "b2", screw((1.052, RY, RIBS["A"]), X, .06, 10), "Pulls the inner post onto a rib", "Thread in the rib", "Thread", [(-.2, 0, 0)], at=[(0, 0, z-RIBS["A"]) for z in RIBS.values()], carry="pocket", tool="torque wrench", mat="steel", apart=(-.55, 0, 0))
add("H-10080", "Screw", "b2", screw((off(RIBS["A"])-.012, RY, RIBS["A"]), neg(X), .08, 10), "Pulls an outer post onto a rib", "Thread in the rib", "Thread", [(.2, 0, 0)], at=[(off(z)-off(RIBS["A"]), 0, z-RIBS["A"]) for k, z in RIBS.items() if k != "B"], carry="pocket", tool="torque wrench", mat="steel", apart=(.60, 0, 0))
# hook: lies on the shoulder beam, Z14.62..14.70, forward to Y-0.76; its catch drops into the beam's slot
add("CH-938", "Hook arm", "b3", [cell((*HX, -1.436, -.76, 14.62, 14.70), deep(FLAT, U), deep(LEAN, U)), box(*HX, -1.436, -1.403, 14.44, 14.62)], "Reaches forward over the shoulder beam and carries the whole plate", "Two bolts through its foot into the top rib", "Its foot stands against the rib", [(0, .3, 0)], [c for x in (1.16, 1.29) for c in hole((x, -.83, 14.688), neg(Z), .12, 12)+hole((x, -1.345, 14.632), Z, .12, 12)+hole((x, -1.415, 14.50), neg(Y), .06, 12)], carry="two-hand", mat="steel", apart=(0, .50, .10))
add("H-12060", "Screw", "b3", screw((1.16, -1.415, 14.50), neg(Y), .06, 12), "Holds the hook arm on the top rib", "Thread in the rib", "Thread", [(0, .3, 0)], at=[(0, 0, 0), (.13, 0, 0)], carry="pocket", tool="torque wrench", mat="yellow", apart=(0, .78, -.05))
add("CH-943", "Catch", "b4", [box(*HX, -.86, -.80, 14.54, 14.62)], "Drops into the beam's slot, so the plate can't slide off", "Two bolts down through the hook arm", "Held up by hand", [(0, 0, -.2)], [rod((x, -.83, 14.5), Z, .2, .0062) for x in (1.16, 1.29)], mat="brass", made="bronze: it wears, not the beam", apart=(0, .50, -.12))
crown = cell((1.045, 2.45, -1.6, -1.1, 14.701, 15.045), *[deep(h, .006) for h in OUT], deep(LEAN, U), thin(LEAN, U+.04))
nl = LEAN[0]; onl = lambda x, z, t: tuple(a+t*b for a, b in zip((x, -1.36+.6545*(z-14.80), z), nl)); SKL = [(1.45, 14.93), (2.05, 14.93)]
add("CH-942", "Crown plate", "b4", [crown], "Stands on the hook arm and holds up the leaning part", "Two bolts up through the hook arm", "Stands on the hook arm", [(0, .3, 0)], [rod((x, -1.345, 14.6), Z, .16, .0062) for x in (1.16, 1.29)]+[rod(onl(x, z, .01), nl, .07, .0042) for x, z in SKL], handed=True, carry="two-hand", made="aluminium plate, 40 mm", apart=(0, .15, .35))
add("H-12120", "Bolt", "b4", screw((1.16, -.83, 14.688), neg(Z), .12, 12), "Holds the catch", "Thread in the catch", "Thread", [(0, 0, .2)], at=[(0, 0, 0), (.13, 0, 0)], carry="pocket", tool="torque wrench", mat="yellow", apart=(0, .50, .35))
add("H-12120@crown", "Bolt", "b4", screw((1.16, -1.345, 14.632), Z, .12, 12), "Holds the crown plate", "Thread in the crown plate", "Thread", [(0, 0, -.14)], at=[(0, 0, 0), (.13, 0, 0)], carry="pocket", tool="torque wrench", mat="yellow", apart=(0, .30, -.15))
add("CH-944", "Rubber strip", "b5", [box(1.04, 1.08, -1.48, -1.477, 12.61, 14.45)], "Between armour and frame, against rattle", "Squeezed by the armour", "Glue on its back", [(0, -.3, 0)], carry="pocket", mat="rubber", made="rubber, 3 mm", apart=(-.35, -.30, 0))
for k, (z0, z1) in {"A": (12.70, 13.05), "B": (13.15, 13.55), "C": (13.65, 14.44)}.items():
    add(f"CH-945-{k}", "Damping sheet", "b5", [cell((1.12, 2.4, -1.48, -1.472, z0, z1), *[deep(h, .06) for h in OUT])], "Glued behind the big plate: knock on it and it says tock, not bong", "Glue, then the armour's own screws press the frame round it", "Tacky at once", [(0, -.3, 0)], mat="rubber", made="rubber, 8 mm", label=k == "B", apart=(0, -.30, 0))
S8 = {"939": [(1.25, 12.64), (1.45, 12.64), (1.70, 13.10), (1.30, 13.589), (2.00, 13.589)], "940": [(1.45, 13.611), (1.85, 13.611), (1.50, 14.489), (2.05, 14.489)], "941": [(1.60, 14.511), (1.95, 14.511)]}
thr = lambda k: [rod((x, -1.45, z), neg(Y), .038, .0042) for x, z in S8[k]]
for p in P:
    if p.pn.startswith("CH-937-") or p.pn.startswith("CH-936-"): p.cut += [rod((x, -1.43, z), neg(Y), .06, .0042) for v in S8.values() for x, z in v]
TAB = cell((1.04, 1.60, -1.6, -1.0, 15.05, 15.14), edge(15.05, 1.60, 15.14, 1.54), LEAN, thin(LEAN, T)); ups = [cell((1.04, 2.45, -1.6, -1.1, 14.5015, 15.05), *OUT, FLAT, LEAN, thin(h, T), less(h, o), INNER) for h, o in ((FLAT, LEAN), (LEAN, FLAT))]
for pn, name, solids, k, job, a in (("CH-939", "Lower skin", skin(12.60, 13.5985), "939", "Armour, tapering to the waist", (0, -.62, -.12)), ("CH-940", "Middle skin", skin(13.6015, 14.4985), "940", "Armour, the big flat part", (0, -.62, 0)), ("CH-941", "Upper skin", ups+[TAB], "941", "Armour, folded: it leans in to the top", (0, -.55, .30))):
    add(pn, name, "b6", solids, job, f"{len(S8[k])+(2 if k == '941' else 0)} screws from inside", "Two clamps of the stand", [(0, -.3, 0)], thr(k)+([rod(onl(x, z, .010), nl, .03, .0042) for x, z in SKL] if k == "941" else []), handed=True, carry="two-hand", mat="ivory", made="aluminium armour plate, 20 mm", apart=a)
AL = [p for v in S8.values() for p in v]
add("H-08050", "Screw", "b7", screw((AL[0][0], -1.437, AL[0][1]), neg(Y), .05, 8), "Pulls a skin tight; ends inside the plate", "Thread in the skin", "Thread", [(0, .2, 0)], at=[(x-AL[0][0], 0, z-AL[0][1]) for x, z in AL], carry="pocket", tool="torque wrench", mat="steel", apart=(0, .30, 0))
p0 = onl(*SKL[0], U+.04); add("H-08050@crown", "Screw", "b7", screw(p0, neg(nl), .05, 8), "Pulls the upper skin onto the crown", "Thread in the skin", "Thread", [tuple(.2*v for v in nl)], at=[(SKL[1][0]-SKL[0][0], 0, 0), (0, 0, 0)], carry="pocket", tool="torque wrench", mat="steel", label=False, apart=(0, .45, .12))
add("CH-946", "Foot arm", "b8", [rod((1.20, -1.437, 12.64), Y, .315, .022), rod((1.20, -1.475, 12.64), Y, .038, .010)], "Leans on the chest's leg, so the plate can't swing in", "Its own thread, M20", "Thread", [(0, .3, 0)], carry="hand", mat="steel", apart=(0, .30, 0))
add("CH-947", "Rubber foot", "b8", [rod((1.20, -1.160, 12.64), Y, .038, .030, .0221), rod((1.20, -1.122, 12.64), Y, .017, .030)], "Soft end of the foot arm", "Pushed on", "Its own grip", [(0, .3, 0)], carry="pocket", mat="rubber", made="rubber", apart=(0, .50, 0))
add("CH-948", "Side buffer", "b8", [box(1.002, 1.04, -1.476, -1.41, 12.80, 12.90), rod((1.04, RY, 12.85), X, .036, .0083)], "Leans on the backpack's lower pad: the plate hangs from its inner end, so its foot would swing in under the hook", "Pulled through its hole in the inner post", "Its own neck", [(-.15, 0, 0)], [], carry="pocket", mat="rubber", made="rubber", apart=(-.60, 0, 0))
S_, B_ = "stand", "torque wrench"
PAGES = [
 Page("b1", "Frame", "lay out", S_, "Lay out the frame of the right back plate first.", "The plate's outline in bars, like a ladder with one bent side", waits=[]),
 Page("b2", "Frame screws", B_, S_, "Screw the frame together first.", "Seven screws, sunk into the edges"),
 Page("b5", "Rubber", "press on", S_, "Press on the rubber first.", "Knock on it: no ring"),
 Page("b3", "Hook arm", "lift on, wrench", S_, "Bolt on the hook arm first.", "A thick arm sticks out at the top: this carries everything"),
 Page("b8", "Feet", "screw in by hand", S_, "Fit the foot arm and the side buffer first.", "Two rubber feet: one leans on the leg in front, one on the backpack's pad beside it"),
 Page("b4", "Catch and crown", B_, S_, "Bolt on the catch and the crown plate first.", "A bronze tooth under the arm, a leaning plate on top"),
 Page("b6", "Skins", "hoist, lay on", S_, "Set the frame down on its three skins first.", "The floor hoist takes the frame off the stand. Three clean plates lie down there on their faces, two thin joints between them; the frame comes down on their backs.", extra=30),
 Page("b7", "Skin screws", B_, S_, "Screw the skins tight from inside first.", "The joints close; nothing shows outside"),
 Page("e1", "Left frame", "lay out, wrench", S_, "Build the frame of the left back plate first.", "The same bars, turned over", waits=["b7"]),
 Page("e2", "Left rubber", "press on", S_, "Press the rubber onto the left frame first.", "Four pieces, one page"),
 Page("e4", "Left hook arm", "lift on, wrench", S_, "Bolt on the left hook arm, catch and crown plate first.", "The same thick arm with its bronze tooth"),
 Page("e5", "Left foot", "screw in by hand", S_, "Fit the left foot arm and side buffer first.", "The side buffer looks the other way"),
 Page("e3", "Left skins", "hoist, then wrench", S_, "Screw on the three left skins first.", "Its own three skins, faces down, and the hoist lowers the left frame on them; now there is a pair", extra=30),
 Page("m1", "Hook on the pair", "crane", "lift down", "Hook on both back plates first.", "Both drop together; two bronze teeth fall into the beam", kind="move", extra=60)]
SUB = Sub("backs", "Back plates (both)", (935, 949), (-2.41, 2.41, -1.51, -.75, 12.59, 15.15), PAGES, P, view=(28, 18))
if __name__ == "__main__":
    kit.main(SUB, hung(SUB, [(0, 0, .75)], ("base", "skeleton", "neck", "sockets")))
