#!/usr/bin/env python3
"""Prove build-steps.csv installs every object of foot-components.csv exactly once.

Usage: python3 check_build_steps.py <repo root>
Checks:
  1. Per part_id, installed quantity == quantity in foot-components.csv (no missing, no extra).
  2. Hardware per use: each step's {uses: ...} tag names hardware.csv uses; its bolts and
     washers match those uses' IDs and counts; per-use totals equal hardware.csv.
  3. Prepared bench subassemblies (@name) are mounted exactly once, after their last bench step.
  4. Step IDs unique; prerequisites exist and come earlier (row order is a valid build order).
  5. Allowed action/station values; every installing step names known merge group(s).
     Groups close when their last member is installed, in any order, so no order is checked.
  6. Objects the foot inventory lists but another design installs (EXTERNAL) appear in no step.
"""
import csv, re, sys, collections
from pathlib import Path

root = Path(sys.argv[1])
pkg = root / "design/legs/foot-and-ankle"
comp = list(csv.DictReader(open(pkg / "foot-components.csv")))
hw_uses = {r["use"]: r for r in csv.DictReader(open(pkg / "hardware.csv"))}
steps = list(csv.DictReader(open(pkg / "build-steps.csv")))

errors = []
# Foot-inventory objects installed by another design (cross-component rule, 2026-12-20).
EXTERNAL = {"Shin flange": "leg design, shin-bolt step"}
GROUPS = {"rear-frame", "rear-fittings", "ring", "adapter", "forefoot-frame", "pitch-actuator",
          "roll-actuator", "forefoot-actuator", "junction-box", "rear-sole", "forefoot-sole",
          "heel-cover", "upper-plate", "toe-cap", "inner-guard", "outer-guard", "unmerged"}
ACTIONS = {"place", "bolt", "pin", "connect", "engage", "crane", "bench"}
STATIONS = {"rig", "bench", "leg-rig"}

expected = collections.Counter()
for r in comp:
    expected[r["part_id"]] += int(r["qty_per_leg"])
external = collections.Counter()
for name in EXTERNAL:
    r = hw_uses[name]
    external[r["bolt_id"]] += int(r["quantity_per_foot"])
    external[r["washer_id"]] += int(r["quantity_per_foot"])
total_expected = sum(expected.values())

def items(field):
    out = []
    for tok in filter(None, (t.strip() for t in field.split(";"))):
        m = re.fullmatch(r"(@?[A-Za-z0-9-]+)×(\d+)", tok)
        if not m:
            errors.append(f"bad token {tok!r}")
            continue
        out.append((m.group(1), int(m.group(2))))
    return out

installed = collections.Counter()
use_totals = collections.Counter()
mounts = collections.Counter()
order = {}
bench_last = {}
for i, s in enumerate(steps):
    sid = s["step_id"]
    if sid in order:
        errors.append(f"duplicate step {sid}")
    order[sid] = i
    if s["action"] not in ACTIONS:
        errors.append(f"{sid}: action {s['action']!r}")
    if s["station"] not in STATIONS:
        errors.append(f"{sid}: station {s['station']!r}")
    if s["action"] == "bench":
        bench_last[s["subassembly"]] = sid
    for pre in filter(None, s["prereq_steps"].split(";")):
        if pre not in order:
            errors.append(f"{sid}: prereq {pre} missing or not earlier")
    for pid, n in items(s["parts"]):
        if pid.startswith("@"):
            mounts[pid[1:]] += n
        else:
            installed[pid] += n
    hw = items(s["hardware"])
    for pid, n in hw:
        installed[pid] += n
    tag = re.search(r"\{uses: ([^}]*)\}", s["notes"])
    if hw and not tag:
        errors.append(f"{sid}: hardware without a uses tag")
    if tag:
        want = collections.Counter()
        for part in tag.group(1).split("|"):
            name, n = part.rsplit("×", 1)
            name, n = name.strip(), int(n)
            if name not in hw_uses:
                errors.append(f"{sid}: unknown use {name!r}")
                continue
            use_totals[name] += n
            want[hw_uses[name]["bolt_id"]] += n
            want[hw_uses[name]["washer_id"]] += n
        if want != collections.Counter(dict(hw)):
            errors.append(f"{sid}: hardware {dict(hw)} != uses {dict(want)}")

# 1. objects
for pid in sorted(set(expected) | set(installed)):
    if expected[pid] - external[pid] != installed[pid]:
        errors.append(f"{pid}: expected {expected[pid] - external[pid]} here, installed {installed[pid]}")
# 2. uses
for name, r in hw_uses.items():
    want_n = 0 if name in EXTERNAL else int(r["quantity_per_foot"])
    if use_totals[name] != want_n:
        errors.append(f"use {name!r}: {use_totals[name]} installed here, expected {want_n}")
# 3. prepared subassemblies
for name, last in bench_last.items():
    if mounts[name] != 1:
        errors.append(f"@{name} mounted {mounts[name]} times")
for name in mounts:
    if name not in bench_last:
        errors.append(f"@{name} has no bench steps")
def ancestors(sid, seen=None):
    seen = set() if seen is None else seen
    for pre in filter(None, steps[order[sid]]["prereq_steps"].split(";")):
        if pre in order and pre not in seen:
            seen.add(pre)
            ancestors(pre, seen)
    return seen
for s in steps:
    for pid, _ in items(s["parts"]):
        if pid.startswith("@") and pid[1:] in bench_last and bench_last[pid[1:]] not in ancestors(s["step_id"]):
            errors.append(f"{s['step_id']}: mounts {pid} without depending on {bench_last[pid[1:]]}")
# 5. merge groups (membership only)
members = collections.Counter()
for s in steps:
    installs = [p for p, _ in items(s["parts"]) + items(s["hardware"]) if not p.startswith("@")]
    gs = [g for g in s["merge_group"].split("+") if g]
    if installs and not gs:
        errors.append(f"{s['step_id']}: installs objects but names no merge group")
    for g in gs:
        if g not in GROUPS:
            errors.append(f"{s['step_id']}: unknown merge group {g}")
        members[g] += 1
for g in GROUPS - set(members):
    errors.append(f"merge group {g} has no members")

# report
by_stage = collections.OrderedDict()
for s in steps:
    st = by_stage.setdefault(s["stage"], collections.Counter())
    st["steps"] += 1
    st[s["station"]] += 1
    st["objects"] += sum(n for p, n in items(s["parts"]) + items(s["hardware"]) if not p.startswith("@"))
print(f"components: {len(comp)} rows, {total_expected} objects, {len(expected)} part IDs")
print(f"steps: {len(steps)}  installed here: {sum(installed.values())} + elsewhere {sum(external.values())} = {sum(installed.values()) + sum(external.values())}  hardware uses: {len(use_totals)}/{len(hw_uses)}")
print("actions:", dict(collections.Counter(s["action"] for s in steps)))
for st, c in by_stage.items():
    print(f"  {st:18} steps {c['steps']:3}  objects {c['objects']:4}  rig {c['rig']:2} bench {c['bench']:2} leg-rig {c['leg-rig']:2}")
print("prepared subassemblies:", {k: f"{v} -> mounted once" for k, v in bench_last.items()})
print("merge groups (member steps):", ", ".join(f"{g} {n}" for g, n in members.items()))
print(f"installed by other designs: {sum(external.values())} objects ({', '.join(f'{k}: {v}' for k, v in EXTERNAL.items())})")
if errors:
    print(f"FAIL: {len(errors)} problem(s)")
    for e in errors:
        print("  -", e)
    sys.exit(1)
print("PASS: every object installed exactly once (here or by its named design); every hardware use reconciled; order, prepared mounts and merge membership valid")
