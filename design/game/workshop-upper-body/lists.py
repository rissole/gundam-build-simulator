"""The real part lists of the chest, the boosters and the leg engine, and the shelf each part needs.

Read straight from the design's own files, so the plan can't fall behind them:
  the CSV lists beside each design   part numbers, names, counts, how each is carried, where it is fitted
  list-sizes.json                    sizes and weights measured from the same parts (measure_lists.py)
`load()` raises if the sizes were measured from other lists than the ones on disk.
Millimetres and kilograms.
"""
import csv
import json
import math
from collections import Counter, OrderedDict, defaultdict
from itertools import permutations
from pathlib import Path

from measure_lists import BOOKS, HERE, ROOT, stamp

# ---------------------------------------------------------------- furniture
# kind: (columns of 0.8 m, [(places, clear across, up, in)], built already). s c m L T t P are the hall's
# (core_storage.KINDS); the others are new and as plain. One place holds one part number.
FURNITURE = OrderedDict([
    ("h", (1, [(60, 135, 100, 520)], False)),                         # small screws: 5 across, 12 up
    ("m", (1, [(21, 235, 205, 520), (2, 365, 205, 520)], True)),
    ("c", (1, [(12, 330, 230, 520)], True)),
    ("k", (1, [(6, 385, 480, 560)], False)),                          # three shelves, halved
    ("v", (1, [(15, 142, 480, 560)], False)),                         # upright slots, three tiers of five
    ("w", (1, [(10, 142, 820, 560)], False)),                         # upright slots, two tiers of five
    ("f", (1, [(5, 142, 1700, 560)], False)),                         # upright slots, full height
    ("g", (1, [(8, 86, 1700, 560)], False)),                          # the same, narrower, for thin plates
    ("s", (1, [(3, 790, 490, 560)], True)),
    ("t", (.5, [(1, 390, 1700, 560)], True)),
    ("l", (2, [(4, 1590, 370, 560)], False)),                         # the long shelf with four levels
    ("L", (2, [(2, 1590, 760, 560)], True)),
    ("P", (2, [(1, 1590, 1590, 560)], True)),                         # the panel rack aisle 1 was given; leg engine only
    ("r", (3, [(9, 2390, 140, 560)], False)),                         # long arms for bars, nine high
    ("R", (3, [(5, 2390, 300, 560)], False)),                         # the same, five high
])
# How many of a kind's places are low, their floor under 0.75 m: whatever weighs over HEAVY goes there. The
# places of a kind count from the floor up, but the small drawers' tiers, which hold nothing heavy.
LOW = {"h": (0,), "m": (0, 2), "c": (4,), "k": (2,), "v": (5,), "w": (5,), "f": (5,), "g": (8,), "s": (1,), "t": (1,), "l": (2,),
       "L": (1,), "P": (1,), "r": (4,), "R": (2,)}
HEAVY, TINY = 25, 150                                                # kg; mm, below which a part always has a drawer
DRAWERS = ("h", "m", "c")
ROOMS = [(k, i, r[1:]) for k, (_, rooms, _) in FURNITURE.items() for i, r in enumerate(rooms)]
OVER = {"LG-642": 35}                  # mm this liner, 574 deep, may stand out past its shelf
SHARED_PAGES = {("s-test", "First light")}                            # one screen cable serves two panels: 2, where whole.csv says 4
SPARE = 3                                                            # mm between pieces in a drawer


def many(box, room):
    """How many pieces fit one place, stacked in rows, with a sixth of its height free to see and reach in."""
    best = 0
    for a, b, c in set(permutations(box)):
        if a <= room[0]-10 and b <= (room[1]*.9 if room[1] < 300 else room[1]-30) and c <= room[2]-10:
            up = max(1, int((room[1]*.85+SPARE)//(b+SPARE)))       # one alone needs only its own height
            best = max(best, int((room[0]+SPARE)//(a+SPARE))*up*int((room[2]+SPARE)//(c+SPARE)))
    return best


def cost(kind, i):
    """Metres of shelving one place takes."""
    width, rooms, _ = FURNITURE[kind]
    share = [r[0]*r[1]*r[2] for r in rooms]
    return .8*width*share[i]/sum(share)/rooms[i][0]


def allowed(part, kind, i):
    if kind == "P" and part["book"] != "engine":
        return False
    if max(part["stored"]) <= TINY and kind not in DRAWERS:
        return False
    return part["kg"] <= HEAVY or LOW[kind][i] > 0


def shelf(part):
    """(kind, room, places) with the least shelving for all of a number's pieces, or None: it stands on the floor."""
    if part["carry"] == "crane" or part["kg"] > HEAVY and part["box"][1] > 480 and part["book"] != "engine":
        return None                                                  # aisle 1 already holds two-hand pieces of 84 kg
    found = options(part)
    return found[0] if found else None


def options(part):
    """Every (kind, room, places) this number could use, cheapest first."""
    out = []
    for kind, i, room in ROOMS:
        n = many(part["stored"], room) if allowed(part, kind, i) else 0
        if n:
            places = math.ceil(part["count"]/n)
            out.append((places*cost(kind, i)*(1 if places == 1 else 1.05), kind, i, places))
    if not out:
        return []
    first = min(out)
    return [o[1:] for o in sorted(out) if o[3] <= max(first[3], 2)]


def rows(path):
    with (ROOT/path).open(encoding="utf-8") as f:
        return list(csv.DictReader(f))


def load():
    """part number -> dict(name, box, stored, kg, carry, count, uses {(book, sub): count}, station {(book, sub): where}, book)."""
    sizes = json.loads((HERE/"list-sizes.json").read_text())
    parts, problems = {}, []
    for book, folder in BOOKS.items():
        data = sizes[book]
        if data["stamp"] != stamp(book):
            problems.append(f"{folder} changed since its parts were measured: run measure_lists.py")
        listed, where, pages, title = {}, {}, Counter(), {}
        for path in sorted((ROOT/folder).glob("*.csv")):
            for r in rows(path.relative_to(ROOT)):
                if r.get("part_no") and r.get("page"):
                    listed.setdefault(r["part_no"], r)
                    where[path.stem, r["page"]] = r["where"]
                    title[path.stem, r["page"]] = r["title"]
                    pages[path.stem, r["page"], r["part_no"]] += int(r["count"])
        missing = set(listed) ^ set(data["parts"])
        if missing:
            problems.append(f"{folder}: listed or measured only: {sorted(missing)[:6]}")
        measured = {(s, g, k) for s, g, k, n in data["pages"]}
        if measured != set(pages):
            problems.append(f"{folder}: pages differ from the lists: {sorted(measured ^ set(pages))[:4]}")
        taken = Counter()
        for sub, page, k, n in data["pages"]:
            taken[sub, page, k] += n
        by_page = defaultdict(set)
        for (sub, page, k), n in taken.items():
            by_page[sub, page].add(n/pages[sub, page, k] if pages[sub, page, k] else 0)
        # A page is done once, twice or four times; one hand of a pair, and a piece two units share, count half.
        odd = [g for g, r in by_page.items() if max(r) not in (.5, 1, 2, 4) or min(r) not in (max(r), max(r)/2)]
        if odd:
            problems.append(f"{folder}: counts differ from the lists on pages {odd[:4]}")
        if (ROOT/folder/"whole.csv").exists():
            whole, mine = Counter(), Counter()
            for r in rows(Path(folder)/"whole.csv"):
                whole[r["page"], r["title"]] += int(r["pieces"] or 0)*int(r.get("units") or 1)
            for (sub, page, k), n in taken.items():
                mine[page, title[sub, page]] += n
            differ = [g for g in mine if mine[g] != whole[g] and g not in SHARED_PAGES]
            if differ:
                problems.append(f"{folder}: pieces differ from whole.csv on {differ[:4]}")
        for sub, page, k, n in data["pages"]:
            m, r = data["parts"].get(k), listed.get(k)
            if not m or not r:
                continue
            p = parts.setdefault(k, dict(name=r["name"], box=m["box"], stored=m.get("coil", m["box"]), kg=m["kg"], coil="coil" in m,
                                         carry=r["carry"], count=0, uses=Counter(), at=defaultdict(Counter), book=book, made=r["material"]))
            p["box"] = [max(a, b) for a, b in zip(p["box"], m["box"])]
            p["kg"] = max(p["kg"], m["kg"])
            if not p["coil"]:
                p["stored"] = [v-OVER.get(k, 0) if v > 560 else v for v in p["box"]]
            p["count"] += n
            p["uses"][book, sub] += n
            p["at"][book, sub][where[sub, page]] += n
    return parts, problems


def hardware(k):
    """Shared screws, washers, nuts, pins and rings carry no section's letters."""
    return not k.startswith(("CH-", "BP-", "LG-"))


if __name__ == "__main__":
    parts, problems = load()
    print(*problems, sep="\n")
    for b in BOOKS:
        own = [p for p in parts.values() if any(u[0] == b for u in p["uses"])]
        print(b, len(own), "numbers", sum(n for p in own for u, n in p["uses"].items() if u[0] == b), "pieces",
              round(sum(p["kg"]*n for p in own for u, n in p["uses"].items() if u[0] == b)), "kg")
    kinds, floor = Counter(), []
    for k, p in parts.items():
        s = shelf(p)
        if s:
            kinds[(s[0], s[1], "hw" if hardware(k) else p["book"])] += s[2]
        else:
            floor.append((p["book"], k, p["name"], p["box"], p["kg"], p["count"], p["carry"]))
    for key, n in sorted(kinds.items()):
        w, rooms, _ = FURNITURE[key[0]]
        print(key, n, "places", round(n*cost(*key[:2])/.8, 1), "columns")
    print("floor", Counter(f[0] for f in floor), "pieces", {b: sum(f[5] for f in floor if f[0] == b) for b in BOOKS})
    print("several places", sum(1 for p in parts.values() if (shelf(p) or (0, 0, 0))[2] > 1))
