"""Sets the kit's real words in the real font files: guides/lettering.png.

Run with python3 from the repository root; needs ImageMagick (`magick`).
A painter copies the words and layout from it; it is also the honest sample of each typeface.
"""
import subprocess
from pathlib import Path

HERE = Path(__file__).resolve().parent
PARTS = HERE.parents[2] / "game/workshop/assets/part-images"
FONT = {k: str(HERE.parents[2] / "game/workshop/assets/fonts" / (v + ".ttf")) for k, v in dict(stencil="SairaStencilOne-Regular", sign="SairaCondensed-SemiBold",
        plain="SairaCondensed-Medium", screen="B612-Regular", strong="B612-Bold").items()}
SLATE, DEEP, INK, CARD, YELLOW, OCHRE, RUBBER = "#58666B", "#39464B", "#1F2A2F", "#EFEBE0", "#F6AD22", "#BB893B", "#31363E"
cmd = ["magick", "-size", "1600x900", "xc:#C9CBC9"]


def rect(x, y, w, h, fill, r=0):
    global cmd
    cmd += ["-fill", fill, "-draw", ("roundrectangle %g,%g %g,%g %g,%g" % (x, y, x + w, y + h, r, r)) if r else "rectangle %g,%g %g,%g" % (x, y, x + w, y + h)]


def text(x, y, words, font, size, fill, gravity="NorthWest"):
    global cmd
    cmd += ["-font", FONT[font], "-pointsize", str(size), "-fill", fill, "-gravity", gravity, "-annotate", "+%g+%g" % (x, y), words]


def screw(x, y, r=7):
    global cmd
    cmd += ["-fill", "#A9AEB0", "-draw", "circle %g,%g %g,%g" % (x, y, x + r, y), "-fill", "#5A6164", "-draw", "rectangle %g,%g %g,%g" % (x - r + 2, y - 1, x + r - 2, y + 1)]


def picture(name, x, y, size):
    global cmd
    cmd += ["(", str(PARTS / name), "-resize", "%dx%d" % (size, size), ")", "-gravity", "NorthWest", "-geometry", "+%d+%d" % (x, y), "-composite"]


# 1 A drawer front with its card, and three narrow ones: picture and number, a name only on the wide front.
rect(40, 40, 470, 250, SLATE, 6); rect(80, 66, 390, 132, "#A9AEB0", 4); rect(88, 74, 374, 116, CARD)
picture("fa-104-a.png", 94, 78, 108)
text(212, 78, "FA-104-A", "sign", 60, INK); text(214, 144, "Outer forefoot rail", "plain", 32, INK)
rect(185, 226, 180, 26, RUBBER, 10)
for i, number in enumerate(("PC-503", "PC-504", "PC-505")):
    x = 40 + i * 160
    rect(x, 300, 150, 134, SLATE, 4); rect(x + 14, 312, 122, 62, "#A9AEB0", 3); rect(x + 18, 316, 114, 54, CARD)
    text(x + 27, 324, number, "sign", 38, INK); rect(x + 40, 392, 70, 18, RUBBER, 7)
# 2 The aisle sign, bolted to its frame.
rect(550, 40, 610, 44, SLATE); rect(560, 84, 26, 350, SLATE); rect(1124, 84, 26, 350, SLATE)
rect(610, 76, 490, 176, "#2B373C", 8); rect(616, 82, 478, 164, DEEP, 6)
text(646, 96, "2", "sign", 150, CARD); text(760, 90, "FOOT", "sign", 88, CARD); text(762, 180, "FA · PC", "plain", 48, CARD)
for x in (630, 1080):
    for y in (96, 232): screw(x, y)
# 3 Machine plate.
rect(640, 300, 420, 110, "#A9AEB0", 6); rect(646, 306, 408, 98, DEEP, 4)
text(719, 328, "FOOT CRADLE", "sign", 56, CARD); screw(668, 355); screw(1032, 355)
# 4 Bay stencil on a beam, and the big wall numeral.
rect(1200, 40, 360, 150, SLATE); rect(1200, 40, 360, 12, DEEP); rect(1200, 178, 360, 12, DEEP)
text(1276, 70, "LIMB", "stencil", 88, "#E4E2D8")
rect(1200, 210, 360, 110, "#D8DAD8"); text(1290, 212, "1", "stencil", 104, SLATE); text(1410, 212, "2", "stencil", 104, SLATE)
# 5 Warning stripe.
rect(1200, 340, 360, 94, YELLOW)
for i in range(-1, 6):
    a = 1200 + i * 72
    cmd += ["-fill", "#23282B", "-draw", "polygon %d,434 %d,434 %d,340 %d,340" % tuple(min(1560, max(1200, v)) for v in (a, a + 36, a + 90, a + 54))]
# 6 The game's own lettering: aim prompt and manual step.
rect(0, 470, 1600, 430, "#8F979A")
rect(60, 560, 520, 130, "#263238F2", 6); text(88, 578, "Crane", "strong", 36, "#F2F1EA")
rect(88, 632, 44, 42, CARD, 6); text(100, 638, "E", "strong", 32, INK); text(150, 634, "Teleport to crane", "screen", 30, "#D5DAD9")
rect(700, 510, 840, 340, "#263238F2", 6)
text(736, 530, "OUTER FOREFOOT RAIL", "sign", 34, "#AEB9BB"); text(1290, 530, "STEP 3 OF 18", "sign", 34, "#AEB9BB")
text(736, 580, "Set FA-104-A in the toe jaws", "strong", 42, "#F2F1EA")
rect(736, 664, 4, 100, YELLOW)
text(762, 664, "✓  Open the toe jaws", "screen", 30, "#8E9A9C"); text(762, 716, "→  Set FA-104-A in the toe jaws", "screen", 30, "#F2F1EA")
rect(60, 720, 520, 70, "#263238F2", 6); text(88, 736, "⚠  Open the toe jaws first", "screen", 30, YELLOW)
subprocess.run(cmd + [str(HERE / "guides" / "lettering.png")], check=True)
