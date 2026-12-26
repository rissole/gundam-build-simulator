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
 ("chest_skeleton_neck", "Rib joints, spine ends, lifting brackets, the neck's flange and spoke", "201 204 205 207 211 214 222 224 226 243 252 283 355 356"),
 ("chest_wheels", "Drive housing, wheels, tyres, brake, brackets", "401 411 412 413 418 419 420 423 426 427 428 434 435 436 451"),
 ("chest_dock", "Cradle, bow, rear ring, shutter and nose socket, the cable end", "151 152 153 157 158 162 170 171 172 173 174 176 199-A 199-B 199-C"),
 ("chest_sealed_a", "Sealed things of the dock, shoulders and cockpit", "sealed:dock sockets wheels floor cage"),
 ("chest_shoulder", "Shoulder socket: rim, petals, crown, button, liners, ring", "811 812 813 814 822 821 841 842"),
 ("chest_cockpit", "Cockpit corners, fan, lamp, handles, padding", "455 456 468 477 501 511 531 533 541 535 583 571 575 577 579"),
 ("chest_sticks_pedals", "Pedals and their bracket; stick, boot, both grip halves", "786 796 797 783 794 789 751 752 756 758 779-A 774-A 774-B 775 777"),
 ("chest_seat", "Pads, headrest, belt reel, buckle", "734 735 737 736 730 717 722 725 726 741 742 744 747 748 707"),
 ("chest_door_screens", "Door skin and pad, latch, hinges; the screens' latch and corner", "622 623 620 612 621 626 631 628 611 637 653 654 655 656 671"),
 ("chest_sealed_b", "Sealed things of the seat, sticks, door, screens, intake, hatch and front", "sealed:seat sticks pedals door screens intake hatch front mounts"),
 ("chest_front", "The right half's armour (the left half is mirrored by script)", "908-R 909-R 910-R 911-R 912-R 913-R 914-R 915-R 916-R 917-R"),
 ("chest_intake", "The right intake's ochre frame and filter drawer (the left ones are mirrored by script), vanes, catches", "981 982 983 984 852 853 857 858 859 862 864 868 869 873 879-K"),
 ("chest_fan", "The fan's motor, hub, blades and arms", "870 872 876 877 878-A 878-B 879-A"),
 ("chest_hatch", "Hatch armour, both handles, catch, hinge arm", "892-A 892-B 892-C 893-A 893-B 893-C 881-A 881-B 881-C 881-D 884 895-A 895-B"),
 ("chest_top_backs", "Roof, collar, right back plate's skins, hook arm (left skins by script)", "930 931 932-A 932-B 992 993 994 929 933-D 933-A 939-R 940-R 941-R 938 943"),
 ("chest_belly", "Belly and panel skins, lower cover; catch arm, lever, tab, hooks", "951-A 951-B 951-C 977-A 978-A 977-G 973-A 973-D 973-E 974-A 964"),
 ("chest_core_frame", "Core frame round the core's door: ivory skins, gunmetal plates, window rims, clamp bar, hanger, cover key (left skins and plates by script)", "335 333 345 323 343 325 326 327 330 321 338 346 347 334 344"),
 ("chest_brackets", "Shoulder socket: tongue head and saddle of its root; bridge, clevises, plug arm and spine that hold its motors", "805 801 834 835 838 831 833"),
 ("chest_neck_box", "The neck's foot, its pins, and the plates and webs of the box between shoulders and head (the left side plate is mirrored by script)", "361 368 367 365 364 354 363 351 352 353 374"),
 ("chest_front_fittings", "The front's rail hook, cam, hatch striker, hinge lug and rain bar", "907 918-A 919-F 919-H"),
 ("chest_belly_catch", "The belly's catch block and bolt, spring drum, upper cover skin", "971 972 970-B 978-B"),
 ("chest_filter", "The fan's coils, nose plate and guard; filter, stone mesh and wire spring", "871 878-C 879-B 879-G 879-H 879-J"),
 ("chest_beams", "The base's and skeleton's welded box sections and channels, the front's hook rail (left rib post by script)", "111 202 206-R 221 231 251"),
 ("chest_opener", "The hatch's opener: gears with real teeth, clutch, shaft, the dark roller round it; the pinion and the hinge gear it climbs", "885-B 885-C 885-D 885-E 886-A 886-B 886-C 886-D 886-E 887-A 887-B 887-C 887-D 889-A 889-B 896"),
 ("chest_hatch_lift", "What carries the hatch: hinge arm and lug, big spring with rod, fork and swan necks, posts and ribs", "888-R 920 889-H 889-G 889-F 889-E 889-D 889-C 899-R 890-D 890-A 890-C 898 883"),
 # Flat parts, one shared brief (model-briefs/30-flat.md) and the facts run.py draws: what the player sees and handles most first
 ("chest_plates_01", "The deck of the base: floors, treads, kerb, their bearers and track beams", "105 127 136 137 133 138 129 134 128 135 125 116 120"),
 ("chest_plates_02", "The skeleton's plates and covers; hatches of the neck's underside", "212 227 223 233 241 244 271 272 273 281 282 213 371 373 235 236"),
 ("chest_plates_03", "Rails, keys, wedges and lugs of base, skeleton and neck", "121 122 123 117 108 112 225 234 232 242 362 375 357 312"),
 ("chest_plates_04", "The cockpit's floor plates, wall panels and lids", "471 472 473 551 552 553 554 555 556 557 558 559 476 772 781"),
 ("chest_plates_05", "The cockpit's floor beams, posts, rails and roof bows", "453 454 457 458 502 503 504 505 506 507 508 509 510 521 581"),
 ("chest_plates_06", "The front's webs, shelves and tunnel; the nose's side plate", "901 905 902-A 902-B 902-C 902-D 903 904 919-A 919-B 919-C 919-E 995 933-C"),
 ("chest_plates_07", "The top's frame; posts and ribs of the back", "921 922 923 924 925 927 942 936-A 936-B 935 937-A 937-B 937-C 937-D"),
 ("chest_plates_08", "Plates of the shoulder's joint and socket; the intake's box", "802 803 827 804 806 848 865 866 985 986 987 988 989 990"),
 ("chest_plates_09", "The door's frame, bolts and strikers", "601 602 603 604 608 609 613 614 617 618 512 513"),
 ("chest_plates_10", "The belly's ribs, stringers, arms and hangers", "952 953 977-B 977-C 967 975 974-B 978-F 978-C 978-G 998 970-A 956"),
 ("chest_plates_11", "Slides and rails of the dock and the seat", "163 164 165 166 167 168 169 701 702 703 709 718-A 720 700"),
 ("chest_plates_12", "The belly's slides and straps; small fittings of the front", "959 960 963 961 978-D 996 997 979-B 907-S 906-F 906-J 918-B"),
 ("chest_plates_13", "The screens' frames, backs and feed bars", "651 652 681 682 658 683 663 664 666 684 667 685 669 686 605"),
 ("chest_plates_14", "The cockpit's leather; small parts of seat, sticks and pedals", "572 573 574 576 578 784 779-C 779-D 759 766 732 743 745"),
 ("chest_plates_15", "The core frame's strips, ribs and posts", "324-A 324-B 336-A 336-B 336-C 336-D 337-A 337-B 339 331 332 328"),
 ("chest_plates_16", "The dock's copper: bars, comb, box, socket", "181 182 183 188 185 186 187 193-B 193-C 198-A 198-D 199 461 463"),
 ("chest_plates_17", "The hub's motor and brake; ring, planet and keys of the shoulder", "483 484 486 487 486-A 489 489-A 490 499 817 819 844 845 414"),
 ("chest_plates_18", "Rubber strips and edges", "161 349-A 349-B 349-C 349-D 349-E 349-F 895-C 918-C 918-D 928 944"),
 ("chest_plates_19", "Damping sheets, seals, buffers, caps of rubber", "919-D 945-A 945-B 945-C 349-H 475 606 670 687 825 891-A 948 962"),
 ("chest_small_shapes", "Bar spring; the arm's stop blocks with their rubber faces; the dust lip of the shoulder's ball", "957 828 OR-828 843"),
 ("chest_round_01", "First stage: tie rod, lifting post, ring nut, rubber, springs, cable tray", "130 139 140 261 262 302 303 305 306 307 311 358 366 372"),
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
        ids = [k for k, (n, name) in sealed.items() if n in ids[7:].split() and not bearing(name) and not k.endswith("-L")] if ids.startswith("sealed:") else [k if k in own or k in hard else k+"-R" for k in ids.split()]      # of a mirrored pair the right one is modelled
        bad += [f"{f}: CH-{k} doesn't exist" for k in ids if k not in own and k not in hard]+[f"CH-{k} is in {used[k]} and {f}" for k in ids if k in used]; used.update({k: f for k in ids}); runs.append((f, what, ids))
    hard |= {k for k, (n, name) in sealed.items() if bearing(name)}; hard -= set(used); rest = [k for k in own if k not in used and k not in hard]; fam = collections.OrderedDict((t[0], []) for t in FAMILY)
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
