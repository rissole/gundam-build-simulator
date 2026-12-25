#!/usr/bin/env python3
"""Sorts every part number of the chest for Modelling and keeps the tables in ../model-runs.md true.

    python3 design/torso/chest/parts/model_runs.py
"""
import collections, os, re, sys
import kit, whole
HERE = os.path.dirname(os.path.abspath(__file__))
# The Astra runs in the order the player meets them: (name of the .blend, what is in it, part numbers without CH-). Whatever is in no run, isn't shared hardware and isn't sealed is made by a script.
RUNS = [
 ("chest_base_mounts", "Castings of the base; the rubber mount and its latch", "106 107 110 113 131 132 115 118 301 304 308 309 310 313 314"),
 ("chest_skeleton_neck", "Rib joints, spine ends, lifting brackets, the neck's flange, spoke and foot", "201 204 205 207 211 214 222 224 226 243 252 283 355 356 361"),
 ("chest_wheels", "Drive housing, wheels, tyres, brake, brackets", "401 411 412 413 418 419 420 423 426 427 428 434 435 436 451"),
 ("chest_dock", "Cradle, bow, rear ring, shutter and nose socket, the cable end", "151 152 153 157 158 162 170 171 172 173 174 176 199-A 199-B 199-C"),
 ("chest_sealed_a", "Sealed things of the dock, shoulders and cockpit", "sealed:dock sockets wheels floor cage"),
 ("chest_shoulder", "Shoulder socket: rim, petals, crown, ring, bridge", "811 812 813 814 801 805 822 821 841 842 831 833 834 835 838"),
 ("chest_cockpit", "Cockpit corners, fan, lamp, handles, padding", "455 456 468 477 501 511 531 533 541 535 583 571 575 577 579"),
 ("chest_sticks_pedals", "Pedals and their bracket; stick, boot, both grip halves", "786 796 797 783 794 789 751 752 756 758 779-A 774-A 774-B 775 777"),
 ("chest_seat", "Pads, headrest, belt reel, buckle", "734 735 737 736 730 717 722 725 726 741 742 744 747 748 707"),
 ("chest_door_screens", "Door skin and pad, latch, hinges; the screens' latch and corner", "622 623 620 612 621 626 631 628 611 637 653 654 655 656 671"),
 ("chest_sealed_b", "Sealed things of the seat, sticks, door, screens, intake, hatch and front", "sealed:seat sticks pedals door screens intake hatch front mounts"),
 ("chest_front", "The right half's armour, rail hook, hatch fittings (the left half is mirrored by script)", "907 908-R 909-R 910-R 911-R 912-R 913-R 914-R 915-R 916-R 917-R 918-A 919-F 920 919-H"),
 ("chest_intake", "The right intake's ochre frame and filter drawer (the left ones are mirrored by script), vanes, catches", "981 982 983 984 852 853 857 858 859 862 864 868 869 873 879-K"),
 ("chest_fan_opener", "The fan and its motor; clutch and gear carrier of the hatch's opener", "870 871 872 876 877 878-A 878-B 878-C 879-A 879-B 879-G 879-H 885-E 887-A 879-J"),
 ("chest_hatch", "Hatch armour, both handles, catch, hinge arm", "892-A 892-B 892-C 893-A 893-B 893-C 881-A 881-B 881-C 881-D 884 888 895-A 895-B 896"),
 ("chest_top_backs", "Roof, collar, right back plate's skins, hook arm (left skins by script)", "930 931 932-A 932-B 992 993 994 929 933-D 933-A 939-R 940-R 941-R 938 943"),
 ("chest_belly", "Belly, panel and cover skins; catch, spring drum, hooks", "951-A 951-B 951-C 977-A 978-A 978-B 977-G 971 972 973-A 973-D 973-E 970-B 974-A 964"),
 ("chest_core_frame", "Core frame round the core's door: ivory skins, gunmetal plates, window rims, clamp bar, hanger, cover key (left skins and plates by script)", "335 333 345 323 343 325 326 327 330 321 338 346 347 334 344"),
]
FAMILY = [("Mirrored lefts", "The right one, mirrored", lambda k, n, q, every: k.endswith("-L") and k[:-1]+"R" in every),
          ("Cables, straps, wires", "Swept along a line: section, line, ends", lambda k, n, q, every: re.search(r" length$|^(Web|Leg|Lap|Shoulder|Pull|Battery) strap$|belt$|[Ww]ires?$|\b[Ll]ead$", n)),
          ("Springs", "Coil: wire, diameter, turns, ends", lambda k, n, q, every: re.search(r"[Ss]prings?$", n) and k != "976"),
          ("Toothed", "Gears, pinions, racks: teeth, size, bore", lambda k, n, q, every: re.search(r"[Gg]ear|[Pp]inion|Rack|Tooth ring|sector", n) and not re.search(r"key$|case$|hood$", n)),
          ("Round", "Turned: outline, bore, keyway, cross holes", lambda k, n, q, every: all(isinstance(f[0], str) for a in q.add for f in a.faces[:1])),
          ("Flat and straight", "Plates, bars, channels, strips: the solids and holes of the kit with a bevel", lambda k, n, q, every: True)]
def sort():
    S = whole.subs(); own, sealed, leads, hard = collections.OrderedDict(), collections.OrderedDict(), set(), set()
    for n, s in S.items():
        for p in s.pieces+s.lefts:
            k = kit.short(p.pn)
            if not k.startswith("CH-"): hard.add(k); continue
            own.setdefault(k[3:], (p.name, p, n))
            if p.ready: (leads.add(k[3:]) if p.ready.startswith("Lead") else sealed.setdefault(k[3:], (n, p.name)))
    runs, used, bad = [], {}, []; bearing = lambda name: re.search(r"[Bb]earing|[Bb]all$", name)
    for f, what, ids in RUNS:
        ids = [k for k, (n, name) in sealed.items() if n in ids[7:].split() and not bearing(name) and not k.endswith("-L")] if ids.startswith("sealed:") else [k if k in own else k+"-R" for k in ids.split()]      # of a mirrored pair the right one is modelled
        bad += [f"{f}: CH-{k} doesn't exist" for k in ids if k not in own]+[f"CH-{k} is in {used[k]} and {f}" for k in ids if k in used]; used.update({k: f for k in ids}); runs.append((f, what, ids))
    hard |= {k for k, (n, name) in sealed.items() if bearing(name)}; rest = [k for k in own if k not in used and k not in hard]; fam = collections.OrderedDict((t[0], []) for t in FAMILY)
    for k in rest: fam[next(t[0] for t in FAMILY if k in leads and t[0].startswith("Cables") or t[2](k, own[k][0], own[k][1], own))].append(k)
    return own, hard, used, runs, fam, bad
def ranges(ks):
    """CH- numbers in a short line: 101..105, 108."""
    out = []
    for k in sorted(set(ks)):
        if out and k.isdigit() and out[-1][-1].isdigit() and int(k) == int(out[-1][-1])+1: out[-1][-1] = k
        else: out.append([k, k])
    return ", ".join(a if a == b else f"{a}{'..' if int(b)-int(a) > 1 else ', '}{b}" for a, b in out)
def main():
    own, hard, used, runs, fam, bad = sort(); n = sum(map(len, fam.values())); names = lambda ids: ", ".join(dict.fromkeys(own[k][0] for k in ids))
    A = ["| Kind | Part numbers | How |", "| --- | --- | --- |", f"| Plain hardware | {len(hard)} | One script from the number itself: screws, washers, nuts, pins, rings, seals, bearings |", f"| Made by script | {n} | {len(fam)} scripts, below, from the kit's own solids |", f"| Astra | {len(used)} | {len(runs)} runs, below |", f"| **All** | **{len(hard)+n+len(used)}** | |"]
    B = ["| Script | What it needs | Count | CH- |", "| --- | --- | --- | --- |"]+[f"| {t} | {w} | {len(fam[t])} | {ranges(fam[t])} |" for t, w, _ in FAMILY]
    C = ["| # | File | What | Types | CH- |", "| --- | --- | --- | --- | --- |"]+[f"| {i+1} | `{f}` | {w} | {len(ids)} | {ranges(ids)} |" for i, (f, w, ids) in enumerate(runs)]
    p = os.path.join(HERE, "..", "model-runs.md"); s = open(p, encoding="utf-8").read()
    for k, t in (("sorted", A), ("scripts", B), ("runs", C)):
        a, b = f"<!-- {k}: written by parts/model_runs.py -->", f"<!-- /{k} -->"; s = s[:s.index(a)+len(a)]+"\n"+"\n".join(t)+"\n"+s[s.index(b):]
    open(p, "w", encoding="utf-8").write(s); print("\n".join(A)); [print(t, len(v)) for t, v in fam.items()]; [print(f, len(ids)) for f, _, ids in runs]; print(*bad or ["All sorted once."], sep="\n"); sys.exit(bool(bad))
if __name__ == "__main__": main()
