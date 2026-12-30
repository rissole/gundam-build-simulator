#!/usr/bin/env python3
"""The arm's outer shape beside the picture the user chose, from the picture's own viewpoints. No Blender.

    python3 -B form_look.py OUT.jpg [FILE.glb ...] [quick] [view hero,front,side,back,elbow] [bend DEGREES]

Per view three pictures of the same size: the chosen picture, the arm as it is now, and the outlines of the arm on the picture:
red the gauntlet, blue the guard behind the elbow, green the upper arm, violet the pauldron, thin grey the hand and wrist.
The arm is the design's solids; a finished model's .glb stands in for its parts. A hole or slot shows what is behind it, without walls of its own.
Hero, front, side and back use the cameras the picture was painted over (images/ar1_guides.py), so an outline that misses is a real
difference. ELBOW was painted over an older outline: take its surfaces from it, not its measures.
"""
import json, math, multiprocessing, os, struct, sys, tempfile
from array import array
from pathlib import Path

HERE = Path(__file__).resolve().parent
IMAGES = HERE.parent/"images"
sys.dont_write_bytecode = True
sys.path[:0] = [str(HERE), str(IMAGES)]
from PIL import Image, ImageDraw, ImageFilter
import ar1_guides as guide

PAINT = {"ivory": (214, 205, 192), "ochre": (214, 137, 30), "dark": (74, 76, 78), "frame": (96, 98, 100), "steel": (150, 155, 160), "rubber": (52, 53, 55), "brass": (150, 120, 70), "yellow": (214, 160, 30)}
PAINT.update(chrome=(214,219,222), red=(190,50,34))
FINISH = {"K.Chrome":"chrome", "Steel":"steel", "K.Red":"red", "K.Ivory": "ivory", "K.Ochre": "ochre", "K.Frame": "dark", "K.Dark": "dark", "K.Rubber": "rubber", "K.Steel": "steel"}
LINES = {1: (215, 25, 25), 2: (20, 90, 225), 3: (0, 140, 60), 4: (150, 40, 190), 5: (110, 110, 110)}


def group(number):
    """Which outline a part belongs to."""
    if 671 <= number <= 719: return 4
    if 721 <= number <= 724: return 3
    if 730 <= number <= 733: return 2
    if 725 <= number <= 819: return 1
    if 461 <= number <= 669: return 5
    return 0


def number(pn):
    digits = "".join(c if c.isdigit() else " " for c in pn).split()
    return int(digits[0]) if digits and pn.startswith("AR-") else 0


def glb(path):
    """(part number, material, triangles in arm axes) for every piece of a finished model."""
    raw = open(path, "rb").read(); n, = struct.unpack("<I", raw[12:16]); j = json.loads(raw[20:20+n]); data = raw[28+n:]
    def read(i):
        a = j["accessors"][i]; v = j["bufferViews"][a["bufferView"]]; kind = {5121: "B", 5123: "H", 5125: "I", 5126: "f"}[a["componentType"]]; wide = {"SCALAR": 1, "VEC3": 3}[a["type"]]
        at = v.get("byteOffset", 0)+a.get("byteOffset", 0); size = struct.calcsize(kind)*wide; assert v.get("byteStride", size) == size
        flat = array(kind, data[at:at+a["count"]*size]); return [tuple(flat[k:k+wide]) for k in range(0, len(flat), wide)] if wide > 1 else flat
    for node in j["nodes"]:
        if "mesh" not in node: continue
        x, y, z, w = node.get("rotation", (0, 0, 0, 1)); s, o = node.get("scale", (1, 1, 1)), node.get("translation", (0, 0, 0))
        R = ((1-2*(y*y+z*z), 2*(x*y-z*w), 2*(x*z+y*w)), (2*(x*y+z*w), 1-2*(x*x+z*z), 2*(y*z-x*w)), (2*(x*z-y*w), 2*(y*z+x*w), 1-2*(x*x+y*y)))
        def put(p):
            q = [p[k]*s[k] for k in range(3)]; a, b, c = (sum(R[i][k]*q[k] for k in range(3))+o[i] for i in range(3)); return (a, -c, b)
        for prim in j["meshes"][node["mesh"]]["primitives"]:
            P = [put(p) for p in read(prim["attributes"]["POSITION"])]; I = read(prim["indices"])
            yield node["name"], FINISH.get(j["materials"][prim["material"]]["name"], "dark"), [[P[I[k]], P[I[k+1]], P[I[k+2]]] for k in range(0, len(I), 3)]


def arm(models=(), bend=0, hand=None):
    """Every piece at rest with a fist: (outline group, piece index, colour, polygons in arm axes, a test for its holes)."""
    import elbow, kit, lines_fit, ram, shells, whole_fit
    import covers
    done, pieces = {}, []
    for f in models:
        for name, mat, faces in glb(f):
            if not 541 <= number(name) <= 619: done.setdefault(name.split("__")[0], []).append((mat, faces))     # models of digits are stretched flat, not in a fist
    fore = whole_fit.lower(True)+([] if hand else whole_fit.glove("fist")); still = whole_fit.head(splay=18.5)+shells.upper()+lines_fit.HEAD[:2]
    if hand:
        assert not bend, "The installed hand comparison uses the straight arm"
        from elbow_covers import socket
        still += list(socket())
        with open(hand) as stream:
            for line in stream:
                material, points, faces = json.loads(line)
                colour = PAINT[FINISH.get(material,'dark')]
                pieces.append((5,len(pieces),colour,[[points[i] for i in f] for f in faces],None))
    still += list(covers.installed(18.5))+list(covers.moving(bend))
    T = elbow.pose(bend); have = {number(pn) for pn in done}
    moves = [(q, None) for q in still+elbow.moving(bend)+ram.moving(bend)]+[(q, T) for q in fore]
    for q, move in moves:
        if number(q.piece.pn) in have and q.piece.pn.startswith("AR-"): continue
        if move and bend: q = q.moved(move)
        paint = {134:'chrome',147:'chrome',672:'dark'}.get(number(q.key),q.piece.mat)
        pieces.append((group(number(q.piece.pn)),len(pieces),PAINT.get(paint,PAINT["dark"]),[f[0] for f in q.faces()],holes(q)))
    for pn, meshes in done.items():
        n = number(pn); turned = bend and n >= 331 and not 671 <= n <= 724
        for mat, faces in meshes:
            if turned: faces = [[tuple(a+b for a, b in zip(kit._mv(T[0], p), T[1])) for p in f] for f in faces]
            pieces.append((group(n), len(pieces), PAINT[mat], faces, None))
    c, s = math.cos(math.radians(18.5)), math.sin(math.radians(18.5))
    def hang(p): return (-(2.45+c*p[0]-s*p[2]), p[1], 14.4+s*p[0]+c*p[2])         # the design draws the left arm on the other side
    return [(g, i, colour, [([hang(p) for p in f], f) for f in faces], cut) for g, i, colour, faces, cut in pieces]


def holes(q):
    """Whether a point on the piece's skin is cut away. None without holes."""
    if not q.piece.cut or not q.piece.pn.startswith("AR-"): return None
    cuts = [(c, c.lo, c.hi) for c in q.piece.cut]; plain, off, back = q.plain, q.off, q.back
    def cut(p):
        p = (p[0]-off[0], p[1]-off[1], p[2]-off[2])
        if not plain: p = tuple(sum(m*k for m, k in zip(row, p)) for row in back)
        return any(all(a <= k <= b for a, k, b in zip(lo, p, hi)) and c.depth(p) > 0 for c, lo, hi in cuts)
    return cut


def draw(pieces, cam, size):
    """The picture, lines where faces fold or pieces meet, and per pixel the outline group. Nearest surface wins."""
    wide, high = size; rgb = bytearray([255])*(3*wide*high); near = array("f", [-1e9])*(wide*high); who = array("i", [0])*(wide*high); faces = [None]; tags = bytearray(wide*high)
    for tag, piece, colour, polygons, cut in pieces:
        for pts, own in polygons:
            q = [cam.q(p) for p in pts]; x = [p[0] for p in q]; y = [p[1] for p in q]; lo, hi = max(0, math.ceil(min(y)-.5)), min(high-1, math.floor(max(y)-.5))
            if lo > hi or max(x) < 0 or min(x) > wide: continue
            n = (0, 0, 0); a = pts[0]
            for b, c in zip(pts[1:], pts[2:]): n = guide.add(n, guide.cross(guide.add(b, a, -1), guide.add(c, a, -1)))
            m = math.sqrt(guide.dot(n, n))
            if m < 1e-12: continue
            n = tuple(k/m for k in n); look = guide.unit(guide.add(cam.eye, a, -1)) if cam.eye else cam.f
            if guide.dot(n, look) < 0: n = tuple(-k for k in n)
            lit = .50+.55*max(0, .55*guide.dot(n, cam.f)+.55*n[2]+.28*guide.dot(n, cam.r)); shade = bytes(min(255, int(k*lit)) for k in colour); faces.append((n, piece)); mark = len(faces)-1
            for i in range(1, len(q)-1):
                (x0, y0, z0), (x1, y1, z1), (x2, y2, z2) = q[0], q[i], q[i+1]; d = (x1-x0)*(y2-y0)-(x2-x0)*(y1-y0)
                if abs(d) < 1e-9: continue
                zx, zy = ((z1-z0)*(y2-y0)-(z2-z0)*(y1-y0))/d, ((z2-z0)*(x1-x0)-(z1-z0)*(x2-x0))/d; E = ((x0, y0, x1, y1), (x1, y1, x2, y2), (x2, y2, x0, y0))
                if cut:             # where this triangle's pixels lie on the piece: linear on the page once divided by the distance
                    K = [z0, z1, z2] if cam.eye else [1, 1, 1]; V = [[c*k for c in own[n]]+[k] for n, k in zip((0, i, i+1), K)]
                    U = [(a, ((b-a)*(y2-y0)-(c-a)*(y1-y0))/d, ((c-a)*(x1-x0)-(b-a)*(x2-x0))/d) for a, b, c in zip(*V)]
                for row in range(max(0, math.ceil(min(y0, y1, y2)-.5)), min(high-1, math.floor(max(y0, y1, y2)-.5))+1):
                    v = row+.5; span = [u0+(v-v0)*(u1-u0)/(v1-v0) for u0, v0, u1, v1 in E if (v0 <= v) != (v1 <= v)]
                    if len(span) < 2: continue
                    l, r = max(0, math.ceil(min(span)-.5)), min(wide-1, math.floor(max(span)-.5)); z = z0+(l+.5-x0)*zx+(v-y0)*zy; k = row*wide+l
                    for k in range(k, row*wide+r+1):
                        if z > near[k]:
                            if cut:
                                X, Y = k-row*wide+.5-x0, v-y0; *a, b = (o+X*m+Y*n for o, m, n in U)
                                if cut([c/b for c in a]): z += zx; continue
                            near[k] = z; who[k] = mark; tags[k] = tag; rgb[3*k:3*k+3] = shade
                        z += zx
    for k in range(wide*high-wide-1):
        a = who[k]
        for j in (k+1, k+wide):
            b = who[j]
            if a == b or not (a or b): continue
            if not a or not b: strong = .25
            else:
                (m, p), (n, q) = faces[a], faces[b]; bent = m[0]*n[0]+m[1]*n[1]+m[2]*n[2]
                if p != q: strong = .45
                elif bent < .985: strong = .72
                else: continue
            at = k if a else j
            for c in range(3*at, 3*at+3): rgb[c] = int(rgb[c]*strong)
            break
    return Image.frombytes("RGB", size, bytes(rgb)), Image.frombytes("L", size, bytes(tags))


def outlined(picture, tags):
    """The picture, paler, with the arm's outlines on it."""
    out = Image.blend(picture, Image.new("RGB", picture.size, "white"), .35); wide = max(3, 2*round(picture.height/900)+1)
    for tag in (5, 3, 4, 2, 1):
        m = tags.point(lambda v: 255*(v == tag)).filter(ImageFilter.MedianFilter(3)); m = m.filter(ImageFilter.MaxFilter(5)).filter(ImageFilter.MinFilter(5))       # seams inside a group don't count
        line = Image.new("L", m.size, 0); a, b = m.filter(ImageFilter.MaxFilter(wide)), m.filter(ImageFilter.MinFilter(3 if tag != 5 else 3)); line.paste(255, (0, 0), a); line.paste(0, (0, 0), b)
        out.paste(LINES[tag], (0, 0), line)
    return out


def pictures():
    """The chosen sheet's two paintings at full size, joined the way the sheet joins them."""
    with tempfile.TemporaryDirectory() as d:
        for n in ("hero-rams", "hero-gauntlet", "views-rams", "views-gauntlet"): os.symlink(IMAGES/f"{n}.jpg", Path(d)/f"{n}.jpg")
        was, guide.HERE = guide.HERE, Path(d); guide.mix(); guide.HERE = was
        return tuple(Image.open(Path(d)/f"{n}-mix.jpg").convert("RGB").copy() for n in ("hero", "views"))


def shots(k):
    """name -> (picture, camera, whole page's size, the part to show). k pixels are drawn for each of the picture's."""
    hero, views = pictures(); Cam = guide.Cam; V, ground = guide.VIEW, 80+guide.VTOP*guide.VIEW; W, H = views.size; elbow = Image.open(IMAGES/"arm-mix.jpg").convert("RGB").crop((866, 554, 1180, 998)).resize((628, 888), Image.LANCZOS)
    side = Cam("side", V*k, 765*k, ground*k); side.f, side.r = (-1, 0, 0), (0, -1, 0)
    up = guide.Arm(-1).p(3.12, 0, -.05); f = 118*318/270*2*k; near = Cam(None, f, 314*k, 0, (-12.6, -7.2, 13.4), up); near.cy = (448/2-64)*318/270*2*k
    return {"hero": (hero, Cam(None, 142*k, 512*k, 768*k, (-10.5, 14.5, 8.6), (-2.50, 0, 11.9)), hero.size, (370, 180, 1010, 1480)),
            "front": (views, Cam("front", V*k, -103*k, ground*k), (W, H), (60, 66, 460, 1016)),
            "side": (views, side, (W, H), (590, 66, 940, 1016)),
            "back": (views, Cam("back", V*k, 1630*k, ground*k), (W, H), (1070, 66, 1470, 1016)),
            "elbow": (elbow, near, elbow.size, (0, 0, *elbow.size))}


def one(cam, box, k):
    cam.cx -= box[0]*k; cam.cy -= box[1]*k; return draw(scene, cam, ((box[2]-box[0])*k, (box[3]-box[1])*k))


def main(out, *args):
    k = 1 if "quick" in args else 2; only = args[args.index("view")+1] if "view" in args else ""; bend = float(args[args.index("bend")+1]) if "bend" in args else 0
    pieces = arm([a for a in args if a.endswith(".glb")], bend); rows = []; high = 1000
    todo = {n: v for n, v in shots(k).items() if not only or n in only.split(",")}
    global scene; scene = pieces
    with multiprocessing.get_context("fork").Pool(min(3, len(todo))) as pool: drawings = pool.starmap(one, [(v[1], v[3], k) for v in todo.values()])
    for (name, (picture, cam, size, box)), (drawn, tags) in zip(todo.items(), drawings):
        shape = (box[2]-box[0], box[3]-box[1]); seen = picture.crop(box)
        three = [seen.resize(drawn.size, Image.LANCZOS), drawn]; three.append(outlined(three[0], tags)); three = [p.resize((round(shape[0]*high/shape[1]), high), Image.LANCZOS) for p in three]
        row = Image.new("RGB", (sum(p.width for p in three)+30, high+34), "white"); x = 0; ink = ImageDraw.Draw(row)
        for p, title in zip(three, (f"{name.upper()}  chosen picture", "arm now", "its outlines on the picture")): row.paste(p, (x, 34)); ink.text((x+4, 2), title, fill=(20, 30, 90), font=guide.g.font(12)); x += p.width+10
        rows.append(row); row.save(Path(out).with_name(Path(out).stem+f"-{name}.jpg"), quality=88); print("drawn", name, flush=True)
    lines = [rows[i:i+2] for i in range(0, len(rows), 2)]; sheet = Image.new("RGB", (max(sum(r.width+20 for r in l) for l in lines), len(lines)*(high+54)), "white")
    for y, l in enumerate(lines):
        x = 0
        for r in l: sheet.paste(r, (x, y*(high+54))); x += r.width+20
    sheet.save(out, quality=86); print(out, sheet.size)


if __name__ == "__main__":
    main(*sys.argv[1:])
