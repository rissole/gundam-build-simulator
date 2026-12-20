"""Check design/torso/hip-build-steps.csv (r2) against design/torso/hip-components.csv.

Checks: conservation (every object exactly once; PV-200 = six prepared placements of
six PV-201 roots; each prepared child placed once); ids/actions/stages; prerequisites
exist and come earlier (external `leg:` ids allowed); render frames and the moving
members that must stay separate; allocation table; one washer per bolt; captive rows;
slot counts per owner; state gates; pacing in both bolt modes.
"""
import csv, re, sys
from collections import Counter, defaultdict, OrderedDict

root = sys.argv[1] if len(sys.argv) > 1 else "."
comp = list(csv.DictReader(open(f"{root}/design/torso/hip-components.csv")))
steps = list(csv.DictReader(open(f"{root}/design/torso/hip-build-steps.csv")))
errors = []
expected = Counter()
for r in comp:
    if r["part_id"] != "PV-200": expected[r["part_id"]] += int(r["qty"])
print(f"components: {len(comp)} rows, {sum(expected.values())} physical objects (PV-200 assembly row excluded)")

STAGES = ["hip_frame","hip_waist","hip_armour","pelvis","hip_cylinders_a","left_leg_dock",
          "hip_cylinders_b","right_leg_dock","hip_guards"]
ACTIONS = {"place","bolt","pin","connect","engage","crane","bench"}
TOOLS = {"staged","hands","two_hands","torque_wrench","captive_fasten","jig_spanner","rig_control",
         "gantry_control","leg_rig","captive","crane"}
OWNERS = {"pelvis","hip_keel","hip_socket_l","hip_socket_r","hip_yaw","hip_lean","hip_cylinder",
          "front_guard_l","front_guard_r"}
PREPARED = {"PV-110-L","PV-110-R","PV-105","PV-310","PV-320","PV-500-L","PV-500-R"}
MOVING = {"PV-115","PV-303","PV-313","PV-208","PV-207","PV-511","PV-330","PV-300","PV-403",
          "PV-402","PV-510-L","PV-510-R","PV-P60220","PV-P40120"}
ITEM = re.compile(r"^(?P<id>[A-Z0-9-]+)×(?P<n>\d+)(?P<tag> \((prepared|captive)\))?$")
HW = ("PV-H","W-","PV-P","S-","H-")

def items(s, col):
    for i in filter(None, s[col].split(";")):
        m = ITEM.match(i.strip())
        if not m: errors.append(f"{s['step_id']}: bad item '{i}'"); continue
        yield m["id"], int(m["n"]), (m["tag"] or "").strip(" ()")

installed, where, prepared = Counter(), defaultdict(list), Counter()
slots = Counter()          # physical slots per owner assembly
order = {}
for dup, n in Counter(s["step_id"] for s in steps).items():
    if n > 1: errors.append(f"duplicate step id {dup}")
for i, s in enumerate(steps):
    sid = s["step_id"]; order[sid] = i
    if s["stage"] not in STAGES: errors.append(f"{sid}: unknown stage {s['stage']}")
    if s["action"] not in ACTIONS: errors.append(f"{sid}: unknown action {s['action']}")
    if s["tool"] not in TOOLS: errors.append(f"{sid}: unknown tool {s['tool']}")
    if s["subassembly"] not in OWNERS: errors.append(f"{sid}: unknown owner {s['subassembly']}")
    if s["action"] == "crane" and "seat_holds" in s["notes"] and "false" in s["notes"]:
        errors.append(f"{sid}: seat_holds false is not allowed (user rule 2026-12-19)")
    for col in ("parts","hardware"):
        for pid, n, tag in items(s, col):
            if tag == "prepared" or pid == "PV-200":
                prepared[pid] += n; slots[s["subassembly"]] += n; continue   # child slot in the parent
            installed[pid] += n; where[pid].append(sid); slots[s["subassembly"]] += n
            if (col == "hardware") != pid.startswith(HW): errors.append(f"{sid}: {pid} in wrong column")
            if tag == "captive" and s["tool"] != "captive_fasten": errors.append(f"{sid}: captive hardware needs captive_fasten")
            frame, _, group = s["merge_after"].partition(":")
            if not s["merge_after"]: errors.append(f"{sid}: {pid} has no render frame")
            elif pid in MOVING and group != "separate": errors.append(f"{sid}: moving {pid} batched into {s['merge_after']}")
            elif frame != s["subassembly"]: errors.append(f"{sid}: frame {frame} differs from owner {s['subassembly']}")
for pid in sorted(set(expected) | set(installed)):
    if expected[pid] != installed[pid]:
        errors.append(f"{pid}: expected {expected[pid]}, installed {installed[pid]} ({', '.join(where[pid])})")
if prepared["PV-200"] != 6 or installed["PV-201"] != 6: errors.append("six cylinder placements need six PV-201 roots")
for pid in PREPARED:
    if prepared[pid] != 1: errors.append(f"{pid}: prepared child placed {prepared[pid]} times")

rank = {st: i for i, st in enumerate(STAGES)}
external, gates = [], defaultdict(list)
for s in steps:
    for p in filter(None, s["prereq_steps"].split(";")):
        if p.startswith("leg:"): external.append((s["step_id"], p)); continue
        if p not in order: errors.append(f"{s['step_id']}: unknown prereq {p}"); continue
        if order[p] >= order[s["step_id"]]: errors.append(f"{s['step_id']}: prereq {p} not earlier")
        if rank[steps[order[p]]["stage"]] > rank[s["stage"]]: errors.append(f"{s['step_id']}: prereq {p} in a later stage")
        src = steps[order[p]]
        if src["action"] in ("engage","connect","bench") and not src["parts"] and (s["parts"] or s["hardware"]):
            gates[p].append(s["step_id"])

def hw(sids, pid):
    return sum(n for s in steps if s["step_id"] in sids for q, n, _ in items(s, "hardware") if q == pid)
alloc = [("pedestal",["HF-02"],"PV-H36120",8),("braces",["HF-03","HF-04"],"PV-H36120",8),
    ("housings",["HF-15","HF-16"],"PV-H36160",4),("liners",["HF-06","HF-11"],"H-12040",16),
    ("baseplate",["HW-01"],"PV-H24080",12),("base ring",["HW-03"],"PV-H24080",24),
    ("upper ring",["HW-11"],"PV-H24080",24),("pinion",["HW-04"],"PV-H24080",4),
    ("yaw stops",["HW-05"],"PV-H24080",4),("trunnion caps",["HW-17"],"PV-H24080",8),
    ("outriggers",["HF-17","HF-18"],"PV-H24080",16),("keel",["HF-23"],"PV-H24080",4),
    ("guard brackets",["HA-01"],"PV-H24080",8),("outer hinges",["HA-02"],"PV-H24080",4),
    ("keys",["HW-19"],"H-12040",8),("lean stops",["HW-13"],"H-12040",4),
    ("guard panels",["HG-02","HG-06"],"H-12040",8),
    ("captive armour",["HA-03","HA-04","HA-05","HA-06","HA-07","HA-08","HL-19","HR-19"],"S-24090",40),
    ("ring bolts",["HL-02","HL-03","HR-02","HR-03"],"PV-H24140",8),("stop cage",["HL-04","HR-04"],"PV-H12060",8),
    ("eye pins",["HL-06","HL-10","HL-14","HR-06","HR-10","HR-14"],"PV-P60220",12),("lean pins",["HW-18"],"PV-P40120",4)]
for label, sids, pid, n in alloc:
    if hw(sids, pid) != n: errors.append(f"allocation {label}: got {hw(sids, pid)}, want {n}")
for s in steps:
    it = Counter(); cap = Counter()
    for pid, n, tag in items(s, "hardware"):
        it[pid] += n; cap[tag] += n
    for w, pres in (("W-36",("PV-H36",)),("W-24",("PV-H24","S-24")),("W-12",("PV-H12","H-12"))):
        b = sum(v for k, v in it.items() if k.startswith(pres))
        if it[w] != b: errors.append(f"{s['step_id']}: {b} bolts need {b} {w}, got {it[w]}")

# pacing: loose hardware 5 s/item (pocket switching, 20-item stack restocks);
# captive pair 3 s; hand part 12 s; two-hand 30 s; prepared cartridge 60 s (jig
# beside the gantry lift); crane trip 120 s; control 10 s; page 15 s; staged root 0.
# Pattern mode: "[pattern]" circles cost the first two pairs by hand + 1 s per pair.
def secs(s, pattern):
    if s["tool"] == "staged": return 0
    if s["action"] == "crane": return 135
    t = 15
    loose = [(pid, n) for pid, n, tag in items(s, "hardware") if tag != "captive"]
    if pattern and "[pattern]" in s["notes"]:
        pairs = sum(n for pid, n in loose if pid.startswith(("PV-H","H-","S-")))
        t += 4 * 5 + (pairs - 2) * 1
    else:
        t += 5 * sum(n for _, n in loose)
    t += 3 * sum(n for pid, n, tag in items(s, "hardware") if tag == "captive" and pid.startswith(("PV-H","S-","H-")))
    for pid, n, tag in items(s, "parts"):
        t += (60 if pid == "PV-200" else 30 if s["tool"] == "two_hands" or tag else 12) * n
    if s["action"] in ("engage","connect","bench") and not s["parts"]: t += 10
    return t
pace = OrderedDict((st, [0,0,0,0,0,0]) for st in STAGES)
for s in steps:
    p = pace[s["stage"]]
    p[0] += 1 if s["tool"] != "staged" else 0
    p[1] += sum(n for col in ("parts","hardware") for pid, n, tag in items(s, col) if tag != "prepared" and pid != "PV-200")
    p[2] += sum(n for pid, n, tag in items(s, "hardware") if tag != "captive")
    p[3] += s["action"] == "crane"
    p[4] += secs(s, False); p[5] += secs(s, True)
print(f"steps: {len(steps)} rows ({sum(1 for s in steps if s['tool']=='staged')} staged roots, no page); actions {dict(Counter(s['action'] for s in steps))}")
print(f"installed objects: {sum(installed.values())} (hardware {sum(v for k,v in installed.items() if k.startswith(HW))}, captive-fastened {sum(n for s in steps for _,n,t in items(s,'hardware') if t=='captive')})")
print("stage              pages objects pickups crane  min(per-object)  min(pattern)")
tot = [0]*6
for st, p in pace.items():
    print(f"{st:18s}{p[0]:6d}{p[1]:8d}{p[2]:8d}{p[3]:6d}{p[4]/60:12.1f}{p[5]/60:14.1f}")
    tot = [a+b for a, b in zip(tot, p)]
print(f"{'total':18s}{tot[0]:6d}{tot[1]:8d}{tot[2]:8d}{tot[3]:6d}{tot[4]/60:12.1f}{tot[5]/60:14.1f}")
print("slots per owner (physical objects + child slots): " + ", ".join(f"{k} {v}" for k, v in sorted(slots.items())))
print(f"state gates ({len(gates)} control rows gate placements): " + "; ".join(f"{g}->{','.join(v)}" for g, v in gates.items()))
print("external prerequisites: " + ", ".join(f"{a}<-{b}" for a, b in external))
frames = Counter(s["merge_after"] for s in steps if s["merge_after"])
print("render frame:group rows: " + ", ".join(f"{k}({v})" for k, v in sorted(frames.items())))
if errors:
    print(f"FAIL: {len(errors)} problems"); [print("  " + e) for e in errors]; sys.exit(1)
print("PASS: every object installed exactly once; prerequisites ordered; moving members separate; allocations match")
