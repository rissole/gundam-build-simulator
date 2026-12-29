"""The arm's kit for the head: solids with holes, fit and way-in checks, parts list, minutes, weights, drawings.

    python3 design/head/parts/NAME.py            checks it and writes NAME.csv
    python3 design/head/parts/NAME.py draw       also draws NAME-apart.jpg and NAME-together.jpg
    python3 design/head/parts/NAME.py only HD-101 HD-111     quick, while you work; never a pass

How to write a file: design/torso/backpack/parts/kit.py (Piece, Page, Sub). This is the arm's kit with HD- numbers and this folder's paths, so there is one kit to mend.
Metres, robot axes: X out to the robot's right (numbers -R at +X), Y forward, Z up from the soles. See README.md.
"""
import os
_HERE = os.path.dirname(os.path.abspath(__file__)); _ARM = os.path.join(_HERE, "..", "..", "arms", "parts", "kit.py")
with open(_ARM, encoding="utf-8") as _g: _text = _g.read()
for _p, _q in (("AR-", "HD-"), ("arm-kit", "head-kit")):
    assert _p in _text, _p; _text = _text.replace(_p, _q)
exec(compile(_text, _ARM, "exec"), globals())

# Long, shared fastener names can run past the 236 px label margin.
# Keep the same callout anchor and fit the lettering to that margin.
class Panel(Panel):
    def name(self, at, x, y, name, anchor="la"):
        from PIL import ImageFont
        k = self.G.SS
        width = ImageFont.truetype(FACE, 18*k, index=1).getlength(name) / k
        if width <= 224:
            return super().name(at, x, y, name, anchor)
        super().name(at, x, y, "", anchor)
        self.say(x, y, name, int(18*224/width), anchor=anchor, bold=True)
