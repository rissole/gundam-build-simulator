"""The booster's kit for the arm: solids with holes, fit and way-in checks, parts list, minutes, weights, drawings.

    python3 design/arms/parts/NAME.py            checks it and writes NAME.csv
    python3 design/arms/parts/NAME.py draw       also draws NAME-apart.jpg and NAME-together.jpg
    python3 design/arms/parts/NAME.py only AR-101 AR-115     quick, while you work; never a pass

How to write a file: design/torso/backpack/parts/kit.py (Piece, Page, Sub, `around`, `turned` moves); this one is that file with AR- numbers and this folder's paths,
so there is one kit to mend. Give a piece `kg` once its model is accepted and measured. Metres, in arm axes with the arm hanging straight down: x = e (out), y = f (forward), z = -t. See README.md.
"""
import os, re
_AT = os.path.dirname(os.path.abspath(__file__)); _PACK = os.path.join(_AT, "..", "..", "torso", "backpack", "parts", "kit.py")
with open(_PACK, encoding="utf-8") as _f: _src = _f.read()
for _a, _b in (("BP-", "AR-"), ('os.path.join(HERE, "..", "..", "images")', 'os.path.join(HERE, "..", "..", "torso", "images")'), ("booster-kit", "arm-kit"), ("(H|W|N|D|R|OR|P|G|B)", "(H|C|L|W|N|D|R|OR|P|G|B)")):
    assert _a in _src, _a; _src = _src.replace(_a, _b)
# A -R and a -L number with names of their own: in the list and on the drawing.
for _a, _b in (("[pn, p.name, len(p.placed)", "[pn, called(p, pn), len(p.placed)"),
               ("        for p in ps:\n            if short(p.pn) in done", "        for p in (s for z in ps for s in sided(z)):\n            if short(p.pn) in done"),
               ("if q.piece is p), key=", "if q in p.placed), key=")):
    assert _a in _src, _a; _src = _src.replace(_a, _b)
exec(compile(_src, _PACK, "exec"), globals()); HERE = _AT
SIDES = {}          # "AR-676-R": "Front side truss"; a module adds its own
def called(piece, pn): return SIDES.get(pn, piece.name)
def sided(piece):
    """For the drawing: a piece whose two numbers have their own names, as two, in -R, -L order."""
    if not any(pn in SIDES for pn in names(piece)): return [piece]
    import copy
    out = [copy.copy(piece) for _ in names(piece)]
    for one, pn, q in zip(out, names(piece), piece.placed): one.pn, one.name, one.placed = pn, SIDES[pn], [q]
    return out
_sampled = weight
def weight(piece, tries=600):
    """Kilograms of one of it: `piece.kg` where its accepted model has been measured, else the booster kit's sample of the drawing."""
    return getattr(piece, "kg", 0) or _sampled(piece, tries)
