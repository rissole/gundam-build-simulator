#!/usr/bin/env python3
"""Joins the sub-assemblies' part rows into core-components.csv and checks them against each other.
Hardware shared by several sub-assemblies becomes one row with the total. Run: python3 design/torso/core/join_parts.py [--write]"""
import csv, io, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__)); NAMES = ("shell", "coil", "heart", "door")
HEAD = "part_id,name,subassembly,category,qty,handed,finish,visibility,status,source,merge_group,motion_group,pivot,axis,travel".split(",")
BLOCK = {"shell": (201, 299), "coil": (301, 339), "heart": (401, 449), "door": (501, 569)}

def main():
    rows, order, uses, bad = {}, [], {}, []
    for n in NAMES:
        path = os.path.join(HERE, "rows-%s.csv" % n)
        if not os.path.exists(path): bad.append("rows-%s.csv is missing" % n); continue
        read = csv.DictReader(open(path)); mine = set()
        if read.fieldnames != HEAD: bad.append("%s: header differs" % n)
        for r in read:
            i = r["part_id"]; k = re.fullmatch(r"PC-(\d{3})", i)
            if None in r or None in r.values(): bad.append("%s %s: a comma inside a field" % (n, i)); continue
            if i in mine: bad.append("%s %s: twice in one file" % (n, i))
            mine.add(i)
            if k and not BLOCK[n][0] <= int(k[1]) <= BLOCK[n][1]: bad.append("%s %s: outside its number block" % (n, i))
            if r["travel"] and not (r["pivot"] and r["axis"] and r["motion_group"]): bad.append("%s %s: moves without pivot, axis or motion group" % (n, i))
            uses.setdefault(i, {})[n] = int(r["qty"])
            if i not in rows: rows[i] = dict(r); order.append(i); continue
            if k: bad.append("%s %s: piece number used twice" % (n, i))
            for c in ("name", "finish", "category"):
                if rows[i][c] != r[c]: bad.append("%s %s: %s '%s' here, '%s' elsewhere" % (n, i, c, r[c], rows[i][c]))
            rows[i].update(qty=str(int(rows[i]["qty"])+int(r["qty"])), subassembly="hardware", merge_group="", source="breakdown.md#shared-hardware", status="total of %s" % " and ".join(uses[i]))
    names = {}
    for i in order: names.setdefault(rows[i]["name"].lower(), []).append(i)
    bad += ["one name, two numbers: %s" % v for v in names.values() if len(v) > 1]
    order.sort(key=lambda i: not re.fullmatch(r"PC-\d{3}", i))                             # pieces first, hardware last; stays in file order
    out = io.StringIO(); w = csv.DictWriter(out, HEAD, lineterminator="\n"); w.writeheader(); [w.writerow(rows[i]) for i in order]
    path = os.path.join(HERE, "core-components.csv")
    if "--write" in sys.argv: open(path, "w").write(out.getvalue())
    print("ok   joined table is up to date" if open(path).read() == out.getvalue() else "NO   core-components.csv differs: run with --write")
    for n in NAMES: print("  %-6s %3d part numbers, %4d pieces" % (n, sum(n in u for u in uses.values()), sum(u.get(n, 0) for u in uses.values())))
    print("  whole  %3d part numbers, %4d pieces" % (len(rows), sum(int(r["qty"]) for r in rows.values())))
    print("  shared hardware: "+", ".join("%s x%s" % (i, rows[i]["qty"]) for i in order if not re.fullmatch(r"PC-\d{3}", i)))
    print("\n".join("NO   "+b for b in bad) or "ok   numbers, names, finishes and motion columns agree"); return bool(bad)
if __name__ == "__main__": sys.exit(main())
