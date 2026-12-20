"""Compare evaluated Blender meshes against the calibrated concept-sheet contours."""

import argparse
import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
WORK = ROOT / "work"
try:
    import numpy as np
    from PIL import Image, ImageDraw, ImageFont
    from scipy import ndimage as ndi
except ImportError:
    local = WORK / "env/bin/python"
    if local.exists() and Path(sys.prefix) != WORK / "env":
        os.execv(local, [str(local), *sys.argv])
    raise

REFERENCE = json.loads((ROOT / "views.json").read_text())
VIEWS = REFERENCE["views"]
RED, CYAN = (229, 40, 62), (0, 202, 231)
ROBOT_FRAME = ("robot", "hip", "hipturn")


def robot_frame(key):
    return key.split("_")[0] in ROBOT_FRAME


def edge(mask):
    return mask ^ ndi.binary_erosion(mask)


def distance(a, b, sampling):
    if not a.any() or not b.any():
        return None
    d = ndi.distance_transform_edt(~b, sampling=sampling)[a]
    return {
        "mean": round(float(d.mean()), 2),
        "p95": round(float(np.percentile(d, 95)), 2),
        "max": round(float(d.max()), 2),
    }


def metrics(sheet, model, region, sx, sy):
    # Take boundaries before restricting samples, so a band has no artificial caps.
    a, b = edge(sheet) & region, edge(model) & region
    union = np.count_nonzero((sheet | model) & region)
    overlap = np.count_nonzero(sheet & model & region)
    sampling = (1000 / sy, 1000 / sx)
    return {
        "iou": round(float(overlap / union), 6) if union else None,
        "intersection_px": int(overlap),
        "union_px": int(union),
        "sheet_to_model_mm": distance(a, b, sampling),
        "model_to_sheet_mm": distance(b, a, sampling),
    }


def envelopes(key, z):
    side = key.endswith("side")
    if key == "foot_top":
        return {"foot": 1460} if -0.90 <= z <= 2.46 else {}
    values = {}
    if 0 <= z <= 1.6:
        values["foot"] = 3360 if side else 1460
    if key.startswith("foot"):
        return values
    if 1.65 <= z <= 4.6:
        values["calf"] = 2400 if side else 2000
    if 5.75 <= z <= 8.23:
        values["thigh"] = 2000 if side else 2150
    if key.split("_")[0] in ("hip", "hipturn"):
        # Hip spec envelopes: guards hang to 7.85, outer plates |X| 2.20, thighs
        # 2.15 wide with 0.20 between them. Side depth runs from rear skirt to guard hem.
        for name, lo, hi, width, depth in [
            ("thighs_pair", 7.85, 9.0, 4500, 2000),
            ("hip_armour", 7.85, 10.45, 3600, 2080),
            ("outer_plates", 9.0, 10.35, 4400, 1000),
            ("waist_bands", 10.4, 11.25, 2200, 1600),
        ]:
            if lo <= z <= hi:
                values[name] = depth if side else width
    if key.startswith("robot"):
        for name, lo, hi, width, depth in [
            ("fixed_hip", 8.7, 10.25, 3600, 1800),
            ("waist", 10.25, 11.3, 2200, 1600),
            ("chest", 13.1, 15.35, 4800, 2850),
            ("pauldrons", 13.30, 15.5, 7240, 1900),
            ("backpack", 11.30, 14.10, 2400, 1000),
            ("helmet", 15.4, 17.4, 2000, 1800),
            ("crest", 17.4, 18, 2600, None),
        ]:
            if lo <= z <= hi and (width if not side else depth):
                values[name] = depth if side else width
    return values


def bands(key, sheet, model, coord, scale, limits):
    # In plan, rows after transposition are Y stations and the width is across X.
    lo, hi = limits

    def span(mask, sel):
        line = mask[sel]
        occupied = line.any(axis=1)
        if not occupied.any():
            return 0
        counts = line.shape[1] - line.argmax(axis=1) - line[:, ::-1].argmax(axis=1)
        return round(float(counts[occupied].max() * 1000 / scale), 1)

    rows = []
    for i in range(int(np.floor(lo * 4)), int(np.ceil(hi * 4))):
        a, b = max(lo, i / 4), min(hi, (i + 1) / 4)
        sel = (coord >= a) & (coord < b)
        if not sel.any():
            continue
        rows.append(
            {
                "interval_m": [a, b],
                "model_mm": span(model, sel),
                "sheet_mm": span(sheet, sel),
                "component_envelopes_mm": envelopes(key, (a + b) / 2),
            }
        )
    return rows


def overlay(key, pad, sheet, model, roi, excluded, path):
    base = Image.open(ROOT / "masks" / f"{key}_trace.png").convert("RGB")
    h, w = sheet.shape
    canvas = Image.new("RGB", (w, h), "white")
    canvas.paste(base, (pad, pad))
    rgb = np.asarray(canvas).astype(float) * 0.56 + np.array([120, 140, 158]) * 0.44
    rgb[~roi] = rgb[~roi] * 0.24 + 185
    y, x = np.ogrid[:h, :w]
    rgb[excluded & ((x + y) % 11 < 2)] *= 0.74
    a, b = edge(sheet), edge(model)
    rgb[ndi.binary_dilation(a) & roi] = RED
    rgb[ndi.binary_dilation(b) & ~a & roi] = CYAN
    rgb[b & roi] = CYAN
    result = Image.fromarray(rgb.astype("uint8"))
    result.save(path / f"{key}_overlay.png")
    visible = np.where(roi.any(axis=1))[0]
    columns = np.where(roi.any(axis=0))[0]
    return result.crop((
        max(0, columns.min() - 5), max(0, visible.min() - 5),
        min(w, columns.max() + 6), min(h, visible.max() + 6),
    ))


def compare(key, folder, pad, z, path, left_leg=False, perturb_x=1.0):
    view = VIEWS[key]
    sx, sy = view["px_per_m"]
    sheet = np.pad(np.asarray(Image.open(ROOT / "masks" / f"{key}.png"), bool), pad)
    if perturb_x != 1:
        # Control copy: the sheet stretched across its own origin column.
        c = view["centre_x_px"] - view["crop_px"][0] + pad
        cols = np.floor(c + (np.arange(sheet.shape[1]) + 0.5 - c) / perturb_x).astype(int)
        inside = (cols >= 0) & (cols < sheet.shape[1])
        model = np.zeros_like(sheet)
        model[:, inside] = sheet[:, cols[inside]]
    elif folder:
        alpha = Image.open(folder / f"{key}.png").getchannel("A")
        model = ndi.binary_fill_holes(np.asarray(alpha) >= 128)
        if model.shape != sheet.shape or any(
            line.any() for line in (model[0], model[-1], model[:, 0], model[:, -1])
        ):
            raise ValueError(f"{key} wrong raster or clipped model")
    else:
        model = sheet.copy()
    left, top, *_ = view["crop_px"]
    height, width = sheet.shape
    rows = (view["zero_row_px"] - top + pad - np.arange(height) - 0.5) / sy
    roi = np.ones_like(sheet)
    if z:
        roi &= ((rows >= z[0]) & (rows < z[1]))[:, None]
    if left_leg and key != "robot_side":
        # Fixed half of the leg region. Exclude the opposite leg and
        # outlying fists without cutting new edges into either silhouette.
        u = (np.arange(width) + 0.5 + left - pad - view["centre_x_px"]) / sx
        x = -u if key == "robot_front" else u
        roi &= ((x >= -2.8) & (x <= 0))[None, :]
    if not roi.any():
        raise ValueError(f"{key} range outside raster")
    excluded = np.zeros_like(sheet)
    for mode, low, high, _ in view["zones"]:
        if mode == "exclude":
            excluded |= ((rows >= low) & (rows < high))[:, None]
    result = {
        "padding_px": pad,
        "calibration_error": view["error"],
        "zones": view["zones"],
        "roi": metrics(sheet, model, roi, sx, sy),
    }
    if (excluded & roi).any():
        result["without_exclusions"] = metrics(sheet, model, roi & ~excluded, sx, sy)
    plan = key == "foot_top"
    if plan:
        axis = (np.arange(width) + 0.5 + left - pad - view["centre_x_px"]) / sx
        first, second, scale = sheet.T, model.T, sy
    else:
        axis, first, second, scale = rows, sheet, model, sx
    if left_leg:
        first, second = first & roi, second & roi
    occupied = axis[(first | second).any(axis=1)]
    limits = z or [
        float(np.floor(occupied.min() * 4) / 4),
        float(np.ceil((occupied.max() + 1e-8) * 4) / 4),
    ]
    result["band_axis"] = "Y" if plan else "Z"
    result["span_axis"] = "Y" if key.endswith("side") else "X"
    result["bands"] = bands(key, first, second, axis, scale, limits)
    return result, overlay(key, pad, sheet, model, roi, excluded, path)


def summary(report, images, path):
    cols = min(len(images), 4 if len(images) <= 4 else 5)
    rows = (len(images) + cols - 1) // cols
    width = max(1050, cols * 448 + 64)
    card = (width - 64) // cols
    canvas = Image.new("RGB", (width, 162 + rows * 794), "#162433")
    draw = ImageDraw.Draw(canvas)

    def label(x, y, s, size=20, colour="#edf2f7", bold=False):
        try:
            font = ImageFont.truetype(
                "/System/Library/Fonts/Supplemental/Arial" + (" Bold" if bold else "") + ".ttf", size
            )
        except OSError:
            font = ImageFont.load_default(size=size)
        draw.text((x, y), s, fill=colour, font=font)

    region = (
        "Full projection" if not report["z_m"] else "Z  {:.2f} to {:.2f} m".format(*tuple(report["z_m"]))
    )
    label(38, 24, "Outline check    /    " + report["source"], 33, bold=True)
    label(40, 79, region + "     |     " + str(report["mesh_count"]) + " meshes", 21)
    label(518, 79, "Sheet", 21, "#ff6474", True)
    label(600, 79, "Model", 21, CYAN, True)
    label(690, 79, "Hatching marks exclusions", 21)
    for i, (key, img) in enumerate(images.items()):
        x, y = 32 + i % cols * card, 130 + i // cols * 794
        entry = report["views"][key]
        m = entry["roi"]
        score = "-" if m["iou"] is None else f"{m['iou']:.3f}"
        label(x + 6, y, key.replace("_", " ").title(), 25, bold=True)
        label(x + card - 143, y, "IoU  " + score, 23, CYAN, True)
        draw.rectangle((x + 6, y + 45, x + card - 7, y + 597), fill="#c4ccd4")
        factor = min((card - 14) / img.width, 552 / img.height)
        img = img.resize(
            (round(img.width * factor), round(img.height * factor)), Image.Resampling.LANCZOS
        )
        canvas.paste(img, (x + (card - img.width) // 2, y + 45 + (552 - img.height) // 2))
        for j, (name, d) in enumerate(
            [
                ("Distance (mm)", None),
                ("Sheet to model", m["sheet_to_model_mm"]),
                ("Model to sheet", m["model_to_sheet_mm"]),
            ]
        ):
            yy = y + 616 + j * 32
            label(x + 8, yy, name, 18)
            for k, field in enumerate(("mean", "p95", "max")):
                label(
                    x + card - 239 + 80 * k,
                    yy,
                    field if not j else (str(round(d[field])) if d else "-"),
                    18,
                )
        if "without_exclusions" in entry:
            val = entry["without_exclusions"]["iou"]
            if val is not None:
                label(x + 8, y + 727, f"IoU above placeholder foot    {val:.3f}", 19, "#ffcd87")
    canvas.save(path / "summary.jpg", quality=94, subsampling=0)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    src = p.add_mutually_exclusive_group(required=True)
    src.add_argument("--blend", type=Path)
    src.add_argument("--self-test", action="store_true")
    p.add_argument("--views", nargs="+", choices=VIEWS, required=True)
    p.add_argument("--collection", action="append", default=[])
    p.add_argument("--glob", default="*")
    p.add_argument("--exclude-glob", action="append", default=[])
    height = p.add_mutually_exclusive_group()
    height.add_argument("--band", choices=REFERENCE["bands_z_m"])
    height.add_argument("--z", nargs=2, type=float, metavar=("LOW", "HIGH"))
    p.add_argument("--left-leg", action="store_true",
                   help="Place leg-local meshes at robot X -1.10 and score the left leg region")
    p.add_argument("--perturb-x", type=float, default=1.0,
                   help="With --self-test, stretch the sheet copy across its origin by this factor")
    p.add_argument("--out", type=Path, required=True)
    p.add_argument("--blender", default="/opt/homebrew/bin/blender")
    args = p.parse_args()
    if args.band:
        args.z = REFERENCE["bands_z_m"][args.band]
    if args.z and ("foot_top" in args.views or not args.z[0] < args.z[1]):
        p.error("Z interval must increase and requires elevation views")
    if args.blend and len({robot_frame(key) for key in args.views}) > 1:
        p.error("Choose either robot or leg-local coordinates")
    if args.left_leg and (not args.blend or not all(k.startswith("robot_") for k in args.views)):
        p.error("--left-leg requires a leg scene and turnaround views")
    if args.perturb_x != 1 and not args.self_test:
        p.error("--perturb-x requires --self-test")
    if args.blend and not args.blend.is_file():
        p.error("Missing .blend")
    out = args.out
    out.mkdir(parents=True, exist_ok=True)
    WORK.mkdir(exist_ok=True)
    job = {
        "views": args.views,
        "collection": args.collection,
        "glob": args.glob,
        "exclude": args.exclude_glob,
        "offset_x_m": -1.10 if args.left_leg else 0.0,
    }
    with tempfile.TemporaryDirectory(dir=WORK) as tmp:
        folder = Path(tmp)
        info = {"mesh_count": 0, "padding": {k: 8 if args.perturb_x == 1 else 64 for k in args.views}}
        if args.blend:
            (folder / "job.json").write_text(json.dumps(job))
            subprocess.run(
                [
                    args.blender,
                    "--background",
                    str(args.blend),
                    "--python-exit-code",
                    "1",
                    "--python",
                    str(ROOT / "src/render_masks.py"),
                    "--",
                    tmp,
                ],
                check=True,
            )
            info = json.loads((folder / "render.json").read_text())
        report = {
            "source": args.blend.name if args.blend else (
                "Sheet identity test" if args.perturb_x == 1 else f"Sheet copy stretched {args.perturb_x:g}x in X"
            ),
            "mesh_count": info["mesh_count"],
            "collection": args.collection,
            "glob": args.glob,
            "exclude": args.exclude_glob,
            "z_m": args.z,
            "views": {},
        }
        if args.left_leg:
            report["offset_x_m"] = job["offset_x_m"]
            report["front_back_roi_x_m"] = [-2.8, 0.0]
        images = {}
        for key in args.views:
            entry, img = compare(
                key, folder if args.blend else None, info["padding"][key], args.z, out, args.left_leg, args.perturb_x
            )
            report["views"][key] = entry
            images[key] = img
            print(key, entry["roi"])
            if args.self_test and args.perturb_x == 1:
                for name in ("roi", "without_exclusions"):
                    if name in entry:
                        m = entry[name]
                        assert (
                            m["iou"] == 1
                            and m["model_to_sheet_mm"]["max"] == m["sheet_to_model_mm"]["max"] == 0
                        )
                assert all(row["model_mm"] == row["sheet_mm"] for row in entry["bands"])
        (out / "report.json").write_text(json.dumps(report, indent=2, allow_nan=False) + "\n")
        summary(report, images, out)


if __name__ == "__main__":
    main()
