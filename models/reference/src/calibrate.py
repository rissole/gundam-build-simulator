"""Rebuild views.json and inspectable masks from hand-picked sheet landmarks."""

import json
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as ndi

ROOT = Path(__file__).resolve().parents[1]
SHEETS = {
    "leg": "design/legs/images/lg01-assembled-v3.jpg",
    "foot": "design/legs/foot-and-ankle/images/fa02-assembled.jpg",
    "robot": "design/visual-design/turnaround/turnaround-v3.jpg",
    "hip": "design/torso/images/pv01-assembled.jpg",
    "hipturn": "design/visual-design/turnaround/turnaround-v3.jpg",
}
# Camera right, up and sight direction in model coordinates.
AXES = {
    "front": ["-X", "+Z", "-Y"],
    "back": ["+X", "+Z", "+Y"],
    "side": ["+Y", "+Z", "-X"],
    "top": ["+Y", "-X", "-Z"],
}
ZONES = {
    "leg": [
        ["exclude", -2, 1.45, "Placeholder foot and excess ankle height. Compare foot to FA-02."],
        [
            "caution",
            1.45,
            4.6,
            "Calf drawn as broad as thigh. Nozzle spacing varies. Pad near 2.80 unclear.",
        ],
        [
            "caution",
            4.25,
            6.45,
            "Drive must reach shin, not fork. Guard leaders unreliable. Pad near 6.10 unclear.",
        ],
        [
            "caution",
            5.75,
            8.3,
            "Thigh/calf width leaders underspan. Use envelopes. Seams, rails and hatches vary.",
        ],
        ["caution", 7.25, 9.7, "Three hip lug carriers not resolved."],
    ],
    "foot": [
        [
            "caution",
            0,
            0.72,
            "Tall instep, hinge channel and seams vary. Ignore extra ochre, wells and hatch.",
        ],
        ["caution", 0.60, 1.7, "Approximate ankle, guard, drive and flange positions. No guard roof."],
    ],
    "robot": [
        ["caution", 7.2, 11.3, "Hands and hinged guards overlap the hip. Fixed armour excludes both."],
        ["caution", 11.3, 15.5, "Arms, backpack and pauldrons can obscure torso limits."],
    ],
    "hip": [
        ["caution", 7.2, 9.4, "Thighs and guards overlap. Score with both thighs as drawn."],
        ["caution", 9.8, 10.5, "Socket caps blend into lower band."],
        ["caution", 10.35, 11.35, "View scales vary. Band gap shadow exaggerated."],
    ],
    "hipturn": [
        ["caution", 7.2, 9.4, "Thighs and guards overlap. Score with both thighs as drawn."],
        ["caution", 10.35, 11.7, "Waist bands not drawn separately. Abdomen and backpack above."],
    ],
}
HIP_ZONES = {
    "hip_front": ["caution", 10.35, 11.35, "Waist band drawn about 2.7 m wide. Spec 2.20 governs."],
    "hip_side": ["caution", 8.9, 10.5, "HIP 9200 dot on outer cover. Drawn joint disc lies aft. No rear skirt."],
    "hip_back": ["caution", 8.9, 10.5, "Rear centre panel too broad. Use 1.20 centre, 1.02 per side."],
    "hipturn_front": ["caution", 8.9, 10.5, "Caps and hip centres estimated under guards."],
    "hipturn_side": ["caution", 8.9, 11.3, "Forearm and fist cover outer plate. Outline still hip and thigh."],
    "hipturn_back": ["caution", 8.9, 10.5, "Skirt centre drawn broad and pointed. Flat 8.95 hem governs."],
}
VIEWS = {}


def fit(pairs):
    return sum(a * b for a, b in pairs) / sum(a * a for a, b in pairs)


def add(key, crop, u0, v0, sx, sy, levels, spans, notes, points=None, extra=None):
    group, face = key.split("_")
    zones = [list(z) for z in ZONES[group]]
    if key in HIP_ZONES:
        zones.append(list(HIP_ZONES[key]))
    if key == "foot_back":
        zones.append(["caution", 0, 0.8, "Rear resembles front. Compact heel cover governs."])
    if key == "foot_top":
        zones = [
            [
                "caution",
                -0.9,
                2.46,
                "Plan varies from elevations. Hinge, guard, actuator and seam placement schematic.",
            ]
        ]
    # Residuals along each image axis. Width checks are full spans, not radii.
    dx = [(r - l) / sx - m for l, r, m in spans.values()]
    dy = [(v0 - y) / sy - m for y, m in levels.values()]
    for x, y, u, v in (points or {}).values():
        dx.append((x - u0) / sx - u)
        if (y, v) not in levels.values() and [y, v] not in levels.values():
            dy.append((v0 - y) / sy - v)

    def errors(d):
        return {
            "rms_mm": round(1000 * np.mean(np.square(d)) ** 0.5),
            "max_mm": round(1000 * max(map(abs, d))),
        }

    # Two-pixel picking uncertainty floor, including exactly constrained spans.
    def estimate(d, scale):
        return {k: max(n, round(2000 / scale)) for k, n in errors(d).items()}

    VIEWS[key] = {
        "sheet": SHEETS[group],
        "crop_px": crop,
        "right_up_look": AXES[face],
        "centre_x_px": u0,
        "zero_row_px": v0,
        "ground_px": levels["ground"][0] if "ground" in levels else None,
        "px_per_m": [sx, sy],
        "rows_px_m": levels,
        "spans_px_m": spans,
        "points_px_m": points or {},
        "error": {"horizontal": estimate(dx, sx), "vertical": estimate(dy, sy)},
        "notes": notes,
        "zones": zones,
    }
    VIEWS[key].update(extra or {})


for face, crop, mid, rows, thigh, calf, pts in [
    (
        "side",
        [562, 48, 908, 905],
        710,
        [110, 433, 751, 889],
        [606, 809, 2.00],
        [599, 809, 2.40],
        {"hip_dot": [704, 110, 0, 9.2], "knee_dot": [704, 433, 0, 5.1], "ankle_dot": [709, 751, 0, 1]},
    ),
    ("front", [910, 42, 1170, 905], 1040, [110, 429, 750, 891], [929, 1152, 2.15], [924, 1154, 2.00], {}),
    (
        "back",
        [1228, 42, 1494, 905],
        1361,
        [108, 429, 750, 891],
        [1249, 1474, 2.15],
        [1250, 1474, 2.00],
        {},
    ),
]:
    levels = dict(zip(["hip", "knee", "ankle", "ground"], zip(rows, [9.2, 5.1, 1, 0])))
    sy = (rows[2] - rows[0]) / 8.2
    v0 = sum(rows[:3]) / 3 + 5.1 * sy
    spans = {"thigh": thigh, "calf": calf}
    sx = fit([(m, r - l) for l, r, m in spans.values()])
    if face == "front":
        spans.update(thigh_arrows=[941, 1141, thigh[2]], calf_arrows=[935, 1143, calf[2]])
    add(
        "leg_" + face,
        crop,
        mid,
        v0,
        sx,
        sy,
        levels,
        spans,
        "Joint fit excludes sole. Widest thigh and calf spans fit together. Side uses depth including bells. "
        "Front/back centres inferred from pivots. Side dots differ slightly from actual hubs.",
        pts,
    )

for face, crop, mid, ground, guard, ankle, span in [
    ("side", [896, 82, 1516, 440], 1070, 425, 95, 242, [910, 1503, 3.36]),
    ("front", [804, 535, 1121, 909], 963, 900, 546, 647, [822, 1104, 1.46]),
    ("back", [1178, 535, 1492, 909], 1335, 891, 546, 647, [1197, 1472, 1.46]),
]:
    sx = (span[1] - span[0]) / span[2]
    sy = fit([(1.6, ground - guard), (1, ground - ankle)])
    spans = {"length" if face == "side" else "width": span}
    pts = {}
    if face == "side":
        spans["length_arrows"] = [906, 1506, 3.36]
        mid = span[0] + 0.9 * sx
        pts["flange_axis"] = [1113, 168, 0, 1.38]
    elif face == "front":
        spans["width_arrows"] = [818, 1106, 1.46]
    add(
        "foot_" + face,
        crop,
        mid,
        ground,
        sx,
        sy,
        {
            "ground": [ground, 0],
            "guard": [guard, 1.6],
            "ankle": [ankle, 1],
            "flange": [168 if face == "side" else 568, 1.38],
        },
        spans,
        "Sole fixed. Fit guard and ankle (leader on side, crossbar elsewhere). Use physical span and heel offset.",
        pts,
    )
add(
    "foot_top",
    [42, 675, 754, 925],
    64 + 0.9 * 659 / 3.36,
    799,
    659 / 3.36,
    205 / 1.46,
    {"far_edge": [696.5, 0.73], "near_edge": [901.5, -0.73]},
    {"length": [64, 723, 3.36]},
    "Toe right. Plan has no visible ground. Row zero is X=0.",
    {"flange": [260, 794, 0, 0], "hinge_gap": [574, 799, 1.34, 0]},
)

for face, crop, mid, rows, spans, pts in [
    (
        "front",
        [20, 6, 582, 996],
        300,
        [23, 60, 219, 396, 460, 681, 894, 981],
        {
            "pauldrons": [76, 529, 7.24],
            "chest": [171, 434, 4.8],
            "waist": [230, 370, 2.2],
            "hip_fixed_est": [189, 411, 3.6],
        },
        {
            "shoulder_r": [147, 219, -2.45, 14.4],
            "shoulder_l": [457, 219, 2.45, 14.4],
            "hip_r": [232, 460, -1.1, 9.2],
            "hip_l": [368, 460, 1.1, 9.2],
            "ankle_r": [216, 894, -1.1, 1],
            "ankle_l": [379, 894, 1.1, 1],
        },
    ),
    (
        "side",
        [605, 4, 920, 996],
        745,
        [16, 55, 219, 393, 459, 679, 890, 980],
        {"chest": [667, 872, 2.85], "chest_with_pack": [631, 872, 3.85], "foot": [650, 899, 3.36]},
        {"hip": [746, 459, 0, 9.2], "knee": [744, 679, 0, 5.1], "ankle": [734, 890, 0, 1]},
    ),
    (
        "back",
        [922, 6, 1480, 996],
        1198,
        [23, 60, 219, 396, 460, 681, 894, 981],
        {
            "pauldrons": [973, 1425, 7.24],
            "chest": [1070, 1328, 4.8],
            "waist": [1129, 1269, 2.2],
            "hip_fixed_est": [1089, 1307, 3.6],
        },
        {
            "shoulder_l": [1044, 219, -2.45, 14.4],
            "shoulder_r": [1353, 219, 2.45, 14.4],
            "hip_l": [1130, 460, -1.1, 9.2],
            "hip_r": [1266, 460, 1.1, 9.2],
            "ankle_l": [1116, 894, -1.1, 1],
            "ankle_r": [1278, 894, 1.1, 1],
        },
    ),
]:
    levels = dict(
        zip(
            ["crest", "helmet", "shoulder", "waist", "hip", "knee", "ankle", "ground"],
            zip(rows, [18, 17.4, 14.4, 10.5, 9.2, 5.1, 1, 0]),
        )
    )
    sx = fit([(m, r - l) for l, r, m in spans.values()])
    add(
        "robot_" + face,
        crop,
        mid,
        rows[-1],
        sx,
        (rows[-1] - rows[0]) / 18,
        levels,
        spans,
        "Full crest to sole. Fit all listed spans. Obscured joint centres and armour edges are estimates.",
        pts,
    )


# Hip views. The spec governs sizes and the sheets govern shape, so PV-01 scales
# are fitted per view to armour silhouette edges at their specified positions.
# The turnaround keeps its whole-figure scales, which a 1.5-2.5 m hip cannot
# improve, and refits only the origin to the hip rows. Unflagged landmarks,
# printed dots included, are residual checks. Rows [y, Z, fit]; spans [left,
# right, metres, fit, centre in metres or None]; points [x, y, u, v].
HIP = {
    "hip_front": (
        [878, 82, 1366, 442],
        {
            "band_top": [91, 11.25, 1],
            "band_gap": [139.5, 10.725, 1],
            "guard_top": [179.5, 10.35, 1],
            "outer_plate_bottom": [306, 9.0, 1],
            "guard_bottom": [395, 7.85, 1],
            "cap_top": [143.5, 10.4, 0],
            "central_plate_top": [192.5, 10.35, 0],
            "top_panel_bottom": [222, 9.85, 0],
            "central_plate_bottom": [287, 9.45, 0],
            "crotch_bottom": [341.5, 8.95, 0],
        },
        {
            "fixed_armour_leader": [963, 1279, 3.6, 1, 0],
            "outer_plates": [906, 1338, 4.4, 1, 0],
            "thighs": [886, 1358, 4.5, 1, 0],
            "waist_band": [990, 1252, 2.2, 0, 0],
            "guards_outer": [964, 1282, 3.4, 0, 0],
            "guards_inner": [1083.5, 1164, 0.74, 0, 0],
            "central_plate": [1093, 1154, 0.64, 0, 0],
            "thigh_gap": [1111, 1134, 0.2, 0, 0],
        },
        {},
        "PV-01 front. Fit band top, gap, guard top and hem, outer plate hem; leader, outer plate and "
        "thigh spans. The 3600 leader marks cap and guard outer edges.",
    ),
    "hip_side": (
        [806, 535, 1056, 914],
        {
            "band_top": [544.5, 11.25, 1],
            "band_gap": [596, 10.725, 1],
            "outer_plate_top": [611.5, 10.35, 1],
            "guard_top": [621.5, 10.35, 1],
            "outer_plate_bottom": [750.5, 9.0, 1],
            "guard_bottom": [845.5, 7.85, 1],
            "chest_seat_dot": [547, 11.3, 0],
            "waist_dot": [611, 10.5, 0],
            "hip_dot": [698, 9.2, 0],
        },
        {
            "band_depth": [847, 984, 1.6, 1, 0],
            "outer_plate_depth": [879.5, 963.5, 1.0, 1, 0],
            "armour_depth": [830, 1041, 2.08, 1, 0.04],
            "thigh_depth": [848, 1011, 2.0, 1, None],
        },
        {"hip_dot": [913, 698, 0, 9.2], "joint_disc": [855, 688, 0, 9.2]},
        "PV-01 side, toe right. Fit band, outer plate and guard rows; band, plate, armour "
        "(rear Y-1.00 to guard hem Y+1.08) and thigh depths. Printed dots are checks.",
    ),
    "hip_back": (
        [1076, 575, 1470, 914],
        {
            "band_top": [584.5, 11.25, 1],
            "band_gap": [621, 10.725, 1],
            "skirt_top": [640, 10.45, 1],
            "skirt_bottom": [744, 8.95, 1],
            "outer_plate_bottom": [751, 9.0, 1],
        },
        {
            "waist_band": [1169, 1373, 2.2, 1, 0],
            "rear_skirt": [1128.5, 1414, 3.24, 1, 0],
            "outer_plates": [1105, 1439, 4.4, 1, 0],
            "thighs": [1081, 1465, 4.5, 1, 0],
            "centre_skirt": [1198.5, 1340.5, 1.2, 0, 0],
            "side_skirt_l": [1128.5, 1198.5, 1.02, 0, -1.11],
            "side_skirt_r": [1340.5, 1414, 1.02, 0, 1.11],
            "thigh_gap": [1263, 1281, 0.2, 0, 0],
        },
        {},
        "PV-01 back. Fit band, skirt and outer plate rows; band, skirt, outer plate and thigh spans.",
    ),
    "hipturn_front": (
        [161, 330, 442, 615],
        {
            "cap_top": [406.5, 10.4, 1],
            "guard_top": [418.5, 10.35, 1],
            "outer_plate_bottom": [501.5, 9.0, 1],
            "guard_bottom": [547, 7.85, 1],
            "waist_est": [396, 10.5, 0],
            "central_plate_top": [429, 10.35, 0],
            "top_panel_bottom": [448, 9.85, 0],
            "central_plate_bottom": [476.5, 9.45, 0],
            "crotch_bottom": [505, 8.95, 0],
        },
        {
            "fixed_armour_caps": [189, 412, 3.6, 1, 0],
            "outer_plates": [167, 433, 4.4, 1, 0],
            "thighs": [162, 436, 4.5, 1, 0],
            "waist": [228, 374, 2.2, 1, 0],
            "guards_outer": [197.5, 403.5, 3.4, 0, 0],
            "central_plate": [281, 318, 0.64, 0, 0],
            "thigh_gap": [294, 305, 0.2, 0, 0],
        },
        {"hip_r": [232, 460, -1.1, 9.2], "hip_l": [368, 460, 1.1, 9.2]},
        "Turnaround front hip. Fit cap, guard and outer plate rows; caps, outer plate, thigh and waist "
        "spans. Robot hip centres are checks.",
    ),
    "hipturn_side": (
        [626, 330, 846, 615],
        {
            "skirt_top": [425.5, 10.45, 1],
            "guard_top": [428.5, 10.35, 1],
            "skirt_bottom": [508.5, 8.95, 1],
            "guard_bottom": [549, 7.85, 1],
            "hip_dot": [459, 9.2, 0],
        },
        {
            "armour_depth": [665, 834, 2.08, 1, 0.04],
            "thigh_depth": [672, 811, 2.0, 1, None],
        },
        {"hip_dot": [746, 459, 0, 9.2]},
        "Turnaround side hip, toe right. Fit skirt and guard rows; armour (rear skirt to guard hem) "
        "and thigh depths. Robot hip dot is a check.",
    ),
    "hipturn_back": (
        [1057, 330, 1341, 615],
        {
            "cap_top": [408.5, 10.4, 1],
            "skirt_top": [417.5, 10.45, 1],
            "outer_plate_bottom": [501.5, 9.0, 1],
            "skirt_bottom": [508.5, 8.95, 1],
        },
        {
            "waist": [1124, 1273, 2.2, 1, 0],
            "fixed_armour_caps": [1089, 1308, 3.6, 1, 0],
            "rear_skirt": [1099, 1299, 3.24, 1, 0],
            "outer_plates": [1067, 1329, 4.4, 1, 0],
            "thighs": [1062, 1334, 4.5, 1, 0],
            "centre_skirt": [1152, 1245, 1.2, 0, 0],
            "thigh_gap": [1191, 1205, 0.2, 0, 0],
        },
        {"hip_l": [1130, 460, -1.1, 9.2], "hip_r": [1266, 460, 1.1, 9.2]},
        "Turnaround back hip. Fit cap, skirt and outer plate rows; waist, caps, skirt, outer plate "
        "and thigh spans. Robot hip centres are checks.",
    ),
}

for key, (crop, rows, widths, pts, notes) in HIP.items():
    used = {k: v for k, v in rows.items() if v[2]}
    fitted = {k: v for k, v in widths.items() if v[3]}
    # Free least squares row = v0 - sy * Z over the fitted rows, and spans through zero.
    a = np.array([[1, -z] for y, z, _ in used.values()])
    v0, sy = (round(float(n), 3) for n in np.linalg.lstsq(a, [y for y, _, _ in used.values()], rcond=None)[0])
    sx = round(fit([(m, r - l) for l, r, m, _, _ in fitted.values()]), 3)
    local = [sx, sy]
    if key.startswith("hipturn"):
        sx, sy = VIEWS["robot_" + key.split("_")[1]]["px_per_m"]
        v0 = round(float(np.mean([y + sy * z for y, z, _ in used.values()])), 2)
    # Horizontal origin from the midpoints of fitted spans with a known centre.
    u0 = round(float(np.mean([(l + r) / 2 - c * sx for l, r, _, _, c in fitted.values() if c is not None])), 2)
    levels = {k: [y, z] for k, (y, z, _) in rows.items()}
    spans = {k: [l, r, m] for k, (l, r, m, _, _) in widths.items()}
    residual = {"rows_z_m": {}, "spans_m": {}, "points_xz_m": {}}
    for k, (y, z, _) in rows.items():
        residual["rows_z_m"][k] = [round((v0 - y) / sy, 3), z]
    for k, (l, r, m, _, c) in widths.items():
        residual["spans_m"][k] = [round((r - l) / sx, 3), m]
    for k, (x, y, u, v) in pts.items():
        residual["points_xz_m"][k] = [[round((x - u0) / sx, 3), round((v0 - y) / sy, 3)], [u, v]]
    extra = {
        "fitted": {"vertical": list(used), "horizontal": list(fitted)},
        "sheet_vs_spec_m": residual,
        "anisotropy_h_over_v": round(sx / sy, 3),
        "local_fit_px_per_m": local,
    }
    add(key, crop, u0, v0, sx, sy, levels, spans, notes, pts, extra)


def extract(key, v):
    sheet = Image.open(ROOT.parents[1] / v["sheet"]).convert("RGB")
    left, top, right, bottom = v["crop_px"]
    x, y = np.meshgrid(np.arange(left, right), np.arange(top, bottom))
    crop = sheet.crop(v["crop_px"])
    rgb = np.asarray(crop).astype(int)
    # PV-01 has pale ivory edges on clean white paper. Use a lighter ink threshold
    # and reject the pale fringes of its blue leaders.
    pv01 = key.startswith("hip_")
    blue = rgb[:, :, 2] - rgb[:, :, 0] >= (20 if pv01 else 48)
    ink = (rgb.mean(axis=2) < (240 if pv01 else 205)) & ~blue
    # Erase annotation fragments. Bridge short crossings at known outline edges only.
    if key == "leg_side":
        for row, edge in [(110, 657), (433, 645), (751, 646)]:
            ink[(abs(y - row) < 6) & (x < edge)] = False
            ink[(abs(y - row) < 6) & (x >= edge) & (x < 725)] = True
    if key == "leg_front":
        ink[(y < 145) & ((x < 985) | (x > 1096))] = False
        ink[(abs(y - 602) < 8) & (x >= 940) & (x < 1139)] = True
    if key == "foot_side":
        ink[(x < 981) & (y < 257)] = False
        ink[(abs(y - 242) < 5) & (x >= 985) & (x < 1000)] = True
    # Suppress soft contact shadows while retaining the dark soles.
    floor = v["ground_px"]
    if floor:
        ink[
            (y >= floor - (36 if key in ("foot_front", "foot_back") else 12)) & (rgb.mean(axis=2) > 110)
        ] = False
        ink[y >= floor] = False
    if key == "foot_top":
        ink &= (y < 902) & ((y < 840) | (rgb.mean(axis=2) < 145))
        ink[(y < 712) & (x < 110)] = False
    if key == "robot_side":
        ink[(x >= 710) & (x < 773) & (y >= 57) & (y < 82)] = True
    if pv01:
        # Leaders cross PV-01 outlines. Restore leader pixels between nearby ink.
        ink |= blue & ndi.binary_closing(ink, np.ones((9, 9)))
    # Callout text beside the drawn hip.
    if key == "hip_side":
        ink[(x < 840) & (y >= 800)] = False
        # The widened thigh top fades into the paper. Close its soft rear edge.
        line = Image.new("1", crop.size)
        path = [(849, 744), (837, 750), (831, 756), (827, 762), (822, 769), (818, 776), (815, 782), (813, 789), (852, 791), (849, 800), (847, 845)]
        ImageDraw.Draw(line).line([(a - left, b - top) for a, b in path], fill=1, width=2)
        ink |= np.asarray(line, bool)
    if key == "hip_back":
        ink[(x >= 1426) & (y < 647)] = False
    ink = ndi.binary_closing(ink, np.ones((4, 4)))
    labels, _ = ndi.label(ink, np.ones((3, 3)))
    mask = ndi.binary_fill_holes(labels == np.argmax(np.bincount(labels.ravel())[1:]) + 1)
    out = ROOT / "masks"
    out.mkdir(exist_ok=True)
    Image.fromarray(mask).save(out / f"{key}.png")
    crop.save(out / f"{key}_trace.png")
    rgb[mask] = rgb[mask] * 0.63 + np.array([0, 212, 175]) * 0.37
    rgb[mask ^ ndi.binary_erosion(mask)] = [235, 25, 60]
    Image.fromarray(rgb.astype("uint8")).save(out / f"{key}_overlay.png")
    print(key, v["error"], Image.fromarray(mask).getbbox())


if __name__ == "__main__":
    for key, v in VIEWS.items():
        extract(key, v)
    (ROOT / "views.json").write_text(
        json.dumps(
            {
                "units": "metres. Sheet pixel edge coordinates from upper left, crop right/bottom exclusive.",
                "frames": {
                    "leg/foot": "Left leg, ground beneath ankle. X inner, Y forward, Z up. Add (-1.10,0,0) for robot.",
                    "robot": "Ground midway between ankles. X robot right, Y forward, Z up.",
                },
                "projection": "x=centre_x_px + u*sx, y=zero_row_px - v*sy. u,v along right,up. No additional mirror.",
                "landmarks": "Rows [y,v], spans [left,right,metres], points [x,y,u,v]. Zones [mode,low,high,reason] in Z or plan Y.",
                "bands_z_m": {"knee": [4.6, 5.9], "hip": [7.85, 11.25]},
                "views": VIEWS,
            },
            indent=2,
        )
        + "\n"
    )
