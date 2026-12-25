#!/usr/bin/env python3
"""Draws the arm direction pictures (Pillow only): plain blocks for size, place and order, not the look.

    python3 design/arms/arm_pictures.py [reach|shoulder|apart|build|fit ...]
"""
import math, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(HERE, "..", "torso", "chest")]
import arm_reach as A
import chest_pictures as K
from PIL import Image, ImageDraw
G = K.G; box, tube, loft, GM, GD, IV, OC = K.box, K.tube, K.loft, K.GM, K.GD, K.IV, K.OC
FIX, TURN, RAM, YEL, GREY = (128, 130, 131), (214, 150, 60), K.RAM, K.YEL, (196, 196, 192)
def mp(fs, fn): return [([fn(p) for p in q[0]], *q[1:]) for q in fs]
def rotz(fs, deg): c, s = math.cos(math.radians(deg)), math.sin(math.radians(deg)); return mp(fs, lambda p: (p[0]*c-p[1]*s, p[0]*s+p[1]*c, p[2]))
def roty(fs, deg): c, s = math.cos(math.radians(deg)), math.sin(math.radians(deg)); return mp(fs, lambda p: (p[0]*c-p[2]*s, p[1], p[2]*c+p[0]*s))
def rotx(fs, y, z, deg): return K.pitch(fs, y, z, deg)
def ring(t, w, b, f, k=.12): return [(-w+k, -b, -t), (w-k, -b, -t), (w, -b+k, -t), (w, f-k, -t), (w-k, f, -t), (-w+k, f, -t), (-w, f-k, -t), (-w, -b+k, -t)]
ball = lambda c, r, col: tube((c[0], c[1], c[2]-r), (0, 0, 1), [(r-r*math.cos(math.radians(a)), max(.003, r*math.sin(math.radians(a)))) for a in range(0, 181, 20)], col, 20)
# --- the arm, hanging straight from its ball at 0, 0, 0; X out, Y forward -------------------------
def bone(): return ball((0, 0, 0), .34, RAM)+tube((0, 0, -.30), (0, 0, -1), [(0, .11), (.75, .11)], RAM)+box(-.17, .17, -.17, .17, -2.62, -1.05, GD)
def motors(col=OC):
    fs = []
    for g in (100, 180, 260):
        a = (.46*math.cos(A.R(g)), .46*math.sin(A.R(g)), -.64); b = (.34*math.cos(A.R(g+45)), .34*math.sin(A.R(g+45)), -1.5); d = [y-x for x, y in zip(a, b)]; n = math.sqrt(sum(v*v for v in d)); d = [v/n for v in d]
        fs += tube(a, d, [(0, .035), (.14, .035), (.14, .08), (n-.20, .08), (n-.20, .04), (n, .04)], col, 14)
    return fs
def rollring(): return tube((0, 0, -1.58), (0, 0, -1), [(0, .46), (.07, .46), (.07, .40), (.10, .40), (.10, .46), (.18, .46)], TURN, 28)
def upper(): return loft([ring(1.80, .60, .56, .56), ring(2.0, .65, .60, .60), ring(2.62, .62, .58, .58)], IV)
def rams(): return [q for x in (-.27, .27) for q in tube((x, -.36, -1.86), (0, 0, -1), [(0, .13), (.62, .13), (.62, .06), (.95, .06)], RAM, 16)]
def knuckle():
    fs = box(-.26, .26, 0, .40, -3.30, -2.70, GD, .05)
    for x in (-.45, .37): fs += loft([[(x+k*.08, .2+.27*math.cos(math.radians(a)), z-.27*math.sin(math.radians(a))) for z, a0 in ((-3.25, 0), (-2.75, 180)) for a in range(a0, a0+181, 30)] for k in (0, 1)], GD)
    for z in (-2.75, -3.25): fs += tube((-.50, .2, z), (1, 0, 0), [(0, .17), (1.0, .17)], TURN, 20)
    return fs
def forebone(): return box(-.24, .24, -.24, .24, -5.05, -3.30, GD)+box(-.20, .20, .26, .52, -4.9, -3.75, OC)
def shells():
    a = ring(3.25, .70, .64, .64); a = [(x, y, z-(.49 if y > .3 else 0)) for x, y, z in a]
    return loft([a, ring(4.0, .92, .92, .92, .2), ring(5.12, .64, .66, .66)], IV)
def wrist():
    fs = tube((0, 0, -4.82), (0, 0, -1), [(0, .60), (.14, .60), (.14, .50), (.40, .50)], GD)+tube((0, 0, -5.2), (0, 0, -1), [(0, .24), (.45, .24)], GM, 18)+ball((0, 0, -5.6), .24, RAM)
    for x, y in ((0, -1), (1, 0)): fs += tube((x*.44, y*.44, -4.35), (x*.048, y*.048, -1), [(0, .09), (.70, .09), (.70, .05), (1.25, .05)], RAM, 12)+box(x*.5-.06, x*.5+.06, y*.5-.06, y*.5+.06, -5.68, -5.54, GD)
    return fs
def hand(fist=True, curl=None):
    """From the wrist's ball at 0: the back of the hand at +X, fingers down -Z."""
    fs = box(-.22, .20, -.50, .50, -.98, -.20, GD, .05)+box(.20, .29, -.52, .52, -1.0, -.16, IV, .06); curl = curl if curl is not None else (85 if fist else 0)
    for i in range(4):
        y = -.39+.26*i; L = (.40, .30, .22); seg = []
        for j in (2, 1, 0):
            z = -.98-sum(L[:j]); seg = box(-.13, .13, y-.115, y+.115, z-L[j]+.015, z, GM if j % 2 else GD, .03)+[q for q in seg]
            c, s = math.cos(math.radians(curl)), math.sin(math.radians(curl)); seg = mp(seg, lambda p: (p[0]*c+(p[2]-z)*s, p[1], z+(p[2]-z)*c-p[0]*s))
        fs += seg
    t = box(-.12, .12, -.11, .11, -.75, 0, GD, .03); t = roty(t, -25 if fist else -5); return fs+mp(t, lambda p: (p[0]-.30, p[1]+.62, p[2]-.38))
def pauldron(col=IV):
    n = A.NECK_R; fs = tube((-.50, 0, 0), (1, 0, 0), [(0, n), (.66, n)], GM, 32)
    r = lambda x, d, z0, z1, c: [(x-2.45, y, z-14.4) for y, z in ((d-.1, z0), (d, z0+.1), (d, z1-c), (d-c, z1), (c-d, z1), (-d, z1-c), (-d, z0+.1), (.1-d, z0))]
    return fs+loft([r(*k) for k in A.CAP], col)
def bend(fs, el): fs = rotx(fs, .2, -3.25, el/2); return rotx(fs, .2, -2.75, el/2)
def arm(el=0, roll=0, skins=True, hand_=None, cap=True):
    top = bone()+motors(); low = rams()+(upper() if skins else [])+rollring(); k = [f for f in rotx(knuckle(), .2, -2.75, el/2)]
    fore = forebone()+wrist()+(shells() if skins else [])+([] if hand_ is None else K.move(hand_, (0, 0, -5.6)))
    return top+rotz(low+k+bend(fore, el), -roll)+(roty(pauldron(), -A.REST) if cap else [])
def place(fs, splay=A.REST, raise_=0, side=1):
    fs = K.move(rotx(roty(fs, splay), 0, 0, raise_), A.C); return fs if side > 0 else K.G.mirror(fs)
def spot(p, el=0, roll=0, splay=A.REST, raise_=0): return place(rotz(bend([([p], 0)], el), -roll) if p[2] < -3 else rotz([([p], 0)], -roll), splay, raise_)[0][0][0]
def head(up=0): return K.move(box(-.72, .72, -.62, .62, 15.40, 15.68, GD)+loft([[(x*w, y*w, z) for x, y in ((-.7, -.9), (.7, -.9), (1, -.5), (1, .4), (.6, .85), (-.6, .85), (-1, .4), (-1, -.5))] for z, w in ((15.68, .92), (16.2, 1), (16.9, .98), (17.4, .66))], IV)+box(-.45, .45, .80, .93, 15.80, 16.55, GD)+box(-.62, .62, .74, .90, 16.62, 16.80, K.HOLE)+G.both(G.beam((.10, .86, 16.9), (1.25, .80, 17.95), .07, .04, OC)), (0, 0, up))
def body(): return K.whole(1.0)+box(-1.75, 1.75, -.85, .95, 9.4, 10.9, GM, .2)
V = lambda az, el, s, at, t: G.View(az, el, s, at, t)
def onhead(up, side):
    rz, sp, ro, el = 114, 20, -46, 134; W = spot((0, 0, -5.6), el, ro, sp, rz); fs = place(arm(el, ro), sp, rz)
    h = mp(hand(False, 10), lambda p: (1.32+p[0], W[1]+p[2]*.98, W[2]+p[2]*.10+p[1])); fs += h; return fs if side > 0 else G.mirror(fs)
def pull(side):
    rz, sp, ro, el = 8, 18.5, -5, 118; fs = place(arm(el, ro, hand_=hand(True)), sp, rz); return fs if side > 0 else G.mirror(fs)
def card(w, h, fs, v, t, notes=()):
    p = K.Panel(w, h); p.draw(fs, v); p.say(16, 14, t, 20, bold=True)
    for at, x, y, n, d, a in notes: p.name(v(at), x, y, n, d, a)
    return p.im.resize((w, h), Image.LANCZOS)
def shoulder():
    """1A: the turning joint, pulled apart along X; and the two-axle elbow, straight and bent."""
    X1 = (1, 0, 0); c = lambda x, y, z: (x, y, 14.40+z)
    fixed = box(-.62, -.45, -.88, .30, 14.10, 14.72, FIX)+box(-1.9, -.45, -1.35, -.92, 14.18, 14.62, GM)
    gear = tube(c(-.10, 0, 0), X1, [(0, .30), (.10, .30), (.10, .25), (.001, .25)], RAM, 36, GD)
    sun = tube(c(.18, 0, 0), X1, [(0, .07), (.26, .07)], TURN, 14)+[q for k in range(3) for q in tube(c(.24, .165*math.cos(k*2.094), .165*math.sin(k*2.094)), X1, [(0, .085), (.10, .085)], OC, 14)]
    motor = tube(c(.56, 0, 0), X1, [(0, .13), (.30, .13), (.30, .19), (.38, .19)], GM, 24)
    bearing = tube(c(1.10, 0, 0), X1, [(0, .31), (.07, .31), (.07, .23), (.001, .23)], RAM, 36, GD)
    carrier = tube(c(1.36, 0, 0), X1, [(0, .30), (.10, .30), (.10, .22), (.16, .22)], TURN, 32)
    cup = K.move(K.G.socket(), (-.45, 0, 0)); v = V(118, 14, 190, (300, 250), (.35, 0, 14.4))
    v = V(35, 14, 200, (330, 262), (.35, 0, 14.4))
    a = card(1020, 500, fixed+gear+sun+motor+bearing+carrier+cup, v, "1A  The shoulder's turning joint, pulled apart", [
        (c(-.55, .30, -.1), 700, 440, "Root", "stays, bolted to the beam", "la"), (c(-.05, .30, -.05), 520, 440, "Toothed ring", "stays", "la"), (c(.29, .165, .08), 340, 60, "Three planet gears", "walk round inside the ring", "la"),
        (c(.7, .13, -.05), 330, 440, "Motor and brake", "in the middle", "la"), (c(1.14, .28, .12), 90, 60, "Big ring bearing", "carries the arm", "la"), (c(1.42, .28, -.12), 170, 440, "Turning plate", "", "la"), (c(2.05, .40, -.1), 20, 440, "The socket", "as approved", "la")])
    b = []
    for el, t in ((0, "Elbow, straight"), (138, "Bent 138")):
        g = lambda q: rotx(q, .2, -2.75, el/2); teeth = [q for z, f in ((-2.75, lambda q: q), (-3.25, lambda q: bend(q, el))) for q in f(tube((-.58, .2, z), X1, [(0, .25), (.10, .25)], OC if z > -3 else TURN, 28))]
        fs = [q for q in upper()+box(-.11, .11, -.40, .40, -2.62, -1.5, GD)]+rotx(knuckle(), .2, -2.75, el/2)+teeth+bend(shells()+forebone(), el); ear = rotx([([(0, -.68, -3.02)], 0)], .2, -2.75, el/2)[0][0][0]
        for x in (-.32, .32):
            o = (x, -.44, -1.66); d = [q-w for q, w in zip((x, ear[1], ear[2]), o)]; n = math.hypot(*d); fs += tube(o, [q/n for q in d], [(0, .15), (.80, .15), (.80, .08), (n, .08)], RAM, 16)+rotx(box(x-.05, x+.05, -.74, .1, -3.12, -2.92, GD), .2, -2.75, el/2)
        b.append(card(505, 500, fs, V(-78, 6, 118, (250 if el else 250, 270), (0, .3 if el else 0, -3.1 if not el else -2.7)), t))
    K.HERE = HERE; K.page("arm-joints.jpg", 1040, 1030, [((10, 10), a), ((10, 520), b[0]), ((525, 520), b[1])])
def apart():
    dz = lambda fs, z, x=0, y=0: K.move(fs, (x, y, z))
    fs = dz(bone(), 0)+dz(motors(), .1, 1.5)+dz(rollring(), -.1)+dz(upper(), -.2, -1.7)+dz(rams(), -.2, 1.4)+dz(knuckle(), -.6)+dz(forebone(), -1.0)+dz(shells(), -1.0, -2.1)+dz(wrist(), -1.6)+dz(hand(True), -7.7)+dz(pauldron(), .3, -3.0)
    v = V(28, 6, 82, (500, 150), (0, 0, 0))
    N = [((0, .3, .1), 290, 90, "Arm bone and ball", "150", "ra"), ((1.55, .3, -1.0), 290, 210, "Three shoulder motors", "3 x 75", "ra"), ((.40, .2, -1.75), 290, 320, "Roll ring", "90", "ra"), ((1.68, -.3, -2.4), 290, 400, "Two elbow rams", "2 x 45, and a hand pump", "ra"), ((.5, .2, -3.6), 290, 500, "Geared elbow", "110", "ra"), ((.2, .5, -5.4), 290, 600, "Forearm frame, valve tray", "180", "ra"), ((.3, .2, -6.9), 290, 720, "Wrist: ball, ring, two rams", "140", "ra"), ((.1, .4, -8.6), 290, 830, "Hand: palm, 4 fingers, thumb", "120 + 4 x 85 + 75", "ra"),
         ((-1.6, .95, 0), 850, 60, "Pauldron", "frame, panels: 170", "la"), ((-2.1, .6, -2.4), 850, 390, "Upper arm shells", "100", "la"), ((-2.7, .8, -5.2), 850, 600, "Forearm shells", "160", "la")]
    c = card(1080, 960, fs, v, "What the arm is made of, and about how many pieces", N); K.HERE = HERE; K.page("arm-apart.jpg", 1100, 980, [((10, 10), c)])
def man(x, y, f=0, h=None): return K.person(x, y, 0, f, h)
def mast(zb, y=-1.5):
    m = [q for x in (-.45, .45) for q in box(x-.10, x+.10, y-.12, y+.12, 0, 8.6, GM)]+[q for z in range(1, 9) for q in box(-.40, .40, y-.05, y+.05, z-.05, z+.05, GM)]+box(-1.3, 1.3, y-.7, 1.2, 0, .10, GD)+box(-.55, .55, y-.1, y+.1, 8.6, 8.8, GM)
    return m+box(-.60, .60, y+.12, y+.30, zb-.45, zb+.55, YEL)+box(-.20, .20, y+.30, -.2, zb+.30, zb+.50, YEL)+tube((0, 0, zb-.12), (0, 0, 1), [(0, .42), (.45, .42), (.55, .20)], YEL, 24)+tube((.95, y+.2, .9), (0, 0, 1), [(0, .025), (7.8, .025)], OC, 6)
def cart(y0, y1, z): return box(-.55, .55, y0, y1, .25, .38, YEL)+[q for y in (y0+.35, y1-.35) for q in box(-.10, .10, y-.10, y+.10, .38, z-.25, YEL)+box(-.35, .35, y-.12, y+.12, z-.27, z-.15, GD)]+[q for x in (-.5, .5) for y in (y0+.2, y1-.2) for q in tube((x-.05, y, .13), (1, 0, 0), [(0, .13), (.10, .13)], GD, 14)]
def build():
    up = lambda fs, zb: K.move(fs, (0, 0, zb)); W, H = 372, 560; vv = lambda: V(118, 9, 52, (165, 500), (0, .6, 0)); j = []
    j.append(card(W, H, mast(3.6)+up(bone()+motors(), 3.6)+man(1.3, .5, 200, (.45, .2, 1.95)), vv(), "1  Bone up, motors on"))
    low = bone()+motors()+rollring()+rotx(knuckle(), .2, -2.75, 45)
    f = bend(forebone(), 90); zb = 4.55; j.append(card(W, H, mast(zb)+up(low+f, zb)+cart(1.0, 3.0, 1.75)+man(1.5, 2.2, 90), vv(), "2  Forearm rolls in, bent"))
    f = bend(forebone()+wrist()+K.move(hand(True), (0, 0, -5.6))+shells(), 90); j.append(card(W, H, mast(zb)+up(low+rams()+upper()+f, zb)+man(1.5, 3.4, 90), vv(), "3  Hand and armour at waist height"))
    zb = 7.75; j.append(card(W, H, mast(zb)+up(arm(hand_=hand(), cap=False), zb)+man(1.5, .9, 180, (.95, -1.2, 1.4)), vv(), "4  Chain up, pump straight"))
    L = arm(hand_=hand(False), cap=False); L = mp(L, lambda p: (p[0], -p[2]-3.6, p[1]+1.55)); sad = [q for y in (-2.1, .5, 2.6) for q in box(-.7, .7, y-.12, y+.12, .1, .9, YEL)]+box(-1.0, 1.0, -4.4, 4.6, 0, .12, GD)
    k = card(1512, 420, L+sad+man(1.7, -1.6, 90)+man(1.7, 2.4, 90), V(68, 14, 112, (756, 300), (0, 0, .5)), "2B  Lying on today's arm rig: 9 m long, straight, and the crane stands it up at the end")
    K.HERE = HERE; K.page("arm-build.jpg", 1532, 1030, [((10+380*i, 40), c) for i, c in enumerate(j)]+[((10, 605), k)], lambda d: d.text((14, 6), "2A  Hanging from a mast: the arm stays bent, so every job is at hand height", fill=K.INK, font=__import__("PIL.ImageFont").ImageFont.truetype(K.FONT, 24, index=1)))
def fit():
    W, H = 500, 560; j = []; b = K.whole(1.0); v = lambda az=30: V(az, 6, 62, (170, 330), (1.6, 0, 13.4)); a0 = arm(hand_=None, cap=False); d = 1.13
    a = K.move(place(a0, 15), (d*A.R(1)*0+d*math.sin(A.R(15)), 0, -d*math.cos(A.R(15)))); p = K.Panel(W, H); q = v(); p.draw(b+a, q); p.say(16, 14, "1  Up into the socket, held at 15 degrees", 20, bold=True); p.arrow(q((3.6, .9, 12.6)), q((3.3, .9, 13.7))); j.append(p.im.resize((W, H), Image.LANCZOS))
    t = lambda z0, r: place(tube((0, 0, -z0), (0, 0, -1), [(0, r), (.18, r)], OC, 28), 15)
    p = K.Panel(W, H); p.draw(b+place(a0, 15)+K.move(t(.08, .48), (0, .75, 0)), q); p.say(16, 14, "2  Two half rings close under the ball", 20, bold=True); p.arrow(q((2.6, 1.5, 14.1)), q((2.55, .6, 14.1))); j.append(p.im.resize((W, H), Image.LANCZOS))
    p = K.Panel(W, H); p.draw(b+place(a0)+K.move(place(roty(pauldron(), -A.REST)), (0, 0, 1.9)), q); p.say(16, 14, "3  Motors pinned; the pauldron comes down", 20, bold=True); p.arrow(q((4.3, .9, 16.6)), q((4.3, .9, 15.3))); j.append(p.im.resize((W, H), Image.LANCZOS))
    K.HERE = HERE; K.page("arm-fit.jpg", 1540, 580, [((10+510*i, 10), c) for i, c in enumerate(j)])
def reach():
    jobs = []
    for i in range(3):
        p = K.Panel(500, 640); v = V(28, 8, 44, (250, 360), (0, .3, 13.2))
        if i == 0: fs = body()+head()+place(arm(hand_=hand()))+place(arm(hand_=hand()), side=-1); t = "Finished, standing: 18.5 degrees out"
        if i == 1: fs = body()+head(.35)+onhead(.35, 1)+onhead(.35, -1); t = "1A  The shoulder turns: hands on the head"
        if i == 2: fs = body()+head(.6)+pull(1)+tube((-1.9, 2.9, 12.2), (0, 0, 1), [(0, .03), (7, .03)], YEL, 6)+tube((0, 0, 18.0), (0, 0, 1), [(0, .03), (1.5, .03)], YEL, 6)+pull(-1); t = "1B  It stays put: a hand hauls a chain"
        p.draw(fs, v); p.say(16, 14, t, 20, bold=True); jobs.append(p.im.resize((500, 640), Image.LANCZOS))
    K.HERE = HERE; K.page("arm-reach.jpg", 1540, 660, [((10+510*i, 10), c) for i, c in enumerate(jobs)])
if __name__ == "__main__":
    for n in sys.argv[1:] or ["reach", "shoulder", "apart", "build", "fit"]: globals()[n]()
