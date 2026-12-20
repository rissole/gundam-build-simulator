"""Build comparison sheets from the two matched orthographic rigs."""

import sys
from pathlib import Path

from PIL import Image, ImageDraw

from knee_boards import label, page, scale, study

root = Path(__file__).resolve().parents[1]
n = int(sys.argv[1])
k = root / f"output/knee/round-{n}"
d = root / f"output/detail/round-{n + 5}"
k0 = root / "output/knee/round-3"
d0 = root / "output/detail/round-8"


def panel(file, title, sub, entries, cols, width, height):
    rows = (len(entries) + cols - 1) // cols
    canvas = page((width + 22) * cols + 22, (height + 120) * rows + 137, title, sub)
    for j, (folder, shot, caption, ppm, crop, mm) in enumerate(entries):
        x = 22 + (width + 22) * (j % cols)
        y = 172 + (height + 120) * (j // cols)
        src = study(shot, folder)
        if crop:
            src = src.crop(crop)
        factor = min(width / src.width, height / src.height)
        tile = src.resize(
            (round(src.width * factor), round(src.height * factor)),
            Image.Resampling.LANCZOS,
        )
        ImageDraw.Draw(canvas).rectangle((x, y, x + width, y + height), fill="#F4F6F7")
        canvas.paste(
            tile, (x + (width - tile.width) // 2, y + (height - tile.height) // 2)
        )
        label(canvas, x + width // 2, y - 31, caption, 26)
        scale(canvas, x + 12, y + height + 25, ppm * factor, mm)
    canvas.save(file, quality=94, subsampling=0)


if __name__ == "__main__":
    entries = []
    for old in [True, False]:
        for shot, title in [
            ("front", "Front"),
            ("side", "Side"),
            ("rake", "Rear three-quarter"),
        ]:
            folder = (
                k
                if not old
                else (k0 if shot != "rake" else root / "output/knee/round-4/before")
            )
            entries.append(
                (
                    folder,
                    shot,
                    f"Round {3 if old else n}    /    {title}",
                    400,
                    (125, 123, 1027, 982),
                    500,
                )
            )
    panel(
        k / "guards.jpg",
        "LG-320-L    /    LG-325-L",
        "Bearing guards    ·    Matched views",
        entries,
        3,
        786,
        744,
    )
    panel(
        k / "reserve.jpg",
        "Knee cylinder reserve",
        "Cyan    /    660 × 650 × 2300 mm    ·    R260 relief",
        [
            (k, "reserve-back", "Rear    /    Drives removed", 400, None, 500),
            (k, "reserve-outer", "Outer    /    Guard and cover off", 400, None, 500),
        ],
        2,
        1020,
        1062,
    )
    panel(
        k / "interfaces.jpg",
        "Fork    /    LG-110-L",
        "LG-155 stop and transport pad",
        [
            (k, "stop", "S16    /    Stop and contact land", 1040 / 0.62, None, 100),
            (
                k,
                "pad",
                "Holder    /    Outer pad and plate window",
                1050 / 0.87,
                None,
                100,
            ),
        ],
        2,
        1120,
        900,
    )
    panel(
        k / "assembly.jpg",
        "Knee    /    Joint stack",
        "Thigh and shin at full extension",
        [
            (k, "joint", "Assembled    /    LG-300 to LG-330", 540, None, 250),
            (k, "fork", "Bare fork    /    LG-110-L", 1080 / 2.28, None, 250),
            (k, "cap", "Inboard    /    LG-150", 918 / 0.49, None, 100),
            (k, "flex", "Flex    /    120°", 1392 / 3.14, None, 250),
        ],
        2,
        966,
        824,
    )
    for shot in ["rear", "above"]:
        (d / (shot + ".png")).write_bytes((k / (shot + ".png")).read_bytes())
    for key, title, box in [
        ("break", "Rear cover facet break", (831, 339, 1130, 664)),
        ("returns", "Lower folds and ochre corner", (636, 973, 1119, 1370)),
        ("seam", "Cover and cheek overlap", (810, 125, 1117, 1324)),
    ]:
        frames = []
        for view in ("outer", "inner"):
            crop = (
                box
                if view == "outer"
                else (1200 - box[2], box[1], 1200 - box[0], box[3])
            )
            for folder, rev in [(d0, 8), (d, n + 5)]:
                frames.append(
                    (
                        folder,
                        view,
                        f"{view.capitalize()}    /    {rev:02}",
                        1500 / 3.16,
                        crop,
                        200,
                    )
                )
        panel(
            d / f"fix-{key}.jpg",
            title,
            "LG-210 / 215    ·    LG-220 / 225",
            frames,
            4,
            454,
            round(454 * (box[3] - box[1]) / (box[2] - box[0])),
        )
    panel(
        d / "fix-rear.jpg",
        "Rear service channel",
        "Cover returns    /    Left thigh",
        [
            (
                folder,
                "rear",
                f"Rear three-quarter    /    {rev:02}",
                1632 / 3.79,
                None,
                500,
            )
            for folder, rev in [(d0, 8), (d, n + 5)]
        ],
        2,
        1000,
        1183,
    )
    panel(
        d / "fix-crown.jpg",
        "Top returns",
        "Gantry view    /    Hip guards off",
        [
            (folder, "above", f"Looking down    /    {rev:02}", 1392 / 3, None, 500)
            for folder, rev in [(root / "output/knee/round-4/before", 8), (d, n + 5)]
        ],
        2,
        1080,
        1037,
    )
    if (k / "cover.png").exists():
        panel(
            k / "bearing.jpg",
            "LG-330    /    Outer bearing cover",
            "H-12040 and W-12    ·    Four pairs on Ø500 mm",
            [
                (k, "cover", "Seated    /    Outer face", 900 / 0.77, None, 100),
                (k, "bore", "Cover off    /    LG-110-L", 900 / 0.77, None, 100),
            ],
            2,
            1080,
            900,
        )
        panel(
            d / "fix-washer.jpg",
            "W-36    /    Rear cover",
            "Seat 013    ·    Plate hidden",
            [
                (
                    root / "output/knee/round-4/before",
                    "washer",
                    "Round 8    /    5 mm",
                    10000,
                    None,
                    10,
                ),
                (k, "washer", f"Round {n + 5}    /    6 mm", 10000, None, 10),
            ],
            2,
            1080,
            900,
        )
