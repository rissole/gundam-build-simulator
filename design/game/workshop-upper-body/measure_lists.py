"""Measure every part of the chest, the boosters and the leg engine from its own solids.

    python3 design/game/workshop-upper-body/measure_lists.py

Writes list-sizes.json: for each part number the smallest box round one piece in any position (a brace
drawn leaning is no wider than it is), a cable's coil, its weight, and how many each page takes. The
lists themselves stay the CSV files; lists.py reads those and refuses sizes measured from older ones.
Standard library only. Each section has a kit.py of its own, so each is measured in its own process.
"""
import hashlib
import json
import math
import random
import re
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
BOOKS = {"chest": "design/torso/chest/parts", "pack": "design/torso/backpack/parts", "engine": "design/legs/engine"}
DENSITY = (("rubber", 1200), ("felt", 300), ("plastic", 1200), ("foam", 60), ("leather", 900), ("ceramic", 2500), ("alumin", 2700),
           ("titan", 4500), ("composite", 1700), ("copper", 8900), ("brass", 8400), ("bronze", 8700), ("glass", 2500), ("lining", 2000))
SOFT = re.compile(r"(cable|lead|wires|loom|harness|wiring|hose)s?\b", re.I)


def stamp(book):
    """One number for all of a section's lists: it changes when any of them does."""
    h = hashlib.sha256()
    for f in sorted((ROOT / BOOKS[book]).glob("*.csv")):
        h.update(f.name.encode() + f.read_bytes())
    return h.hexdigest()[:16]


def dot(a, b): return a[0]*b[0] + a[1]*b[1] + a[2]*b[2]
def cross(a, b): return (a[1]*b[2]-a[2]*b[1], a[2]*b[0]-a[0]*b[2], a[0]*b[1]-a[1]*b[0])


def unit(v):
    m = math.sqrt(dot(v, v))
    return tuple(a/m for a in v) if m > 1e-9 else None


def smallest_box(polygons):
    """Extents of the smallest box found: every distinct broad face tried flat, turned to its longest edges."""
    points = list({tuple(round(c, 5) for c in p) for f in polygons for p in f})
    frames = [((1, 0, 0), (0, 1, 0), (0, 0, 1))]
    broad = {}
    for f in polygons:
        area = (0, 0, 0)
        for i in range(1, len(f)-1):
            n = cross([f[i][k]-f[0][k] for k in range(3)], [f[i+1][k]-f[0][k] for k in range(3)])
            area = tuple(a+b for a, b in zip(area, n))
        n = unit(area)
        if not n:
            continue
        if n < (0, 0, 0):
            n = tuple(-c for c in n)
        key = next((m for m in broad if abs(dot(m, n)) > .9995), n)
        size, edges = broad.get(key, (0, []))
        broad[key] = size+math.sqrt(dot(area, area)), edges+[(a, b) for a, b in zip(f, f[1:]+f[:1])]
    for n, (_, edges) in sorted(broad.items(), key=lambda e: -e[1][0])[:16]:
        tried = []
        for a, b in sorted(edges, key=lambda e: -math.dist(*e))[:40]:
            e = unit([q-p for p, q in zip(a, b)])
            if e and abs(dot(e, n)) < .02 and all(abs(dot(e, t)) < .9995 and abs(dot(e, t)) > .02 for t in tried) and len(tried) < 5:
                tried.append(e)
                frames.append((e, cross(n, e), n))
    best = None
    for f in frames:
        d = [max(c)-min(c) for c in ([dot(p, a) for p in points] for a in f)]
        if best is None or d[0]*d[1]*d[2] < best[0]*.995:
            best = d[0]*d[1]*d[2], sorted(d, reverse=True)
    return best[1]


def volume(add, cut):
    """Cubic metres: each solid sampled in its own box, finer until enough samples hit a thin or leaning one."""
    total, rnd = 0, random.Random(1)                    # shifted at random inside its cell, or thin shells fall between rows
    for n_, a in enumerate(add):
        span = [max(h-l, 1e-6) for l, h in zip(a.lo, a.hi)]
        box = span[0]*span[1]*span[2]
        for samples in (2000, 16000, 130000):
            pitch = (box/samples)**(1/3)
            n = [min(600, max(6, round(s/pitch))) for s in span]
            hit = inside = 0
            for i in range(n[0]):
                for j in range(n[1]):
                    for k in range(n[2]):
                        p = tuple(l+(c+rnd.random())*s/m for l, c, s, m in zip(a.lo, (i, j, k), span, n))
                        if a.depth(p) > 0:
                            inside += 1
                            hit += not (any(c.depth(p) > 0 for c in cut) or any(o.depth(p) > 0 for o in add[:n_]))
            if inside >= 300:
                break
        total += box*hit/(n[0]*n[1]*n[2])
    return total


def measure(book):
    folder = ROOT / BOOKS[book]
    sys.path.insert(0, str(folder))
    sys.dont_write_bytecode = True
    import kit
    if book == "engine":
        import engine
        subs = {v.name: v for v in vars(engine).values() if isinstance(v, kit.Sub)}
        often = lambda n, s, g: 4                       # four engines a robot
    else:
        import whole
        subs = whole.subs()
        often = (lambda n, s, g: whole.times(n, s, g)) if book == "chest" else (lambda n, s, g: s.units)
    parts, pages = {}, []
    for name, s in subs.items():
        by_id = {g.id: g for g in s.pages}
        if book == "chest":
            rows = kit.needed(s, lambda page: often(name, s, by_id[page]))
        else:
            rows = [(p, len(p.placed)//len(kit.names(p))*often(name, s, None), pn) for p in s.pieces for pn in kit.names(p)]
        for p, count, *pn in rows:
            pn = pn[0] if pn else kit.short(p.pn)
            pages.append(["engine" if book == "engine" else name, p.page, pn, count])
            polygons = [list(f[1]) if f[0] == "soft" else list(f) for a in p.add for f in a.faces]
            box = [round(v*1000, 1) for v in smallest_box(polygons)]
            laid = [round(v*1000) for v in p.size]
            v = volume(p.add, p.cut)
            row = {"box": box, "laid": laid, "kg": round(v*next((d for k, d in DENSITY if k in p.made), 7800), 3)}
            if (p.ready.startswith("Lead") or SOFT.search(p.name) and not re.search("steel|alumin|titan", p.made)) and laid[0] > 200 and not re.search("clip|clamp|guide|box|cover|tray", p.name, re.I):
                d = (3*v/.35)**(1/3)*1000               # a flat coil, a third as thick as wide, 35% cable
                row["coil"] = [round(max(d, 90)), round(max(d, 90)), round(max(d/3, 40))]
            old = parts.setdefault(pn, row)
            for k in ("box", "coil"):
                if k in row:
                    old[k] = [max(a, b) for a, b in zip(old.get(k, row[k]), row[k])]
            old["kg"] = max(old["kg"], row["kg"])
    return {"stamp": stamp(book), "parts": dict(sorted(parts.items())), "pages": pages}


if __name__ == "__main__":
    if "--one" in sys.argv:
        json.dump(measure(sys.argv[-1]), sys.stdout)
    else:                                               # python3 measure_lists.py [chest] [pack] [engine]: only those again
        again = sys.argv[1:] or list(BOOKS)
        out = {} if again == list(BOOKS) else json.loads((HERE / "list-sizes.json").read_text())
        for b in again:
            out[b] = json.loads(subprocess.run([sys.executable, __file__, "--one", b], check=True, capture_output=True, text=True).stdout)
        text = "{\n" + ",\n".join(f' "{b}": {{"stamp": "{d["stamp"]}",\n  "pages": {json.dumps(d["pages"], separators=(",", ":"))},\n  "parts": {{\n'
                                 + ",\n".join(f'   "{k}": {json.dumps(v, separators=(",", ":"))}' for k, v in d["parts"].items()) + "\n  }}" for b, d in out.items()) + "\n}\n"
        (HERE / "list-sizes.json").write_text(text)
        for b, d in out.items():
            print(b, len(d["parts"]), "numbers", sum(p[3] for p in d["pages"]), "pieces", sum("coil" in p for p in d["parts"].values()), "coiled")
