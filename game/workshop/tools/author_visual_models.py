"""Author assets/robot-look/visual-models.json from the look-demo GLBs.

Copies each model GLB from models/ into assets/robot-look/, dumps blockout and
model bounds headlessly (tools/visual_model_bounds.gd), pairs model instances
with stock items and writes the registry. Rerun after a model re-export; then
import (`./play.command --headless --editor --import --quit`).

Pairing (same assembly source space only, never R- mirrored sources):
- A model instance maps onto a stock item's source when the item's part number
  equals the model's part_id, or the source uid equals the instance id, and the
  bounds agree: centre within clamp(half the blockout's longest side, 3 cm,
  30 cm), or the boxes overlap by half for parts 0.2 m and longer. Sources in
  TRUST_IDS keep the game's instance ids by design (the pitch bench, the PV-200
  cartridge): there a same-id instance maps within 0.35 m.
- Otherwise it is unmapped with a reason: renamed (only a suffix/prefix
  differs), older (the game's part is elsewhere: FA-01 or pre-PV-01 layout),
  owner unmapped (hardware of an unmapped part) or new (no game part).
- New parts of ATTACH sources become visual-only attachments with the
  hardware they own: leg armour and knee on the left leg, the front guards on
  the pelvis once both legs are docked.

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
    "calf-armour-left": ("models/leg-3d02/output/leg-3d02-calf-armour.glb", "leg", {"space": LEG_SPACE, "status": "accepted (r3)"}),
    "foot-frame-left": ("models/foot-fa02/output/foot-fa02-frame.glb", "foot", {"space": "FA-02 left foot in leg-local metres (the FA-01 foot GLB source space)", "status": "07a rear frame + 07b forefoot frame and hinge (07b accepted 2026-12-22)"}),
    "foot-pitch-actuator": ("models/foot-fa02/output/foot-fa02-actuators.glb", "foot", {"space": "FA-02 foot space: the pitch (FA-500-P), roll (-R) and forefoot (-F) actuators at their installed poses; pitch base eye still the old (-540, 800, 480) mm", "status": "06a pitch mapped; 06b roll/forefoot in the same GLB, unmapped until its fixes land; re-pose to the new eye expected"}),
    "foot-shells-left": ("models/foot-fa02/output/foot-fa02-shells.glb", "foot", {"space": "FA-02 left foot in leg-local metres (the FA-01 foot GLB source space)", "status": "FA-02 armour, accepted"}),
    "hip-cylinder": ("models/hip-pv01/output/hip-pv01-cylinder.glb", "hip", {"space": "PV-200 cartridge-local metres (the hip_cylinder source space)", "status": "accepted",
                                                                            "installed": {"source": "hip-cylinder-lod1", "in": "pelvis"}}),
    "hip-cylinder-lod1": ("models/hip-pv01/output/hip-pv01-cylinder-lod1.glb", "hip", {"space": "as hip-cylinder (authored LOD1)", "status": "accepted"}),
    "hip-armour-front": ("models/hip-pv01/output/hip-pv01-armour-front.glb", "hip", {"space": "robot metres; offset to pelvis-local [X, Z-9.2, -Y]", "status": "accepted", "offset": [0, -9.2, 0]}),
    # The moving band (render_frame hip_lean) is authored in the lean cradle's
    # frame: pelvis-local y 1.70 (yaw 1.39 + lean 0.31).
    "hip-armour-rear": ("models/hip-pv01/output/hip-pv01-armour-rear.glb", "hip", {"space": "robot metres; offset to pelvis-local [X, Z-9.2, -Y], the moving band to lean-cradle local", "status": "accepted",
                                                                                  "offset": [0, -9.2, 0], "frame_offsets": {"hip_lean": [0, -10.9, 0]}}),
}
ORDER = ["foot-pitch-actuator", "foot-frame-left", "foot-shells-left", "hip-cylinder", "hip-armour-front",
         "hip-armour-rear", "knee-left", "thigh-armour-left", "calf-armour-left"]
TRUST_IDS = {"foot-pitch-actuator", "hip-cylinder"}
# The PV-P60220 eye pins are authored about their own origin in the cartridge
# GLB; the game's six left-hand pins live in the pelvis (robot-content), so they map
# in the part's local frame.
LOCAL_PINS = {"source": "hip-cylinder", "node": "PV-P60220__001", "family": "PV-P60220"}
LEG_ATTACHMENT = {"assembly": "left_leg", "milestone": "structural_ready", "parent_assembly": "pelvis", "frame": "source"}
# The front guards (PV-500/501 with PV-503 pins) are craned on after both legs
# dock (HG-*, no game stage yet): shown on the pelvis from then, visual-only.
ATTACH = {"thigh-armour-left": LEG_ATTACHMENT, "knee-left": LEG_ATTACHMENT, "calf-armour-left": LEG_ATTACHMENT,
          "hip-armour-front": {"assembly": "pelvis", "milestone": "right_leg_secured", "frame": "source"}}
ATTACHMENT_IDS = {"hip-armour-front": "hip-front-guards"}
# Model assemblies (glTF extras `assembly`) left unmapped until their review
# lands: the 06b roll and forefoot actuators share the pitch actuator's GLB.
DEFERRED = {"FA-500-R": "06b roll actuator: model fixed 2026-12-22; worktop pose 9.5 mm off the model, not mapped yet",
            "FA-500-F": "06b forefoot actuator: model fixed 2026-12-22; worktop pose 8.5 mm off the model, not mapped yet"}
# Each attachment follows the leg slot its parts move with: armour by source,
# knee parts by their motion_group.
FIXED_SLOT = {"thigh-armour-left": "spar", "calf-armour-left": "shin", "hip-armour-front": "frame"}
SLOT_BY_MOTION = {"thigh": "spar", "shin": "shin"}
HARDWARE = re.compile(r"^(LG-|PV-)?[HWS]-?\d")
CONTENT_SPACES = [("hip-workshop.json", "hip"), ("leg-prototype-content.json", "leg"), ("robot-content.json", "robot")]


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


def classify(bounds):
    space = {}
    for name, label in CONTENT_SPACES:
        for uid in json.loads((PROJECT / "assets" / name).read_text()).get("sources", {}):
            space.setdefault(uid, label)
    for uid in bounds["game"]:
        space.setdefault(uid, "foot")
    families = collections.defaultdict(set)
    by_family = collections.defaultdict(set)
    for item in bounds["items"].values():
        uid = item["source_id"]
        if uid.startswith("R-") or uid not in bounds["game"]:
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
            if model.get("assembly") in DEFERRED:
                rows[base] = {"part_id": pid, "owner": model["owner"].split(".")[0], "motion": model["motion_group"],
                              "status": "deferred", "why": DEFERRED[model["assembly"]]}
                continue
            candidates = {uid for uid in by_family.get(pid, ()) if space[uid] == home}
            if base in families and space[base] == home:
                candidates.add(base)
            best = None
            for uid in sorted(candidates - used[home]):
                game = bounds["game"][uid]
                d = math.dist(model["c"], game["c"])
                ok = (d <= tolerance(game) or (overlap(model, game) >= 0.5 and max(game["s"]) >= 0.2)
                      or (sid in TRUST_IDS and uid == base and d <= 0.35))
                score = (not ok, uid != base, round(d, 6), uid)
                if best is None or score < best[0]:
                    best = (score, uid, d, ok)
            row = {"part_id": pid, "owner": model["owner"].split(".")[0], "motion": model["motion_group"]}
            if best and best[3]:
                used[home].add(best[1])
                row.update(status="mapped", source=best[1], d=round(best[2], 3), family=sorted(families[best[1]])[0])
            elif best and not (HARDWARE.match(pid) and best[2] > 0.5):
                row.update(status="older", near=best[1], d=round(best[2], 3))
            else:
                renamed = None
                for uid, fams in families.items():
                    if space[uid] != home or uid in used[home]:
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
        layout = {"foot": "game uses the FA-01 part", "hip": "game uses the pre-PV-01 blockout", "leg": "game uses the older leg part"}[home]
        return "%s %s, %.2f m away" % (layout, row["near"], row["d"])
    if status == "owner":
        return "hardware of unmapped %s" % row["owner"]
    if status == "deferred":
        return row["why"]
    if status == "duplicate":
        return "same pin as %s (the six game pins use it; R- mirrored pins keep their blockout)" % row["near"]
    if home == "hip" and HARDWARE.match(row["part_id"]):
        return "fastener of %s, which is not shown" % row["owner"]
    if home == "hip":
        return "new part; mounts on pre-PV-01 game parts, not attached until the hip build uses PV-01 geometry"
    if home == "foot":
        return "new instance; its FA-01 counterpart is already paired with another instance"
    return "new part"


def build(bounds):
    rows = classify(bounds)
    instances, unmapped, attachments = {}, {}, []
    for sid in ORDER:
        if sid in ATTACH:
            attached = {b for b, r in rows[sid].items() if r["status"] == "new" and not HARDWARE.match(r["part_id"])}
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
            for slot, nodes in sorted(groups.items()):
                entry = {"id": ATTACHMENT_IDS.get(sid, sid) if len(groups) == 1 else "%s-%s" % (sid, {"spar": "thigh", "shin": "shin"}[slot]),
                         "source": sid, **ATTACH[sid], "slot": slot}
                if not whole:
                    entry["nodes"] = nodes
                attachments.append(entry)
        for base, row in rows[sid].items():
            if row["status"] == "mapped":
                instances[row["source"]] = {"source": sid, "node": base, "frame": "source"}
            elif row["status"] == "mapped-local":
                for uid in row["sources"]:
                    instances[uid] = {"source": sid, "node": base, "frame": "local"}
            elif not (sid in ATTACH and row["status"] == "new"):
                unmapped.setdefault(sid, {})[base] = reason(sid, base, row, rows[sid])
    sources = {}
    for sid, (_, _, fields) in SOURCES.items():
        sources[sid] = {"path": "res://assets/robot-look/%s.glb" % sid, **fields}
    order = {"thigh-armour-left": 0}
    attachments.sort(key=lambda e: (order.get(e["id"], 1), e["id"]))
    registry = {"version": 1, "sources": sources, "parts": {}, "instances": dict(sorted(instances.items())),
                "attachments": attachments, "unmapped": unmapped}
    return registry, rows


def summary(registry, rows):
    lines = ["| Model | Mapped parts | Visual-only | Unmapped |", "| --- | ---: | ---: | ---: |"]
    for sid in ORDER:
        mapped = sum(1 for r in rows[sid].values() if r["status"] == "mapped") + \
            (1 if any(r["status"] == "mapped-local" for r in rows[sid].values()) else 0)
        attached = sum(len(e.get("nodes", rows[sid])) for e in registry["attachments"] if e["source"] == sid)
        lines.append("| %s | %d | %d | %d |" % (sid, mapped, attached, len(registry["unmapped"].get(sid, {}))))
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
    registry, rows = build(bounds)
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
