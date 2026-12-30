#!/usr/bin/env python3
"""One left arm. Run with --write to refresh the two ledgers, without to check.
For the moving assembly run whole_fit.py separately. See whole.md for rig holds.
"""
import argparse
from collections import Counter, defaultdict
import csv
from functools import lru_cache
import importlib
import io
from pathlib import Path

import kit

HERE = Path(__file__).resolve().parent
SOURCES = ("bone motor ring elbow frame ram lines shells tray cooler wrist wram "
           "palm finger thumb pauldron covers").split()
MOTORS = ("motor100", "motor180", "motor260")
FINGERS = ("finger+140", "finger-140", "finger+420", "finger-420")
COPIES = dict(motor=MOTORS, finger=FINGERS, ram=("ramIn", "ramOut"),
              wram=("wramRear", "wramOuter"))

# A number always denotes the same stock even at a different tilt or in a
# different use. These are the only sealed items in the design.
SEALED = set("102 111 119 133 137 141 176 180 215 253 264 316 342 353 356 "
             "383 384 434 450 452 479 524 525 543 544 566 630".split())
LID = {"AR-182", "AR-183", "H-06020@lid"}

# In each phase use the local page range, inclusive. Unnumbered entries are
# additional operations on existing stock or equipment. A partial page keeps
# the same source ID and incurs one page allowance in all.
ORDER = [
    ("trestles", "bone.1-3 lines.1 bone.4-14 bone.15a"),
    ("bone cart", "dockBone jaws liftBone parkCart"),
    ("mast 3", "motor100.1-13 seat100 motor180.1-13 seat180 motor260.1-13 seat260"),
    ("mast 3 and split pad", "pad ring.1-9"),
    ("mast 3", "clearPad ring.10-13 stowBar ring.14-21 lines.2 bone.15b bone.16"),
    ("mast 4.5", "raise jack elbow.1-3 lines.3-4 elbow.4-5"),
    ("mast and frame cart", "inserts frame.1-12 lines.5-7 frame.13 lines.8-9 frame.14-20 elbow.6-13"),
    ("both drums and locked deck", "bear elbow.14 elbow.15"),
    ("both drums", "withdraw lower"),
    ("drums pinned straight", "ramIn.1-17 ramOut.1-17 elbow.16-17 lines.10-27 ramIn.18 checkLatches ramOut.18"),
    ("mast oil", "charge clearShoes lines.28"),
    ("drums pinned level", "recapture redock"),
    ("both drums and heel", "shells.1-11 tray.1-21 cooler.1-41 wrist.1-18 splice wrist.19-26 "
                            "wramRear.1-18 wramOuter.1-18 wrist.27-28 "
                            "wramRear.19 swivel wramOuter.19 lines.29-30 "
                            "wramRear.20 proveRear wramOuter.20 lines.31 wrist.29 "
                            "testSupply wrist.30 lines.32 ventTest cooler.42 wrist.31 form shells.12"),
    ("drums pinned level", "clearHeel"),
    ("both drums and hand fixture", "palm.1-12 finger+140.1-12 finger-140.1-12 "
                                    "finger+420.1-12 finger-420.1-12 thumb.1-10 palm.13-19"),
    ("both drums and split form", "clearHand shells.13 shells.14a hoistPair shells.14b shells.15-40"),
    ("both drums and door stands", "shells.41 unloadLinks shells.42-52 resling shells.53-54"),
    ("both drums and cuff runner", "freeDoors shells.55-62"),
    ("drums pinned level", "thumbSet holders tie glove"),
    ("mast oil", "loadRams haul straighten"),
    ("mast and travel pin", "ventMast disconnect armSupply socket rack ride"),
    ("yoke and mast", "grip release"),
    ("four yoke seats", "leave station turn tilt approach dock"),
    ("locked tongs and heels", "shoes raiseRack rear front lowerRack keys rise bolts clearBeam "
                               "connect eye100 pin100 eye180 pin180 eye260 pin260"),
    ("locked shoulder and yoke", "clamp strip pins struts open draw returnBar"),
    ("locked shoulder", "tongs backAway rest"),
    ("locked shoulder and elbow lift", "covers.1-4"),
    ("shoulder and armour stand", "pauldron.1-38"),
    ("shoulder and lifting stems", "pauldron.39-40"),
    ("shoulder", "pauldron.41-42"),
    ("locked shoulder and lift", "covers.5-6"),
]

# Control and release conditions for moves which are outside the component
# pages. No new pieces are consumed here. Chest items have their own ledger.
MOVES = {
    "dockBone": ("push bar", "Cart caught and ball seated in the open head"),
    "jaws": ("pull handle down", "Both jaws clasp the neck"),
    "liftBone": ("haul chain", "Pads clear, upright pin home, ball at 3 m"),
    "parkCart": ("push bar", "Trestles stowed at the bay"),
    "pad": ("dock split pad", "Post supported with the wrench lane open"),
    "clearPad": ("withdraw cart", "Collar tight and bar path clear"),
    "stowBar": ("hook bar", "Centre detent engaged and bar home"),
    "raise": ("haul chain", "Cap locked and ball at 4.50 m"),
    "jack": ("raise split pad", "Lower plate supported with eight driver paths clear"),
    "inserts": ("key inserts", "V and heel locked to the frame cart"),
    "bear": ("screw and pin", "V down, grip folded, both shoes loaded before lowering heel"),
    "withdraw": ("dock screw", "Both shoes pinned at 90 degrees, folded cart back in bay"),
    "lower": ("mast wheel", "Followers loaded through descent, both shoes pinned at zero"),
    "checkLatches": ("pull back", "Both ends of each first ram loop held by their ball locks"),
    "swivel": ("swing tails", "Rear tray swivels free with shoulders seated"),
    "proveRear": ("pull back", "Both collets retain each rear line"),
    "form": ("close split form", "Support ring takes the folds before the palm goes on"),
    "charge": ("mate and charge", "Both isolators shut, mast pressurised, both rams bearing"),
    "clearShoes": ("retract supports", "Retract both tongues 134 mm, run aft and nest both rails"),
    "recapture": ("screw and pin", "Advance both carriers, extend both tongues 134 mm, prove both rims loaded and pinned at 90 degrees before unloading drive"),
    "redock": ("dock screw", "Empty deck locked, heel pinned and bearing, grip folded"),
    "splice": ("crimp", "Second half of AR-359-E closed on AR-478"),
    "testSupply": ("lock and bleed", "Shaft blocked, cooler unplugged, both test sockets live"),
    "ventTest": ("vent and uncouple", "Both sockets shut, shaft lock removed, wrist centred and locked"),
    "clearHeel": ("dock screw", "Check both rim switches and pins before lowering the heel, prove deck unloaded and withdraw folded cart"),
    "clearHand": ("release fixtures", "Back tight, digit tools clear, form still supporting gaiter"),
    "hoistPair": ("lift together", "Both outriggers on hooks with all four tips through"),
    "unloadLinks": ("withdraw stirrups", "Both stops loaded at 16 degrees and four hinges secure"),
    "resling": ("take slings", "Both leaves supported with tongues back"),
    "freeDoors": ("clear stands", "All four locks seated and both slings clear"),
    "thumbSet": ("glove", "Keep both rim supports pinned, tip at 30 degrees and sweep at 41"),
    "holders": ("pin holders", "Two cuff pins seated with all four transport locks in"),
    "tie": ("slide bar", "Both end seats keyed and bar held"),
    "glove": ("close glove", "All pads on the bar, hand restrained"),
    "loadRams": ("transfer pressure", "Prove ram load, unpin and retract both tongues 134 mm, run aft and nest both rails before hauling"),
    "haul": ("haul chain", "Ball at 7.80 m"),
    "straighten": ("hold Down", "Elbow straight and travel pin home"),
    "ventMast": ("stop and vent", "Both galleries depressurised with head mated"),
    "disconnect": ("withdraw head", "Both dry breaks shut and couplings parked"),
    "armSupply": ("prove seats", "Arm sealed and bled, pump inhibited pending chest power"),
    "socket": ("prepare rim", "Cap and three pins parked, four screw and washer pairs in carriers"),
    "rack": ("ride bar", "Rack low, truck braked at left dock, both gantries open"),
    "ride": ("board and lower", "Folded yoke at the pickup stop"),
    "grip": ("grip switch", "Two toes and two live shoes loaded, extensions locked"),
    "release": ("open handle", "Mast jaws clear on the rider side"),
    "leave": ("hold lift", "Drop, advance, rise to 15 m"),
    "station": ("fly west then forward", "Braked at the turn station"),
    "turn": ("extend and yaw", "Rider west, beam high, half turn locked"),
    "tilt": ("pitch", "15 degrees out and pitch locked"),
    "approach": ("fly in", "At guide entry with both gantries clear"),
    "dock": ("hold receiver stroke", "Ball seated, cams and heels locked, travel braked"),
    "shoes": ("magnet switch", "Shoes reeled up and front rail shortened"),
    "raiseRack": ("dock button", "Both saddles locked, clip in tray, peg at 17.12 m"),
    "rear": ("jog trunnion", "Near half gripped, indexed and held at rear stop"),
    "front": ("index opposite", "Deep half gripped, indexed and held at front stop"),
    "lowerRack": ("dock button", "Track stowed, empty lift down and upper gantry shut"),
    "keys": ("advance slides", "Both halves in 590 mm with keys engaged"),
    "rise": ("lift together", "Both halves up 12 mm against cup"),
    "bolts": ("press four plungers", "Four separate 68 mm strokes seat four washers and bolts"),
    "clearBeam": ("withdraw carriers", "Rope clear, upper gantry open, empty carriers down and folded"),
    "connect": ("mate leads", "Arm plug and all three motor plugs latched"),
    "clamp": ("close draw clamp", "Runner locked and shaft supported"),
    "strip": ("open catches", "Both end seats in trays"),
    "pins": ("extract pins", "Both holders supported, two pins in trays"),
    "struts": ("raise feet", "Both holders off the shaft"),
    "open": ("reverse grip", "Thumb clear and all digits open"),
    "draw": ("run clamp", "Bar forward 2.12 m with two lift saddles catching"),
    "returnBar": ("lower fork", "Clamp clear, bar forward another 2.72 m, tools stowed"),
    "tongs": ("release grip", "Sleeves restored, toes down and retracted"),
    "backAway": ("reverse guide", "Yoke clear, crane and truck returned"),
    "rest": ("set shoulder", "Arm straight at 18.5 degrees, roll centred and supported"),
}
for motor in MOTORS:
    angle = motor[5:]
    MOVES["seat" + angle] = ("refit lower pin", f"{angle} degree motor clipped and upper eye restrained")
    MOVES["eye" + angle] = ("hold extend", f"{angle} degree eye up 20 mm into the fork")
    MOVES["pin" + angle] = ("push and clip", f"{angle} degree chest pin and both clips home")


def sequence():
    for support, steps in ORDER:
        for step in steps.split():
            if "-" in step.split(".")[-1]:
                unit, span = step.split(".")
                first, last = map(int, span.split("-"))
                for i in range(first, last + 1):
                    yield support, f"{unit}.{i}"
            else:
                yield support, step


def validate(order):
    """Reject unsafe crossings even when each local manual remains in order."""
    index = {key: i for i, key in enumerate(order)}
    if len(index) != len(order) or {k for k in index if "." not in k} != MOVES.keys():
        raise ValueError("Duplicate step or missing equipment control")
    for route in (
        "bone.3 lines.1 bone.4 bone.15a dockBone jaws liftBone parkCart",
        "pad ring.1 ring.9 clearPad ring.10 ring.13 stowBar ring.20 ring.21 lines.2 bone.15b bone.16 raise jack elbow.1",
        "elbow.3 lines.3 lines.4 elbow.4 elbow.5 inserts frame.1 frame.12 lines.5 lines.7 frame.13 lines.8 lines.9 frame.20 elbow.6",
        "elbow.13 bear elbow.14 elbow.15 withdraw lower elbow.16 elbow.17 lines.10 lines.27 charge clearShoes lines.28 recapture redock",
        "redock shells.1 shells.11 tray.20 tray.21 cooler.40 cooler.41 wrist.1 wrist.18 splice wrist.19 wrist.26 wrist.27 wrist.28 lines.29",
        "ramIn.18 checkLatches ramOut.18",
        "wramRear.19 swivel wramOuter.19",
        "wramRear.20 proveRear wramOuter.20",
        "lines.31 wrist.29 testSupply wrist.30 lines.32 ventTest cooler.42 wrist.31 form shells.12 clearHeel palm.1",
        "palm.12 thumb.10 palm.13 palm.15 palm.16 palm.17 palm.18 palm.19 clearHand shells.13 shells.14a hoistPair shells.14b shells.15",
        "shells.41 unloadLinks shells.42 shells.52 resling shells.53 shells.54 freeDoors shells.55 shells.58 shells.62 thumbSet holders tie glove",
        "glove loadRams haul straighten ventMast disconnect armSupply socket rack ride grip release leave station turn tilt approach dock",
        "dock shoes raiseRack rear front lowerRack keys rise bolts clearBeam connect clamp strip pins struts open draw returnBar tongs backAway rest covers.1 covers.2 covers.3 covers.4 pauldron.1 pauldron.42 covers.5 covers.6",
        *(f"parkCart {m}.13 seat{m[5:]} pad" for m in MOTORS),
        *(f"connect eye{m[5:]} pin{m[5:]} clamp" for m in MOTORS),
        *(f"lower {r}.16 {r}.17 elbow.16 elbow.17 {r}.18 charge" for r in COPIES["ram"]),
        *(f"wrist.26 {r}.16 {r}.18 wrist.27 wrist.28 {r}.19 lines.29 lines.30 {r}.20 lines.31" for r in COPIES["wram"]),
        *(f"palm.12 {f}.12 thumb.10" for f in FINGERS),
    ):
        keys = route.split()
        for before, after in zip(keys, keys[1:]):
            if index[before] >= index[after]:
                raise ValueError(f"{after} requires {before}")


def numbers(piece):
    for pn in kit.names(piece):
        count, remainder = divmod(len(piece.placed), len(kit.names(piece)))
        if remainder or count < 1:
            raise ValueError(f"Unequal handed stock {pn}")
        yield pn, count


def size(p):
    return "x".join(f"{v*1000:.0f}" for v in p.size)


def verify_source(name, s):
    """Match the input kit and its published list, including no-stock pages."""
    rows = []
    for page in s.pages:
        head = [page.id, page.title, page.control, page.where]
        if not s.on(page):
            rows.append(head + [""] * 11)
        for p in s.on(page):
            for pn, count in numbers(p):
                rows.append(head + [pn, kit.called(p, pn), str(count), size(p), p.made, p.job, p.joint,
                                    p.holds, p.tool, p.carry, p.ready])
    with (HERE / f"{name}.csv").open(encoding="utf-8", newline="") as stream:
        reader = csv.reader(stream)
        next(reader)
        if rows != list(reader):
            raise ValueError(f"Review {name}.csv against the kit")


def load():
    sources = {n: importlib.import_module(n).SUB for n in SOURCES}
    units = {}
    for name, s in sources.items():
        copies = COPIES.get(name, (name,))
        if len(copies) != s.units:
            raise ValueError(f"Wrong copy count for {name}")
        verify_source(name, s)
        for copy in copies:
            units[copy] = s
    # Outer fingers have single-slot cheeks and the shorter AR-569 lead.
    import finger
    short = finger.sub(short=True)
    for name in FINGERS[2:]:
        units[name] = short
    return units


def page_step(key, s, i, split):
    """Two operations straddle another machine. Account for each pickup once."""
    page = s.pages[i]
    pieces = s.on(page)
    title, control, where, result = page.title, page.control, page.where, page.see
    if key.startswith("bone.15"):
        pieces = [p for p in pieces if (p.pn in LID) == (split == "b")]
        if split == "a":
            result = "Plug parked, junction open"
        else:
            title, control, where = "Junction lid", "torque", "mast"
            result = "Both gland leads clamped and four lid screws seated"
    elif key.startswith("shells.14"):
        if split == "a":
            title, control, where = "Load outriggers", "feed screws", "stand"
            result = "Four screws in the guides with tips 5 mm through"
        else:
            pieces = []
    elif split:
        raise ValueError(f"Unrecognised split {key}")
    if key in ("lines.5", "lines.6"):
        where = "frame cart"
    if key in ("lines.7", "lines.8", "lines.9"):
        where = "mast and frame cart"
    if key == "shells.27":
        result = "Spine up 150 mm with heel space clear"
    if key == "shells.58":
        result = "All four pins seated at both stops and back at transport"
    if key == "lines.28":
        result = "Slides through 100 degrees and back to 90, mast head still connected"
    if key == "lines.30":
        result = "Four free tails through liners, second ends open"
    if key == "lines.32":
        result = "Four turns witnessed during the same test, three axes locked at centre"
    if key == "shells.13":
        result = "Both arms on the slings at the stand with guides in place"
    return page, pieces, (title, control, where, result)


@lru_cache(None)
def weight(p):
    # The default sample misses the narrow thumb lead, dished cap and wrist boot,
    # in their large bounding boxes.
    return kit.weight(p, 60000) if p.page in ("E1","E2","E3","E4","S1","S2") or p.pn in ("AR-597", "AR-184", "AR-480") else kit.weight(p)


def ledgers(units):
    order = list(sequence())
    validate([key for support, key in order])
    pages = [["step", "key", "support", "source_page", "operation", "control",
              "where", "release", "pieces", "kit_seconds", "stock"]]
    stock = [["part_no", "name", "count", "carry", "material", "kind",
              "supplied_because", "source_sizes_mm", "kg_total_est", "allocated_to"]]
    numbers_by_step = defaultdict(Counter)
    definition, sizes = {}, defaultdict(set)
    masses, consumed, progress = Counter(), Counter(), Counter()
    for step, (support, key) in enumerate(order, 1):
        if key in MOVES:
            control, release = MOVES[key]
            pages.append([step, key, support, "", "", control, "", release, 0, "", ""])
            continue
        unit, leaf = key.split(".")
        s = units[unit]
        split = leaf[-1] if leaf[-1].isalpha() else ""
        i = int(leaf.rstrip("ab")) - 1
        if i != progress[unit]:
            raise ValueError(f"Skipped or repeated page at {key}")
        page, pieces, fields = page_step(key, s, i, split)
        if split != "a":
            progress[unit] += 1
        sec = sum(map(kit.seconds, pieces)) + (0 if split == "b" else 6 + page.extra)
        allocated = Counter()
        for p in pieces:
            consumed[unit, p] += 1
            for pn, count in numbers(p):
                kind = "hardware" if not pn.startswith("AR-") else "sealed" if p.ready else "part"
                meta = kit.called(p, pn), p.carry, p.made, kind, p.ready
                if definition.setdefault(pn, meta) != meta:
                    raise ValueError(f"Conflicting stock descriptions for {pn}")
                if p.ready and max(p.size) > kit.FIST:
                    raise ValueError(f"Oversize sealed item {pn}")
                sizes[pn].add(size(p))
                numbers_by_step[pn][key] += count
                masses[pn] += count * weight(p)
                allocated[pn] += count
        pickups = " ".join(f"{pn}*{qty}" for pn, qty in allocated.items())
        pages.append([step, key, support, page.id, *fields, sum(allocated.values()), sec, pickups])
    for before, after in zip(pages[1:], pages[2:]):
        if before[5] == after[5]:
            raise ValueError(f"Repeated adjacent control at {after[1]}")
    if consumed != Counter((unit, p) for unit, s in units.items() for p in s.pieces):
        raise ValueError("Source pieces omitted or used twice")
    if progress != Counter({unit: len(s.pages) for unit, s in units.items()}):
        raise ValueError("Missing page, including controls without pickups")
    for pn, uses in sorted(numbers_by_step.items()):
        name, carry, material, kind, why = definition[pn]
        stock.append([pn, name, sum(uses.values()), carry, material, kind, why,
                      " ".join(sorted(sizes[pn])), f"{masses[pn]:.4f}",
                      " ".join(f"{key}*{qty}" for key, qty in uses.items())])
    if any(float(row[8]) <= 0 for row in stock[1:]):
        raise ValueError("Insufficient samples for a stock weight")
    if {row[0] for row in stock[1:] if row[5] == "sealed"} != {"AR-" + n for n in SEALED}:
        raise ValueError("Review the supplied list in whole.md")
    expected_time = round(sum(kit.minutes(s) * 60 for s in units.values()))
    totals = (sum(row[8] for row in pages[1:]), len(definition), sum(progress.values()),
              sum(row[9] or 0 for row in pages[1:]))
    if totals != (2447, 527, 502, 24064) or totals[-1] != expected_time:
        raise ValueError(f"Review count, timing and whole.md {totals}")
    return {"whole.csv": pages, "whole-stock.csv": stock}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    units = load()
    tables = ledgers(units)
    for name, rows in tables.items():
        out = io.StringIO()
        csv.writer(out, lineterminator="\n").writerows(rows)
        data = out.getvalue().encode("utf-8")
        path = HERE / name
        if args.write:
            path.write_bytes(data)
        elif not path.exists() or path.read_bytes() != data:
            raise SystemExit(f"{name} is stale, review and run whole.py --write")
    print("unit             pieces pages seconds   kg")
    for unit, s in units.items():
        print(f"{unit:17} {sum(len(p.placed) for p in s.pieces):4} {len(s.pages):5}"
              f" {kit.minutes(s)*60:7.0f} {sum(weight(p)*len(p.placed) for p in s.pieces):6.1f}")
    stock = tables["whole-stock.csv"][1:]
    for k in ("hardware", "part", "sealed"):
        selected = [row for row in stock if row[5] == k]
        print(k, len(selected), "numbers,", sum(row[2] for row in selected), "pieces")
    print({k: sum(row[2] for row in stock if row[3] == k) for k in ("pocket", "hand", "two-hand", "crane")})
    print("Left arm: 2447 pieces, 527 numbers, 502 pages, 24064 kit seconds,",
          len(MOVES), "additional moves,", round(sum(float(row[8]) for row in stock)), "kg estimated")


if __name__ == "__main__":
    main()
