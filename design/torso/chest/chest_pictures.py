#!/usr/bin/env python3
"""Draws the chest direction pictures from chest_checks.py's sizes (Pillow only).

    python3 design/torso/chest/chest_pictures.py [apart|build|lift|waist|choices ...]

Shapes are plain blocks: size, place and order, never surface detail. Solids and z-buffer come from ../images/ch01_guides.py.
"""
import math, os, sys
from multiprocessing import Pool
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [os.path.join(HERE, "..", "images"), HERE]
import ch01_guides as G
import chest_checks as K
from PIL import Image, ImageDraw, ImageFont

box, both, loft, beam, slab, tube, GM, GD, IV, OC, HOLE = G.box, G.both, G.loft, G.beam, G.slab, G.tube, G.GM, G.GD, G.IV, G.OC, G.HOLE
FRAME, POD, RED, INK, BG, MAN = (128, 130, 131), (150, 164, 176), (196, 60, 42), (34, 38, 43), (248, 246, 241), (57, 86, 110)
FLOOR, PLATE, YEL, RAM, GLASS, SEATC = (238, 236, 231), (196, 196, 192), (242, 183, 5), (205, 212, 218), (70, 150, 190), (92, 62, 48)
FONT = "/System/Library/Fonts/Helvetica.ttc"

def move(fs, d): return [([(x+d[0], y+d[1], z+d[2]) for x, y, z in f[0]], *f[1:]) for f in fs]
def pitch(fs, y0, z0, deg):
    c, s = math.cos(math.radians(deg)), math.sin(math.radians(deg))
    return [([(x, y0+(y-y0)*c-(z-z0)*s, z0+(y-y0)*s+(z-z0)*c) for x, y, z in f[0]], *f[1:]) for f in fs]
def soft(fs): return [(f[0], f[1], "soft") for f in fs]

# --- the chest's parts ------------------------------------------------------------------------
def frame():
    c, s = FRAME, []
    a, b, e, wx, wy = K.RIB; n0, n1 = K.RIB_NOTCH
    for q in K.LEGS: s += box(*q, c)
    for y in (-.71, 1.00):
        s += beam((a[0], y, a[1]), (b[0], y, b[1]), wx, wy, c)
        s += box(b[0]-wx, b[0]+wx, y-wy, y+wy, b[1], e[1], c) if y > 0 else box(b[0]-wx, b[0]+wx, y-wy, y+wy, b[1], n0, c)+box(b[0]-wx, 1.53, y-wy, y+wy, n0, n1, c)+box(b[0]-wx, b[0]+wx, y-wy, y+wy, n1, e[1], c)
    s += box(1.02, 1.18, -.70, 1.00, 11.30, 11.38, c)+box(1.41, 1.67, -.82, 1.11, 14.74, 14.85, c)+box(*K.LEDGE, c)
    s += box(1.41, 1.58, .96, 1.12, 14.85, 15.12, c)+box(*K.SPINE_LEG, c)+box(.72, 1.32, -1.10, -.44, 11.30, 11.38, c)
    for q in K.BRACKET+K.LUG+K.DECK[:3]: s += box(*q, c)
    for y in (-.65, .65): s += tube((1.15, y, 14.90), (0, 0, 1), [(0, .08), (.53, .08)], RAM, 16)
    s += box(*K.CHEST_TRACK, GM)+[f for q in K.MOUNT for f in box(*q, YEL)]+[f for x0, x1, y in K.TRACK.values() for f in box(x0, x1, y-.12, y+.12, 12.395, 12.402, HOLE)]
    s += box(.76, 1.00, -1.36, -1.10, 12.70, 14.65, c)
    for _, _, y, z0, z1 in K.PADS:
        s += box(.76, 1.00, y, -1.36, z0, z1-K.PAD_SLOT[2], GD)+box(.76, 1.00, *K.PAD_LIP, z1-K.PAD_SLOT[2], z1, GD)
    s += [f for x, z in K.PAD_BOLTS for f in tube((x, -1.455, z), (0, -1, 0), [(0, .022), (.006, .022)], HOLE, 8)]
    s += tube((K.POWER[0], -1.10, K.POWER[2]), (0, -1, 0), [(0, .06), (.02, .06), (.02, .035)], YEL, 14, HOLE)
    s += box(*K.BACK_CATCH[:4], 14.612, 14.624, HOLE)
    fs = both(s)+box(-1.0, 1.0, -.75, .75, 11.30, 11.40, c, .08)+box(-1.32, 1.32, -1.10, -.82, 12.70, 12.95, c)
    fs += box(-.25, .25, -1.10, -.82, 12.95, 14.18, c)+box(-1.70, 1.70, -1.10, -.65, 14.18, 14.62, c)+box(-.25, .25, -1.10, -.82, 14.62, 14.90, c)
    fs += box(-.48, .48, -.95, .48, 14.86, 15.34, c, .06)+box(*K.RAIL, c)+tube((0, 0, 15.34), (0, 0, 1), [(0, .44), (.06, .44)], c)+tube((0, 0, 15.40), (0, 0, 1), [(0, .16), (.18, .16)], GD)
    return fs+box(-.56, .56, -1.0, .72, 12.45, 12.47, c)+tube((0, -1.03, 11.95), (0, 1, 0), [(0, .55), (.08, .55), (.08, .47), (0, .47)], GD)+both(box(.24, .36, -1.0, .55, 11.52, 11.60, GD))
def sockets(d=0): return both(move(G.socket()+G.root()+box(1.53, 1.70, -.88, -.50, 14.18, 14.62, GM), (d, 0, 0)))
def root_bolts(d=0): return both([f for x in (1.57, 1.66) for z in (14.27, 14.53) for f in tube((x, -1.12-d, z), (0, -1, 0), [(0, .04), (.05, .04)], YEL, 8)])
def backs(d=(0, 0, 0)):
    y = K.back_y; return both(move(loft([[(1.04, y(z), z), (x, y(z), z), (x, y(z)+.10, z), (1.04, y(z)+.10, z)] for z, x in K.BACK_EDGE], IV)+box(*K.BACK_HOOK, GD)+box(*K.BACK_CATCH, GD), d))
def pod(d=(0, 0, 0), screens=False, door=None):
    c = POD; fs = box(-.70, .70, -.55, 1.0, 12.55, 12.67, c)+box(-.70, .70, -.55, 1.0, 14.63, 14.75, c)+box(-.70, .70, -.55, -.43, 12.67, 14.63, c)
    fs += both(box(.58, .70, -.55, 1.0, 12.67, 13.30, c)+box(.58, .70, -.55, -.40, 13.3, 14.63, c)+box(.58, .70, .85, 1.0, 13.3, 14.63, c)+box(.58, .70, -.4, .85, 14.45, 14.63, c)+box(.48, .60, .92, 1.0, 12.67, 14.63, c))
    fs += box(-.48, .48, .92, 1.0, 12.67, 13.0, c)+box(-.48, .48, .92, 1.0, 14.40, 14.63, c)+both(box(.70, .92, -.40, .82, 12.50, 12.60, GD))
    fs += both([f for x0, x1, y in K.TRACK.values() for f in tube((x0, y, 12.44), (1, 0, 0), [(0, .09), (x1-x0, .09)], GD, 16)])
    if screens: fs += both(box(.60, .65, -.40, .85, 13.30, 14.45, GLASS)+box(.65, .68, -.40, .85, 13.30, 14.45, (86, 94, 102)))
    if door is not None: fs += pitch(box(-.50, .50, 1.01, 1.06, 12.97, 14.42, c)+box(-.42, .42, .97, 1.01, 13.35, 14.0, GLASS), 1.03, 14.44, door)
    return move(fs, d)
def seat(d=(0, 0, 0)): return move(box(-.26, .26, -.22, .36, 12.80, 12.98, SEATC)+pitch(box(-.26, .26, -.36, -.22, 12.95, 13.95, SEATC), -.3, 12.95, 9)+pitch(box(-.15, .15, -.36, -.24, 13.97, 14.2, SEATC), -.3, 12.95, 9), d)
def sticks(d=(0, 0, 0)): return move(both(box(.33, .47, -.15, .45, 12.95, 13.12, GD)+box(.38, .42, .30, .34, 13.12, 13.32, YEL)+box(.365, .435, .285, .355, 13.30, 13.42, HOLE)), d)
def pedals(d=(0, 0, 0)): return move(both(pitch(box(.08, .24, .66, .70, 12.74, 12.98, YEL), .68, 12.74, 20)), d)
def ties(d=(0, 0, 0)): return move(both(beam((1.15, 1.085, 12.50), (.62, 1.085, 15.12), .06, .035, FRAME)), d)
def tunnel(d=(0, 0, 0)):
    """The way in, part of the chest front."""
    fs = both(box(.56, .60, 1.12, 2.0, 12.86, 14.54, GD))+box(-.60, .60, 1.12, 2.0, 12.82, 12.90, GD)+box(-.60, .60, 1.12, 2.0, 14.50, 14.56, GD)
    return move(fs+tube((-.40, 2.06, 14.60), (1, 0, 0), [(0, .05), (.80, .05)], GM), d)
def tie_bolts(): return both([f for x, z in ((1.15, 12.60), (.64, 15.04)) for f in tube((x, 1.12, z), (0, 1, 0), [(0, .045), (.03, .045)], YEL, 8)])
FY = lambda x, z: 2.22-.20*(x-.62)+.05*(z-14.2)
def fronts(d=(0, 0, 0), grille=True, bolts=False):
    f = [(.68, 13.10), (1.98, 13.22), (2.30, 14.62), (1.98, 14.78), (.68, 14.78)]; o = [(.62, 12.60), (1.60, 12.60), (2.05, 13.10), (2.40, 14.80), (2.05, 15.33), (.62, 15.33)]
    ry = [1.95, 1.82, 1.66, 1.45, 1.17, 1.17]; F = [(x, FY(x, z), z) for x, z in f]; R = [(x, y, z) for (x, z), y in zip(o, ry)]
    fs = [(F, IV), ([R[0], R[1], F[1], F[0]], IV), ([R[1], R[2], F[1]], IV), ([R[2], R[3], F[2], F[1]], IV), ([R[3], R[4], F[3], F[2]], IV), ([R[4], R[5], F[4], F[3]], IV), ([R[5], R[0], F[0], F[4]], IV)]
    fs += loft([R, [(x, 1.12, z) for x, z in o]], IV)+[f for b in K.HOOKS+K.HOOK_LIP for f in box(*b, GD)]
    ii = [(x, FY(x, z)+.012, z) for x, z in G.IN_I]
    if grille: fs += intake()
    else: fs.append((ii, HOLE))
    if bolts: fs += [f for x, z in ((1.70, 13.92), (1.76, 14.30)) for f in tube((x, FY(x, z)+.01, z), (0, 1, 0), [(0, .05), (.03, .05)], YEL, 8)]
    return move(both(fs)+tunnel(), d)
def intake(d=(0, 0, 0)):
    o0, o1 = [[(x, FY(x, z)+k, z) for x, z in G.IN_O] for k in (-.02, .05)]; i1 = [(x, FY(x, z)+.05, z) for x, z in G.IN_I]
    fs = loft([o0, o1], OC, False)+[([o1[k], o1[(k+1) % 4], i1[(k+1) % 4], i1[k]], OC) for k in range(4)]+[([(x, y-.03, z) for x, y, z in i1], HOLE)]
    for t in (.25, .5, .75):
        a, b = [(p[0]+(q[0]-p[0])*t, p[2]+(q[2]-p[2])*t) for p, q in ((i1[0], i1[1]), (i1[3], i1[2]))]
        fs.append(([(a[0]-.04, FY(*a)+.035, a[1]), (a[0]+.04, FY(*a)+.035, a[1]), (b[0]+.04, FY(*b)+.035, b[1]), (b[0]-.04, FY(*b)+.035, b[1])], GM))
    return move(fs, d)
def hatch(deg=0, d=(0, 0, 0)): return move(pitch(move(G.hatch(), (0, .64, 0)), 2.12, 14.60, deg), d)
def top(d=(0, 0, 0)):
    fs = loft([[(-1.58, y0, z), (1.58, y0, z), (1.58, y1, z), (-1.58, y1, z)] for _, y0, y1, *zs in (K.SLAB,) for z in zs], GD)+both(box(*K.SKIRT, GD))
    fs += loft([[(-x, y0, z), (x, y0, z), (x, y1, z), (-x, y1, z)] for x, y0, y1, z in ((1.58, -1.0, 1.10, 15.36), (1.12, -.85, .95, 15.44))], GD)
    fs += move(G.collar(), (0, 0, .001))+loft([[(-.59, 1.14, z), (.59, 1.14, z), (.59, y, z), (-.59, y, z)] for z, y in ((14.67, 2.10), (14.80, 1.90), (15.33, 1.18))], IV)
    return move(fs+both([f for y in (-.65, .65) for f in tube((1.15, y, 15.36), (0, 0, 1), [(0, .10), (.071, .10)], HOLE, 16)+(tube((1.15, y, 15.36), (0, 0, 1), [(0, .08), (.076, .08)], RAM, 16) if not any(d) else [])]), d)
def covers(d=0):
    (y0, y1), p, t = K.COVER_Y, K.COVER, K.COVER_T
    return both(move(loft([[(x, y0, z), (x, y1, z), (x-t, y1, z), (x-t, y0, z)] for x, z in p], GD), (d, 0, 0)))
def under(d=(0, 0, 0)):
    (w0, y0, z0), (w1, y1, z1), t = K.UNDER; return move(loft([[(-w0, y0+k, z0), (w0, y0+k, z0), (w1, y1+k, z1), (-w1, y1+k, z1)] for k in (0, t)], GD), d)
def belly(down=1.0, d=(0, 0, 0)):
    fs, w = [], K.belly_w
    for k, (a, b) in enumerate(K.PLATES):
        up = (K.PLATES[0][0]-a)*(1-down); y = lambda z: K.belly_y(z, k)
        fs += loft([[(-w(z), y(z+up)-t, z+up), (w(z), y(z+up)-t, z+up), (w(z2), y(z2+up)-t, z2+up), (-w(z2), y(z2+up)-t, z2+up)] for t in (K.BELLY_T, 0) for z, z2 in ((a, b),)], IV)
    return move(fs, d)

# --- lift, people, waist ----------------------------------------------------------------------
def floor(z, x=60, y0=-60, y1=60, hole=True):
    w, r, f = K.OPENING; q = lambda a, b, c, e, col, h=0: ([(a, c, z+h), (b, c, z+h), (b, e, z+h), (a, e, z+h)], col, "soft")
    fs = [q(-x, x, y0, r, FLOOR), q(-x, x, f, y1, FLOOR), q(-x, -w, r, f, FLOOR), q(w, x, r, f, FLOOR)] if hole else [q(-x, x, y0, y1, FLOOR)]
    if hole:
        (a, r0, f0), n = K.LINE, .07
        fs += [q(-a-n, a+n, r0-n, r0, YEL, .004), q(-a-n, a+n, f0, f0+n, YEL, .004), q(-a-n, -a, r0, f0, YEL, .004), q(a, a+n, r0, f0, YEL, .004)]
        m = .10; fs += [q(-w-m, w+m, r-m, r, YEL, .004), q(-w-m, w+m, f, f+m, YEL, .004), q(-w-m, -w, r, f, YEL, .004), q(w, w+m, r, f, YEL, .004)]
        fs += soft(both([([(w, r, z), (w, f, z), (w, f, z-1.7), (w, r, z-1.7)], HOLE)]))+[([(-w, r, z), (w, r, z), (w, r, z-1.7), (-w, r, z-1.7)], HOLE, "soft"), ([(-w, f, z), (w, f, z), (w, f, z-1.7), (-w, f, z-1.7)], HOLE, "soft"), ([(-w, r, z-1.7), (w, r, z-1.7), (w, f, z-1.7), (-w, f, z-1.7)], (60, 60, 60), "soft")]
    return fs
def rams(z):
    """Lift raised: the floor plate stops flush, four bright rams carry the chest on up."""
    w, r, f = K.OPENING; fs = [([(-w, r, z), (w, r, z), (w, f, z), (-w, f, z)], PLATE)]
    for x in (-.86, .86):
        for y in (-.58, .58): fs += tube((x, y, z), (0, 0, 1), [(0, .17), (.10, .17), (.10, .11), (11.17-z, .11), (11.17-z, .19), (11.30-z, .19)], RAM, 16)
    return fs+box(-1.0, 1.0, -.72, .72, 11.10, 11.20, YEL)
def track(z): return both([f for x0, x1, _ in K.TRACK.values() for f in box(x0, x1, K.OPENING[2]+.10, 5.0, z, z+.006, GM)])
def person(x, y, z, face=0, hand=None):
    c, s = math.cos(math.radians(face)), math.sin(math.radians(face))
    fs = box(-.16, -.02, -.08, .08, 0, .84, MAN)+box(.02, .16, -.08, .08, 0, .84, MAN)+box(-.21, .21, -.11, .11, .84, 1.42, MAN, .05)+tube((0, 0, 1.44), (0, 0, 1), [(0, .06), (.06, .115), (.20, .125), (.31, .06)], MAN, 12)
    fs = [([(x+a*c-b*s, y+a*s+b*c, z+h) for a, b, h in f[0]], f[1], "soft") for f in fs]
    if hand:
        a = (x, y, z+1.32); n = [h-q for h, q in zip(hand, a)]; m = math.hypot(*n); fs += soft(tube(a, [v/m for v in n], [(0, .055), (m, .045)], MAN, 8))
    return fs
def sitter(d): return soft(move(box(-.19, .19, -.16, .08, 12.98, 13.62, MAN, .04)+both(box(.05, .18, .0, .52, 12.98, 13.13, MAN)+box(.05, .17, .42, .54, 12.70, 13.0, MAN)+beam((.22, -.04, 13.50), (.38, .28, 13.36), .04, .04, MAN))+tube((0, -.06, 13.66), (0, 0, 1), [(0, .06), (.05, .11), (.2, .125), (.31, .06)], MAN, 12), d))
def pendant(hand, z, post=(3.55, 1.55)):
    x, y = post; h = (hand[0], hand[1], hand[2]-.02); fs = box(x-.05, x+.05, y-.05, y+.05, z, z+2.7, GD)+beam((x, y, z+2.65), (h[0], h[1], z+2.72), .035, .035, YEL)
    return fs+soft(tube((h[0], h[1], h[2]+.12), (0, 0, 1), [(0, .012), (z+2.66-h[2]-.12, .012)], HOLE, 6))+box(h[0]-.045, h[0]+.045, h[1]-.04, h[1]+.04, h[2]-.14, h[2]+.12, YEL)
def whole(belly_down=None, open_=0):
    fs = frame()+sockets()+backs()+pod(screens=True, door=0)+ties()+fronts()+hatch(open_)+top()
    return fs+(covers()+under()+belly(belly_down) if belly_down is not None else [])

# --- panels and pages -------------------------------------------------------------------------
class Panel(G.Page):
    def __init__(s, w, h, bg=(255, 255, 255)):
        G.W, G.H = w, h; s.w, s.h = w, h; s.im = Image.new("RGB", (w*G.SS, h*G.SS), bg); s.d = ImageDraw.Draw(s.im)
    def say(s, x, y, t, size=17, fill=INK, anchor="la", bold=False):
        s.d.multiline_text((x*G.SS, y*G.SS), t, fill=fill, font=ImageFont.truetype(FONT, size*G.SS, index=1 if bold else 0), anchor=anchor, spacing=4*G.SS)
    def arrow(s, a, b, w=5, fill=RED):
        a, b = [(p[0], p[1]) for p in (a, b)]; t = math.atan2(b[1]-a[1], b[0]-a[0]); r = 17*G.SS
        s.d.line([a, (b[0]-r*.7*math.cos(t), b[1]-r*.7*math.sin(t))], fill=fill, width=w*G.SS); s.d.polygon([b]+[(b[0]-r*math.cos(t+k), b[1]-r*math.sin(t+k)) for k in (.45, -.45)], fill=fill)
    def name(s, at, x, y, name, does="", anchor="la"):
        tx = x*G.SS+(-7 if anchor[0] == "l" else 7)*G.SS; s.d.line([at[0], at[1], tx, (y+10)*G.SS], fill=INK, width=2); r = 3.5*G.SS
        s.d.ellipse([at[0]-r, at[1]-r, at[0]+r, at[1]+r], fill=INK); s.say(x, y, name, 18, anchor=anchor, bold=True)
        if does: s.say(x, y+22, does, 14, (80, 86, 93), anchor)
class Eye:
    """First-person camera: perspective with a near plane."""
    def __init__(s, eye, look, f, at):
        d = [b-a for a, b in zip(eye, look)]; m = math.hypot(*d); s.v = [k/m for k in d]; m = math.hypot(s.v[0], s.v[1]); s.r = (s.v[1]/m, -s.v[0]/m, 0)
        s.u = [s.r[1]*s.v[2]-s.r[2]*s.v[1], s.r[2]*s.v[0]-s.r[0]*s.v[2], s.r[0]*s.v[1]-s.r[1]*s.v[0]]; s.d = [-k for k in s.v]; s.e, s.f, s.at = eye, f, at
    def z(s, p): return sum((a-b)*c for a, b, c in zip(p, s.e, s.v))
    def __call__(s, p):
        q = [a-b for a, b in zip(p, s.e)]; z = max(.02, sum(a*b for a, b in zip(q, s.v))); x, y = (sum(a*b for a, b in zip(q, v)) for v in (s.r, s.u))
        return (s.at[0]+s.f*x/z)*G.SS, (s.at[1]-s.f*y/z)*G.SS, 1/z
    def clip(s, fs, near=.12):
        out = []
        for f in fs:
            p = []
            for a, b in zip(f[0], f[0][1:]+f[0][:1]):
                za, zb = s.z(a)-near, s.z(b)-near
                if za >= 0: p.append(a)
                if (za < 0) != (zb < 0): t = za/(za-zb); p.append(tuple(i+(j-i)*t for i, j in zip(a, b)))
            if len(p) > 2: out.append((p, *f[1:]))
        return out

def page(name, w, h, cards, extra=None):
    im = Image.new("RGB", (w, h), BG); d = ImageDraw.Draw(im)
    for (x, y), c in cards:
        im.paste(c, (x, y))
    if extra: extra(d)
    im.save(os.path.join(HERE, name), quality=90)
def shot(job):
    fn, a = job; p = globals()[fn](*a); return p.im.resize((p.w, p.h), Image.LANCZOS)
def cards(jobs):
    with Pool(6) as pool: return pool.map(shot, jobs, chunksize=1)

D, U = K.FLOOR_DOWN, K.FLOOR_UP
def step(i):
    w, h = 500, 392; p = Panel(w, h); V = lambda az=32, el=20, s=58, at=(250, 292), t=(0, .5, 12.4): G.View(az, el, s, at, t)
    if i == 0:
        v = V(32, 17, 47, (250, 330), (0, .5, U)); hnd = (2.95, 3.35, U+1.25); p.draw(floor(U)+rams(U)+frame()+person(2.7, 3.5, U, 0, hnd)+pendant(hnd, U), v); p.arrow(v((-2.3, .6, 13.6)), v((-2.3, .6, 12.1))); t = "1  Send the bare frame down"
    if i == 1:
        v = V(148, 20, 58, (250, 275), (0, -.3, 12.4)); p.draw(floor(D)+frame()+sockets(.55)+root_bolts(.45)+person(1.75, -2.55, D, 180), v)
        for s in (1, -1): p.arrow(v((s*3.75, 0, 14.9)), v((s*3.15, 0, 14.9)))
        t = "2  Shoulders in from the sides"
    if i == 2:
        v = V(148, 20, 58, (250, 290), (0, -.3, 12.4)); p.draw(floor(D)+frame()+sockets()+root_bolts()+backs((0, 0, .75)), v)
        for x in (1.7, -1.7): p.arrow(v((x, -1.2, 16.70)), v((x, -1.2, 16.05)))
        t = "3  Both back plates, one crane trip"
    if i == 3:
        o = (0, K.RIDE, .05); v = V(35, 20, 52, (262, 262), (0, 2.0, 12.4)); p.draw(floor(D)+track(D)+frame()+sockets()+backs()+pod(o)+seat(o)+sticks(o)+pedals(o)+sitter(o), v)
        p.arrow(v((-1.5, 4.3, 12.45)), v((-1.5, 2.3, 12.45))); t = "4–5  Fit the seat, sit down, ride it in"
    if i == 4:
        v = V(28, 18, 66, (250, 285), (0, .8, 12.4)); p.draw(floor(D)+track(D)+frame()+sockets()+backs()+pod(screens=True, door=0)+ties()+tie_bolts()+person(-1.7, 2.1, D, 170, (-1.13, 1.2, 12.9)), v)
        t = "6–7  Screens in, door shut, two ties across"
    if i == 5:
        v = V(28, 18, 62, (250, 300), (0, .8, 12.4)); p.draw(floor(D)+frame()+sockets()+backs()+pod(screens=True, door=0)+ties()+tie_bolts()+fronts((0, .55, .55), grille=False), v)
        a, b, c = v((-2.95, 1.75, 15.75)), v((-2.95, .75, 15.75)), v((-2.95, .75, 14.85)); p.d.line([a[:2], b[:2]], fill=RED, width=5*G.SS); p.arrow(b, c)
        t = "8  The chest front hooks over the rail"
    if i == 6:
        v = V(16, 12, 84, (190, 262), (.6, 1.2, 13.1)); p.draw(floor(D)+frame()+sockets()+backs()+pod(screens=True, door=0)+ties()+fronts(grille=False, bolts=True)+[([(a, b+.6, c) for a, b, c in f[0]], *f[1:]) for f in intake()]+person(2.75, 3.2, D, 170, (1.95, 2.2, 14.1)), v)
        t = "9  Bolt through the intakes, press the grilles in"
    if i == 7:
        v = V(30, 20, 56, (250, 318), (0, .8, 12.4)); p.draw(floor(D)+frame()+sockets()+backs()+pod(screens=True, door=0)+ties()+fronts()+hatch(62)+top((0, 0, .8)), v)
        p.arrow(v((-2.1, 0, 17.0)), v((-2.1, 0, 16.0))); t = "10–11  Hang the hatch, drop the top over the neck"
    if i == 8:
        v = V(32, 13, 47, (250, 338), (0, .5, U)); hnd = (2.95, 3.35, U+1.25); p.draw(floor(U)+rams(U)+whole(0)+person(2.7, 3.5, U, 0, hnd)+pendant(hnd, U), v); p.arrow(v((-3.2, .6, 12.0)), v((-3.2, .6, 13.9))); t = "12–13  Up it comes; covers and belly plates on"
    p.say(14, 12, t, 18, bold=True); return p
def build():
    im = cards([("step", (i,)) for i in range(9)]); page("chest-build.jpg", 1536, 1212, [((8+i % 3*510, 8+i//3*400), c) for i, c in enumerate(im)])

def explode():
    p = Panel(1536, 1180); v = G.View(33, 17, 98, (740, 560), (0, .8, 13.5))
    F, B, C = (0, 3.2, 0), (0, -2.0, .15), (0, 1.35, -.02)
    p.draw(frame()+sockets(.8)+backs(B)+ties((0, 1.0, 0)), v)
    L = lambda *a, **k: p.name(v(a[0]), *a[1:], **k)
    p.draw(top((0, 0, 1.35)), v)
    q = G.View(33, 17, 98, (330, 860), (0, .8, 13.5)); p.draw(pod(door=80), q); p.draw(seat((1.6, 1.4, -.1))+sticks((1.6, 1.4, -.1))+pedals((1.6, 1.4, -.1)), q); p.draw(both(box(.61, .66, -.40, .85, 13.30, 14.45, GLASS)) and move(box(.61, .66, -.40, .85, 13.30, 14.45, GLASS), (-2.2, 0, .3))+move(box(.61, .66, -.40, .85, 13.30, 14.45, GLASS), (-1.95, 0, .3)), q)
    r = G.View(33, 17, 98, (1130, 830), (0, 1.6, 13.5)); p.draw(fronts(grille=False), r); p.draw(intake((.0, .8, 0))+[([(-x, y, z) for x, y, z in f[0]], *f[1:]) for f in intake((0, .8, 0))]+hatch(0, (0, 1.0, 0)), r); p.draw(under((0, .9, -.35))+belly(1, (0, .9, -.65)), r)
    N = lambda w, at, x, y, n, does="", a="la": p.name(w(at), x, y, n, does, a)
    c = G.View(33, 17, 98, (690, 1040), (0, 0, 12.4)); p.draw(covers(.1), c)
    N(v, (0, .3, 16.95), 905, 40, "Top and collar", "closes the chest round the neck")
    N(v, (3.6, 0, 14.75), 215, 330, "Shoulder sockets ×2", "the arms hang here", "ra")
    N(v, (2.1, -3.4, 14.95), 250, 250, "Back plates ×2", "plain; stop at the backpack's rails", "ra")
    N(v, (.35, .75, 11.32), 700, 815, "Bare frame", "stands on the lift from the start", "ra")
    N(v, (-.95, 2.08, 13.6), 1090, 470, "Ties ×2", "close the frame in front of the cockpit")
    N(q, (.45, .6, 14.75), 262, 630, "Cockpit", "rolls in on its own four wheels", "ra")
    N(q, (1.6, 1.2, 13.7), 160, 750, "Seat, sticks,\npedals", "", "ra")
    N(q, (-1.45, .2, 14.0), 505, 890, "Screens ×3", "two at the sides, the main one\non the inner door")
    N(r, (-1.9, 1.7, 14.9), 1310, 540, "Chest front", "one piece: two intake boxes\nand the way in between them")
    N(r, (-1.85, 2.86, 14.05), 1370, 860, "Ochre grilles ×2", "cover the bolts")
    N(r, (0, 3.35, 13.45), 1360, 940, "Hatch")
    N(r, (-.7, 2.1, 11.2), 1290, 1020, "Belly plates ×3", "and the panel above them")
    N(c, (1.6, .4, 12.6), 500, 1120, "Side covers ×2", "dark, close the lower sides", "ra")
    p.im.resize((1536, 1180), Image.LANCZOS).save(os.path.join(HERE, "chest-apart.jpg"), quality=90)

def side(k):
    """The lift from the side, the workshop floor cut away."""
    w, h, z = 760, 650, (D, U)[k]; p = Panel(w, h); v = G.View(90, 0, 72, (360, 470), (0, .6, z)); sx = lambda y, zz: v((3.5, y, zz))
    a = sx(0, z); x0, x1 = sorted((sx(K.OPENING[1], z)[0], sx(K.OPENING[2], z)[0]))
    for q0, q1 in ((0, x0), (x1, w*G.SS)): p.d.rectangle([q0, a[1], q1, h*G.SS], fill=(214, 210, 202)); p.d.line([q0, a[1], q1, a[1]], fill=INK, width=4)
    p.d.rectangle([x0, a[1], x1, h*G.SS], fill=(92, 92, 92))
    for y in K.LINE[1:]: m = sx(y, z)[0]; p.d.rectangle([m-12*G.SS, a[1]-2*G.SS, m+12*G.SS, a[1]+5*G.SS], fill=YEL)      # the yellow line on the floor
    seat = 11.30; fs = box(-1.0, 1.0, -.72, .72, seat-.20, seat-.10, YEL)
    for y in (-.58, .58): fs += tube((.86, y, z-3), (0, 0, 1), [(0, .17), (3-.02 if k else 1.45, .17)], GD, 16)+tube((.86, y, z-2), (0, 0, 1), [(0, .11), (seat-z+1.8, .11)], RAM, 16)+tube((.86, y, seat-.1), (0, 0, 1), [(0, .19), (.1, .19)], RAM, 16)
    if k: fs += box(-1.6, 1.6, K.OPENING[1]+.02, K.OPENING[2]-.02, z-.12, z, PLATE)
    p.draw(fs+(whole(0) if k else frame()+sockets()+backs()+pod(screens=True, door=0)+ties()+fronts()+hatch()+top())+person(0, 3.25, z, 0, (0, 3.6, z+1.2))+box(-.05, .05, 3.55, 3.64, z+1.05, z+1.32, YEL)+([] if k else person(0, -2.5, z, 0)), v)
    q = sx(3.6, z+1.32); p.d.line([q[0], q[1], q[0]+6, 60*G.SS], fill=INK, width=2)
    def line(zz, t, x=18):
        q = sx(0, zz); p.d.line([x*G.SS, q[1], (x+92)*G.SS, q[1]], fill=(20, 105, 235), width=3); p.say(x, q[1]/G.SS-19, t, 15, (20, 105, 235))
    line(15.62, f"{15.62-z:.1f} m"); line(14.40, f"{14.40-z:.1f} m"); line(z, "floor")
    p.d.rectangle([0, 0, w*G.SS, 60*G.SS], fill=(255, 255, 255))
    p.say(14, 12, ("Down: the shoulders come to you, 2 m up", "Up: 5.3 m tall, ready for the crane")[k], 20, bold=True)
    p.say(14, 38, ("Every fastener on the upper chest is 0.2 to 2.7 m above the floor", "Four rams carry it; the floor plate stops flush, so there is no hole")[k], 15, (80, 86, 93)); return p
def lift():
    im = cards([("side", (0,)), ("side", (1,))]); page("chest-lift.jpg", 1536, 666, [((8, 8), im[0]), ((772, 8), im[1])])

def hip(): return G.bands()+box(-1.8, 1.8, -.9, 1.2, 9.2, 10.3, IV, .2)
def waist_panel(k):
    w, h = 500, 520; p = Panel(w, h)
    if k == 0:
        v = G.View(30, 8, 62, (250, 400), (0, .5, 11.3)); p.draw(hip()+move(whole(0), (0, 0, .9)), v); p.arrow(v((-3.1, .5, 13.6)), v((-3.1, .5, 12.6))); t, s = "14  Down onto the waist", "Armoured already, belly plates tucked up"
    if k == 1:
        v = G.View(90, 0, 78, (270, 420), (0, 1.0, 10.8)); e = (1.1, K.LINE_Y-.5, 11.90); feet = 11.90-1.63
        man = soft(pitch(person(1.1, e[1], feet, 180), e[1], 11.4, 6)); p.draw(hip()+whole(0)+man, v)
        q = lambda y, z: v((3.6, y, z)); p.d.line([*q(e[1]-.02, 11.7)[:2], *q(e[1]+.5*(17.2-11.7)/(20.4-11.7), 17.2)[:2]], fill=INK, width=4)
        b = q(.58, 11.46); p.arrow(q(e[1]-.12, 11.86), b, 3); p.d.ellipse([b[0]-9, b[1]-9, b[0]+9, b[1]+9], fill=YEL)
        t, s = "15  Waist bolts from the rope", "New rope line in front of the chest; 1.9 m reach,\nunder the raised belly plates"
    if k == 2:
        v = G.View(24, 6, 92, (250, 390), (0, .8, 11.6)); hnd = (.72, 1.15, 11.02); p.draw(hip()+whole(1)+person(1.62, 2.0, 10.0, 130, hnd), v); q = v((1.62, 2.05, 11.6)); p.d.line([q[0], q[1]-30, q[0]+20, 0], fill=INK, width=4)
        p.arrow(v((-1.35, 1.6, 12.1)), v((-1.35, 1.6, 11.0))); t, s = "16  Pull the belly down", "Three plates, one pull: clack, clack, clack"
    p.d.rectangle([0, 0, w*G.SS, 74*G.SS if k == 1 else 62*G.SS], fill=(255, 255, 255)); p.say(14, 12, t, 18, bold=True); p.say(14, 36, s, 14, (80, 86, 93)); return p
def waist():
    im = cards([("waist_panel", (k,)) for k in range(3)]); page("chest-waist.jpg", 1536, 536, [((8+k*510, 8), c) for k, c in enumerate(im)])

def choice(k):
    w, h = 756, 500; p = Panel(w, h); grey = (80, 86, 93)
    if k == 0:
        v = G.View(34, 16, 74, (360, 400), (0, .8, D)); hnd = (3.05, 3.15, D+1.25); p.draw(floor(D)+frame()+sockets()+backs()+pod(screens=True, door=0)+ties()+fronts(grille=False)+person(2.8, 3.3, D, 0, hnd)+pendant(hnd, D)+person(-1.0, 3.2, D, 170), v)
        t, s = "1A  It sinks into the floor (recommended)", "You work at its shoulders with your feet on the ground, then it rises"
    if k == 1:
        z = 10.0; lie = lambda fs: [([(x, q-11.3+.2-1.6, y+1.80+z) for x, y, q in f[0]], *f[1:]) for f in fs]
        v = G.View(38, 20, 62, (400, 390), (0, .5, z)); fs = lie(frame()+sockets()+backs()+pod(screens=True, door=0)+ties()+fronts(grille=False))
        deck = both(box(3.25, 4.35, -1.6, 3.0, z+1.45, z+1.55, GD)+[f for y in (-1.4, 2.8) for f in box(3.4, 3.5, y, y+.1, z, z+1.45, GD)+box(4.1, 4.2, y, y+.1, z, z+1.45, GD)]+[f for i in range(6) for f in box(3.3, 4.3, 3.0+i*.26, 3.26+i*.26, z+1.25-i*.22, z+1.3-i*.22, GD)])
        p.draw(soft(floor(z, hole=False))+fs+deck+box(-1.1, 1.1, -1.72, -1.46, z+.2, z+2.6, YEL)+box(-.9, .9, -1.5, 2.2, z, z+.28, YEL)+person(3.75, 1.2, z+1.55, 90), v)
        q = [v((0, -1.6-3.9*math.cos(math.radians(a))*-1, z+.9+4.2*math.sin(math.radians(a)))) for a in range(18, 72, 6)]; p.d.line([c[:2] for c in q[:-1]], fill=RED, width=10); p.arrow(q[-3], q[-1])
        t, s = "1B  It lies on its back, then stands up", "Each layer drops in from above; the front is 4 m up, so it needs decks both sides"
    if k == 2:
        o = (0, .10, .05); e = (0, -.24+.10, 14.23); v = Eye(e, (.42, 1.55, 13.42), 262, (378, 268)); room = pod(o)
        fs = frame()+sockets()+floor(D, 30, -3, 40, False)+track(D)+[f for x in range(-12, 13, 4) for f in box(x-1.0, x+1.0, 22, 26, D, D+2.8, (150, 148, 143))]+box(4.2, 7.0, 13, 15, D, D+2.0, (128, 134, 138))+box(-9, -7.2, 11, 15, D, D+3.4, (140, 143, 146))+room+pedals(o)+sticks(o)+soft(move(both(box(.05, .18, .05, .52, 12.98, 13.13, MAN)+beam((.30, .02, 13.40), (.40, .30, 13.42), .04, .045, MAN)), o))
        p.im.paste((206, 212, 216), (0, 0, w*G.SS, h*G.SS)); p.draw(v.clip(fs), v); t, s = "2A  Ride it in, from the pilot's seat (recommended)", "The hall slides away and the ribs close in; you feel it drop onto its mounts"
    if k == 3:
        o = (0, 1.6, .05); v = G.View(50, 18, 64, (330, 370), (0, 1.4, D)); c = (1.75, 3.1)
        p.draw(floor(D)+track(D)+frame()+sockets()+backs()+pod(o)+seat(o)+sticks(o)+box(c[0]-.09, c[0]+.09, c[1]-.09, c[1]+.09, D, D+.95, GD)+tube((c[0]+.10, c[1], D+.95), (1, 0, 0), [(-.24, .13), (.02, .13)], YEL, 14)+box(c[0]+.12, c[0]+.16, c[1]-.03, c[1]+.36, D+.93, D+.99, YEL)+person(c[0]+.35, c[1]-.75, D, 180, (c[0]+.2, c[1]+.30, D+.97)), v)
        p.arrow(v((-1.5, 3.4, 12.45)), v((-1.5, 1.9, 12.45))); t, s = "2B  Wind it in from beside, with a crank", "You see the whole thing go in, but from outside"
    p.d.rectangle([0, 0, w*G.SS, 66*G.SS], fill=(255, 255, 255)); p.say(14, 12, t, 20, bold=True); p.say(14, 39, s, 15, grey); return p
def choices():
    im = cards([("choice", (k,)) for k in range(4)]); page("chest-choices.jpg", 1536, 1024, [((8+k % 2*764, 8+k//2*508), c) for k, c in enumerate(im)])

if __name__ == "__main__":
    for n in sys.argv[1:] or ["apart", "build", "lift", "waist", "choices"]: {"apart": explode, "build": build, "lift": lift, "waist": waist, "choices": choices}[n]()
