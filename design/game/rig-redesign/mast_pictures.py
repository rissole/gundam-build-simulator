"""Pictures of mast.py: python3 design/game/rig-redesign/mast.py pictures"""
import math, os
import mast as M
from PIL import Image, ImageDraw, ImageFont
P, K = M.P, M.K; HERE = M.HERE; V = P.V
man = lambda x, y, f=0, h=None, z=0: M.move(K.person(x, y, 0, f, h), (0, 0, z))
def scene(n):
    B1, B2, B3 = M.B1, M.B2, M.B3; R = M.RIG; g = M.glove(-1)+M.glove(1); lean = M.raising(2.35)[0]
    return {
        "load": (R(M.B_LOAD, 90, 0, 0)+M.cart(.05)+M.lying()+man(1.45, .55, 200, (.60, .15, 1.30))+g, "1  Cart in, jaws shut"),
        "swing": (R(2.35, lean)+M.cart(.05)+M.move(P.rotx(M.bone(), 0, 0, lean), (0, 0, 2.35))+man(1.35, -.40, 180, (1.16, -1.2, 1.4))+g, "2  Haul: it swings up"),
        "walk": (R(B1)+M.arm(["bone", "motors", "ring"], B1)+M.capstan(B1, 60)+man(1.05, .95, 250, (.65, 1.13, 1.34))+g, "3  Walk the ring round"),
        "roll": (R(B2)+M.arm(M.ELBOW, B2)+M.cart(-.45, False)+man(0, 2.45, 180, (.2, 1.85, 1.02))+g, "4  Forearm in, axles"),
        "oil": (R(B2)+M.arm(M.ELBOW+["rams"], B2, 100)+M.cart(2.6, False)+man(1.55, -.35, 160, (1.80, -1.1, 1.0))+g, "5  Oil on: it moves"),
        "fist": (R(B2)+M.arm(M.LIMB+["hand", "shells", "tie"], B2)+man(-1.72, 4.95, 330, (-1.55, 4.25, 1.15))+g, "6  Your fist, his fist"),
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
    from mast_place import picture
    picture()
def main(): steps(); machine(); hall(); guide("mast-guide-work.jpg", "fist", (1536, 1024), V(-56, 7, 104, (980, 960), (0, 0, 0))); guide("mast-guide-top.jpg", "sink", (1024, 1536), V(62, 5, 146, (420, 1430), (0, 0, 0)))
