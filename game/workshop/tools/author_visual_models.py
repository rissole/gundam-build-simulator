"""Author assets/robot-look/visual-models.json from the look-demo GLBs.

Copies each model GLB from models/ into assets/robot-look/, dumps blockout and
model bounds headlessly (tools/visual_model_bounds.gd), pairs model instances
with stock items and writes the registry. Rerun after a model re-export; then
import (`./play.command --headless --editor --import --quit`).

Pairing (same assembly source space only; R- mirrored sources only in the hip,
whose models carry both hands):
- A model instance maps onto a stock item's source when the item's part number
  equals the model's part_id, or the source uid equals the instance id, and the
  bounds agree: centre within clamp(half the blockout's longest side, 3 cm,
  30 cm), or the boxes overlap by half for parts 0.2 m and longer. In the hip
  the model node's render_frame must also be the source's child assembly
  (sockets, keel, yaw, lean, cartridge; else the pelvis). Sources in
  TRUST_IDS keep the game's instance ids by design (the PV-200 cartridge):
  there a same-id instance maps within 0.35 m.
- Otherwise it is unmapped with a reason: renamed (only a suffix/prefix
  differs), older (the game's part is elsewhere: the pre-PV-01 layout),
  owner unmapped (hardware of an unmapped part) or new (no game part).

The foot is not here: since the FA-02 identity switch its sources are the
FA-02 models themselves (assets/foot-fa02/, author_foot_sources.py), so its
R- sources are those meshes mirrored (mirrored_sources.gd).
- New parts of ATTACH sources become visual-only attachments with the
  hardware they own: leg armour and knee on the left leg, the front guards on
  the pelvis once both legs are docked.

Mirroring: the workshop makes every R- source by reflecting its original
across X (mirrored_sources.gd; the bounds dump makes them the same way, so the
blockout-box comparison below only guards against an R- source authored
directly). An R- source that wasn't paired directly shows its original's model
node mirrored (`"mirror": true`), except a definition's context source that
workshop_world.make_leg_context draws itself (steel override, its own
placement). Where the booted workshop places R-
visuals was checked once by hand (2026-12-22), not by this script. The left
leg's attachments repeat on the right leg, mirrored. Hip frame only: fastener
stacks map whole (STACKED) and shelved parts must fit their shelf
(SHELF_CHECKED).

python3 game/workshop/tools/author_visual_models.py [--check]
"""
import argparse
import collections
import json
import math
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
PROJECT = ROOT / "game" / "workshop"
LOOK = PROJECT / "assets" / "robot-look"
REGISTRY = LOOK / "visual-models.json"
LEG_SPACE = "left leg-local metres, Godot X robot right, Y up, -Z forward (the leg-prototype-content source space)"

# id: (model GLB, assembly space, registry fields)
SOURCES = {
    "thigh-armour-left": ("models/leg-3d02/output/leg-3d02-thigh-armour.glb", "leg", {"space": LEG_SPACE, "status": "accepted (r13)"}),
    "knee-left": ("models/leg-3d02/output/leg-3d02-knee.glb", "leg", {"space": LEG_SPACE, "status": "accepted (r8)"}),
    "cradle-left": ("models/leg-3d03/output/cradle-left.glb", "leg", {"space": LEG_SPACE, "status": "3D-03 brief 2, one bolt a foot; the cradle comes with its heat shield on"}),
    "knee-drive-left": ("models/leg-3d03/output/knee-drive-left.glb", "leg", {"space": LEG_SPACE, "status": "3D-03 brief 4"}),
    "knee-cylinder": ("models/leg-3d03/output/knee-cylinder.glb", "leg", {"space": LEG_SPACE, "status": "3D-03 brief 4; both cylinders at neutral"}),
    "calf-armour-left": ("models/leg-3d02/output/leg-3d02-calf-armour.glb", "leg", {"space": LEG_SPACE, "status": "accepted (r3)"}),
    "shin-left": ("models/leg-3d03/output/shin-left.glb", "leg", {"space": LEG_SPACE, "status": "3D-03 round 3; the calf stays wait for the calf plates' build"}),
    "shin-socket": ("models/leg-3d03/output/shin-socket.glb", "leg", {"space": LEG_SPACE, "status": "3D-03 brief 6b"}),
    "shin-services-parked": ("models/leg-3d03/output/shin-services-parked.glb", "leg", {"space": LEG_SPACE, "status": "3D-03 brief 6b, harness and lower feed block as first fitted"}),
    "shin-services": ("models/leg-3d03/output/shin-services.glb", "leg", {"space": LEG_SPACE, "status": "3D-03 brief 6b, clamps, both engine feeds and the deployed harness branches"}),
    "spar-left": ("models/leg-3d03/output/spar-left.glb", "leg", {"space": LEG_SPACE, "status": "3D-03 brief 3; the third hip lug is drawn on it until its own step, and on the right leg every lug and the neck collar"}),
    "service-block": ("models/leg-3d03/output/service-block.glb", "leg", {"space": LEG_SPACE, "status": "3D-03 brief 6a; the loop parked in its clips"}),
    "thigh-channel": ("models/leg-3d03/output/thigh-channel.glb", "leg", {"space": LEG_SPACE, "status": "3D-03 brief 6a, guarded thigh channel"}),
    "calf-engine": ("game/workshop/assets/robot-look/calf-engine.glb", "leg", {"space": LEG_SPACE, "status": "the engine's own models as one (finished_engine.py), at both seats"}),
    "knee-crossover": ("models/leg-3d03/output/knee-crossover.glb", "leg", {"space": LEG_SPACE, "status": "3D-03 brief 6a, feed manifold, feed hoses and crossover harness"}),
    "hip-cylinder": ("models/hip-pv01/output/hip-pv01-cylinder.glb", "hip", {"space": "PV-200 cartridge-local metres (the hip_cylinder source space)", "status": "accepted",
                                                                            "installed": {"source": "hip-cylinder-lod1", "in": "pelvis"}}),
    "hip-cylinder-lod1": ("models/hip-pv01/output/hip-pv01-cylinder-lod1.glb", "hip", {"space": "as hip-cylinder (authored LOD1)", "status": "accepted"}),
    "hip-armour-front": ("models/hip-pv01/output/hip-pv01-armour-front.glb", "hip", {"space": "robot metres; offset to pelvis-local [X, Z-9.2, -Y]", "status": "accepted", "offset": [0, -9.2, 0]}),
    # The moving band (render_frame hip_lean) is authored in the lean cradle's
    # frame: pelvis-local y 1.70 (yaw 1.39 + lean 0.31).
    "hip-armour-rear": ("models/hip-pv01/output/hip-pv01-armour-rear.glb", "hip", {"space": "robot metres; offset to pelvis-local [X, Z-9.2, -Y], the moving band to lean-cradle local", "status": "accepted",
                                                                                  "offset": [0, -9.2, 0], "frame_offsets": {"hip_lean": [0, -10.9, 0]}}),
    # Socket and keel nodes are authored in robot metres but the game poses
    # their parts in each child assembly's frame (pelvis slots socket_l at
    # x -1.1, socket_r at x 1.1, keel at (0, 0.15, -0.1)).
    "hip-waist": ("models/hip-pv01/output/hip-pv01-waist.glb", "hip", {
        "space": "Lean axis in metres, re-based to each workshop assembly",
        "status": "PW1", "offset": [0, 1.70, 0],
        "frame_offsets": {"hip_yaw": [0, 0.31, 0], "hip_lean": [0, 0, 0]}}),
    "hip-frame": ("models/hip-pv01/output/hip-pv01-frame.glb", "hip", {"space": "robot metres; offset to pelvis-local [X, Z-9.2, -Y], socket and keel nodes to their assembly frames",
                                                                       "status": "accepted 2026-12-22 (11a-1 frame and keel, 11a-2 sockets and services, knuckle fixes)",
                                                                       "offset": [0, -9.2, 0], "frame_offsets": {"hip_socket_l": [1.1, -9.2, 0], "hip_socket_r": [-1.1, -9.2, 0], "hip_keel": [0, -9.35, 0.1]}}),
}
ORDER = ["hip-cylinder", "hip-armour-front",
         "hip-armour-rear", "hip-frame", "hip-waist", "shin-socket", "shin-services-parked", "shin-services", "shin-left", "spar-left", "knee-left", "thigh-armour-left", "calf-armour-left", "cradle-left", "knee-drive-left", "knee-cylinder", "service-block", "thigh-channel", "knee-crossover", "calf-engine"]
# Game part numbers that differ from a model's instance id, mapped by hand:
# model instance -> game source.
SAME_PART = {"LG-100-L__001": "LG-100__001", "LG-110-L__001": "LG-110__001", "LG-120-L__001": "LG-120__001", "LG-512__001_parked": "LG-512__001", "LG-506-B__001_parked": "LG-506-B__001"}
# Model instances drawn as one with a mapped part until the game has them as
# parts of their own (then the pairing takes them and these entries go).
DRAWN_WITH = {"LG-100-L__001": ["LG-513__001"],
              "LG-120-L__001": ["LG-240-L__001", "LG-242-L__001", "LG-244-L__001", "LG-125__001", "LG-125__002",
                                *("LG-H24100__%03d" % n for n in range(5, 11)), *("H-24070__%03d" % n for n in range(21, 25)),
                                *("W-24__%03d" % n for n in range(77, 87))]}
# Parts already bolted on when the player gets theirs (author_leg_armour.py `aboard`).
DRAWN_WITH.update(json.loads((PROJECT / "assets" / "leg-armour.json").read_text()).get("drawn_with", {}))
# Models of two alike units whose parts share the first one's sources: the player builds
# both on the left, so the second is drawn only where the right leg still shows them.
TWINS = {"knee-cylinder", "calf-engine"}
# Models with parts neither leg has yet: each stays out of the game until its own step is built.
LATER = {"thigh-channel", "knee-crossover"}
# Hip child assemblies with their own source frame (render_frame in the GLBs).
HIP_FRAMES = {"hip_socket_l", "hip_socket_r", "hip_keel", "hip_yaw", "hip_lean", "hip_cylinder"}
TRUST_IDS = {"hip-cylinder"}
# Fastener stacks (bolt and washer on one hole: glTF extras `seat` and `axis`)
# map whole or not at all, so a model bolt never sits off its blockout washer.
# The hip frame's holes mostly differ from the game's hip build.
STACKED = {"hip-frame"}
# Shelved hip-kit parts (part_storage.gd) whose true-size model can't stand on
# the 0.54 m shelf in its kit rotation keep the blockout (parts_hall_test's
# shelf contract) until the hip build stores them elsewhere.
SHELF_CHECKED = {"hip-frame"}
SHELF_DEPTH = 0.542
# The PV-P60220 eye pins are authored about their own origin in the cartridge
# GLB; the game's six left-hand pins live in the pelvis (robot-content), so they map
# in the part's local frame.
LOCAL_PINS = {"source": "hip-cylinder", "node": "PV-P60220__001", "family": "PV-P60220"}
LEG_ATTACHMENT = {"assembly": "left_leg", "milestone": "structural_ready", "parent_assembly": "pelvis", "frame": "source"}
# The right leg shows the left leg's attachments mirrored (its definition has
# the same slots and milestone).
MIRROR_ASSEMBLIES = {"left_leg": "right_leg"}
# The front guards (PV-500/501 with PV-503 pins) are craned on after both legs
# dock (HG-*, no game stage yet): shown on the pelvis from then, visual-only.
ATTACH = {"thigh-armour-left": LEG_ATTACHMENT, "knee-left": LEG_ATTACHMENT, "calf-armour-left": LEG_ATTACHMENT, "shin-left": LEG_ATTACHMENT, "cradle-left": LEG_ATTACHMENT,
          "knee-drive-left": LEG_ATTACHMENT, "knee-cylinder": LEG_ATTACHMENT, "service-block": LEG_ATTACHMENT, "thigh-channel": LEG_ATTACHMENT, "knee-crossover": LEG_ATTACHMENT, "calf-engine": LEG_ATTACHMENT,
          "hip-armour-front": {"assembly": "pelvis", "milestone": "right_leg_secured", "frame": "source"}}
ATTACHMENT_IDS = {"knee-cylinder": "knee-cylinder-left", "calf-engine": "calf-engine-left", "hip-armour-front": "hip-front-guards"}
# Each attachment follows the leg slot its parts move with: armour by source,
# knee parts by their motion_group.
FIXED_SLOT = {"thigh-armour-left": "spar", "calf-armour-left": "shin", "shin-left": "shin", "cradle-left": "shin", "knee-cylinder": "spar", "service-block": "spar", "thigh-channel": "spar", "knee-crossover": "shin", "calf-engine": "shin", "hip-armour-front": "frame"}
SLOT_BY_MOTION = {"thigh": "spar", "shin": "shin"}
OWNER_OF_WIRING = "left_leg"
HARDWARE = re.compile(r"^(LG-|PV-)?[HWS]-?\d")
CONTENT_SPACES = [("hip-workshop.json", "hip"), ("leg-prototype-content.json", "leg"), ("leg-armour.json", "leg"), ("leg-wiring.json", "leg"), ("knee-cylinders.json", "leg"), ("leg-engine/engine-fit.json", "leg"), ("robot-content.json", "robot")]


def normal(family):
    family = re.sub(r"^(LG|PV)-(?=[HWS]-?\d)", "", family)
    family = re.sub(r"^([HWS])(\d)", r"\1-\2", family)
    return re.sub(r"-(L|R|A|B|C)$", "", family)


def tolerance(box):
    return min(0.30, max(0.03, 0.5 * max(box["s"])))


def overlap(a, b, pad=0.02):
    shared = size_a = size_b = 1.0
    for i in range(3):
        lo = max(a["c"][i] - a["s"][i] / 2, b["c"][i] - b["s"][i] / 2) - pad
        hi = min(a["c"][i] + a["s"][i] / 2, b["c"][i] + b["s"][i] / 2) + pad
        shared *= max(0.0, hi - lo)
        size_a *= a["s"][i] + 2 * pad
        size_b *= b["s"][i] + 2 * pad
    return shared / min(size_a, size_b)


def dump_bounds():
    spec = {"sources": {sid: {"path": "res://assets/robot-look/%s.glb" % sid, **{k: f[2][k] for k in ("offset", "frame_offsets") if k in f[2]}}
                        for sid, f in SOURCES.items()}}
    with tempfile.TemporaryDirectory() as folder:
        inp, out = Path(folder) / "spec.json", Path(folder) / "bounds.json"
        inp.write_text(json.dumps(spec))
        subprocess.run([str(ROOT / "play.command"), "--headless", "--script", "tools/visual_model_bounds.gd", "--",
                        "--in=" + str(inp), "--out=" + str(out)], cwd=ROOT, check=True, capture_output=True)
        return json.loads(out.read_text())


def whole_parts(nodes):
    """Model records grouped by instance (split pieces `<id>.<piece>` together)."""
    parts = collections.OrderedDict()
    for key in sorted(nodes):
        parts.setdefault(key.split(".")[0], []).append(nodes[key])
    result = {}
    for base, pieces in parts.items():
        lo = [min(p["c"][i] - p["s"][i] / 2 for p in pieces) for i in range(3)]
        hi = [max(p["c"][i] + p["s"][i] / 2 for p in pieces) for i in range(3)]
        result[base] = dict(pieces[0], c=[(lo[i] + hi[i]) / 2 for i in range(3)], s=[hi[i] - lo[i] for i in range(3)])
    return result


def spaces(bounds):
    space = {}
    for name, label in CONTENT_SPACES:
        for uid in json.loads((PROJECT / "assets" / name).read_text()).get("sources", {}):
            space.setdefault(uid, label)
    for alias, original in bounds["mirrors"].items():
        if original in space:
            space.setdefault(alias, space[original])
    return space


def game_frame(bounds, uid):
    """The hip child assembly whose slots pose the source, else the pelvis."""
    return next((f for f in bounds["frames"].get(uid, []) if f in HIP_FRAMES), "pelvis")


def model_frame(model):
    return model["render_frame"] if model.get("render_frame") in HIP_FRAMES else "pelvis"


def hole_axis(model):
    """A fastener's hole axis with its sign normalised (first non-zero component
    positive), or None. `axis` is in the model's robot axes (Z up)."""
    axis = model.get("axis") or []
    if len(axis) != 3 or not any(abs(v) > 1e-6 for v in axis):
        return None
    sign = next(1 if v > 0 else -1 for v in axis if abs(v) > 1e-6)
    return [sign * v for v in axis]


def stacks(models):
    """Fastener instances grouped by hole (the seat projected along the axis)."""
    holes = collections.defaultdict(list)
    for base, model in models.items():
        seat, axis = model.get("seat") or [], hole_axis(model)
        if len(seat) == 3 and axis:
            along = sum(seat[i] * axis[i] for i in range(3))
            holes[tuple(round(seat[i] - along * axis[i], 3) + 0.0 for i in range(3)) + tuple(round(v, 3) + 0.0 for v in axis)].append(base)
    return [sorted(v) for v in holes.values() if len(v) > 1]


def off_axis(a, b, axis):
    """Distance between two points across a hole axis given in robot axes
    (Godot source space is [X, Z, -Y])."""
    g = [axis[0], axis[2], -axis[1]]
    d = [a[i] - b[i] for i in range(3)]
    along = sum(d[i] * g[i] for i in range(3))
    return math.dist(d, [along * g[i] for i in range(3)])


def unstack(rows, models, used, game):
    """Unmap every member of a hole unless all map, onto game parts that share
    one hole themselves."""
    for hole in stacks(models):
        missing = [b for b in hole if rows[b]["status"] != "mapped"]
        why = "partner"
        if not missing:
            axis = hole_axis(models[hole[0]])
            centres = [game[rows[b]["source"]]["c"] for b in hole]
            if all(off_axis(c, centres[0], axis) <= 0.005 for c in centres[1:]):
                continue
            missing, why = hole[1:], "split"
        for base in hole:
            row = rows[base]
            if row["status"] == "mapped":
                used.discard(row["source"])
                rows[base] = {k: row[k] for k in ("part_id", "owner", "motion")}
                rows[base].update(status="stack", near=row["source"], d=row["d"], partner=missing[0], why=why)


def euler_basis(degrees):
    """Godot Basis.from_euler (YXZ order) as rows."""
    x, y, z = (math.radians(v) for v in degrees)
    rx = [[1, 0, 0], [0, math.cos(x), -math.sin(x)], [0, math.sin(x), math.cos(x)]]
    ry = [[math.cos(y), 0, math.sin(y)], [0, 1, 0], [-math.sin(y), 0, math.cos(y)]]
    rz = [[math.cos(z), -math.sin(z), 0], [math.sin(z), math.cos(z), 0], [0, 0, 1]]
    mul = lambda a, b: [[sum(a[i][k] * b[k][j] for k in range(3)) for j in range(3)] for i in range(3)]
    return mul(mul(ry, rx), rz)


def box_size(basis, size):
    """Axis-aligned size of a box of `size` turned by `basis`."""
    return [sum(abs(basis[i][j]) * size[j] for j in range(3)) for i in range(3)]


def shelf_depth(size, source_degrees, kit_degrees):
    """Depth on the shelf of a model box measured in the assembly's source
    space: into the part's own frame (the inverse, i.e. transposed, source
    rotation), then turned by the shelf's kit rotation."""
    source = euler_basis(source_degrees)
    local = box_size([[source[j][i] for j in range(3)] for i in range(3)], size)
    return box_size(euler_basis(kit_degrees), local)[2]


def unshelve(rows, models, used, hip=None):
    hip = hip or json.loads((PROJECT / "assets" / "hip-workshop.json").read_text())
    shelved = {hip["parts"][it["kind"]]["family"] for it in hip["items"]
               if it.get("location") == "bin" and hip["parts"].get(it["kind"], {}).get("carry_class") in ("hand", "two_hand")}
    for base, row in rows.items():
        if row["status"] != "mapped" or row["family"] not in shelved:
            continue
        depth = shelf_depth(models[base]["s"], hip["sources"].get(row["source"], {}).get("rotation_degrees", [0, 0, 0]),
                            hip.get("kit_rotations", {}).get(row["family"], [0, 0, 0]))
        if depth > SHELF_DEPTH:
            used.discard(row["source"])
            rows[base] = {k: row[k] for k in ("part_id", "owner", "motion")}
            rows[base].update(status="shelf", near=row["source"], d=row["d"], depth=round(depth, 2))


def classify(bounds):
    space = spaces(bounds)
    families = collections.defaultdict(set)
    by_family = collections.defaultdict(set)
    for item in bounds["items"].values():
        uid = item["source_id"]
        # R- sources pair directly only in the hip, whose models carry both
        # hands; elsewhere they show their original's model mirrored.
        # Foot sources have no space: the foot's models are its sources.
        if (uid.startswith("R-") and space.get(uid) != "hip") or uid not in bounds["game"] or uid not in space:
            continue
        families[uid].add(item["family"])
        by_family[item["family"]].add(uid)
    used = collections.defaultdict(set)
    result = {}
    for sid in ORDER:
        home = SOURCES[sid][1]
        rows = {}
        for base, model in whole_parts(bounds["models"][sid]).items():
            pid = model["part_id"]
            wanted = SAME_PART.get(base, base)
            candidates = {uid for uid in by_family.get(pid, ()) if space[uid] == home}
            if wanted in families and space[wanted] == home:
                candidates.add(wanted)
            if home == "hip":
                candidates = {uid for uid in candidates if game_frame(bounds, uid) == model_frame(model)}
            best = None
            for uid in sorted(candidates - used[home]):
                game = bounds["game"][uid]
                d = math.dist(model["c"], game["c"])
                ok = (d <= tolerance(game) or (overlap(model, game) >= 0.5 and max(game["s"]) >= 0.2)
                      or (sid in TRUST_IDS and uid == wanted and d <= 0.35))
                score = (not ok, uid != wanted, round(d, 6), uid)
                if best is None or score < best[0]:
                    best = (score, uid, d, ok)
            row = {"part_id": pid, "owner": model["owner"].split(".")[0], "motion": model["motion_group"]}
            if best and best[3]:
                used[home].add(best[1])
                row.update(status="mapped", source=best[1], d=round(best[2], 3), family=sorted(families[best[1]])[0])
            # The nearest game part may be this model's other one of two alike.
            elif best and not (best[2] > 0.5 if HARDWARE.match(pid) else best[1] != wanted and best[1] in whole_parts(bounds["models"][sid])):
                row.update(status="older", near=best[1], d=round(best[2], 3), tol=round(tolerance(bounds["game"][best[1]]), 3))
            else:
                renamed = None
                for uid, fams in families.items():
                    if space[uid] != home or uid in used[home]:
                        continue
                    if home == "hip" and game_frame(bounds, uid) != model_frame(model):
                        continue
                    if not any(f != pid and normal(f) == normal(pid) for f in fams):
                        continue
                    d = math.dist(model["c"], bounds["game"][uid]["c"])
                    if d <= 0.30 and (renamed is None or (round(d, 6), uid) < (round(renamed[1], 6), renamed[0])):
                        renamed = (uid, d, sorted(fams)[0])
                if renamed:
                    row.update(status="renamed", near=renamed[0], family=renamed[2], d=round(renamed[1], 3))
                else:
                    row.update(status="new")
            rows[base] = row
        if sid in SHELF_CHECKED:
            unshelve(rows, whole_parts(bounds["models"][sid]), used[home])
        if sid in STACKED:
            unstack(rows, whole_parts(bounds["models"][sid]), used[home], bounds["game"])
        result[sid] = rows
    if LOCAL_PINS:
        pins = sorted(uid for uid in by_family.get(LOCAL_PINS["family"], ()) if space[uid] == "robot")
        result[LOCAL_PINS["source"]][LOCAL_PINS["node"]].update(status="mapped-local", sources=pins)
        result[LOCAL_PINS["source"]]["PV-P60220__002"].update(status="duplicate", near=LOCAL_PINS["node"])
    return result


def reason(sid, base, row, rows):
    home = SOURCES[sid][1]
    status = row["status"]
    if status == "renamed":
        return "renamed id: game item %s (%s) at %.2f m; kept blockout" % (row["near"], row["family"], row["d"])
    if status == "older":
        if sid in STACKED and HARDWARE.match(row["part_id"]):
            return "game hole layout differs: nearest game item %s is %.2f m away" % (row["near"], row["d"])
        if sid in STACKED:
            return "game item %s is %.2f m away, beyond its %.2f m match distance (half its blockout's longest side); kept blockout" % (row["near"], row["d"], row["tol"])
        layout = {"hip": "game uses the pre-PV-01 blockout", "leg": "game uses the older leg part"}[home]
        return "%s %s, %.2f m away" % (layout, row["near"], row["d"])
    if status == "owner":
        return "hardware of unmapped %s" % row["owner"]
    if status == "shelf":
        return "game item %s (%.2f m away) is shelved: the true-size model is %.2f m deep on its 0.54 m hip-kit shelf; kept blockout" % (row["near"], row["d"], row["depth"])
    if status == "stack" and row.get("why") == "split":
        return "game item %s is %.2f m away but the game parts of this hole are on different holes; kept blockout" % (row["near"], row["d"])
    if status == "stack":
        return "game item %s is %.2f m away but %s on the same hole has no game part there; kept blockout" % (row["near"], row["d"], row["partner"])
    if status == "duplicate":
        return "same pin as %s (the six game pins use it, and the six R- pins mirrored)" % row["near"]
    if sid in STACKED and HARDWARE.match(row["part_id"]):
        return "no game fastener within 0.5 m (the game's hip hole layout differs)"
    if home == "hip" and HARDWARE.match(row["part_id"]):
        return "fastener of %s, which is not shown" % row["owner"]
    if home == "hip":
        return "new part; mounts on pre-PV-01 game parts, not attached until the hip build uses PV-01 geometry"
    return "new part"


def mirror_box(box):
    return {"c": [-box["c"][0], box["c"][1], box["c"][2]], "s": list(box["s"])}


def mirrored(bounds, instances, space=None):
    """R- sources outside the hip with no direct pair whose original shows a
    model: the same node, mirrored. Returns (entries, refused {alias: why})."""
    space = space if space is not None else spaces(bounds)
    context = set(bounds.get("context", [])) - set(bounds.get("foot_context", []))
    entries, refused = {}, {}
    for alias, original in sorted(bounds["mirrors"].items()):
        if alias in instances or original not in instances or space.get(alias) == "hip":
            continue
        if alias in context:
            refused[alias] = "context source drawn by workshop_world.make_leg_context (steel override, its own placement)"
            continue
        a, b = bounds["game"].get(alias), bounds["game"].get(original)
        if a is None or b is None:
            refused[alias] = "no blockout source"
            continue
        m = mirror_box(b)
        off = max(math.dist(a["c"], m["c"]), max(abs(a["s"][i] - m["s"][i]) for i in range(3)))
        if off > 0.001:
            refused[alias] = "blockout is not %s mirrored in X (%.3f m off)" % (original, off)
            continue
        entries[alias] = dict(instances[original], mirror=True)
    return entries, refused


def mirror_id(attachment_id):
    return attachment_id.replace("-left", "-right") if "-left" in attachment_id else attachment_id + "-right"


def build(bounds):
    rows = classify(bounds)
    instances, unmapped, attachments = {}, {}, []
    # Left-leg armour fitted as real parts leaves the left attachment; the right
    # leg has no such parts yet, so its mirrored attachment still shows them.
    fitted = {uid for name in ("leg-armour.json", "knee-cylinders.json", "leg-engine/engine-fit.json") for uid in json.loads((PROJECT / "assets" / name).read_text())["sources"]}
    mirror_nodes = {}
    right_only = []
    for sid in ORDER:
        # DRAWN_WITH instances still without a part of their own on one leg at least.
        joined = {base: [b for b in DRAWN_WITH.get(base, []) if not rows[sid][b]["status"].startswith("mapped") or rows[sid][b]["source"] in fitted]
                  for base, row in rows[sid].items() if row["status"] == "mapped"}
        drawn = {b for ids in joined.values() for b in ids}
        twins = {b for b, r in rows[sid].items() if r["status"] != "mapped"} if sid in TWINS else set()
        drawn |= twins
        if sid == "hip-waist":
            for node, assembly, slot in (("liner-yaw", "hip_yaw", "cradle"),
                                         ("liner-floor", "pelvis", "fixed_1"),
                                         ("liner-lean", "hip_lean", "band_1")):
                if node in rows[sid]:
                    drawn.add(node)
                    attachments.append({"id": node, "source": sid, "assembly": assembly,
                                        "slot": slot, "frame": "source", "nodes": [node]})
        if sid == "cradle-left":
            # Both engines already include their own retaining rings.
            for ring in ("LG-441__001", "LG-441__002"):
                drawn.add(ring)
                unmapped.setdefault(sid, {})[ring] = "replaced by the engine's own retaining ring"
        if sid in ATTACH:
            attached = {b for b, r in rows[sid].items() if r["status"] == "new" and not HARDWARE.match(r["part_id"]) and b not in drawn and sid not in LATER}
            for base, row in rows[sid].items():
                if row["status"] not in ("mapped", "mapped-local") and HARDWARE.match(row["part_id"]):
                    if row["owner"] in attached:
                        row["status"] = "new"
                        attached.add(base)
                    elif row["status"] == "new":
                        row["status"] = "owner"
            groups = collections.defaultdict(list)
            for base in sorted(attached):
                owner = rows[sid].get(rows[sid][base]["owner"]) if HARDWARE.match(rows[sid][base]["part_id"]) else None
                motion = (owner or rows[sid][base])["motion"]
                groups[FIXED_SLOT.get(sid) or SLOT_BY_MOTION[motion]].append(base)
            whole = len(attached) == len(rows[sid]) and len(groups) == 1
            built = collections.defaultdict(list)
            for base, row in rows[sid].items():
                if row["status"] == "mapped" and row["source"] in fitted:
                    owner = rows[sid].get(row["owner"]) if HARDWARE.match(row["part_id"]) else None
                    built[FIXED_SLOT.get(sid) or SLOT_BY_MOTION[(owner or row)["motion"]]] += [base, *joined[base]]
            if twins:
                built[FIXED_SLOT[sid]] += twins
            slots = sorted(set(groups) | set(built))
            for slot in slots:
                nodes = groups[slot]
                entry = {"id": ATTACHMENT_IDS.get(sid, sid) if len(slots) == 1 else "%s-%s" % (sid, {"spar": "thigh", "shin": "shin"}[slot]),
                         "source": sid, **ATTACH[sid], "slot": slot}
                if not whole:
                    entry["nodes"] = nodes
                if built[slot]:
                    mirror_nodes[entry["id"]] = None if len(nodes) + len(built[slot]) == len(rows[sid]) else sorted(nodes + built[slot])
                # All of it built by hand on the left: only the right leg still shows it.
                (attachments if nodes else right_only).append(entry)
        for base, row in rows[sid].items():
            if row["status"] == "mapped":
                instances[row["source"]] = {"source": sid, "node": base, "frame": "source"}
                if joined[base]:
                    instances[row["source"]]["with"] = joined[base]
            elif row["status"] == "mapped-local":
                for uid in row["sources"]:
                    instances[uid] = {"source": sid, "node": base, "frame": "local"}
            elif base not in drawn and not (sid in ATTACH and sid not in LATER and row["status"] == "new"):
                unmapped.setdefault(sid, {})[base] = reason(sid, base, row, rows[sid])
    # The four transit shoes stay behind when the ring seats on PV-103.
    if "PV-300__001" in instances:
        instances["PV-300__001"].update(fitted_node="PV-300__001.body", fitted_in="pelvis")
    mirrors, refused = mirrored(bounds, instances)
    instances.update(mirrors)
    # The left shin's socket and the left beam's hip end are parts of their own
    # (author_leg_wiring.py, author_leg_armour.py); the right leg still draws them with its shin and beam.
    wired = json.loads((PROJECT / "assets" / "leg-wiring.json").read_text())
    own = collections.defaultdict(set)
    for uid in fitted & instances.keys():
        own[instances[uid]["source"]].add(instances[uid]["node"])
    for uid in [uid for uid, entry in instances.items() if "with" in entry and not entry.get("mirror")]:
        entry = instances[uid] = dict(instances[uid])
        entry["with"] = [node for node in entry["with"] if node not in wired["sources"] and node not in own[entry["source"]]]
        if not entry["with"]:
            entry.pop("with")
    # A fitted clamp shows its body alone: shin_latches.gd draws the latch, which moves.
    for latch in wired["latches"].values():
        uid = latch["node"].split(".")[0]
        instances[uid].update(fitted_node=uid + ".body", fitted_in=OWNER_OF_WIRING)
    # Keep the trunk fitted throughout. The hank and unstrapped branches
    # swap at the knee crossover (line_couplings.gd).
    instances["LG-512__001"].update(fitted_node="LG-512__001_parked.trunk", fitted_in=OWNER_OF_WIRING)
    # A fitted run shows without its loose ends: line_couplings.gd draws those.
    cuts = collections.defaultdict(dict)
    for key, end in json.loads((PROJECT / "assets" / "leg-armour.json").read_text())["couplings"].items():
        cuts[end["model"]].setdefault(end["part"], {})[key] = end["box"]
        instances[end["part"]].update(fitted_node=end["part"] + ".body", fitted_in=OWNER_OF_WIRING)
    for entry in attachments + right_only:
        if entry["assembly"] in MIRROR_ASSEMBLIES:
            twin = dict(entry, id=mirror_id(entry["id"]), assembly=MIRROR_ASSEMBLIES[entry["assembly"]], mirror=True)
            if entry["id"] in mirror_nodes:
                twin.pop("nodes", None)
                if mirror_nodes[entry["id"]] is not None:
                    twin["nodes"] = mirror_nodes[entry["id"]]
            attachments.append(twin)
    sources = {}
    for sid, (_, _, fields) in SOURCES.items():
        sources[sid] = {"path": "res://assets/robot-look/%s.glb" % sid, **fields, **({"cuts": cuts[sid]} if sid in cuts else {})}
    order = {"thigh-armour-left": 0}
    attachments.sort(key=lambda e: (order.get(e["id"], 1), e["id"]))
    registry = {"version": 1, "sources": sources, "parts": {}, "instances": dict(sorted(instances.items())),
                "attachments": attachments, "unmapped": unmapped}
    return registry, rows, refused


def summary(registry, rows):
    """Mapped parts and visual-only nodes count model instances; R- mirrored
    counts game sources showing a mirrored model, and mirrored visual-only the
    nodes repeated on the right leg."""
    lines = ["| Model | Mapped parts | R- mirrored | Visual-only | Visual-only mirrored | Unmapped |",
             "| --- | ---: | ---: | ---: | ---: | ---: |"]
    for sid in ORDER:
        mapped = sum(1 for r in rows[sid].values() if r["status"] == "mapped") + \
            (1 if any(r["status"] == "mapped-local" for r in rows[sid].values()) else 0)
        mirrors = sum(1 for e in registry["instances"].values() if e["source"] == sid and e.get("mirror"))
        attached = [sum(len(e.get("nodes", rows[sid])) for e in registry["attachments"] if e["source"] == sid and e.get("mirror", False) == side)
                    for side in (False, True)]
        lines.append("| %s | %d | %d | %d | %d | %d |" % (sid, mapped, mirrors, attached[0], attached[1], len(registry["unmapped"].get(sid, {}))))
    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--check", action="store_true", help="fail if the registry or a GLB copy is out of date")
    args = parser.parse_args()
    stale = []
    for sid, (model, _, _) in SOURCES.items():
        target = LOOK / ("%s.glb" % sid)
        if not target.exists() or target.read_bytes() != (ROOT / model).read_bytes():
            stale.append(target.name)
            if not args.check:
                shutil.copyfile(ROOT / model, target)
    if stale and not args.check:
        print("Copied %s; import before trusting the bounds." % ", ".join(stale))
    bounds = dump_bounds()
    if bounds["errors"]:
        sys.exit("Content errors: %s" % bounds["errors"])
    registry, rows, refused = build(bounds)
    for alias, why in sorted(refused.items()):
        print("Not mirrored: %s: %s" % (alias, why))
    text = json.dumps(registry, indent=1) + "\n"
    if args.check:
        if stale or REGISTRY.read_text() != text:
            sys.exit("visual-models.json is out of date: %s" % (", ".join(stale) or "registry"))
        print("visual-models.json is current.")
    else:
        REGISTRY.write_text(text)
    print(summary(registry, rows))


if __name__ == "__main__":
    main()
