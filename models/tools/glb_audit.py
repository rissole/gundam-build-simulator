#!/usr/bin/env python3
"""Audit an exported robot-look GLB against the visual-model contract. Plain Python.

  python3 models/tools/glb_audit.py OUT.glb
  python3 models/tools/glb_audit.py OUT.glb --parts design/legs/leg-components-detailed.csv \
      --where subassembly=knee-joint,knee-armor --where 'subassembly=thigh-frame&name~knee fork' \
      --csv OUT-triangles.csv

Checks (any failure exits 1; warnings never fail):
  - one scene-root node per instance; node name == extras.instance_id; names unique.
    A root may have child "piece" nodes named "<instance>.<piece>" (moving pieces,
    split or modelled as children); pieces carry no instance_id and inherit the
    root's extras.
  - required extras present and typed: instance_id part_id part_name finish
    merge_group (str), armor provisional (bool); motion_group, render_frame,
    owner (str) and withdrawal (3 numbers) when present. --require KEY adds keys.
  - kit materials only (K.Ivory K.Frame K.Ochre K.Red K.Chrome K.Steel K.Bronze
    K.Rubber K.Gap K.Grey K.Copper K.CoreGlow K.CoreGlass K.Glass K.BlueGlass K.Leather
    K.MotorGreen); K.CoreGlow must glow (a non-black
    emissiveFactor); every primitive is triangles with COLOR_0 (VEC4) and
    TEXCOORD_0, and finite POSITION min/max.
  - a non-empty merge_group never spans two motion_group or render_frame values.
  - with --parts: instance counts per part_id equal the summed CSV qty (rows kept
    by --where, divided by --per), and part_name/finish match one of that part's CSV rows
    (a per-use row "M24 x 60 bolt - Ankle pin caps" also accepts part_name "Ankle pin caps";
    a GLB family id "FA-100" that is not itself a CSV id sums its variant rows FA-100-A/-B).
    A part_id absent from the whole CSV whose instances are all provisional is a warning.
  - --subset (partial delivery): only part_ids present in the GLB are checked, and
    their counts must be <= the CSV qty instead of equal.
  - --hardware-totals: hardware rows (category hardware/bolt/washer) ignore --where and
    count against the whole-CSV total, for CSVs whose hardware rows are assembly totals.
    Use with --subset.
Reports triangles per merge_group and total (--nodes for per-instance lines,
--csv to write instance,part_id,owner,merge_group,triangles).
"""
import argparse, csv, json, math, re, struct, sys
from collections import Counter, defaultdict

KIT = {"K." + n for n in "Ivory Frame Ochre Red Chrome Steel Bronze Rubber Gap Grey Copper CoreGlow CoreGlass Glass BlueGlass Leather MotorGreen".split()}
GLOW = {"K.CoreGlow"}  # the only kit materials that emit light
REQUIRED = {"instance_id": str, "part_id": str, "part_name": str, "finish": str,
            "merge_group": str, "armor": bool, "provisional": bool}
OPTIONAL = {"motion_group": str, "render_frame": str, "owner": str}
QTY_COLUMNS = ("qty", "qty_per_leg", "count", "quantity")
HARDWARE_CATEGORIES = {"hardware", "bolt", "washer"}


def load(path):
    blob = open(path, "rb").read()
    magic, version, length = struct.unpack_from("<4sII", blob)
    if magic != b"glTF" or version != 2 or length != len(blob):
        raise ValueError("not a GLB 2.0 file (or truncated)")
    size, kind = struct.unpack_from("<II", blob, 12)
    if kind != 0x4E4F534A:
        raise ValueError("first chunk is not JSON")
    doc = json.loads(blob[20:20 + size])
    bin_at = 20 + size + 8 if len(blob) > 20 + size else None
    return doc, blob, bin_at


def read_vec3(doc, blob, bin_at, index):
    """POSITION-style float VEC3 accessor as a list of tuples (used by blender_export)."""
    a = doc["accessors"][index]
    assert a["componentType"] == 5126 and a["type"] == "VEC3"
    view = doc["bufferViews"][a["bufferView"]]
    start = bin_at + view.get("byteOffset", 0) + a.get("byteOffset", 0)
    stride = view.get("byteStride", 12)
    return [struct.unpack_from("<3f", blob, start + i * stride) for i in range(a["count"])]


def audit(path, require=(), parts_csv=None, where=(), qty_col=None, per=1,
          subset=False, hardware_totals=False):
    """Return (failures, warnings, rows, summary). rows: per-instance dicts."""
    fail, warn = [], []
    doc, blob, bin_at = load(path)
    nodes = doc.get("nodes", [])
    scene = doc["scenes"][doc.get("scene", 0)]
    roots = scene.get("nodes", [])
    names = Counter(n.get("name", "") for n in nodes)
    for name, c in names.items():
        if c > 1 or not name:
            fail.append(f"node name {name!r} used {c}x" if name else "unnamed node")
    parent = {c: i for i, n in enumerate(nodes) for c in n.get("children", [])}
    required = dict(REQUIRED, **{k: None for k in require if k not in REQUIRED})

    mats = [m.get("name", "") for m in doc.get("materials", [])]
    bad = sorted(set(mats) - KIT)
    if bad:
        fail.append(f"non-kit materials {bad}")
    for m in doc.get("materials", []):
        if m.get("name") in GLOW and not any(m.get("emissiveFactor", ())):
            fail.append(f"material {m['name']} doesn't glow (no emissiveFactor)")

    mesh_tris = {}
    for mi, mesh in enumerate(doc.get("meshes", [])):
        tris = 0
        for p in mesh["primitives"]:
            attrs = p.get("attributes", {})
            where_ = f"mesh {mesh.get('name', mi)!r}"
            if p.get("mode", 4) != 4:
                fail.append(f"{where_}: primitive mode {p.get('mode')} (triangles only)")
            if "COLOR_0" not in attrs:
                fail.append(f"{where_}: no COLOR_0")
            elif doc["accessors"][attrs["COLOR_0"]]["type"] != "VEC4":
                fail.append(f"{where_}: COLOR_0 is not VEC4")
            if "TEXCOORD_0" not in attrs:
                fail.append(f"{where_}: no TEXCOORD_0 (UV0)")
            if "NORMAL" not in attrs:
                warn.append(f"{where_}: no NORMAL")
            pos = doc["accessors"][attrs["POSITION"]] if "POSITION" in attrs else None
            if pos is None:
                fail.append(f"{where_}: no POSITION")
            elif not all(math.isfinite(v) for v in pos.get("min", []) + pos.get("max", [])):
                fail.append(f"{where_}: non-finite POSITION bounds")
            if "material" not in p:
                fail.append(f"{where_}: primitive without material")
            count = doc["accessors"][p["indices"]]["count"] if "indices" in p else (pos or {}).get("count", 0)
            tris += count // 3
        mesh_tris[mi] = tris

    rows = []
    for ri in roots:
        node = nodes[ri]
        name = node.get("name", f"#{ri}")
        ex = node.get("extras", {})
        for k, t in required.items():
            if k not in ex:
                fail.append(f"{name}: missing extras.{k}")
            elif t and type(ex[k]) is not t:
                fail.append(f"{name}: extras.{k} is {type(ex[k]).__name__}, want {t.__name__}")
        for k, t in OPTIONAL.items():
            if k in ex and type(ex[k]) is not t:
                fail.append(f"{name}: extras.{k} is {type(ex[k]).__name__}, want {t.__name__}")
        w = ex.get("withdrawal")
        if w is not None and not (isinstance(w, list) and len(w) == 3
                                  and all(isinstance(v, (int, float)) for v in w)):
            fail.append(f"{name}: extras.withdrawal is not 3 numbers")
        if ex.get("instance_id", name) != name:
            fail.append(f"{name}: instance_id {ex.get('instance_id')!r} != node name")
        bodies = []  # (node name, motion_group, render_frame, merge_group)
        tris = 0
        stack = [ri]
        while stack:
            i = stack.pop()
            n = nodes[i]
            nex = n.get("extras", {})
            if i != ri:
                if not n.get("name", "").startswith(name + "."):
                    fail.append(f"{name}: child {n.get('name')!r} is not named {name}.<piece>")
                if "instance_id" in nex:
                    fail.append(f"{n.get('name')}: nested node carries its own instance_id")
            if "mesh" in n:
                tris += mesh_tris[n["mesh"]]
                mg = nex.get("merge_group", ex.get("merge_group", ""))
                bodies.append((n.get("name"), nex.get("motion_group", ex.get("motion_group")),
                               nex.get("render_frame", ex.get("render_frame")), mg))
            stack.extend(n.get("children", []))
        if not bodies:
            fail.append(f"{name}: no mesh under this instance")
        rows.append(dict(instance=name, part_id=ex.get("part_id", ""), owner=ex.get("owner", ""),
                         merge_group=ex.get("merge_group", ""), triangles=tris,
                         part_name=ex.get("part_name"), finish=ex.get("finish"),
                         provisional=ex.get("provisional"),
                         mesh=node.get("mesh"), bodies=bodies))
    for i, n in enumerate(nodes):
        if i not in roots and i not in parent:
            fail.append(f"{n.get('name')}: node not reachable from the scene")

    # merge_group must stay inside one motion group and one render frame.
    spread = defaultdict(lambda: (set(), set()))
    for r in rows:
        for _, motion, frame, mg in r["bodies"]:
            if mg:
                spread[mg][0].add(motion)
                spread[mg][1].add(frame)
    for mg, (motions, frames) in sorted(spread.items()):
        if len(motions) > 1:
            fail.append(f"merge_group {mg!r} spans motion_group {sorted(map(str, motions))}")
        if len(frames) > 1:
            fail.append(f"merge_group {mg!r} spans render_frame {sorted(map(str, frames))}")

    # Identical parts should share one mesh (part identity rule). Warning only.
    meshes = defaultdict(set)
    for r in rows:
        if r["mesh"] is not None:
            meshes[r["part_id"]].add(r["mesh"])
    multi = sorted(p for p, m in meshes.items() if len(m) > 1)
    if multi:
        warn.append(f"part_ids with more than one mesh: {multi}")

    if parts_csv:
        pfail, pwarn = compare_parts(rows, parts_csv, where, qty_col, per, subset, hardware_totals)
        fail += pfail
        warn += pwarn

    groups = Counter()
    for r in rows:
        groups[r["merge_group"] or "(none)"] += r["triangles"]
    summary = dict(instances=len(rows), nodes=len(nodes), meshes=len(mesh_tris),
                   materials=sorted(set(mats)), triangles=sum(groups.values()),
                   merge_groups=dict(sorted(groups.items())))
    return fail, warn, rows, summary


def _clause(text):
    """'col=v1,v2&col2~sub' -> list of (col, op, values)."""
    out = []
    for term in text.split("&"):
        op = "~" if "~" in term and ("=" not in term or term.index("~") < term.index("=")) else "="
        col, _, vals = term.partition(op)
        out.append((col.strip(), op, [v.strip().lower() if op == "~" else v.strip() for v in vals.split(",")]))
    return out


def _match(row, clause):
    for col, op, vals in clause:
        cell = row.get(col) or ""
        if op == "=" and cell not in vals:
            return False
        if op == "~" and not any(v in cell.lower() for v in vals):
            return False
    return True


def _hardware(row):
    return (row.get("category") or "").strip().lower() in HARDWARE_CATEGORIES


def compare_parts(rows, parts_csv, where, qty_col, per=1, subset=False, hardware_totals=False):
    """Return (failures, warnings) for counts, names and finishes against the part CSV."""
    clauses = [_clause(w) for w in where]
    with open(parts_csv, newline="") as f:
        everything = list(csv.DictReader(f))
    table = [r for r in everything if not clauses or any(_match(r, c) for c in clauses)
             or (hardware_totals and _hardware(r))]
    if not table:
        return [f"--parts: no CSV rows match {list(where)}"], []
    col = qty_col or next((c for c in QTY_COLUMNS if c in table[0]), None)
    if not col:
        return [f"--parts: no qty column (tried {QTY_COLUMNS}); pass --qty-col"], []
    want = Counter()
    names, finishes = defaultdict(set), defaultdict(set)
    for r in table:
        want[r["part_id"]] += int(r[col] or 0)
        names[r["part_id"]].add(r.get("name"))
        finishes[r["part_id"]].add(r.get("finish"))
    have = Counter(r["part_id"] for r in rows)
    known = {r["part_id"] for r in everything}
    # Family ids: a GLB part_id "FA-100" that isn't a CSV id stands for its variant
    # rows "FA-100-A", "FA-100-B" (the foot's convention); their counts are summed.
    for pid in sorted(set(have) - known):
        family = [q for q in list(want) if re.fullmatch(re.escape(pid) + r"-[A-Z]{1,2}", q)]
        for q in family:
            want[pid] += want.pop(q)
            names[pid] |= names.pop(q)
            finishes[pid] |= finishes.pop(q)
        if any(re.fullmatch(re.escape(pid) + r"-[A-Z]{1,2}", q) for q in known):
            known.add(pid)
    if per != 1:
        bad = sorted(p for p, n in want.items() if n % per and (p in have or not subset))
        if bad:
            return [f"--per {per}: CSV qty not divisible for {bad}"], []
        want = Counter({p: n // per for p, n in want.items()})
    out, warn = [], []
    for pid in sorted(set(want) | set(have)):
        if pid not in want and pid not in known and all(
                r["provisional"] is True for r in rows if r["part_id"] == pid):
            warn.append(f"part {pid}: {have[pid]} provisional in GLB, not in CSV")
        elif subset and pid not in have:
            continue
        elif (have[pid] > want[pid]) if subset else (have[pid] != want[pid]):
            out.append(f"part {pid}: {have[pid]} in GLB, CSV {col} {want[pid]}"
                       + (" (--subset allows up to the CSV qty)" if subset else ""))
    # A part id may appear on several CSV rows (one per use); any row's name counts,
    # and a per-use row "<hardware> - <use>" also accepts the bare use as part_name.
    for r in rows:
        pid = r["part_id"]
        if pid not in want:
            continue
        uses = {n.rsplit(" - ", 1)[1] for n in names[pid] if n and " - " in n}
        if None not in names[pid] and r["part_name"] not in names[pid] | uses:
            out.append(f"{r['instance']}: part_name {r['part_name']!r} not in CSV names for {pid}")
        if None not in finishes[pid] and r["finish"] not in finishes[pid]:
            out.append(f"{r['instance']}: finish {r['finish']!r} != CSV {sorted(finishes[pid])}")
    return out, warn


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("glb")
    ap.add_argument("--require", action="append", default=[], metavar="KEY",
                    help="extra extras key every instance must carry (repeatable)")
    ap.add_argument("--parts", metavar="CSV", help="part table to compare counts with")
    ap.add_argument("--where", action="append", default=[], metavar="CLAUSE",
                    help="keep CSV rows matching COL=V1,V2 (exact) or COL~text (substring); "
                         "join terms with & (AND); repeat --where for OR")
    ap.add_argument("--qty-col", help="CSV quantity column (default: qty/qty_per_leg/count)")
    ap.add_argument("--per", type=int, default=1, metavar="N",
                    help="the GLB holds 1/N of the CSV qty (e.g. one of six cylinders)")
    ap.add_argument("--subset", action="store_true",
                    help="partial delivery: check only part_ids in the GLB, counts <= CSV qty")
    ap.add_argument("--hardware-totals", action="store_true",
                    help="hardware rows ignore --where (whole-assembly totals); use with --subset")
    ap.add_argument("--max-tris", type=int, help="fail if total triangles exceed this")
    ap.add_argument("--nodes", action="store_true", help="print one line per instance")
    ap.add_argument("--csv", metavar="PATH", help="write per-instance triangle CSV")
    ap.add_argument("--max-lines", type=int, default=25, help="cap on printed failures")
    a = ap.parse_args(argv)
    try:
        fail, warn, rows, s = audit(a.glb, a.require, a.parts, a.where, a.qty_col, a.per,
                                    a.subset, a.hardware_totals)
    except (OSError, ValueError, KeyError) as e:
        print(f"FAIL {a.glb}: {e}")
        return 1
    if a.max_tris and s["triangles"] > a.max_tris:
        fail.append(f"total triangles {s['triangles']} > --max-tris {a.max_tris}")
    if a.csv:
        with open(a.csv, "w", newline="") as f:
            w = csv.writer(f, lineterminator="\n")
            w.writerow(["instance", "part_id", "owner", "merge_group", "triangles"])
            for r in sorted(rows, key=lambda r: r["instance"]):
                w.writerow([r["instance"], r["part_id"], r["owner"], r["merge_group"], r["triangles"]])
    print(f"{a.glb}: {s['instances']} instances, {s['nodes']} nodes, {s['meshes']} meshes, "
          f"{s['triangles']} tris")
    print("  groups " + ", ".join(f"{k} {v}" for k, v in s["merge_groups"].items()))
    print("  materials " + " ".join(s["materials"]))
    if a.nodes:
        for r in sorted(rows, key=lambda r: r["instance"]):
            print(f"  {r['instance']:28} {r['part_id']:12} {r['merge_group']:24} {r['triangles']}")
    for m in warn[:a.max_lines]:
        print("  WARN " + m)
    for m in fail[:a.max_lines]:
        print("  FAIL " + m)
    if len(fail) > a.max_lines:
        print(f"  ... {len(fail) - a.max_lines} more failures")
    print("PASS" if not fail else f"FAIL ({len(fail)})")
    return 1 if fail else 0


if __name__ == "__main__":
    sys.exit(main())
