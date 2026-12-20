"""Pair fresh Cycles captures with both sheets as drawn, matching vertical scale."""

import json
import os
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

root = Path(__file__).resolve().parents[1]
out = root / "output/detail" / ("round-" + sys.argv[1])
out.mkdir(exist_ok=True, parents=True)
ref = root.parent / "reference"
views = json.loads((ref / "views.json").read_text())["views"]
navy, blue, pale = "#14263A", "#25577B", "#D4E5ED"
fonts = Path("/System/Library/Fonts/Supplemental")


def label(im, x, y, s, sz, colour=navy, bold=False, anchor="lm"):
    font = ImageFont.truetype(
        str(fonts / ("Arial Bold.ttf" if bold else "Arial.ttf")), sz
    )
    ImageDraw.Draw(im).text((x, y), s, fill=colour, font=font, anchor=anchor)


def capture(name):
    folder = root / os.environ.get("CAPTURE_DIR", "work/detail")
    image = Image.open(folder / f"{name}.png").convert("RGBA")
    canvas = Image.new("RGB", image.size, "#F4F6F7")
    canvas.paste(image, mask=image.getchannel("A"))
    return canvas


def board(w, h, title, sub):
    page = Image.new("RGB", (w, h), "white")
    ImageDraw.Draw(page).rectangle((0, 0, w, 104), fill=navy)
    label(page, 35, 53, title, 40, "white", True)
    label(page, w - 35, 53, sub, 26, pale, anchor="rm")
    return page


def sheet_crop(key):
    v = views[key]
    sx, sy = v["px_per_m"]
    cx = v["centre_x_px"] - v["crop_px"][0]
    if key == "robot_front":
        cx += 1.10 * sx
    if key == "robot_back":
        cx -= 1.10 * sx
    # Show the same Z interval as the square-pixel camera. Preserve
    # the drawing's horizontal distortion, with no fitting to the mesh.
    cy = v["zero_row_px"] - v["crop_px"][1] - 7.60 * sy
    source = Image.open(ref / "masks" / f"{key}_trace.png")
    step = sy / 288
    return source.transform(
        (948, 1296),
        Image.Transform.AFFINE,
        (step, 0, cx - 474 * step, 0, step, cy - 648 * step),
        resample=Image.Resampling.BICUBIC,
        fillcolor="white",
    )


def scale(pic, x, y, ppm, mm=500):
    draw = ImageDraw.Draw(pic)
    w = round(ppm * mm / 1000)
    draw.rectangle((x - 10, y - 22, x + w + 147, y + 22), fill="white")
    draw.line((x, y, x + w, y), fill=navy, width=6)
    for t in [x, x + w]:
        draw.line((t, y - 10, t, y + 10), fill=navy, width=4)
    label(pic, x + w + 12, y, f"{mm} mm", 26, navy, True)


assembled = []
for name in ["front", "side", "back"]:
    model = capture(name)
    assert model.size == (864, 1296)
    page = board(
        2880,
        1500,
        "Left thigh    /    " + name.capitalize(),
        "LG-01-3D-02    ·    Stage 2     /     Z 5.35–9.85 m",
    )
    for x, img, caption in [
        (490, sheet_crop("leg_" + name), "LG-01    /    As drawn"),
        (1440, model, "Model    /    True proportions"),
        (2390, sheet_crop("robot_" + name), "Turnaround    /    Left leg"),
    ]:
        label(page, x, 150, caption, 34, blue, True, anchor="mm")
        page.paste(img, (x - img.width // 2, 192))
    scale(page, 1040, 1435, 288)
    page.save(out / f"{name}.png")
    assembled.append(page)

sheet = Image.open(root.parents[1] / "design/legs/images/lg01-armor-v3.jpg").crop(
    (17, 18, 1437, 475)
)
exploded = capture("exploded")
page = board(
    4020,
    1030,
    "Left thigh    /    Exploded",
    "LG-01-3D-02     /     Five removable plates",
)
page.paste(sheet.resize((1960, 631), Image.Resampling.LANCZOS), (20, 206))
page.paste(exploded.resize((2000, 800), Image.Resampling.LANCZOS), (2010, 118))
for centre, part in [
    (4.64, "LG-200"),
    (2.32, "LG-210-L"),
    (0.58, "Context"),
    (-1.21, "LG-215-L"),
    (-3.33, "LG-220-L"),
    (-5.04, "LG-225-L"),
]:
    x = 3010 - centre * 2000 / 12.5
    label(page, x, 966, part, 27, blue, True, anchor="mm")
label(page, 36, 966, "LG-01     /     Exploded concept", 28, blue, True)
scale(page, 2070, 863, 160, 1000)
page.save(out / "exploded.png")
contact = Image.new("RGB", (2880, 1260), "white")
for i, img in enumerate(assembled):
    contact.paste(img.resize((960, 500), Image.Resampling.LANCZOS), (i * 960, 0))
contact.paste(page.resize((2880, 738), Image.Resampling.LANCZOS), (0, 518))
contact.save(out / "comparison.jpg", quality=95, subsampling=0)

page = board(
    3180,
    1020,
    "LG-220-L    /    Outer cover",
    "360 mm aft    ·    M36 screws retracted 59 mm",
)
for i, (shot, label_text) in enumerate(
    [
        ("socket", "Bracket    /    Socket & seats"),
        ("release", "Cover    /    Tab & bosses"),
        ("face", "Outside    /    Captive pair"),
    ]
):
    im = capture(shot)
    im.save(out / (shot + ".png"))
    page.paste(im.resize((1032, 688), Image.Resampling.LANCZOS), (29 + 1045 * i, 157))
    label(page, 545 + 1045 * i, 912, label_text, 36, blue, True, anchor="mm")
    scale(page, 60 + 1045 * i, 804, 1032 / [1.18, 0.85, 0.664][i], 100)
page.save(out / "mounts.jpg", quality=95, subsampling=0)
capture("hero").save(out / "hero.png")

details = ["service", "outer", "grip"]
if int(sys.argv[1]) >= 7:
    details.extend(["inner", "stays"])
for name in details:
    capture(name).save(out / (name + ".png"))
