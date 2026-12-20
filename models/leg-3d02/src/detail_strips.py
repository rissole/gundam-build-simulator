"""Pass the round and the directory of matched extra captures from the prior scene.

Rounds 5–6 use round 4 outer/grip. Round 7 uses round 6 inner/stays.
"""
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

root = Path(__file__).resolve().parents[1] / "output/detail"
number = int(sys.argv[1])
assert 5 <= number <= 7
out = root / f"round-{number}"
before = Path(sys.argv[2])
baseline = 6 if number == 7 else 4
extra = ("inner", "stays") if baseline == 6 else ("outer", "grip")
fonts = Path("/System/Library/Fonts/Supplemental")
font = ImageFont.truetype(str(fonts / "Arial Bold.ttf"), 28)
small = ImageFont.truetype(str(fonts / "Arial.ttf"), 22)


def view(old, name, bounds):
    source = root / f"round-{baseline}" if old else out
    if old and name in extra:
        source = before
    with Image.open(source / (name + ".png")) as image:
        tile = image.crop(bounds).convert("RGBA")
    base = Image.new("RGB", tile.size, "#F4F6F7")
    base.paste(tile, mask=tile.getchannel("A"))
    return base


def strip(key, caption, *crops):
    panels = []
    for old in (True, False):
        tiles = [view(old, *shot) for shot in crops]
        height = min(im.height for im in tiles)
        tiles = [im.resize((round(im.width * height / im.height), height),
                           Image.Resampling.LANCZOS) for im in tiles]
        width = sum(im.width + 6 for im in tiles) - 6
        panel = Image.new("RGB", (width, height), "white")
        x = 0
        for tile in tiles:
            panel.paste(tile, (x, 0))
            x += tile.width + 6
        panels.append(panel)
    page = Image.new("RGB", (width * 2 + 12, height + 90), "#14263A")
    draw = ImageDraw.Draw(page)
    draw.text((20, 8), caption, fill="white", font=font)
    for x, panel, label in zip((0, width + 12), panels, (f"Before    /    {baseline}", f"After    /    {number}")):
        draw.text((x + 20, 51), label, fill="#D4E5ED", font=small)
        page.paste(panel, (x, 90))
    page.save(out / f"fix-{key}.jpg", quality=94, subsampling=0)


if number == 7:
    strip("1-returns", "01    /    Rear laps     ·     Outer and inner profiles",
          ("outer", (780, 35, 1130, 1320)), ("inner", (70, 35, 420, 1320)))
    strip("2-shoulders", "02    /    Brow and shoulder planes",
          ("front", (1080, 530, 1800, 900)), ("outer", (70, 45, 1130, 675)))
    strip("3-strips", "03    /    LG-200     ·     Strip edges and upper face",
          ("front", (1100, 550, 1780, 1190)), ("hero", (345, 400, 1010, 1210)))
    strip("4-corner", "04    /    LG-210-L     ·     Corner shoe and service field",
          ("service", (42, 40, 1030, 1385)))
    strip("5-inset", "05    /    LG-215-L     ·     Inner cheek",
          ("inner", (140, 150, 720, 1200)))
    strip("6-ledges", "06    /    LG-220-L and LG-225-L     ·     Slot ledges and tip marks",
          ("back", (1130, 647, 1740, 1335)))
    strip("7-stays", "07    /    Side and rear stays     ·     Plates removed",
          ("stays", (0, 50, 1200, 1380)))
else:
    front = ("front", (1060, 540, 1820, 1410))
    back = ("back", (1060, 540, 1820, 1410))
    inner = ("side", (1080, 540, 1800, 1410))
    outer = ("outer", (70, 36, 1130, 1460))
    strip("1-ochre", "01    /    Ochre placement", front, outer, back)
    strip("2-faces", "02    /    Shield and edge planes", front,
          ("hero", (395, 500, 1270, 1600)))
    strip("3-joints", "03    /    Front wrap joints", outer, inner)
    strip("4-covers", "04    /    Channel, steps and tips", back)
    strip("5-rail", "05    /    Grip and seats", ("service", (0, 450, 1040, 1450)),
          ("grip", (225, 204, 975, 1296)))
    strip("6-inner", "06    /    Inner cheek", inner)
    strip("7-wells", "07    /    Perimeter wells", ("exploded", (2020, 302, 4000, 825)))
