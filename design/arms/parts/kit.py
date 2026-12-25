"""The booster's kit for the arm: solids with holes, fit and way-in checks, parts list, minutes, weights, drawings.

    python3 design/arms/parts/NAME.py            checks it and writes NAME.csv
    python3 design/arms/parts/NAME.py draw       also draws NAME-apart.jpg and NAME-together.jpg
    python3 design/arms/parts/NAME.py only AR-101 AR-115     quick, while you work; never a pass

How to write a file: design/torso/backpack/parts/kit.py (Piece, Page, Sub, `around`, `turned` moves); this one is that file with AR- numbers and this folder's paths,
so there is one kit to mend. Metres, in arm axes with the arm hanging straight down: x = e (out), y = f (forward), z = -t. See README.md.
"""
import os, re
_AT = os.path.dirname(os.path.abspath(__file__)); _PACK = os.path.join(_AT, "..", "..", "torso", "backpack", "parts", "kit.py")
with open(_PACK, encoding="utf-8") as _f: _src = _f.read()
for _a, _b in (("BP-", "AR-"), ('os.path.join(HERE, "..", "..", "images")', 'os.path.join(HERE, "..", "..", "torso", "images")'), ("booster-kit", "arm-kit"), ("(H|W|N|D|R|OR|P|G|B)", "(H|C|L|W|N|D|R|OR|P|G|B)")):
    assert _a in _src, _a; _src = _src.replace(_a, _b)
exec(compile(_src, _PACK, "exec"), globals()); HERE = _AT
