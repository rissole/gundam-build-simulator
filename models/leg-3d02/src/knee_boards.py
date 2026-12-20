"""Boards from the square-pixel Cycles rig. Preserve all source aspect ratios."""

import json
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

root = Path(__file__).resolve().parents[1]
out = root / "output/knee" / ("round-" + sys.argv[1])
thigh = root / "output/detail/round-8"
ref = root.parent / "reference"
views = json.loads((ref / "views.json").read_text())["views"]
navy, blue, pale = "#14263A", "#25577B", "#D4E5ED"
fonts = Path("/System/Library/Fonts/Supplemental")


def label(im, x, y, text, size, colour=blue, bold=True, anchor="mm"):
    font = ImageFont.truetype(
        str(fonts / ("Arial Bold.ttf" if bold else "Arial.ttf")), size
    )
    ImageDraw.Draw(im).text((x, y), text, font=font, fill=colour, anchor=anchor)


def page(w, h, title, subtitle):
    canvas = Image.new("RGB", (w, h), "white")
    ImageDraw.Draw(canvas).rectangle((0, 0, w, 100), fill=navy)
    label(canvas, 34, 51, title, 38, "white", anchor="lm")
    label(canvas, w - 34, 51, subtitle, 25, pale, False, "rm")
    return canvas


def study(name, folder=out):
    pic = Image.open(folder / (name + ".png")).convert("RGBA")
    base = Image.new("RGB", pic.size, "#F4F6F7")
    base.paste(pic, mask=pic.getchannel("A"))
    return base


def art(key):
    v = views[key]
    sx, sy = v["px_per_m"]
    cx = v["centre_x_px"]
    if key == "robot_front":
        cx += 1.1 * sx
    if key == "robot_back":
        cx -= 1.1 * sx
    # For visual comparisons centre the drawing's own hinge at the same
    # height as Z5.10 in the 400 px/m camera. The scored masks stay fixed.
    cy = v["rows_px_m"]["knee"][0]
    src = Image.open(root.parents[1] / v["sheet"])
    step = sy / 400
    return src.transform(
        (1152, 1080),
        Image.Transform.AFFINE,
        (step, 0, cx - 576 * step, 0, step, cy - 628 * step),
        resample=Image.Resampling.BICUBIC,
        fillcolor="white",
    )


def scale(pic, x, y, ppm, mm=500):
    draw = ImageDraw.Draw(pic)
    w = round(ppm * mm / 1000)
    draw.rectangle((x - 10, y - 20, x + w + 124, y + 20), fill="white")
    draw.line((x, y, x + w, y), fill=navy, width=6)
    for t in [x, x + w]:
        draw.line((t, y - 9, t, y + 9), fill=navy, width=4)
    label(pic, x + w + 14, y, f"{mm} mm", 22, navy, True, "lm")


def save(pic, name, folder=out):
    if name.endswith("-comparison") and name != "exploded-comparison":
        scale(pic, 1225, 1234, 400)
    if name == "exploded-comparison":
        scale(pic, 1980, 915, 968 / 2.29 * 2160 / 3030)
    if name == "comparison":
        scale(pic, 810, 2240, 400 * 704 / 1152)
    if name == "mounts":
        scale(pic, 65, 1215, 1080 / 1.28, 200)
        scale(pic, 1610, 1215, 1080 / 1.17, 200)
    if name == "travel":
        scale(pic, 65, 1095, 952 / 2.86)

    pic.save(folder / (name + ".jpg"), quality=94, subsampling=0)


def compare():
    all_views = page(
        2220,
        2390,
        "Left knee    /    %02d" % int(sys.argv[1]),
        "LG-01-3D-02    /    Neutral",
    )
    names = [
        "LG-01   /   As drawn",
        "Model   /   True proportions",
        "Turnaround   /   Left leg",
    ]
    for j, name in enumerate(names):
        label(all_views, 435 + 710 * j, 145, name, 28)
    for i, view in enumerate(["front", "side", "back"]):
        pic = page(
            3520,
            1340,
            "Left knee    /    " + view.capitalize(),
            "LG-01-3D-02    /    400 px per vertical metre",
        )
        label(all_views, 16, 517 + 703 * i, view.upper(), 18, anchor="lm")
        model = study(view)
        assert model.size == (1152, 1080)
        for j, src in enumerate([art("leg_" + view), model, art("robot_" + view)]):
            x = 16 + j * 1168
            label(pic, x + 576, 149, names[j], 32)
            pic.paste(src, (x, 192))
            all_views.paste(
                src.resize((704, 660), Image.Resampling.LANCZOS),
                (83 + j * 710, 187 + i * 703),
            )
        label(
            pic,
            1760,
            1306,
            "Hinges aligned for viewing only. Both drawings keep their original aspect ratios. The outline reports use fixed world coordinates.",
            25,
            bold=False,
        )
        save(pic, view + "-comparison")
    label(
        all_views,
        1110,
        2329,
        "Hinges aligned for viewing. Art retains its drawn proportions. The model uses square pixels throughout.",
        26,
        bold=False,
    )
    save(all_views, "comparison")


def exploded():
    sheet = Image.open(root.parents[1] / "design/legs/images/lg01-armor-v3.jpg").crop(
        (83, 391, 1105, 606)
    )
    model = study("exploded")
    pic = page(
        4120,
        1000,
        "Left knee    /    Covers and guards",
        "LG-01-3D-02    /    Exploded",
    )
    for cx, src, width, name in [
        (969, sheet, 1904, "LG-01   /   Armour sheet"),
        (3020, model, 2160, "LG-01-3D-02   /   Shield, guards, covers and joint"),
    ]:
        label(pic, cx, 160, name, 34)
        height = round(src.height * width / src.width)
        pic.paste(
            src.resize((width, height), Image.Resampling.LANCZOS),
            (cx - width // 2, 558 - height // 2),
        )
    label(
        pic,
        3020,
        946,
        "Exploded display    /    LG-300, LG-320-L, LG-325-L and both LG-330 covers",
        27,
        bold=False,
    )
    save(pic, "exploded-comparison")
    pic = page(
        2958,
        1280,
        "LG-320-L    /    Outer guard",
        "430 mm withdrawal    /    34 mm screw release",
    )
    for x, key, name in [
        (24, "mount", "Fork sockets and seated cover"),
        (1584, "release", "Locating tabs and retained screws"),
    ]:
        src = study(key)
        pic.paste(src, (x, 171))
        label(pic, x + src.width // 2, 136, name, 28)
    save(pic, "mounts")


def travel():
    pic = page(
        2630,
        1210,
        "Knee flex    /    Provisional range",
        "LG-01-3D-02    /    Drive cartridges and mounts removed",
    )
    for i, angle in enumerate((0, 60, 120)):
        x = 20 + i * 870
        label(pic, x + 425, 145, f"{angle}°", 34)
        pic.paste(study(f"travel-{angle}"), (x, 188))
    label(
        pic,
        1315,
        1174,
        "The shield follows the upper shin. Both guards stay on the fork.",
        26,
        bold=False,
    )
    save(pic, "travel")


def strips():
    # Matched 3.16 m fields. Round 7 is the preserved, flattened original.
    for key, title, box in [
        ("returns", "Rear seams", (754, 45, 1140, 1385)),
        ("wedge", "Lower return", (619, 858, 1147, 1361)),
    ]:
        w, h = box[2] - box[0], box[3] - box[1]
        pic = page(
            4 * w + 112,
            h + 205,
            "Left thigh    /    " + title,
            "Round 7    /    Round 8",
        )
        for i, view in enumerate(["outer", "inner"]):
            for j, n in enumerate((7, 8)):
                src = study(view, root / f"output/detail/round-{n}")
                assert src.size == (1200, 1500)
                x = 16 + 2 * i * (w + 28) + j * (w + 12)
                cut = box if i == 0 else (1200 - box[2], box[1], 1200 - box[0], box[3])
                pic.paste(src.crop(cut), (x, 173))
                label(
                    pic,
                    x + w // 2,
                    137,
                    view.capitalize() + "   /   " + ("Before" if j == 0 else "After"),
                    26,
                )
        save(pic, "fix-" + key, thigh)


if __name__ == "__main__":
    compare()
    exploded()
    travel()
    if int(sys.argv[1]) == 3:
        strips()
