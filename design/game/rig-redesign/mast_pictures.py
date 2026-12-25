"""Pictures of mast.py: python3 design/game/rig-redesign/mast.py pictures"""
import math, os
import mast as M
from PIL import Image, ImageDraw, ImageFont
P, K = M.P, M.K; HERE = M.HERE; V = P.V
man = lambda x, y, f=0, h=None, z=0: M.move(K.person(x, y, 0, f, h), (0, 0, z))
def scene(n):
    B1, B2, B3 = M.B1, M.B2, M.B3; R = M.RIG; g = M.glove(-1)+M.glove(1); lean = M.raising(1.9)[0]
    return {
        "load": (R(M.B_LOAD, 90, 80, 90)+M.cart(.05)+M.lying()+man(1.45, .55, 200, (.60, .15, 1.30))+g, "1  Cart in, jaws shut"),
        "swing": (R(1.9, lean)+M.cart(.05, False)+M.move(P.rotx(M.bone(), 0, 0, lean), (0, 0, 1.9))+man(1.35, -.40, 180, (1.16, -1.2, 1.4))+g, "2  Haul: it swings up"),
        "walk": (R(B1)+M.arm(["bone", "motors", "ring"], B1)+M.capstan(B1, 60)+man(1.05, .95, 250, (.65, 1.13, 1.34))+g, "3  Walk the ring round"),
        "roll": (R(B2)+M.arm(M.ELBOW, B2)+M.cart(-.45, False)+man(0, 2.45, 180, (.2, 1.85, 1.02))+g, "4  Forearm in, axles"),
        "oil": (R(B2)+M.arm(M.ELBOW+["rams"], B2, 100)+M.cart(2.6, False)+man(1.55, -.35, 160, (1.80, -1.1, 1.0))+g, "5  Oil on: it moves"),
        "fist": (R(B2)+M.arm(M.LIMB+["hand", "shells", "tie"], B2)+man(-1.75, 4.75, 330, (-1.30, 4.1, 1.15))+g, "6  Your fist, his fist"),
        "sink": (R(B3)+M.arm(M.ALL, B3, 45)+man(1.55, -.35, 160, (1.80, -1.1, 1.0))+g, "7  Hauled up, it sinks straight"),
        "off": (R(B3, 0, 80, 90)+M.arm(M.ALL, B3-M.DROP, 0)+man(2.9, 0, 90, (.80, .3, 2.10), B3-2.12)+P.box(2.4, 3.9, -.75, .75, B3-2.22, B3-2.12, M.YEL)+g, "8  Jaws open, from the crane"),
    }[n]
def card(w, h, fs, v, t): p = K.Panel(w, h); p.draw(fs, v); p.say(14, 10, t, 19, bold=True); return p.im.resize((w, h), Image.LANCZOS)
def steps():
    W, H = 470, 560; j = [card(W, H, scene(n)[0], V(66, 10, 52, (185, 500), (0, 0, 0)) if n != "fist" else V(-58, 10, 52, (285, 500), (0, 0, 0)), scene(n)[1]) for n in ("load", "swing", "walk", "roll", "oil", "fist", "sink", "off")]
    K.HERE = HERE; K.page("mast-steps.jpg", 1920, 1150, [((10+478*(i % 4), 10+568*(i//4)), c) for i, c in enumerate(j)])
def machine():
    v = V(66, 10, 88, (400, 860), (0, 0, 0)); q = K.Panel(1000, 960); fs = scene("fist")[0]; q.draw([f for f in fs], v); q.say(16, 12, "The mast, arm half built", 22, bold=True)
    for at, x, y, n, d, a in [((-.5, -1.4, 8.6), 640, 40, "Crown", "chains over two wheels", "la"), ((0, -1.5, 4.5), 700, 250, "Counterweight", "comes down as the arm goes up", "la"), ((.5, -1.2, 4.9), 200, 330, "Carriage", "clicks past a notch every 0.25", "ra"), ((.4, .2, 4.6), 200, 430, "Head and jaws", "tips to take the ball", "ra"), ((1.2, -1.2, 1.7), 200, 620, "Hand chain", "", "ra"), ((1.8, -1.15, .95), 200, 740, "Oil up, oil down", "", "ra"), ((-1.2, -1.2, .5), 800, 640, "Low step", "", "la"), ((-1.3, 4.05, 1.1), 800, 860, "Glove", "one for each arm", "la")]: q.name(v(at), x, y, n, d, a)
    q.im.resize((1000, 960), Image.LANCZOS).save(os.path.join(HERE, "mast-machine.jpg"), quality=88)
def guide(name, sc, size, view):
    """A painter's guide: blocks only, no words."""
    p = K.Panel(*size); p.draw(scene(sc)[0], view); os.makedirs(os.path.join(HERE, "concepts"), exist_ok=True); p.im.resize(size, Image.LANCZOS).save(os.path.join(HERE, "concepts", name), quality=90)
def hall():
    """Both spots from above, on today's floor."""
    import json, sys; T = os.path.join(M.ROOT, "game/workshop"); sys.path.insert(0, os.path.join(T, "tools")); import workshop_zones as Z
    U = Z.units(json.load(open(os.path.join(T, "assets/workshop-layout.json"))), json.load(open(os.path.join(T, "assets/hip-workshop.json")))); U = list(U.values() if isinstance(U, dict) else U)
    S = 50; w, h = 920, 800; im = Image.new("RGB", (w, h), (250, 249, 245)); d = ImageDraw.Draw(im); X = lambda x: (x-8.4)*S; Y = lambda z: (z+9.4)*S+60; F = lambda n, b=0: ImageFont.truetype(K.FONT, n, index=b)
    box = lambda q, f, o=None, wd=2: d.rectangle([X(q[0]), Y(q[2]), X(q[1]), Y(q[3])], fill=f, outline=o, width=wd)
    box((8.5, 25.85, -8.85, 6.2), (238, 238, 234)); d.line([X(8.5), Y(-8.85), X(25.85), Y(-8.85), X(25.85), Y(6.2)], fill=(90, 100, 110), width=6)
    for u in U:
        for q in u.rects:
            if u.top < 20 and q[2] < 6.2: gone = u.zone == "staging" and (q[1] < 16 or q[0] > 22); box(q, None if gone else (176, 184, 190), (205, 60, 45) if gone else None, 1)
    for cx, col, t, bay in ((23.4, (246, 173, 34), "East: my pick", (22.3, 24.6, -.75, .15)), (15.2, (250, 220, 150), "West", (17.6, 18.6, -3.2, -.9))):
        z = -6.25; box((cx-1.95, cx+1.60, z-2.55, z+1.2), col, (60, 60, 60)); box((cx-1.07, cx+.93, z-.2, z+4.7), (222, 214, 204), (60, 60, 60)); d.ellipse([X(cx)-23, Y(z)-23, X(cx)+23, Y(z)+23], fill=(90, 100, 112)); box(bay, None, (60, 60, 60)); d.text((X(cx), Y(z+3.6)), t, fill=(30, 30, 30), font=F(18, 1), anchor="mm"); d.text((X((bay[0]+bay[1])/2), Y((bay[2]+bay[3])/2)), "cart", fill=(30, 30, 30), font=F(15), anchor="mm")
    for x, z, t in ((20, -6.1, "right foot\nstore"), (20, -1.9, "pallet\nrest"), (21, 3.1, "benches"), (10.2, -4, "parts hall"), (11.7, 3.8, "foot bay")): d.multiline_text((X(x), Y(z)), t, fill=(30, 30, 30), font=F(15), anchor="mm", align="center")
    d.text((14, 12), "Where the mast can stand", fill=(30, 30, 30), font=F(24, 1)); d.text((14, 42), "Seen from above. Red outlines: today's arm rig and right arm store, which go", fill=(70, 70, 70), font=F(15)); im.save(os.path.join(HERE, "mast-place.jpg"), quality=90)
def main(): steps(); machine(); hall(); guide("mast-guide-work.jpg", "fist", (1536, 1024), V(-56, 7, 104, (980, 960), (0, 0, 0))); guide("mast-guide-top.jpg", "sink", (1024, 1536), V(62, 5, 146, (420, 1430), (0, 0, 0)))
