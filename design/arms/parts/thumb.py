#!/usr/bin/env python3
"""The thumb: a base in the palm's side that sweeps it, a yoke that folds it across the palm, two segments. Page: thumb.md. Run: see kit.py.

Drawn with every joint at 0: straight down beside the first finger. Its drives, tip and pins are the finger's own parts, made by finger.py about 0 and set in place by `put`.
Sweep: about f through (t 6.00, e -0.04), from down towards the palm's open side. Fold: across the palm, towards -f. Tip: back towards the fingers."""
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit, finger as fg
from kit import box, prism, rod, hexa, Piece, Page, Sub, Placed, turned, meet
from finger import disc, S, H, F, RR, TINE, EAR, WS, MOT, SEAT, lay, after, STILL

X0, Y0, B0, T0 = -.04, .73, .41, 6.00                                 # sweep axis (e, t), middle of the thumb (f), middle of the sweep drive (f)
D, L1 = .24, .46                                                      # sweep axis to fold pin, fold pin to tip pin
RANGE = {"sweep": 80, "fold": 45, "tip": 80}
# Each centre follows its own link. The lead runs between adjacent centres.
LEAD_GUIDES = [(0, (0, .245, 0)), (1, (0, .60, 0)), (1, (-.045, Y0+.024, .055)),
               (2, (-.045, Y0+.024, D+.215)), (2, (-.024, Y0-.045, D+L1-.175)),
               (3, (-.024, Y0-.045, D+L1+MOT+.014))]
TB = (((0, 0, -1), (0, 1, 0), (1, 0, 0)), (X0, B0, -T0))              # the finger's axes set down in the base (the drive lies towards the back of the hand)
TF = (((0, -1, 0), (1, 0, 0), (0, 0, 1)), (X0, Y0, -T0-D))            # in the first segment, a quarter turn round
TT = (((-1, 0, 0), (0, -1, 0), (0, 0, 1)), (X0, Y0, -T0-D-L1))        # in the tip, half a turn round
ZERO = dict(F0=0, x0=0, z=0)
low = lambda sh: lay(sh, (0, 0, 0), 0)                                # finger axes (h, f, s) to a laid shape about 0
at = lambda sh: kit._put(sh, (((1, 0, 0), (0, 1, 0), (0, 0, -1)), (X0, 0, -T0)))      # thumb axes: x from the sweep axis, f as it is, s down from it

def put(ps, T):
    """The finger's pieces, made about 0, set in another place: a turn and a shift, never a mirror."""
    R, o = T; Rt = tuple(zip(*R))
    for p in ps:
        p.add, p.cut = kit._put(p.add, T), kit._put(p.cut, T) if p.cut else []; p.way = [kit._mv(R, w) for w in p.way]; p.apart = kit._mv(R, p.apart); new = []
        for q in p.placed:
            Q = kit._mm(kit._mm(R, q.rot), Rt); Q = kit.I3 if all(abs(Q[i][j]-(i == j)) < 1e-9 for i in range(3) for j in range(3)) else Q; new.append(Placed(p, tuple(a+b-c for a, b, c in zip(kit._mv(R, q.off), o, kit._mv(Q, o))), Q))
        p.placed = new
    return ps
def made(f, T, *a, shift=(0, 0, 0), **k):
    P = []; f(P, *a, **{**ZERO, **k}); put(P, T)
    for p in P: p.apart = tuple(u+v for u, v in zip(p.apart, shift))
    return P
def screw(pn, name, pg, o, d, n, r, hr, hh, job, spots=((0, 0, 0),), app=(0, 0, 0)):
    """A cap screw with the underside of its head at o, pointing along d; o, d and spots in thumb axes."""
    back = tuple(-v for v in d); z = lambda v, k=1: (v[0]*k, v[1]*k, -v[2]*k)
    return Piece(pn, name, pg, at([rod(o, d, n, r, m=10), rod(o, back, hh, hr, m=12)]), job, name.split("×")[0].split()[1]+" thread", "its thread, turned in by hand", at=[z(s) for s in spots], way=[z(back, n+.02)], tool="torque wrench", mat="yellow", carry="pocket", apart=app or z(back, .1))

HEX = .0276
FOUR = [(x, y) for x in (-.165, .215) for y in (-.105, .105)]          # four M12 in the palm: (x, s) from the sweep axis
def crown(x0,x1,t0,t1,corner,base,top,dx,dt):
    """Octagonal cap with straight draft on the four sides and both ends."""
    def ring(y,u,v):
        a,b,c,d = x0+u,x1-u,t0+v,t1-v
        k = corner-.45*(u+v)
        return [(x,y,t) for x,t in [(a+k,c),(b-k,c),(b,c+k),(b,d-k),
                                    (b-k,d),(a+k,d),(a,d-k),(a,c+k)]]
    return kit.loft(ring(base,0,0),ring(top,dx,dt))


def build():
    P = []; W = []
    for i, T, sh in ((1, TB, (.16, -.30, .10)), (2, TF, (0, 0, 0)), (3, TT, (0, 0, -.10))): W += made(fg.works, T, i, 0, shift=sh, pg=("drives", "drives", "worms"))
    # Page two. Press the second bush into the loose lower plate on the
    # bench. With the worm in the motor half, lower that half onto the
    # bush. In the motor frame both lower pieces approach together from
    # below, hence the identical relative ways in the assembly check.
    sweep = {p.pn: p for p in W}
    lower, bush2 = sweep["AR-541@1b"], sweep["AR-542@1b"]
    W.remove(lower)
    W.insert(W.index(bush2), lower)
    lower.holds = "lies flat on the bench under the sweep drive"
    P += W
    bush = dict(tool="mallet", mat="brass", made="bronze", carry="pocket")
    low2 = lambda sh, T: kit._put(low(sh), T)
    C3 = made(fg.sides, TT, 3, "AR-553", "Side cheek, tip", 3, None, 0, ("cheeks", "sides")); P += C3[:2]
    # Enter the gap sideways, then feed each part along the thumb.
    # A direct lengthwise approach from above crosses the fold drive.
    e = D+L1; kn = [box(-.1035, .1035, Y0-.132, Y0+.132, e-.165, e-.1195)]
    for v in (1, -1): y = sorted((Y0+v*TINE[0], Y0+v*TINE[1])); kn += [box(-RR, RR, *y, e-.13, e), rod((0, y[0], e), F, TINE[1]-TINE[0], RR, m=28)]
    Q = made(fg.quad, TT, 3, "cheeks", 0, w=(0, 0, -.140)); Q[0].way.insert(0, (.20, 0, .140)); P.append(Q[0])
    P.append(Piece("AR-595", "Knuckle", "cheeks", at(kn), "Ties the first segment's far end and carries the tip's pin", "four screws through the cheeks", "a hand", mat="dark", made="aluminium", carry="hand",
        cut=low2(SEAT, TT)+at([rod((0, .5, e), F, .5, .0162), rod((0, Y0+.1240, e), F, .05, .0265), rod((0, Y0-.1240-.05, e), F, .05, .0265)]+[rod((v*.06, Y0+k*.050, e-.143), (v, 0, 0), .06, .0041) for v in (1, -1) for k in (1, -1)]), way=[(.30, 0, .095), (0, 0, .095)], apart=(0, 0, 0)))
    P += Q[1:]; P += made(fg.grommet, TT, 3, "cheeks", 0, app=(0, 0, 0), shift=(.20, 0, 0))
    # cheeks: the thumb's own on the first segment, the finger's on the tip
    e0, e1 = EAR; t0, t1 = TINE; a, c = fg.cheek(3, None); a += [box(-.10, .10, t0, t1, .19, L1-.121)]
    c += [g for k in (1, -1) for g in (rod((k*.050, .1240, L1-.143), F, .05, .0070), rod((k*.050, .10, L1-.143), F, .05, .0041), rod((k*.080, .1080, .220), F, .05, .0050))]
    G = []
    def two(ps):
        G.append(ps)
        ps.placed.append(Placed(ps, (0, 0, 0), fg.OVER))
    two(Piece("AR-596", "Thumb cheek", "cheeks", low(a), "One side of the first segment; both sides are the same piece", "screws from both sides", "its pockets on the plates' tongues", cut=low(c), way=[(0, .2, 0)], mat="dark", made="aluminium", apart=(0, .22, 0)))
    two(Piece("AR-554@2", "Ear bush", "cheeks", low([disc(0, .0220, .0700, .0995), disc(0, .0300, .0992, .1032)]), "The thumb folds on it", "press fit", "its tight fit", cut=low([disc(0, .0162, 0, .2)]), way=[(0, .1, 0)], apart=(0, .32, 0), **bush))
    def m8(tg, h, s, y, app): two(Piece(f"H-08050@2{tg}", "Screw M8×50", "sides", low([rod((h, y, s), fg.neg(F), .050, .004, m=10), rod((h, y, s), F, .008, .006, m=12)]), "Holds cheek and plate, or cheek and knuckle", "M8 thread", "its thread, turned in by hand", way=[(0, .10, 0)], tool="torque wrench", mat="yellow", carry="pocket", apart=(0, app, 0)))
    for tg, h, s, y in (("n", .068, .178, .0962), ("u", -.068, .178, .0962), ("f", .050, L1-.143, .1240), ("g", -.050, L1-.143, .1240)): m8(tg, h, s, y, .36)
    P += put(G, TF); P += C3[2:]
    # the base: the drive stands still and its wheel turns
    f, r = B0+EAR[0], B0-EAR[0]; slots = lambda s: [box(.1495, .1905, *sorted((B0+s*.06, B0+s*.0805)), *sorted((-k*.0601, -k*.0759))) for k in (1, -1)]
    sideholes = lambda s: [g for k in (1, -1) for g in (rod((.178, B0+s*.0962, k*.068), (0, s, 0), .05, .0070), rod((.178, B0+s*.06, k*.068), (0, s, 0), .05, .0041))]
    wheel = kit._put(low([fg.quadrant()]), turned((0, 0, 0), F, -90))
    P += put([Piece("AR-591", "Sweep wheel", "base", wheel+low([disc(0, .030, -.0640, .0300)]), "Turns with the thumb; the worm drives it and holds it", "six flats on the yoke's shaft", "a hand", cut=[hexa((0, -.07, 0), F, .11, HEX+.0004, up=(1, 0, 0))], way=[(0, 0, .07)], mat="brass", made="bronze", carry="pocket", apart=(0, 0, .12))], TB)
    P.append(Piece("AR-592", "Base flange", "base", at([box(-.19, .24, f, f+.0295, -.13, .13)]), "Closes the drive and bolts to the palm's side", "two slots over the drive plates, two screws, later four M12", "its slots on the plates' tongues", made="aluminium",
        cut=at([rod((0, .4, 0), F, .2, .0220)]+slots(1)+sideholes(1)+[rod((x, .4, y), F, .2, .0066) for x, y in FOUR]), way=[(0, .20, 0)], mat="dark", apart=(0, .10, 0)))
    P += put([Piece("AR-554@0", "Ear bush", "base", low([disc(0, .0220, .0700, .0995), disc(0, .0300, .0992, .1032)]), "The yoke's shaft turns in it", "press fit", "its tight fit", cut=low([disc(0, .0162, 0, .2)]), way=[(0, .1, 0)], apart=(0, .20, 0), **bush)], TB)
    P.append(Piece("AR-593", "Rear wall", "base", at([box(-.05, .195, r-.0295, r, -.085, .085)]), "The drive's other side, with the shaft's second bush", "two slots over the drive plates, two screws", "its slots on the plates' tongues",
        cut=at([rod((0, .25, 0), F, .2, .0140), rod((0, .28, 0), F, r-.0160-.28, .0300), rod((MOT, .25, -.024), F, .2, .0110)]+slots(-1)+sideholes(-1)), way=[(0, -.2, 0)], mat="dark", made="aluminium", apart=(.16, -.46, .10)))
    P.append(Piece("AR-542@0", "Worm bush", "base", at([rod((0, r-.0150, 0), F, .0170, .0140, .0101), rod((0, r, 0), F, .0039, .0190, .0101)]), "The shaft's far end turns in it", "press fit", "its tight fit", way=[(0, -.2, 0)], apart=(0, -.26, 0), **bush))
    P.append(screw("H-08050@0", "Screw M8×50", "base", (.178, B0+.0962, .068), (0, -1, 0), .050, .004, .006, .008, "Holds the wall to the drive plate", ((0, 0, 0), (0, 0, -.136)), (0, .22, 0)))
    q = screw("H-08050@w", "Screw M8×50", "base", (.178, B0-.0962, .068), (0, 1, 0), .050, .004, .006, .008, "Holds the wall to the drive plate", ((0, 0, 0), (0, 0, -.136)), (.16, -.56, .10)); P.append(q)
    # the yoke: shaft, table, two tines and the seat of the fold quadrant
    y0, y1, wall = .5400, Y0+.085, D-.1195
    yoke = [rod((0, .5135, 0), F, .0270, .105, m=32), rod((0, .4405, 0), F, .0740, .0160), hexa((0, .3440, 0), F, .0980, HEX, up=(0, 0, 1)), rod((0, r-.0230, 0), F, .0300, .0100)]
    yoke += [box(-.132, .132, y0, y1, -.100, -.075), box(-.132, .132, y0, y1, D-.155, wall), box(-.132, -.100, y0, y1, -.08, D-.15), box(.100, .132, y0, y1, -.08, D-.15)]
    for v in (1, -1): x = sorted((v*TINE[0], v*TINE[1])); yoke += [box(*x, Y0-RR, Y0+RR, D-.13, D), rod((x[0], Y0, D), H, TINE[1]-TINE[0], RR, m=28)]
    cut = low2(SEAT, TF)+at([rod((0, .30, 0), F, .30, .0066), rod((0, r-.0170, 0), F, .0016, .02, .0092), rod((-.2, Y0, D), H, .4, .0162), rod((.1240, Y0, D), H, .05, .0265), rod((-.17, Y0, D), H, .0460, .0265)]+[rod((k*.116, y1-.030, -.02), F, .05, .0050) for k in (1, -1)])
    Q = made(fg.quad, TF, 2, "yoke", 0, shift=(0, .32, 0), w=(0, 0, -.13)); P.append(Q[0])
    P.append(Piece("AR-594", "Yoke", "yoke", at(yoke), "Turns in the base and carries the fold pin", "shaft in two bushes, a spring ring behind", "its shaft in the bush", cut=cut, way=[(0, .25, 0)], mat="dark", made="aluminium", carry="two-hand", apart=(0, .32, 0)))
    P += Q[1:]+made(fg.grommet, TF, 2, "yoke", 0, app=(0, 0, 0), shift=(-.22, .32, 0))
    P.append(Piece("AR-601", "Spring ring Ø20", "yoke", at([rod((0, r-.0168, 0), F, .0012, .0160, .0094)]), "Keeps the yoke in", "snaps in its groove", "its groove", way=[(0, -.06, 0)], made="spring steel", carry="pocket", apart=(0, -.50, 0)))
    P += made(fg.hinge, TF, 2, "hinges", 0); P += made(fg.hinge, TT, 3, "hinges", 0)
    pts = [point for _,point in LEAD_GUIDES]
    lead = kit.pipe(pts, .0060, m=10)+kit.pipe([(0, .292, 0), (MOT, .292, -.024), (MOT, B0-.026, -.024)], .0050, m=8)+[rod((-.045, Y0+.024, D+MOT-.014), S, .028, .0095, m=10), rod((-.024, Y0-.045, e+MOT-.014), S, .028, .0095, m=10)]
    P.append(Piece("AR-597", "Thumb lead", "hinges", at(lead), "Feeds three motors and brings back three counts", "a sleeve clips on each motor's socket", "two rubber rings", mat="ochre", made="copper in rubber", apart=(-.42, .10, 0)))
    # shoes, pads, plates
    k10 = [g for h in (1, -1) for g in (rod((.09, Y0+h*.080, D+.220), H, .3, .0053), rod((.140, Y0+h*.080, D+.220), H, .2, .0095))]
    P.append(Piece("AR-598", "Thumb shoe", "covers", at([prism([(.132, D+.165), (.150, D+.180), (.150, D+.262), (.132, D+.277)], "y", Y0-.125, Y0+.125)]), "Carries the rubber", "two screws into the cheek", "two screws, started by hand", mat="dark", made="aluminium",
        cut=at(k10+[rod((.134, Y0+v*.045, D+.220), H, .03, .0076) for v in (1, -1)]), way=[(.15, 0, 0)], apart=(.34, 0, 0)))
    TP = (TT[0], (X0, Y0, -T0-D)); pads = made(fg.pad, TP, 2, "covers", (.190,), .150, (-.44, 0, 0), 0); P += pads
    m10 = lambda tg, x, d, ap, job: screw(f"H-10030@{tg}", "Screw M10×30", "covers", (x, Y0+.080, D+.220), (d, 0, 0), .030, .005, .0075, .010, job, ((0, 0, 0), (0, -.160, 0)), ap)
    P.insert(-1, m10("s", .140, -1, (.40, 0, .0), "Holds the thumb shoe"))
    d, sp = fg.PADS[3]; P += made(fg.outer, TT, 3, "AR-562", "Fingertip", "covers", fg.TIP, fg.studs(d, sp)+fg.HOLLOW[3], -1, .111, "The thumb's flat end, with its rubber", "dark", (-.16, 0, .10), 0); P += made(fg.pad, TT, 3, "covers", sp, d, (-.30, 0, .10), 0)
    # The lifting shoes sweep under the inner cheek. Carry the pin
    # shield entirely on the outer wall of the bolted tip cover.
    tip, recess = fg.tip_shell(.128)
    cheek = [(-.094,.218),(-.094,.016),(-.082,-.045),(-.044,-.082),
             (0,-.094),(.048,-.082),(.084,-.046),(.111,.052),
             (.111,.260),(.074,.273),(-.052,.256)]
    tip += [prism(cheek,"y",-.146,-.1375),
            box(.104,.130,-.144,-.122,.078,.224)]
    tip += [crown(-.094,.110,-.087,.246,.064,-.143,-.157,.032,.061)]
    badge = crown(-.068,.081,.053,.216,.029,-.154,-.170,.012,.015)
    P += made(fg.outer, TT, 3, "AR-602", "Thumb tip cover", "covers",
              tip+[badge], recess, 1, .121, "Closes the last drive", "ivory", (.26, 0, .06), 0)
    # The long cover slides on over the cheeks before the yoke hood.
    # Leave the shoe clear on +x and the pin cover free at the far end.
    a,b = D+.091, e-.101
    def wall(profile):
        return prism([(x,Y0+y) for x,y in profile],"z",a,b)
    shell = [wall([(-.132,-.136),(-.153,-.136),(-.153,.140),(-.132,.140)]),
             wall([(-.153,.137),(-.153,.140),(-.126,.147),(.100,.147),(.128,.146),(.128,.137)]),
             wall([(-.153,-.134),(-.153,-.136),(-.132,-.145),(.109,-.145),(.128,-.134)]),
             crown(-.152,.127,a,b,.052,.869,.888,.043,.042),
             crown(-.110,.088,a+.036,b-.036,.026,.883,.900,.015,.015)]
    back = [g for h in (1,-1) for g in (
        rod((-.09,Y0+h*.080,D+.220),(-1,0,0),.3,.0053),
        rod((-.150,Y0+h*.080,D+.220),(-1,0,0),.2,.0095))]
    P.append(Piece("AR-599","Thumb plate","covers",at(shell),
        "Closes three sides of the first link","two screws into the cheek",
        "two screws, started by hand",cut=at(back),way=[(-.30,0,0)],
        mat="ivory",made="aluminium",apart=(-.34,0,0)))
    P.append(screw("H-10040@p","Screw M10×40","covers",(-.150,Y0+.080,D+.220),
                   H,.040,.005,.0075,.010,"Holds the thumb plate",
                   ((0,0,0),(0,-.160,0)),(-.46,0,0)))
    # The stepped skirts straddle the yoke and shield the fold pin.
    # A shallow hood over the pivot leaves its end free to fold inward.
    cap = [box(-.148,.148,.815,.852,-.326,.118),
           crown(-.148,.148,-.326,.118,.073,.841,.900,.069,.104)]
    cap += [box(*sorted((v*.148,v*.134)),.538,.82,-.119,.118) for v in (-1,1)]
    cap += [box(*sorted((v*.148,v*.134)),.700,.82,-.326,-.115) for v in (-1,1)]
    cap += [box(-.145,.145,.538,.82,.103,.118)]
    # Leave the screw side flush with the lifting head's foot bar.
    flank = crown(.560,.846,-.118,.112,.082,.144,.179,.072,.051)
    cap.append(kit._put(flank,(((0,1,0),(1,0,0),(0,0,1)),(0,0,0))))
    cap = kit._put(cap,(kit.I3,(X0,0,-T0)))
    P.append(Piece("AR-600", "Yoke cap", "covers", cap, "Closes the yoke over its lead", "two screws into the yoke", "sits on the yoke, two screws started by hand", made="composite",
        cut=at([g for k in (1, -1) for g in (rod((k*.116, y1-.01, -.02), F, .1, .0053), rod((k*.116, y1+.010, -.02), F, .14, .0095))]
               +[box(-.094,.094,.80,.849,-.086,.33)]), way=[(0, .34, 0)], mat="dark", apart=(0, .46, 0)))
    P.append(screw("H-10030@y", "Screw M10×30", "covers", (.116, y1+.010, -.02), (0, -1, 0), .030, .005, .0075, .010, "Holds the yoke cap", ((0, 0, 0), (-.232, 0, 0)), (0, .56, 0)))
    P.append(Piece("AR-566", "Finger plug", "palm", at([rod((0, .235, 0), F, .045, .0140, .0062)]), "The thumb's one connection", "clamped on the lead's end by its cap", "its tight fit", way=[(.55, -.08, 0), (0, -.08, 0)], mat="green", made="plastic, sealed contacts", carry="pocket", ready="five contacts cast in plastic", apart=(0, -.58, 0)))
    P.append(screw("C-12050", "Screw M12×50", "palm", (FOUR[0][0], f+.0295, FOUR[0][1]), (0, -1, 0), .050, .006, .009, .012, "Holds the thumb on the palm", [(x-FOUR[0][0], 0, y-FOUR[0][1]) for x, y in FOUR], (0, .20, 0)))
    return P
pg = [Page("drives", "Three drives", "press and quarter turn", "bench", "Press the bushes and sensors into the drive plates first.", "The finger's drive, three times: bush and sensor pressed in, motor turned fast"),
      Page("worms", "Worms and gears", "push and snap", "bench", "Put the worms and gears in first.", "Spin the brass gear with a finger: the worm turns under it"),
      Page("cheeks", "Side cheeks and knuckle", "slide on", "bench", "Close the cheeks over the drives first.", "Tip first, then the knuckle, then the first segment's cheeks, a quarter turn round"),
      Page("sides", "Side screws", "torque", "bench", "Tighten the side screws first.", "Two stiff boxes", extra=8),
      Page("base", "Sweep base", "clap together", "bench", "Close the sweep base over its drive first.", "Two walls clap on the third drive, and between them the gold wheel in the worm's teeth"),
      Page("yoke", "Yoke", "push through and snap", "bench", "Push the yoke through the sweep base first.", "Its shaft goes through wall, wheel and wall, and a ring snaps on behind; its tines take the first segment"),
      Page("hinges", "Hinge pins and lead", "pin and pull through", "bench", "Push the hinge pins in first.", "Two pins at right angles; the lead goes down the middle of the shaft, so sweeping only twists it", extra=10),
      Page("sweep", "First sweep", "wind", "bench", "Sweep the thumb with the crank first.", "Crank on the hexagon: the base stands still, the whole thumb walks round and stays where it is left", kind="test", extra=25),
      Page("covers", "Shoes and plates", "bolts and snap", "bench", "Fit the shoes and plates first.", "Rubber on the inside, light plates on the outside"),
      Page("palm", "On the palm", "plug and bolts", "palm", "Bolt the thumb to the palm's side.", "The drive disappears into the palm; pointing straight down, the thumb leaves all four screws free", extra=12)]
fits = fg.usual((1, 2, 3))+[(a, b, "press") for a, b in (("AR-554@0", "AR-592"), ("AR-542@0", "AR-593"))]+[("AR-545@1", "AR-591", "teeth, checked by `mesh`")]
fits += [("AR-597", k, "soft") for k in ("AR-549@2", "AR-549@3", "AR-544@1", "AR-544@2", "AR-544@3")]+[("AR-566", "AR-597", "clamped")]
def segment(key):
    """0 the base, 1 the yoke, 2 the first segment, 3 the tip."""
    a, _, b = key.partition("@")
    if a in ("AR-594", "AR-591", "AR-600", "AR-601") or key == "H-10030@y": return 1
    if a in ("AR-595", "AR-596", "AR-598", "AR-599") or key in ("H-10030@s", "H-10040@p"): return 2
    if a in ("AR-562", "AR-602", "AR-553"): return 3
    if not b or not b[0].isdigit(): return 0
    n = int(b[0]); return 0 if n < 2 else n-(a in ("AR-548", "AR-549", "AR-556", "R-32", "H-10030"))
def joint(i, deg): return turned((X0, 0, -T0), (0, 1, 0), deg) if i == 0 else turned((X0, Y0, -T0-D), (1, 0, 0), -deg) if i == 1 else turned((X0, 0, -T0-D-L1), (0, 1, 0), -deg)
def pose(bends):
    T = [STILL]
    for i, b in enumerate(bends): T.append(after(T[-1], joint(i, b)))
    return T
def sub():
    P = build(); K = [p.pn for p in P if p.pn not in ("AR-597", "AR-566")]
    mv = [(f"{n}, 0 to {RANGE[n]} degrees", [k for k in K if segment(k) > i], lambda q, i=i, n=n: joint(i, RANGE[n]*q), ["AR-597"]) for i, n in enumerate(RANGE)]
    return Sub("thumb", "Thumb", (541, 619), (-.36, .34, .22, .9001, -7.02, -5.85), pg, P, fits=fits, moves=mv, view=(-50, 14))
SUB = sub()
SOLID = ("AR-592", "AR-594", "AR-595", "AR-596", "AR-553", "AR-598", "AR-599", "AR-600", "AR-562", "AR-602", "AR-559", "AR-591", "AR-593")
def body(bends): T = pose(bends); return [(segment(q.key), q.moved(T[segment(q.key)])) for p in SUB.pieces if p.pn.split("@")[0] in SOLID for q in p.placed]
# The mast has a 160 mm bar from f -0.75 to +0.90. Its front strut is
# centred at +0.95. Keep the earlier, more restrictive +0.92 keep-out.
FORWARD_LIMIT, HOLDER = .900, .920
BAR = kit._Wall(rod((-.24, -.75, -6.86), F, 1.65, .080, m=40), "mast tie bar")

def peak(u, v, angle):
    """Maximum of u cos(theta) + v sin(theta) on [0, angle] in degrees."""
    limit = math.radians(angle)
    if 0 <= math.atan2(v, u) <= limit:
        return math.hypot(u, v)
    return max(u, u*math.cos(limit) + v*math.sin(limit))

def forward_bound(group, point):
    """An upper bound for the part's front edge at *all* joint angles.

    Sweep turns around f, leaving f unchanged. Fold projects the tip's
    vertical coordinate onto f with a nonnegative multiplier, so first
    maximize tip height, then fold. Taking the high corner of each part's
    box is conservative since every sine and cosine here is nonnegative.
    """
    x, y, z = point
    if group < 2:
        return y
    height = z+T0+D
    if group == 3:
        height = peak(height+L1, x-X0, RANGE["tip"])-L1
    return Y0+peak(y-Y0, height, RANGE["fold"])

# Proposed receiver for palm.py. Keep its root and back plate in the
# frozen envelope. Bevel the inside front corner so the thumb can fold.
def receiver(covered=True):
    skin = prism([(-.42,-.56),(.44,-.56),(.44,.48),(-.235,.48),(-.42,.265)], "z", -6.44, -5.8)
    rim = box(-.03,.44,-.56,.56,-6.5,-6.44)
    outer = box(.44,.60,-.62,.62,-6.62,-5.80)
    boot = rod((0,0,-5.80), S, .50, .43)
    seat = box(-.10,.161,.285,.50,-6.10,-5.883)
    feed = rod((X0,.215,-T0), F, .08, .017)
    # Reach the plug from the open back before the palm plate goes on.
    access = box(-.070,.45,.145,.23,-6.035,-5.965)
    holes = [rod((X0+x,.45,-T0-y), F, .05, .006) for x,y in FOUR]
    return Piece("palm", "Palm", "palm", [skin,rim,boot]+([outer] if covered else []), "", "", "",
                 cut=[seat,feed,access]+holes).placed[0]

FIST = (50, 2.5, 74)
GRIP = (35.18, 0, 30)
OPPOSE = (80, 45, 70)

def on_palm():
    """Bring the prepared thumb up to the palm, then use all three drives.

    The nearest finger is short. The others cannot reach it during the
    tested fist and bar closures (their front edge lies behind f .28).
    Opposition across the palm requires open fingers.
    """
    bad = []
    palm = receiver(covered=False)
    by = {p.pn: p for p in SUB.pieces}
    flange = by["AR-592"].placed[0]
    screws = by["C-12050"].placed
    if len(screws) != 4:
        bad.append("four palm screws required")
    for (dx,dt), screw in zip(FOUR, screws):
        x,z = X0+dx, -T0-dt
        # A head bearing on the flange, four threads in solid material
        # around their bores, and a straight approach with a socket.
        for sx,sz in [(1,0),(-1,0),(0,1),(0,-1)]:
            seat = x+.008*sx, .5095, z+.008*sz
            if abs(screw.depth(seat)) > 1e-6 or abs(flange.depth(seat)) > 1e-6:
                bad.append(f"no head seat at {x,z}")
            for f in (.460, .479):
                if palm.depth((x+.008*sx, f, z+.008*sz)) <= 0 or screw.depth((x,f,z)) <= 0:
                    bad.append(f"no thread at {x,f,z}")
        socket = kit._Wall(rod((x,.522,z), F, .40, .013), "socket")
        for part in SUB.pieces:
            if any(meet(q, socket) for q in part.placed):
                bad.append(f"socket at {x,z} blocked by {part.pn}")
    index = fg.sub(True,.42)
    open_hand = fg.body(index,(0,0,0))
    for part in SUB.pieces:
        for q in part.placed:
            # The plug and screws are fitted once the thumb is in place.
            way = part.way if part.page == "palm" else [(0,.35,0), (0,0,0)]
            for o in [*kit._steps(way), (0,0,0)]:
                if any(meet(q, other, o, 300) for _, other in [(0,palm)]+open_hand):
                    bad.append(f"{q.key} blocked at {o} on the way to the palm")
                    break
    print("  Palm socket, boot and nearest finger: checked approach, four M12 seats and tool access.")
    palm = receiver()
    close = fg.body(index,fg.FIST)
    bar_hand = fg.body(index,(7,80,74))
    routes = [
        ("fist", close, [(0,0,0),(0,0,70),(49,0,70),FIST]),
        ("opposition", open_hand, [(0,0,0),(0,0,70),(80,0,70),OPPOSE]),
        ("prepare for bar", open_hand, [(0,0,0),(0,0,30),(41,0,30)]),
        ("grip", bar_hand+[(0,BAR)], [(41,0,30),GRIP]),
    ]
    for name, neighbours, poses in routes:
        for start, end in zip(poses, poses[1:]):
            for i in range(13):
                angles = tuple(a+(b-a)*i/12 for a,b in zip(start,end))
                hand = body(angles)
                for j,q in hand:
                    if j == 0:
                        continue
                    for _,other in [(0,palm)]+neighbours:
                        if other is BAR and q.key == "AR-559@3" and angles == GRIP:
                            continue
                        if meet(q, other, budget=350):
                            bad.append(f"{name} at {angles}: {q.key} hits {other.key}")
                if name == "fist" and min(q.lo[0] for _,q in hand) < -.700:
                    bad.append(f"empty fist exceeds e -0.70 at {angles}")
    # Exact cylinder-to-pad squeeze. Fold is zero, so bar and pad run
    # parallel along f. Work in the pad's straight frame.
    R,o = pose(GRIP)[3]
    x,y,z = kit._mv(tuple(zip(*R)), tuple(a-b for a,b in zip((-.24,Y0,-6.86),o)))
    pad = by["AR-559@3"].placed[-1]
    squeeze = .08-(x-pad.hi[0])
    if not (pad.lo[2] < z < pad.hi[2] and pad.lo[1] < y < pad.hi[1] and .001 < squeeze < .002):
        bad.append("the thumb does not press the bar with its end pad")
    print(f"  Empty fist, opposition and tie bar: {squeeze*1000:.2f} mm end pad squeeze.")
    return bad

def more():
    bad = fg.open_solids(SUB.pieces)+on_palm()
    bounds = [(forward_bound(segment(q.key), q.hi), q.key) for p in SUB.pieces for q in p.placed]
    # Straight runs cannot project past both ends. Include bend and sleeve radii.
    bounds.extend((forward_bound(group, (X0+x,y,-T0-s))+.010, "AR-597")
                  for group, (x,y,s) in LEAD_GUIDES)
    top, name = max(bounds)
    print(f"  Continuous forward bound f {top:.4f} ({name}), at least {(HOLDER-top)*1000:.1f} mm before the front holder.")
    if top > FORWARD_LIMIT+1e-9:
        bad.append(f"the thumb reaches f {top:.4f}")
    for s in [(a, b, c) for a in (0, 40, 80) for b in (0, 15, 30, 45) for c in (0, 40, 80)]:
        B = body(s); hit = [t for i in range(4) for j in range(i+1, 4) for t in fg.touch([x for x in B if x[0] == i], [x for x in B if x[0] == j])]
        if hit: bad.append(f"thumb at {s}: {hit[:3]}")
    by = {p.pn: p for p in SUB.pieces}; w, q = by["AR-545@1"].placed[0], by["AR-591"].placed[0]; worst = least = None
    for b in range(0, 81, 8):                                         # the sweep's worm in its wheel
        def deep(err):
            W = w.moved(turned((X0+WS, B0, -T0), (0, 0, 1), (err-b)*fg.NQ)); g = q.moved(joint(0, b)); m = 0
            for u in range(-14, 15):
                for v in range(-2, 3):
                    for r in range(6): p = (X0+fg.RQ-.0045+r*.0016, B0+v*.0045, -T0+u*.0012); m = max(m, min(W.depth(p), g.depth(p)))
            return m
        worst = max(worst or 0, deep(0)); x = min(deep(1.5), deep(-1.5)); least = x if least is None else min(least, x)
    print(f"  Sweep worm and wheel, every 8 degrees: at most {worst*1000:.2f} mm into each other; 1.5 degrees off they meet by {least*1000:.2f} mm.")
    if worst > .0006 or least < .0002: bad.append("sweep worm and wheel don't mesh")
    return bad
if __name__ == "__main__":
    bad = more() if not kit.ONLY else []
    if bad: print(*("  FAIL "+b for b in bad), sep="\n"); kit.check(SUB); sys.exit(1)
    kit.main(SUB)
