"""Pair fresh Cycles captures with unchanged LG-01 sheet crops."""

import json
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

root = Path(__file__).resolve().parents[1]
out = root / "output/silhouette"
ref = root.parent / "reference"
views = json.loads((ref / "views.json").read_text())["views"]
score = json.loads((out / "round-1/report.json").read_text())["views"]
navy, blue, pale = "#14263A", "#25577B", "#D4E5ED"
fonts = Path("/System/Library/Fonts/Supplemental")


def label(im, x, y, s, sz, colour=navy, bold=False, anchor="lm"):
    font = ImageFont.truetype(
        str(fonts / ("Arial Bold.ttf" if bold else "Arial.ttf")), sz
    )
    ImageDraw.Draw(im).text((x, y), s, fill=colour, font=font, anchor=anchor)


def capture(name):
    image = Image.open(root / "work" / f"{name}.png").convert("RGBA")
    canvas = Image.new("RGB", image.size, "#F4F6F7")
    canvas.paste(image, mask=image.getchannel("A"))
    return canvas


def board(w, h, title, sub):
    page = Image.new("RGB", (w, h), "white")
    ImageDraw.Draw(page).rectangle((0, 0, w, 104), fill=navy)
    label(page, 35, 53, title, 40, "white", True)
    label(page, w - 35, 53, sub, 26, pale, anchor="rm")
    return page


assembled = []
for name in ["front", "side", "back"]:
    key = "leg_" + name
    data = views[key]
    cx = data["centre_x_px"] - data["crop_px"][0]
    crop = Image.open(ref / "masks" / f"{key}_trace.png").crop(
        (cx - 130, 12, cx + 130, 368)
    )
    model = capture(name)
    assert abs(model.width - 780) <= 1 and abs(model.height - 1068) <= 1
    m = score[key]["roi"]
    p95 = max(m[k]["p95"] for k in ("sheet_to_model_mm", "model_to_sheet_mm"))
    page = board(
        1600,
        1272,
        "Left thigh    /    " + name.capitalize(),
        f"Z 5.90–9.30 m     ·     IoU {m['iou']:.3f}     ·     p95 {p95:.0f} mm",
    )
    for x, img, caption in [
        (12, crop, "LG-01     /     Assembled concept"),
        (808, model, "LG-01-3D-02     /     Silhouette"),
    ]:
        label(page, x + 22, 150, caption, 29, blue, True)
        page.paste(img.resize((780, 1068), Image.Resampling.LANCZOS), (x, 192))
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
    (4.26, "LG-200"),
    (2.13, "LG-210-L"),
    (0.58, "Context"),
    (-1.14, "LG-215-L"),
    (-3.17, "LG-220-L"),
    (-4.65, "LG-225-L"),
]:
    x = 3010 - centre * 2000 / 11.5
    label(page, x, 966, part, 27, blue, True, anchor="mm")
label(page, 36, 966, "LG-01     /     Exploded concept", 28, blue, True)
page.save(out / "exploded.png")
contact = Image.new("RGB", (2400, 1280), "white")
for i, img in enumerate(assembled):
    contact.paste(img.resize((800, 636), Image.Resampling.LANCZOS), (i * 800, 0))
contact.paste(page.resize((2400, 615), Image.Resampling.LANCZOS), (0, 657))
contact.save(out / "comparison.jpg", quality=95, subsampling=0)
