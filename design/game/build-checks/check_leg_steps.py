#!/usr/bin/env python3
"""Check design/legs/build-steps.csv against leg-components-detailed.csv.

Proves:
- every physical object in the detailed leg CSV is installed exactly once
  (bench parts once at the bench, each prepared assembly once on the rig);
- no step installs an unknown part, and the leg installs nothing owned by the
  foot or hip manuals;
- prerequisites exist (locally, or in the foot/hip step CSVs when written
  foot:ID / hip:ID), local ones come earlier, and there are no cycles;
- each batch of prepared installs depends on bench pages whose parts make
  exactly that many units;
- every closure (plate, cover, guard) depends on each connection it covers,
  following prerequisites across the foot and hip manuals;
- merge groups close at or after their last member; dock_ready covers every
  rig step; the calf enclosure matches the visibility column;
- bolt/pin steps carry hardware; part numbers follow the rules.
"""
import csv, re, sys
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(sys.argv[1] if len(sys.argv) > 1 else ".")
LEGS = ROOT / "design/legs"
ACTIONS = {"place", "bolt", "pin", "connect", "engage", "crane", "bench"}
errors = []
def err(msg): errors.append(msg)
def read(path):
    with open(path, newline="") as f:
        return list(csv.DictReader(f))

comp = read(LEGS / "leg-components-detailed.csv")
steps = read(LEGS / "build-steps.csv")
ext_steps = {"foot": read(LEGS / "foot-and-ankle/build-steps.csv"),
             "hip": read(ROOT / "design/torso/hip-build-steps.csv")}
ext_prereq = {k: {s["step_id"]: [x for x in s["prereq_steps"].split(";") if x] for s in v}
              for k, v in ext_steps.items()}
foot_parts = {r["part_id"] for r in read(LEGS / "foot-and-ankle/foot-components.csv")}
hip_parts = {r["part_id"] for r in read(ROOT / "design/torso/hip-components.csv")}

# ---- components
need = Counter(); assembly = Counter(); cat = {}; vis = defaultdict(set)
SHARED = re.compile(r"(H|W|S)-\d+(-[A-Z])?")
for r in comp:
    q = int(r["qty_per_leg"]); pid = r["part_id"]
    (assembly if r["category"] == "assembly" else need)[pid] += q
    cat[pid] = r["category"]; vis[pid].add(r["visibility"])
    if not re.fullmatch(r"[A-Z]+(-[A-Z])?-[A-Z]?\d+(-[A-Z])?", pid):
        err(f"part number form: {pid}")
    if r["handed"] == "yes" and not pid.endswith("-L"): err(f"handed row without -L: {pid}")
    if r["handed"] == "no" and re.search(r"-[LR]$", pid): err(f"-L/-R on a non-handed row: {pid}")
    if r["category"] == "hardware" and pid.startswith(("PV-", "FA-")): err(f"component-prefixed hardware from another manual: {pid}")
    if pid in hip_parts and not SHARED.fullmatch(pid): err(f"{pid} is also a hip part")
    if pid in foot_parts and not SHARED.fullmatch(pid): err(f"{pid} is also a foot part")

# ---- parse steps
ITEM = re.compile(r"^([A-Za-z0-9-]+)\u00d7(\d+)$")
ids = [s["step_id"] for s in steps]
if len(ids) != len(set(ids)): err("duplicate step ids")
index = {s: i for i, s in enumerate(ids)}
installed = Counter(); installed_asm = Counter(); step_items = {}
prereq = {}
for s in steps:
    sid = s["step_id"]
    if s["action"] not in ACTIONS: err(f"{sid}: action {s['action']}")
    items = Counter()
    for field in ("parts", "hardware"):
        for raw in [x for x in s[field].split(";") if x.strip()]:
            m = ITEM.match(raw.strip())
            if not m: err(f"{sid}: cannot parse '{raw}' (foreign parts are not allowed)"); continue
            pid, q = m.group(1), int(m.group(2))
            if pid in assembly: installed_asm[pid] += q
            elif pid in need: installed[pid] += q
            else: err(f"{sid}: {pid} is not in leg-components-detailed.csv")
            items[pid] += q
    step_items[sid] = items
    if s["action"] in ("bolt", "pin") and not s["hardware"].strip(): err(f"{sid}: {s['action']} without hardware")
    if s["action"] in ("place", "bolt", "pin") and not items: err(f"{sid}: {s['action']} installs nothing")
    pre = [x for x in s["prereq_steps"].split(";") if x]
    prereq[sid] = pre
    for p in pre:
        if ":" in p:
            man, pid = p.split(":", 1)
            if man not in ext_prereq or pid not in ext_prereq[man]: err(f"{sid}: external prereq {p} missing")
        elif p not in index: err(f"{sid}: prereq {p} missing")
        elif index[p] >= index[sid]: err(f"{sid}: prereq {p} does not precede it")

for pid in sorted(set(need) | set(installed)):
    if installed[pid] != need[pid]: err(f"{pid}: installed {installed[pid]}, CSV {need[pid]}")
for pid in sorted(set(assembly) | set(installed_asm)):
    if installed_asm[pid] != assembly[pid]: err(f"{pid} (prepared): installed {installed_asm[pid]}, CSV {assembly[pid]}")

def closure(sid, man=None):
    """All steps sid depends on, as 'ID' (leg) or 'foot:ID' / 'hip:ID'."""
    seen, todo = set(), [(man, p) for p in (prereq[sid] if man is None else ext_prereq[man][sid])]
    while todo:
        m, p = todo.pop()
        if ":" in p: m, p = p.split(":", 1)
        if m == "leg": m = None
        if p.endswith("-R") and m is None: p = p[:-2]  # right-leg twin of a left step
        key = p if m is None else f"{m}:{p}"
        if key in seen: continue
        seen.add(key)
        todo.extend((m, q) for q in (prereq.get(p, []) if m is None else ext_prereq[m].get(p, [])))
    return seen

# ---- prepared assemblies: batch closure makes exactly the units installed
by_id = {s["step_id"]: s for s in steps}
unit = {"LG-340": "knee-cylinder", "LG-450": "thruster-unit"}
per_unit = {}
for asm, sub in unit.items():
    per = Counter()
    for r in comp:
        if r["subassembly"] == sub and r["category"] != "assembly":
            per[r["part_id"]] += int(r["qty_per_leg"])
    # The retaining ring goes on before the bell and travels with the engine,
    # but it is cradle hardware, so its CSV row stays in thruster-cradle.
    if asm == "LG-450": per["LG-441"] = need["LG-441"]
    per_unit[asm] = Counter({k: v // assembly[asm] for k, v in per.items()})
groups = defaultdict(list)
for s in steps:
    for asm in unit:
        n = step_items[s["step_id"]].get(asm, 0)
        if n:
            bench = frozenset(p for p in closure(s["step_id"]) if p in by_id and by_id[p]["stage"] == "bench" and by_id[p]["subassembly"] == unit[asm])
            groups[(asm, bench)].append((s["step_id"], n))
for (asm, bench), installs in groups.items():
    got = Counter()
    for p in bench: got.update(step_items[p])
    units = sum(n for _, n in installs)
    want = Counter({k: v * units for k, v in per_unit[asm].items()})
    if got != want: err(f"{asm}: installs {[i for i,_ in installs]} depend on bench parts {dict(got)}, need {dict(want)}")

# ---- closures cover what they hide
COVERS = {
    "D04": ["hip:HL-06", "hip:HL-10", "hip:HL-17", "hip:HL-18", "H02", "H03", "H04", "H05", "H06", "H07", "A06", "A08"],
    "A05": ["A03", "K07", "V03", "V07"], "A07": ["A04", "K10", "V02", "V04", "V05", "V06", "V07", "H05"],
    "A30": ["A01", "A06", "K07", "V03", "V07", "V09"], "A32": ["A02", "A08", "K10", "V04", "V07", "V09", "H08"],
    # The knee cylinders' brackets go on before what covers their bolts, the upper ones before the turnover.
    "T01": ["K03", "K04"], "K01": ["C01"], "K02": ["C01"], "A01": ["K03"], "A02": ["K04"], "A13": ["K01"], "A14": ["K02"],
    "A15": ["A13", "K06", "E03", "E06", "V13"], "A17": ["A14", "K09", "E03", "E06", "V11", "V13"],
    "A22": ["A21", "A16", "A18"], "A26": ["C05", "E02", "E03", "E05", "E06", "A16", "A18"],
    "A28": ["A27", "C01"], "A11": ["A09", "S11", "A00", "K06"], "A12": ["A10", "A00", "K09"], "A25": ["A24", "S16"],
    "S01": ["foot:T04"],
}
for sid, covered in COVERS.items():
    c = closure(sid)
    for x in covered:
        if x not in c: err(f"closure {sid} does not depend on {x}")

# ---- merge groups: members by installing step; marker at or after the last member
MEMBERS = {
    "knee_cylinder_barrel": ["B01", "B02", "B03", "B06", "B07"], "knee_cylinder_rod": ["B03", "B04", "B05"],
    "thruster_unit": ["B08", "B10", "B11", "B12", "B13"],
    "shin_frame": ["S01", "S02", "S05", "S07", "K01", "K02", "K06", "K09", "A13", "A14", "A21", "A24"],
    "thigh_frame": ["S08", "S09", "S10", "S11", "S13", "S14", "S16", "H01", "H02", "H03", "H08", "K03", "K04", "K07", "K10"],
    "thigh_services": ["H04", "H05", "V01", "V02", "V05", "V06", "V08", "V09"],
    "calf_internal": ["B09", "C01", "C02", "C04", "C05", "V11", "V13", "E02", "E03", "E05", "E06", "V14"],
    "thigh_armour_brackets": ["H06", "H07", "A01", "A02", "A03", "A04"],
    "knee_guards": ["A09", "A10", "A11", "A12"],
    "calf_armour_shell": ["A15", "A16", "A17", "A18", "A22", "A23", "A25", "A26", "A27", "A28", "A29"],
    "thigh_armour_shell": ["A05", "A06", "A07", "A08", "A30", "A31", "A32", "A33", "D04", "D05"],
}
UNMERGED = ["H05", "V03", "V04", "V10", "V12", "A19", "A20"]   # flexible runs, hatches
PREPARED = ["K05", "K08", "E01", "E04"]                        # prepared units keep their own groups
marks = defaultdict(list)
for s in steps:
    for g in [x for x in s["merge_after"].split(";") if x]:
        if g not in MEMBERS: err(f"{s['step_id']}: unknown merge group {g}")
        marks[g].append(s["step_id"])
for g, members in MEMBERS.items():
    missing = [m for m in members if m not in index]
    if missing: err(f"merge group {g}: member steps {missing} missing"); continue
    if not marks[g]: err(f"merge group {g} never closes"); continue
    if index[marks[g][-1]] < max(index[m] for m in members): err(f"merge group {g} closes before its last member")
covered = set(m for ms in MEMBERS.values() for m in ms) | set(UNMERGED) | set(PREPARED)
for s in steps:
    if step_items[s["step_id"]] and s["step_id"] not in covered:
        err(f"{s['step_id']} installs leg objects but is in no merge group or exception list")

# ---- calf enclosure = calf_internal; its parts and only they are 'hidden' in the calf
calf_internal = Counter()
for m in MEMBERS["calf_internal"]: calf_internal.update(step_items[m])
for r in comp:
    if r["category"] in ("hardware", "assembly"): continue
    inside = r["part_id"] in calf_internal
    calf_row = r["subassembly"] in ("thruster-cradle", "thruster-unit") or r["part_id"] in ("LG-505", "LG-506-A", "LG-506-B", "LG-512", "LG-521", "LG-513")
    if inside and r["visibility"] != "hidden": err(f"{r['part_id']} is in calf_internal but marked {r['visibility']}")
    if calf_row and not inside and r["visibility"] == "hidden": err(f"{r['part_id']} marked hidden but not in the calf enclosure")

# ---- dock_ready (D01) covers every leg-object step except the LG-200 group
dock = closure("D01")
for s in steps:
    sid = s["step_id"]
    if sid in ("D04", "D05") or not step_items[sid] or s["stage"] in ("dock", "bench"): continue
    if sid not in dock: err(f"D01 (dock_ready) does not depend on {sid}")

# ---- report
objects = sum(need.values())
hw = sum(q for p, q in need.items() if cat[p] == "hardware")
stages = Counter(s["stage"] for s in steps)
ext = sorted({p for ps in prereq.values() for p in ps if ":" in p})
print(f"component rows {len(comp)} ({len(set(r['part_id'] for r in comp))} part numbers); physical objects {objects} "
      f"(bolts and washers {hw}, other {objects-hw}); prepared assemblies {dict(assembly)}")
print(f"steps {len(steps)}: " + ", ".join(f"{k} {v}" for k, v in stages.items()))
print(f"leg objects installed {sum(installed.values())} / {objects}; prepared installs {sum(installed_asm.values())} / {sum(assembly.values())}")
print("external prerequisites: " + ", ".join(ext))
print("merge closures: " + ", ".join(f"{g}@{','.join(v)}" for g, v in marks.items()))
print(f"closure-coverage rules checked: {len(COVERS)}")
if errors:
    print(f"FAIL: {len(errors)} problem(s)")
    for e in errors: print("  -", e)
    sys.exit(1)
print("PASS")
