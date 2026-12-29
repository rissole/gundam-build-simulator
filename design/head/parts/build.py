#!/usr/bin/env python3
"""The whole head in the order it is built: which page comes when, how much there is of everything, and whether a driver, an eye and a hand get at each piece on the stand.
    python3 -B design/head/parts/build.py              order, counts, minutes and weight: writes build.csv
    python3 -B design/head/parts/build.py reach        every screw and piece fitted on the stand: a driver's way, and a place to stand that sees it (some minutes)
    python3 -B design/head/parts/build.py reach frame top      only the steps of these files
    python3 -B design/head/parts/build.py places             sockets, handles, knobs: seen from the floor"""
import csv, importlib, math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit
ARGS = sys.argv[1:]; sys.argv = sys.argv[:1]
# --- the order ------------------------------------------------------------------------------------------------------------
# (file, page on the stand or "", bench pages built just before it, which come in with it)
STEPS = [
    ("frame", "set", ["hub"]), ("frame", "stand", ["dress", "feet", "lintel", "slide", "brace"]), ("frame", "shelf", []),
    ("wiring", "", ["tub", "nose", "inlet", "boards", "coils", "rotor", "fanon", "lid"]), ("wiring", "mount", []), ("wiring", "", ["ends", "socket"]), ("wiring", "run", []),
    ("bridge", "keepers", []),
    ("camera", "", ["foot", "table", "worm", "saddle", "lens", "leaves", "iris", "irismotor", "barrel", "sensor", "rods", "focus", "housing", "lamps", "signal", "cap"]),
    ("latch", "posts", ["lugs", "hold"]), ("latch", "catches", ["jaw", "pawl", "second"]),
    ("top", "hangr", ["right"]), ("top", "hangl", ["left"]), ("top", "down", ["beams", "arches", "crest", "sills", "roof", "ledge"]), ("top", "ring", []), ("top", "brow", []),
    ("range", "", ["foot", "hinge", "catch", "mast", "sender", "receiver", "aim", "prism", "house", "window", "join"]),
    ("guards", "hoops", []), ("bowl", "rings", []), ("bowl", "back", []), ("bowl", "flank", []), ("bowl", "front", []), ("bowl", "stud", []),      # top.md says why in this order
    ("guards", "low", []), ("guards", "mid", []), ("guards", "top", []), ("bowl", "brow", []),
    ("again", "", ["second"]),
    ("bridge", "", ["ribs", "pads", "runners", "latch", "mounts", "plug", "angle", "eyes", "finder"]), ("bridge", "lift", []), ("bridge", "leads", []), ("bridge", "home", []),
    ("try", "mast", []), ("wiring", "plugin", ["ring", "pins"]),
    ("face", "hangf", ["mask", "cheeks", "door", "strap"]), ("face", "hangm", []), ("latch", "stop", []), ("try", "shut", []), ("bowl", "roof", []), ("crest", "", ["core", "skin", "yoke"])]
# What was built on the bench earlier and comes in on this page: (file, its pages)
BRINGS = {("wiring", "mount"): [("wiring", ["tub", "nose", "inlet", "boards", "coils", "rotor", "fanon", "lid"])], ("wiring", "run"): [("wiring", ["ends", "socket"])],
          ("bridge", "home"): [("bridge", ["ribs", "pads", "runners", "latch", "mounts", "plug", "angle", "eyes", "finder"]), ("camera", None), ("range", None)]}
PARKED = [("crest", "nut"), ("crest", "fly")]     # on the robot: waits for the user's way to fit the head
# Waits that a file's own pages can't say: a page, and the pages that have to be done before it.
AFTER = {("latch", "stop"): [("face", "hangf"), ("face", "hangm")],         # the rod goes in once both halves of the face hang
         ("bowl", "roof"): [("bridge", "home"), ("top", "down")],           # the roof shuts over both
         ("bowl", "brow"): [("guards", "top")],
         ("bowl", "stud"): [("bowl", "front")]}
# Pieces that go in before the rest of their page, so that reach looks for them with the rest not there yet. The dowels are tapped into the open post caps and the top comes down onto them.
FIRST = {("top", "down"): ["D-1040"]}
# The power try uses wiring.plugin, the same operation checked by wiring.py.
TRIES = {
    "mast": ("Mast up", "swing", "Swing the mast up by its rungs.", "The mast clicks behind the brow slot", "rungs → brow slot → upright click"),
    "plugin": ("Power", "push and turn", "Push the stand’s neck plug into the socket and turn the ring.", "Three lamps light, the fan starts and both eyes turn to you", "neck plug → keyed socket → ring clicks"),
    "shut": ("Shut the face", "pull, press, draw", "Pull the strap, press the yellow tab, then draw the mask by its left cheek.", "The eyes become slits, then the mask snaps shut", "strap → upper catch → click, tab → down, left cheek → lower catch → click")
}

def trial(key):
    title, control, goal, see, glow = TRIES[key]
    return kit.Page(key, title, control, "stand", goal, see, kind="test", extra=15)

def second_eye(sub):
    # Start the independent sensor plate beside the lens. Fit its three pillars
    # before the lamp strips so both complete stacks stay on one page each.
    parts = [p for g in sub.pages for p in sub.on(g)]
    def advance(numbers, before):
        picked = [p for p in parts if p.pn in numbers]
        for p in picked: parts.remove(p)
        i = next(i for i,p in enumerate(parts) if p.page == before)
        parts[i:i] = picked
    advance({"HD-633","HD-634","HD-635"}, "leaves")
    advance({"HD-657"}, "lamps")
    stages = [
        (24, "Second camera foot", "press and wind", "Fit the lock pin, table and worm."),
        (47, "Saddle and glass", "bolt and drop in", "Finish the motor and saddle, stack the glasses and seat the board plate."),
        (71, "Iris and barrel", "lay and turn", "Fit the iris, close the barrel and seat the front glass."),
        (95, "Focus slide", "slide and pin", "Fit the picture board, guide rods and focus screw."),
        (117, "Housing and lamps", "clamp and plug", "Fit the gears, housing, pillars and lamp carrier."),
        (139, "Second camera test", "wind and run", "Fit the lamp strips, signal board and cap, then plug in the camera.")]
    count = 0
    for i,(end,title,control,goal) in enumerate(stages,1):
        batch = []
        while count < end:
            piece = parts.pop(0)
            count += len(piece.placed)
            batch.append(piece)
        assert count == end and end - (stages[i-2][0] if i>1 else 0) <= 24, (title,count)
        yield "camera", kit.Page(f"again{i}",title,control,"bench",goal,"",extra=15 if i==6 else 0),batch
    assert not parts

def kind(g):
    import re
    return re.sub(r"\b(?:bolts?|(?:set )?screws?(?: in)?|torque|driver|spanner|hex key|wind in)\b", "screw", g.control)

# --- the game -------------------------------------------------------------------------------------------------------------
FLOOR, EYES, REACH, BODY, TALL = 14.65, (1.63, .93), 2.35, .26, (1.70, 1.0)     # player_controller.gd; the stand's floor in robot heights
DECKS = [0]+[.45+.25*i for i in range(7)]                                       # floor, then the mobile platform's deck
SCREWS = ("H", "L", "C", "B")
def load(): return {n: importlib.import_module(n) for n in dict.fromkeys(s[0] for s in STEPS) if os.path.exists(os.path.join(os.path.dirname(os.path.abspath(__file__)), n+".py"))}
def unit(v): n = math.sqrt(sum(a*a for a in v)); return tuple(a/n for a in v)
def go(p, d, t): return tuple(a+b*t for a, b in zip(p, d))
def hit(things, a, b, r=.0004, skip=()):
    """The first thing that comes nearer than r to the line from a to b; None if it is free."""
    n = math.dist(a, b); d = tuple((q-p)/n for p, q in zip(a, b))
    for q in things:
        if q in skip: continue
        t0, t1 = 0., n
        for i in range(3):
            lo, hi = q.lo[i]-r, q.hi[i]+r
            if abs(d[i]) < 1e-9:
                if not lo <= a[i] <= hi: t1 = -1; break
            else: u, w = (lo-a[i])/d[i], (hi-a[i])/d[i]; t0, t1 = max(t0, min(u, w)), min(t1, max(u, w))
            if t0 > t1: break
        while t0 <= t1:
            gap = -q.depth(go(a, d, t0))-r
            if gap < 0: return q
            t0 += max(gap, .0008)
    return None
def spots(things):
    """Places to stand round the head: (eye, deck), nearest first, where the body touches nothing that is there already."""
    out = []
    for deck in DECKS:
        for eye, tall in zip(EYES, TALL):
            z0, z1 = FLOOR+deck+.02, FLOOR+deck+tall; near = [q for q in things if q.lo[2] < z1 and q.hi[2] > z0]
            base = .72 if deck == 0 else 0                # the stand's floor plate and column
            for k in range(24):
                a = math.radians(15*k); free = 0
                for i in range(30):
                    R = .55+.06*i; x, y = R*math.sin(a), R*math.cos(a)
                    if R < base or any(math.hypot(max(q.lo[0]-x, 0, x-q.hi[0]), max(q.lo[1]-y, 0, y-q.hi[1])) < BODY for q in near): continue
                    out.append(((x, y, FLOOR+deck+eye), deck)); free += 1
                    if free == 3: break
    return out
def seen(points, places, things, own):
    """The lowest place that sees one of the points and has it within reach."""
    for eye, deck in places:
        for p in points:
            if math.dist(eye, p) <= REACH and hit(things, p, eye, skip=own) is None: return eye, deck
    return None
def axis(q):
    """A screw's way out and the middle of its head's outer end."""
    p = q.piece; w = next((v for v in reversed(p.way[:-1]) if any(v)), (0, 0, 1)); d = unit(q.turn(w)); a = p.add[0]; mid = q.put(tuple((l+h)/2 for l, h in zip(a.lo, a.hi)))
    far = max(sum((v[i]-mid[i])*d[i] for i in range(3)) for s in p.add for f in s.faces for v in map(q.put, f[1] if f[0] == "soft" else f)); return d, go(mid, d, far)
def driver(q, things):
    """A straight driver on an extension, or a hex key with room to swing 60 degrees; what stops it otherwise."""
    d, top = axis(q); own = (q,); size = q.piece.pn[2:4]; bit = .0005+.0004*(int(size) if size.isdigit() else 10)
    if (b := hit(things, go(top, d, bit+.0005), go(top, d, .032), bit, own)): return None, b
    for long in (.07, .15, .25, .35):
        b = hit(things, go(top, d, .032), go(top, d, long), .008, own)
        if b: break
        c = hit(things, go(top, d, long+.034), go(top, d, long+.12), .034, own)
        if not c: return f"driver {1000*long:.0f}", None
        b = c
    _, e, f = kit._basis(d); up = go(top, d, .035); free = []
    for i in range(12): a = math.radians(30*i); s = tuple(math.cos(a)*u+math.sin(a)*w for u, w in zip(e, f)); free.append(hit(things, up, go(up, s, .11), bit, own) is None)
    if any(free[i-2] and free[i-1] and free[i] for i in range(12)): return "hex key", None
    return None, b
def dots(q):
    """Points on a piece: the middles of its largest faces and its corners' middles."""
    F = []
    for s in q.piece.add:
        for f in s.faces:
            v = f[1] if f[0] == "soft" else f; m = tuple(sum(c)/len(v) for c in zip(*v)); r = max(math.dist(m, u) for u in v); F.append((r, m)); F += [(r*.9, tuple(.85*a+.15*b for a, b in zip(u, m))) for u in v[:4]]
    F.sort(key=lambda a: -a[0]); step = max(1, len(F)//24); return [q.put(m) for _, m in F[:12]+F[12::step]][:36]
def reach(only):
    M = load(); there, bad, high = [], [], {}
    def pieces(file, ids):
        Q = [q for p in M[file].SUB.pieces if ids is None or p.page in ids for q in p.placed]; return Q+[q.moved((-.60, 0, 0)) for q in Q] if file == "camera" else Q
    for file, page, bench in STEPS:
        if not page or file not in M: continue
        new = pieces(file, [page, *bench])
        for f, ids in BRINGS.get((file, page), []): new += pieces(f, ids)
        there += new; place = lambda ids: pieces(file, ids)
        if only and file not in only: continue
        P = spots(there); tools, decks = {}, set()
        early = there[:len(there)-len(new)]+[q for q in place([page]) if kit.short(q.key) in FIRST.get((file, page), ())]; PE = spots(early) if len(early) > len(there)-len(new) else []
        for q in place([page]):
            things, stands = (early, PE) if q in early else (there, P)
            screw = q.piece.pn[0] in SCREWS and q.piece.pn[1] == "-"
            if screw:
                how, stop = driver(q, things); tools[how] = tools.get(how, 0)+1
                if not how: bad.append(f"{file} {page}: no driver reaches {q.key} at {tuple(round(c, 2) for c in axis(q)[1])}: {stop.key} {stop.piece.name} in the way")
                d, top = axis(q); pts = [go(top, d, .002), go(top, d, .02)]
            else: pts = dots(q)
            s = seen(pts, stands, things, (q,))
            if s: decks.add(s[1])
            else: bad.append(f"{file} {page}: nobody sees {q.key} {q.piece.name} at {tuple(round((a+b)/2, 2) for a, b in zip(q.lo, q.hi))} within {REACH} m")
        print(f"  {file:7} {page:8} {len(new):4} pieces; "+(", ".join(f"{v} by {k}" for k, v in tools.items()) or "no screws")+("; from the floor" if decks <= {0} else f"; platform up to {max(decks):.2f}"), flush=True)
    return bad
def places():
    """What the player aims at besides pieces: seen from where, with everything there that is there by then."""
    M = load(); bad = []; B = M["bridge"]; R = M["range"]; up, swing = R.SUB.moves[0][1:3]; T = swing(0)
    all_ = lambda f, ids=None: [q for p in M[f].SUB.pieces if ids is None or p.page in ids for q in p.placed]
    head = [q for f in ("frame", "latch", "top", "guards", "bowl", "wiring") if f in M for q in all_(f)]; keep = all_("bridge", ["keepers"])
    eyes = all_("camera"); eyes += [q.moved((-.60, 0, 0)) for q in eyes]; drawer = [q for q in all_("bridge") if q not in keep]; mast = all_("range"); low = [q.moved(T) if q.key in up else q for q in mast if q.key != "HD-663"]
    out = lambda Q, y: [q.moved((0, y, 0)) for q in Q]; both = lambda x, y, z: [(x, y, z), (-x, y, z)]
    middle = lambda Q: tuple(sum(q.lo[i]+q.hi[i] for q in Q)/2/len(Q) for i in range(3))
    def look(what, points, things, own=lambda q: False, floor=True, below=False, one=False):
        P = [e for e in spots(things) if e[1] == 0 or not floor]
        if one: points = [next((p for p in points if seen([p], P, [q for q in things if not own(q)], ())), points[0])]
        for p in points:
            s = seen([p], [e for e in P if not below or p[2]-e[0][2] > .3*math.dist(e[0], p)], [q for q in things if not own(q)], ())
            print(f"  {what} at ({p[0]:+.2f}, {p[1]:+.2f}, {p[2]:.2f}): "+(f"seen from X{s[0][0]:+.2f} Y{s[0][1]:+.2f}, eye {s[0][2]-FLOOR:.2f} over the floor, {math.dist(s[0], p):.2f} m" if s else "nobody sees it")); bad.extend([] if s else [f"{what} at {p}"])
    look("mouth of a rail", both(.622, .425, 16.146), head+keep)
    drawn = head+out(drawer+eyes+low, B.OUT); plugs = lambda q: kit.short(q.key) in ("HD-723", "HD-724", "HD-725", "HD-726")
    look("camera's socket, bridge drawn out", both(.30, B.AY+B.OUT, 16.150), drawn, plugs, below=True); look("range finder's socket, bridge drawn out", [(0, B.FY+B.OUT, 16.150)], drawn, plugs, below=True)
    home = head+drawer+keep+eyes; look("handle, bridge home", both(B.HX, sum(B.HY)/2, B.HZ+.012), home+low); look("wing, bridge home", both(B.SX+.022, .520, B.SZ-.006), home+low)
    look("the lying mast's rungs", [tuple(a+b for a, b in zip(middle([q]), (0, 0, .012))) for q in low if q.piece.name.startswith("Rung")], home+low, lambda q: q.piece.name.startswith("Rung")); look("mast's yellow knob", [tuple(a+b for a, b in zip(middle([q]), (0, .012, .004))) for q in low if q.key == "HD-672"], home+low)
    if "latch" in M: shut = home+mast+all_("face"); look("release knob, face shut", [tuple(a+b for a, b in zip(middle([q]), (0, .012, 0))) for q in all_("latch") if kit.short(q.key) == "HD-567"], shut)
    wide = [q.moved(M["face"].swing(0)) for q in all_("face")]; look("faceplate's strap, face open", [p for q in wide if q.piece.page == "strap" for p in dots(q)], home+mast+wide, lambda q: q.piece.page == "strap", one=True)
    L = M["latch"]
    look("yellow tab", [(*L.he(-.013,.090), L.DT+.001)], home+mast+wide, lambda q:q.key=="HD-548")
    look("left cheek", [p for q in wide if q.key=="HD-313" and q.hi[1]>1.5 for p in dots(q)], home+mast+wide, lambda q:q.key=="HD-313", one=True)
    look("neck plug ring", [(-.48,.345,15.92)], home+mast, lambda q:q.key in M["wiring"].PLUG)
    return bad
def order():
    """Every page once, each after what it waits for; neighbours with the same control are named."""
    M = load(); bad, rows, done, last = [], [], set(), None
    for file, page, bench in STEPS:
        if file == "try":
            rows.append((file,trial(page),[]))
            continue
        if file == "again":
            rows.extend(second_eye(M["camera"].SUB))
            continue
        if file not in M: continue
        S = M[file].SUB; pages = {g.id: g for g in S.pages}
        for g in [*bench, page]:
            if not g: continue
            if g not in pages: bad.append(f"{file} has no page {g}"); continue
            i = S.pages.index(pages[g]); bad += [f"{file} {g} comes before {w}" for w in S.waits(i) if (file, w) not in done]
            bad += [f"{file} {g} comes before {f} {w}" for f, w in AFTER.get((file, g), []) if (f, w) not in done]
            if (file, g) in done: bad.append(f"{file} {g} comes twice")
            done.add((file, g)); rows.append((file, trial(g) if g=="plugin" else pages[g], S.on(pages[g])))
    for n, m in M.items(): bad += [f"{n} {g.id} is left out" for g in m.SUB.pages if (n, g.id) not in done and (n, g.id) not in PARKED]
    bad += [f"AFTER names {f} {g}, which no step builds" for f, g in {*AFTER, *(w for W in AFTER.values() for w in W)} if f in M and (f, g) not in done]
    positions = [(f,g.id) for f,g,_ in rows]
    for first,last in [(("camera","again6"), ("bridge","eyes")), (("range","join"), ("bridge","finder")),
                       (("bridge","home"), ("try","mast")), (("try","mast"), ("wiring","plugin")),
                       (("wiring","plugin"), ("face","hangf")), (("latch","stop"), ("try","shut")),
                       (("try","shut"), ("bowl","roof"))]:
        if first not in positions or last not in positions or positions.index(first)>=positions.index(last):
            bad.append(f"{first} must precede {last}")
    for key in (("try","mast"), ("wiring","plugin"), ("try","shut")):
        if positions.count(key)!=1: bad.append(f"expected one {key} try")
    same = [f"{a[0]} {a[1].title} and {b[0]} {b[1].title}: {kind(a[1])}" for a, b in zip(rows, rows[1:]) if kind(a[1]) == kind(b[1])]
    moments = set("brace nose rotor table worm iris focus cap hold pawl beams aim prism join home again6".split())
    longest = run = 0
    for _,g,_ in rows:
        run = 0 if g.kind=="test" or g.id in moments or getattr(g,"moment",False) else run+1
        longest = max(run,longest)
    print(f"  {len({kind(g) for _,g,_ in rows})} control kinds, longest run without movement, click or light: {longest}")
    return rows, bad, same
def table():
    rows, bad, same = order(); path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "build.csv")
    tot = {"pieces": 0, "min": 0, "kg": 0}; numbers = {}
    with open(path, "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n"); w.writerow(["step", "file", "page", "title", "where", "control", "pieces", "minutes", "kg", "parts", "goal", "try result", "try glow"])
        for i, (file, g, on) in enumerate(rows, 1):
            n = sum(len(p.placed) for p in on); m = (sum(map(kit.seconds, on))+6+g.extra)/60; kg = sum(kit.weight(p, 1500)*len(p.placed) for p in on)
            for a, v in zip(("pieces", "min", "kg"), (n, m, kg)): tot[a] += v
            for p in on:
                for x in kit.names(p): numbers[x] = numbers.get(x, 0)+len(p.placed)//len(kit.names(p))
            w.writerow([i, file, g.id, g.title, g.where, g.control, n, f"{m:.1f}", f"{kg:.1f}", " ".join(f"{x}x{len(p.placed)//len(kit.names(p))}" for p in on for x in kit.names(p)),g.tell,*(TRIES[g.id][-2:] if file=="try" or (file,g.id)==("wiring","plugin") else ("",""))])
    print(f"  {len(rows)} pages, {tot['pieces']} pieces, {len(numbers)} part numbers, {tot['min']:.0f} minutes of handling, {tot['kg']:.0f} kg"); print(*(f"  same control twice: {s}" for s in same), sep="\n"); return bad
if __name__ == "__main__":
    bad = places() if "places" in ARGS else reach(set(ARGS)-{"reach"}) if "reach" in ARGS else table()
    print(*(f"  FAIL {b}" for b in bad), sep="\n") if bad else print("  All of it passes."); sys.exit(bool(bad))
