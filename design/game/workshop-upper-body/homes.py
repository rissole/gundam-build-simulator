"""Which furniture each job's parts need, with the fewest columns. Used by plan.py; prints the count alone.

A job is the sub-assemblies built at one place, one after another. Each part number gets the cheapest place
it fits (lists.py). Then columns are taken away one at a time for as long as every number still finds a
place of its own, in the same or a roomier kind.
"""
import math
from collections import Counter, OrderedDict, defaultdict

from lists import FURNITURE, HEAVY, LOW, cost, hardware, load, options, shelf

JOBS = OrderedDict([
    ("chest frame", "base mounts skeleton neck dock coreframe"),
    ("cockpit", "wheels floor cage seat sticks pedals door screens"),
    ("chest armour", "hubmotor turn sockets backs front top intake hatch belly"),
    ("booster engines", "pump chamber thrust bell band"),
    ("booster frame", "spine arms swivel gears beam lines neck"),
    ("booster tops", "shells topframe fan fins nose brow"),
    ("leg engines", "engine"),
])
# Bulky and fetched once: the blankets and the liner stand in aisle 5, so the engines' other parts share aisle 1.
FAR = {"LG-643": "engine blankets", "LG-642": "engine blankets"}
JOB = {("engine" if s == "engine" else "pack" if j.startswith("booster") else "chest", s): j for j, v in JOBS.items() for s in v.split()}


def job(k, p, bank=()):
    """Shared screws used by two sections are in the bank; one section's own are at the mouth of its aisle."""
    if k in bank:
        return "bank"
    if k in FAR:
        return FAR[k]
    where = max(p["uses"], key=lambda u: (p["uses"][u], u))
    if not hardware(k):
        return JOB[where]
    return {"chest": "chest screws", "pack": "booster screws", "engine": "leg engines"}[where[0]]


def assign(keys, choice, have, heavy):
    """Give every number its places from `have` columns of each kind, or None. Heavy ones take low places only."""
    low = {(k, i): n*LOW[k][i] for k, n in have.items() for i in range(len(FURNITURE[k][1]))}
    high = {(k, i): n*(r[0]-LOW[k][i]) for k, n in have.items() for i, r in enumerate(FURNITURE[k][1])}
    out = {}
    for k in sorted(keys, key=lambda k: k not in heavy):
        for kind, i, n in choice[k]:
            a, b = low.get((kind, i), 0), high.get((kind, i), 0)
            if a >= n if k in heavy else a+b >= n:
                up = 0 if k in heavy else min(n, b)
                high[kind, i] = b-up
                low[kind, i] = a-(n-up)
                out[k] = kind, i, n
                break
        else:
            return None
    return out


def solve(parts, keys):
    """(columns of each kind, number -> place)."""
    choice = {k: options(parts[k]) for k in keys}
    heavy = {k for k in keys if parts[k]["kg"] > HEAVY}
    have = Counter()
    want, weighty = Counter(), Counter()
    for k in keys:
        kind, i, n = choice[k][0]
        want[kind, i] += n
        weighty[kind, i] += n*(k in heavy)
    for (kind, i), n in want.items():
        have[kind] = max(have[kind], math.ceil(n/FURNITURE[kind][1][i][0]), math.ceil(weighty[kind, i]/max(1, LOW[kind][i])))
    orders = [sorted(keys, key=lambda k: (len(choice[k]), -max(parts[k]["stored"]), k)),
              sorted(keys, key=lambda k: (-min(o[2]*cost(o[0], o[1]) for o in choice[k]), k))]
    width = lambda h: sum(FURNITURE[k][0]*n for k, n in h.items())

    def good(h):
        return next((a for a in (assign(o, choice, h, heavy) for o in orders) if a), None)

    best = good(have)
    assert best is not None
    while True:
        tries = []
        for a in [k for k, n in have.items() if n]:
            less = Counter(have)
            less[a] -= 1
            tries.append((width(less), len(+less), less))
            for b in FURNITURE:
                if b != a and FURNITURE[b][0] < FURNITURE[a][0]:
                    more = Counter(less)
                    more[b] += 1
                    tries.append((width(more), len(+more), more))
        for w, _, h in sorted(tries, key=lambda t: t[:2]):
            a = good(h) if w < width(have) else None
            if a:
                have, best = +h, a
                break
        else:
            return have, best


def plan(bank=()):
    parts, problems = load()
    groups, floor = defaultdict(list), []
    for k, p in sorted(parts.items()):
        if k in bank:
            continue
        (groups[job(k, p)] if shelf(p) else floor).append(k)
    return parts, problems, {g: solve(parts, ks) for g, ks in groups.items()}, floor


if __name__ == "__main__":
    parts, problems = load()
    both = [k for k, p in parts.items() if hardware(k) and len({b for b, _ in p["uses"]}) > 1]
    print(*problems, "used by two sections:", len(both))
    parts, _, done, floor = plan(set(both))
    for g, (have, a) in sorted(done.items()):
        print(g, len(a), "numbers", sum(FURNITURE[k][0]*n for k, n in have.items()), "columns", dict(have))
    print("all", sum(FURNITURE[k][0]*n for have, _ in done.values() for k, n in have.items()), "floor", len(floor))
