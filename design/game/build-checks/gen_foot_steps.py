#!/usr/bin/env python3
"""Emit design/legs/foot-and-ankle/build-steps.csv. Revision 2 (review fixes), plus the
sole-pallet hand-off of the leg holder's Revision 3.1 (2026-12-21): K01, R01, T01, T04-T06.

Usage: python3 design/game/build-checks/gen_foot_steps.py <repo root>
"""
import csv, sys
from pathlib import Path

OUT = Path(sys.argv[1]) / "design/legs/foot-and-ankle/build-steps.csv"
H36 = "hex-27 socket, torque wrench"
H24 = "hex-19 socket"
H12 = "hex-10 key"
JOG = "rig: hold-E jog"
SW = "rig: switch"

rows = []
def s(step_id, stage, station, sub, action, parts="", hw="", tool="", access="", prereq="", group="", notes=""):
    rows.append(dict(step_id=step_id, stage=stage, station=station, subassembly=sub, action=action,
                     parts=parts, hardware=hw, tool=tool, access_dir=access, prereq_steps=prereq,
                     merge_group=group, notes=notes))

def bw(bolt, washer, n):
    return f"{bolt}×{n};{washer}×{n}"

TWO = "hand (two-hand carry)"

# ---------------- S1 frame ----------------
S = "S1 frame"
s("F01", S, "rig", "rear-frame", "place", "FA-100-A×1", tool=TWO, access="+Z", group="rear-frame",
  notes="Outer rear rail (-X; ledge faces inward) into the open outer rear jaws; the jaw end stop locates it.")
s("F02", S, "rig", "rear-frame", "place", "FA-100-B×1", tool=TWO, access="+Z", group="rear-frame",
  notes="Inner rear rail (+X) into the inner rear jaws.")
s("F03", S, "rig", "forefoot-frame", "place", "FA-104-A×1", tool=TWO, access="+Z", group="forefoot-frame",
  notes="Outer forefoot rail into the toe-carriage jaws; carriage parked at BUILD, 300 mm forward of JOINED.")
s("F04", S, "rig", "forefoot-frame", "place", "FA-104-B×1", tool=TWO, access="+Z", group="forefoot-frame",
  notes="Inner forefoot rail into the toe-carriage jaws.")
s("F05", S, "rig", "rig", "engage", tool=SW, access="-", prereq="F01;F02",
  notes="REAR CLAMPS switch -> closed (lamp): jaws grip both rear rails' outer faces, Z240-440, at Y-300 and Y+1000.")
s("F06", S, "rig", "rig", "engage", tool=SW, access="-", prereq="F03;F04",
  notes="TOE CLAMP switch -> closed (lamp): jaws grip both forefoot rails near Y1950 (build position +300).")
s("F07", S, "rig", "rig", "engage", tool=JOG, access="-", prereq="F05;F06",
  notes="ROLL 0->90 deg to the green ghost: underside faces the outer aisle. First ROLL, only bare rails aboard.")
s("F08", S, "rig", "rear-frame", "bolt", "FA-107-A×4", bw("H-12030", "W-12", 8), H12, "-Z (roll 90)", "F07", "rear-frame",
  notes="Crossmember nut plates under both rear-rail ledges at (+-395,-560) and (+-395,1120); two keepers each, driven up through the plate ears. {uses: Nut plate keepers×8}")
s("F09", S, "rig", "rear-frame", "bolt", "FA-107-B×2", bw("H-12030", "W-12", 4), H12, "-Z (roll 90)", "F07", "rear-frame",
  notes="Long cradle nut plates at (+-395,0). {uses: Nut plate keepers×4}")
s("F10", S, "rig", "forefoot-frame", "bolt", "FA-107-C×4", bw("H-12030", "W-12", 8), H12, "-Z (roll 90)", "F07", "forefoot-frame",
  notes="Forefoot nut plates at the hinge-beam and toe joints. {uses: Nut plate keepers×8}")
s("F11", S, "rig", "rig", "engage", tool=JOG, access="-", prereq="F07",
  notes="ROLL 90->0 deg: upright for the crossmembers. (Nothing in the CSV forces F08-F10 first: rolling back early only means rolling again.)")
s("F12", S, "rig", "rear-frame", "bolt", "FA-101×1", bw("H-36140", "W-36", 4), H36, "+Z", "F08;F11", "rear-frame",
  notes="Rear crossmember drops onto both ledges (locating tongues); four M36 into FA-107-A. {uses: Rear frame joints×4}")
s("F13", S, "rig", "rear-frame", "bolt", "FA-102×1", bw("H-36140", "W-36", 4), H36, "+Z", "F08;F11", "rear-frame",
  notes="Front crossmember with the fixed hinge lugs. Squares the rear frame with F12. {uses: Rear frame joints×4}")
s("F14", S, "rig", "forefoot-frame", "bolt", "FA-106×1", bw("H-36140", "W-36", 4), H36, "+Z", "F10;F11", "forefoot-frame",
  notes="Hinge beam; moving lugs face rearward. {uses: Forefoot frame joints×4}")
s("F15", S, "rig", "forefoot-frame", "bolt", "FA-105×1", bw("H-36140", "W-36", 4), H36, "+Z", "F10;F11", "forefoot-frame",
  notes="Toe crossmember closes the forefoot box. {uses: Forefoot frame joints×4}")

# ---------------- S2 cradle ----------------
S = "S2 cradle"
s("C01", S, "rig", "rear-frame", "crane", "FA-103-L×1", tool="crane hook ride", access="+Z", prereq="F09;F11", group="rear-frame",
  notes="Only crane trip of the foot: Foot Bay pad -> four cradle seats at (+-395,+-110). Cradle is about 1.38 x 1.56 x 1.08 m. Magnets on both cheek tops and the outrigger node; the seat holds the landed load, magnets release before bolting.")
s("C02", S, "rig", "rear-frame", "bolt", hw=bw("H-36140", "W-36", 4), tool=H36, access="+Z", prereq="C01", group="rear-frame",
  notes="Cradle feet into FA-107-B; open access from above before the ring. {uses: Rear frame joints×4}")
s("C03", S, "rig", "rear-fittings", "bolt", "FA-230-A×1;FA-230-B×1", bw("H-24070", "W-24", 4), H24, "+Z", "C02", "rear-fittings",
  notes="Pitch rear/forward stops on the cradle while its interior is open. {uses: Mechanical stops×4}")

# ---------------- S3 ankle core ----------------
S = "S3 ankle core"
s("K01", S, "rig", "rig", "engage", tool=JOG, access="-", prereq="C02",
  notes="CORE PROP up through the open frame centre (and the centre openings of the parked sole support and sole pallet #1) to PREP: ring ghost ~250 mm above the pin line, clear of the cheek tops.")
s("K02", S, "rig", "ring", "place", "FA-200×1", tool=TWO, access="+Z", prereq="K01", group="ring",
  notes="Ring rests level on the prop's three pads, ~1.8 m above the floor.")
s("K03", S, "rig", "ring", "place", "FA-204×2", tool="bushing driver", access="+-X", prereq="K02", group="ring",
  notes="Pitch bushings into the ring's side bosses: the only ring work that needs PREP (bosses face the cheeks).")
s("K04", S, "rig", "rig", "engage", tool=JOG, access="-", prereq="K03;C03",
  notes="CORE PROP down to PIN LINE: ring ghost between the cheeks turns green when the bores are concentric.")
s("K05", S, "rig", "rear-fittings", "place", "FA-206×2", tool="hand", access="+Z", prereq="K04", group="rear-fittings",
  notes="Pitch thrust washers dropped into the ring/cheek gaps.")
s("K06", S, "rig", "rear-fittings", "pin", "FA-202×2;FA-208×2", bw("H-24060", "W-24", 4), H24, "+X;-X", "K05", "rear-fittings",
  notes="Short pitch pins through the cheeks from outside (300 mm clear each side), caps two bolts each. No shaft crosses the ring opening. The prop keeps the ring level until both ankle drives are pinned. {uses: Ankle pin caps×4}")
s("K07", S, "rig", "ring", "bolt", "FA-230-C×1;FA-230-D×1", bw("H-24070", "W-24", 4), H24, "-Z", "K02", "ring",
  notes="Roll stops under the ring ears, bolts up from below, reached through the empty ring opening. {uses: Mechanical stops×4}")
s("K08", S, "rig", "ring", "bolt", "FA-220-C×1", bw("H-24070", "W-24", 2), H24, "-Z;-Y", "K02", "ring",
  notes="Roll ring clevis under the rear ring land (behind the cheek): slides +Y under the land, lifts 15 mm onto its key, then two M24×70 up from below. The pitch ring clevis B goes in with the pitch actuator at D02. {uses: Actuator clevis mounts×2}")
s("BA01", S, "bench", "adapter", "bench", "FA-201×1;FA-205×2;FA-220-D×1", bw("H-24070", "W-24", 2), "bushing driver, " + H24, "stand", group="adapter",
  notes="Adapter on a magnetic stand: press both roll bushings and bolt the roll adapter clevis (its open underside keeps the rear roll pin reachable). Must fit the 0.55 m stand sphere; check in the model. {uses: Actuator clevis mounts×2}")
s("K09", S, "rig", "ankle-core", "place", "@adapter×1", tool=TWO, access="+Z", prereq="K07;BA01;K02",
  notes="Prepared adapter lowered into the ring opening (flange ~1.9 m above floor), bushings in line with the roll bores; the prop's centre pad holds it level.")
s("K10", S, "rig", "ring", "place", "FA-207×2", tool="hand", access="+-Y", prereq="K09", group="ring",
  notes="Roll thrust washers dropped into the adapter/ring gaps.")
s("K11", S, "rig", "ring", "pin", "FA-203×2;FA-209×2", bw("H-24060", "W-24", 4), H24, "+Y;-Y", "K10", "ring",
  notes="Short roll pins from front and rear (ring ends lie outside the cheeks), flats engaged; caps two bolts each. {uses: Ankle pin caps×4}")

# ---------------- S4 pitch drive ----------------
S = "S4 pitch drive"
s("D01", S, "rig", "rear-fittings", "bolt", "FA-220-A×1", bw("H-24070", "W-24", 2), H24, "-Z", "C02", "rear-fittings",
  notes="Pitch cradle clevis hung under the outer outrigger pad: slides +Y onto its key, then two M24×70 up from below into the pad. Eye at (-540,850,540). {uses: Actuator clevis mounts×2}")
P = "pitch-actuator"
pitch_pages = [
    ("BP01", "FA-513-A×1;FA-514-A×1", bw("H-12040", "W-12", 4), "Drive cartridge", "Gearbox flanges×4"),
    ("BP02", "FA-515-A×1;FA-522-A×1", "", "Coupling & bearing", ""),
    ("BP03", "FA-516-A×1", bw("H-12030", "W-12", 2), "Lead screw", "Actuator coupling clamps×2"),
    ("BP04", "FA-523-A×1;FA-524-A×1;FA-524-B×1", bw("H-12030", "W-12", 2), "Retain the shaft", "Actuator split shaft collars×2"),
    ("BP05", "FA-517-A×1", "", "Travelling nut", ""),
    ("BP06", "FA-518-A×1", bw("H-12040", "W-12", 2), "Output rod", "Travelling nut to output rod×2"),
    ("BP07", "FA-510-A×1", bw("H-12040", "W-12", 6), "Enclose the drive", "Motor flanges×4|Actuator bearing retainer plates×2"),
    ("BP08", "FA-521-A×1", bw("H-12030", "W-12", 2), "Guide key", "Actuator antirotation guides×2"),
    ("BP09", "FA-528×2;FA-530×1", bw("H-12030", "W-12", 2), "End sensors", "Actuator end sensors×2"),
    ("BP10", "FA-519-A×1;FA-520-A×1;FA-529-A×1;FA-529-B×1", "", "Front guide & seals", ""),
    ("BP11", "FA-511-A×1;FA-512-A×1", bw("H-12050", "W-12", 8), "Close the housing", "Actuator front and rear caps×8"),
    ("BP12", "FA-525-A×1;FA-526-A×1;FA-527-A×1", bw("H-12040", "W-12", 2), "Base eye", "Actuator eye housings×2"),
    ("BP13", "FA-525-B×1;FA-526-A×1;FA-527-A×1", bw("H-12040", "W-12", 2), "Rod eye", "Actuator eye housings×2"),
]
prev = ""
for sid, parts, hw, title, uses in pitch_pages:
    extra = " Leave the rod at neutral, 721 mm eye to eye." if sid == "BP13" else ""
    lead = "Bench interlude, unchanged pages and pace (player: 'building the actuator feels good'). " if sid == "BP01" else ""
    s(sid, S, "bench", P, "bench", parts, hw, H12 if hw else "hand", "stand", prev, P,
      notes=f"{lead}Existing page '{title}'.{extra}" + (f" {{uses: {uses}}}" if uses else ""))
    prev = sid
# Review 08a r1: B rides in on the rod eye. With B bolted first, the actuator can't be seated or removed.
s("D02", S, "rig", "drives", "pin", "@pitch-actuator×1;FA-220-B×1;FA-221-A×2;FA-222-A×2",
  bw("H-24070", "W-24", 2) + ";" + bw("H-12030", "W-12", 2), "hand, " + H12 + ", " + H24, "+Z;-X",
  "BP13;D01;K08;K06", "rear-fittings+ring",
  notes="On the bench, ring clevis B goes on the rod eye: rod Ø50 pin from -X, keeper + one screw. On the foot, FA-500-P comes down with B riding on its rod eye, slides 160 along its axis toward the base clevis, and B drops 12 onto its key on the ring land (a 0.74° tilt about the base eye); two M24×70 down through B into the ring. Last, the base Ø50 pin from -X through the Ø92 longeron port, keeper + one screw. With B bolted first the actuator can't be seated or removed. Base pin/keeper join rear-fittings; B, its bolts and the rod pin/keeper join ring. {uses: Actuator clevis mounts×2|Actuator attachment pin keepers×2}")

# ---------------- S5 hinge ----------------
S = "S5 hinge"
s("H01", S, "rig", "forefoot-frame", "place", "FA-211×2", tool="bushing driver", access="+-X", prereq="F14", group="forefoot-frame",
  notes="Forefoot bushings into the moving lugs while the carriage is still at BUILD.")
s("H02", S, "rig", "forefoot-frame", "bolt", "FA-220-F×1", bw("H-24070", "W-24", 2), H24, "+Z", "F14", "forefoot-frame",
  notes="Forefoot lever clevis on the hinge beam, eye at H+(0,60,220). {uses: Actuator clevis mounts×2}")
s("H03", S, "rig", "rig", "engage", tool=JOG, access="-", prereq="H01;F13;F15",
  notes="TOE CARRIAGE jog rearward to JOINED: moving lugs pass inside the fixed lugs; the ghost axle bore turns green at H=(0,1340,350) (+-2 mm, captured over the last 5 mm).")
s("H04", S, "rig", "rear-fittings", "place", "FA-212×2", tool="hand", access="+Z", prereq="H03", group="rear-fittings",
  notes="Forefoot thrust washers dropped into the two 10 mm lug gaps.")
s("H05", S, "rig", "rear-fittings", "pin", "FA-210×1;FA-213×1", bw("H-24060", "W-24", 2), H24, "-X;+X", "H04", "rear-fittings",
  notes="Continuous axle pushed in from the OUTER side through all four lugs, shoulder engaged; cap on the inner side. Keep the 1.3 m outer corridor clear. {uses: Forefoot axle cap×2}")
s("H06", S, "rig", "rear-fittings", "bolt", "FA-230-E×1;FA-230-F×1", bw("H-24070", "W-24", 4), H24, "-Z;+Z", "H05", "rear-fittings",
  notes="Forefoot stops on FA-102. Flat stop E bolts up from below through the sole gap and meets FA-106's lower rear face under the axle; raised stop F bolts down and meets FA-106's pad at 30° toe raise. {uses: Mechanical stops×4}")

# ---------------- S6 roll drive ----------------
S = "S6 roll drive"
def repeat_actuator(prefix, stage, sub, v, c, g, e, neutral, lead):
    s(f"{prefix}01", stage, "bench", sub, "bench", f"FA-513-{v}×1;FA-514-{v}×1", bw("H-12040", "W-12", 4), H12, "stand", group=sub,
      notes=f"{lead} Drive cartridge. {{uses: Gearbox flanges×4}}")
    s(f"{prefix}02", stage, "bench", sub, "bench",
      f"FA-515-{v}×1;FA-522-{v}×1;FA-516-{v}×1;FA-523-{v}×1;FA-524-{c[0]}×1;FA-524-{c[1]}×1",
      "H-12030×4;W-12×4", H12, "stand", f"{prefix}01", sub,
      notes="Screw support: coupling, bearing, lead screw clamped, retainer and split collar. {uses: Actuator coupling clamps×2|Actuator split shaft collars×2}")
    s(f"{prefix}03", stage, "bench", sub, "bench", f"FA-517-{v}×1;FA-518-{v}×1", bw("H-12040", "W-12", 2), H12, "stand", f"{prefix}02", sub,
      notes="Nut and rod. {uses: Travelling nut to output rod×2}")
    s(f"{prefix}04", stage, "bench", sub, "bench", f"FA-510-{v}×1;FA-521-{v}×1", "H-12040×6;H-12030×2;W-12×8", H12, "stand", f"{prefix}03", sub,
      notes="Enclose the drive and fit the guide key. {uses: Motor flanges×4|Actuator bearing retainer plates×2|Actuator antirotation guides×2}")
    s(f"{prefix}05", stage, "bench", sub, "bench", f"FA-528×2;FA-530×1;FA-519-{v}×1;FA-520-{v}×1;FA-529-{g[0]}×1;FA-529-{g[1]}×1",
      bw("H-12030", "W-12", 2), H12, "stand", f"{prefix}04", sub,
      notes="Sensors, plug, front guide and seals. {uses: Actuator end sensors×2}")
    s(f"{prefix}06", stage, "bench", sub, "bench", f"FA-511-{v}×1;FA-512-{v}×1", bw("H-12050", "W-12", 8), H12, "stand", f"{prefix}05", sub,
      notes="Close the housing. {uses: Actuator front and rear caps×8}")
    s(f"{prefix}07", stage, "bench", sub, "bench", f"FA-525-{e[0]}×1;FA-525-{e[1]}×1;FA-526-B×2;FA-527-B×2",
      bw("H-12040", "W-12", 4), H12, "stand", f"{prefix}06", sub,
      notes=f"Both eyes. Leave the rod at neutral, {neutral} mm eye to eye. {{uses: Actuator eye housings×4}}")

repeat_actuator("BR", S, "roll-actuator", "B", "CD", "CD", "CD", "558",
                "Bench interlude: repeat build of FA-500-R (same parts and order as the pitch pages, 7 pages).")
s("D03", S, "rig", "drives", "pin", "@roll-actuator×1;FA-221-B×2;FA-222-B×2", bw("H-12030", "W-12", 2), "hand, " + H12, "-Y;+Z",
  "BR07;K08;K09;K11", "ring+adapter",
  notes="Seat FA-500-R behind the ring between FA-220-C and FA-220-D; Ø40 pins and keepers. C's pin goes in upward from under the ring (-axis side); D's goes in downward from above (+axis side). Base pin/keeper join ring, rod pin/keeper join adapter. {uses: Actuator attachment pin keepers×2}")
s("D04", S, "rig", "rig", "engage", tool=JOG, access="-", prereq="D02;D03",
  notes="CORE PROP retracts below the frame: both ankle drives now hold the ring and adapter at neutral. Required before ROLL and before the sole carrier.")

# ---------------- S7 services ----------------
S = "S7 services"
s("BJ01", S, "bench", "junction-box", "bench", "FA-600×1;FA-604×4", tool="hand", access="stand", group="junction-box",
  notes="Bench interlude: housing on a stand; four threaded bulkhead sockets (rings and seals included, no screws).")
s("BJ02", S, "bench", "junction-box", "bench", "FA-603×1", bw("H-12040", "W-12", 4), H12, "stand", "BJ01", "junction-box",
  notes="Controller board on its standoffs. {uses: Controller board mounting×4}")
s("BJ03", S, "bench", "junction-box", "bench", "FA-602×1;FA-601×1", bw("H-12040", "W-12", 4), H12, "stand", "BJ02", "junction-box",
  notes="Gasket and lid closed on the bench: all plugs mate outside the box. {uses: Junction box lid×4}")
s("E01", S, "rig", "services", "bolt", "@junction-box×1", bw("H-12040", "W-12", 4), H12, "+Z", "BJ03;C02", "rear-fittings",
  notes="Box onto its frame ears at X150-450,Y650-950,Z460-620, beside the forefoot actuator's lane. Mounting screws join rear-fittings. {uses: Junction box mounting×4}")
s("E02", S, "rig", "services", "connect", "FA-606-A×1;FA-607×3", bw("H-12030", "W-12", 3), "hand, " + H12, "+Z;-X", "E01;D02", "unmerged",
  notes="Pitch branch (1800): front frame, outer outrigger, pitch actuator socket; small eye-pivot loop. Clips stay cell-batched until foot-complete. {uses: Cable clips×3}")
s("E03", S, "rig", "services", "connect", "FA-606-B×1;FA-607×3", bw("H-12030", "W-12", 3), "hand, " + H12, "+Z;-Y", "E01;D03", "unmerged",
  notes="Roll branch (2200): inner frame, pitch loop, ring rear, roll actuator socket. {uses: Cable clips×3}")
s("E04", S, "rig", "services", "connect", "FA-605-L×1;FA-607×5", bw("H-12030", "W-12", 5), "hand, " + H12, "+Z;+X", "E01;K11", "unmerged",
  notes="Main input (2200): box socket, inner rail, cradle, ring, adapter; loops pass through the ring opening BEHIND the adapter (about 40 mm each side at +-10 deg roll: pinch risk, flag for the services model). Shin plug parks in its last clip on the adapter; the leg design mates it. {uses: Cable clips×5}")

# ---------------- S8 forefoot drive ----------------
S = "S8 forefoot drive"
s("D05", S, "rig", "rear-fittings", "bolt", "FA-220-E×1", bw("H-24070", "W-24", 2), H24, "+Z", "F13", "rear-fittings",
  notes="Forefoot fixed clevis reaching back from FA-102, eye at (0,790,520). {uses: Actuator clevis mounts×2}")
repeat_actuator("BF", S, "forefoot-actuator", "C", "EF", "EF", "EF", "612",
                "Bench interlude: repeat build of FA-500-F (7 pages).")
s("D06", S, "rig", "drives", "pin", "@forefoot-actuator×1;FA-221-B×2;FA-222-B×2", bw("H-12030", "W-12", 2), "hand, " + H12, "+Z",
  "BF07;D05;H02;H05", "rear-fittings+forefoot-frame",
  notes="Seat FA-500-F along the centreline between FA-220-E and the lever clevis; Ø40 pins and keepers. Base pin/keeper join rear-fittings, rod pin/keeper join forefoot-frame. {uses: Actuator attachment pin keepers×2}")
s("D07", S, "rig", "rig", "engage", tool=SW, access="-", prereq="D06",
  notes="TOE CLAMP switch -> open (lamp): its jaws open downward. The forefoot now hangs on its hinge and self-locking actuator. Only the jaws move.")
s("D08", S, "rig", "rig", "engage", tool=JOG, access="-", prereq="D07",
  notes="TOE CARRIAGE jog forward to STOW: clear of the toe cap's approach and the forefoot's 0-30 deg sweep.")
s("E05", S, "rig", "services", "connect", "FA-606-C×1;FA-607×1", bw("H-12030", "W-12", 1), "hand, " + H12, "+Z", "E01;D06", "unmerged",
  notes="Forefoot branch (900): one clip at the fixed clevis, box socket to actuator socket; clear of rod and hinge. {uses: Cable clips×1}")

# ---------------- S9 sole ----------------
S = "S9 sole"
s("P01", S, "rig", "rig", "engage", tool=JOG, access="-", prereq="D04",
  notes="ROLL 0->90 deg: sole faces the outer aisle (0.46-1.85 m above floor). Interlock: prop retracted; the forefoot is always held (toe clamp until D06, then its actuator).")
s("P02", S, "rig", "rear-sole", "bolt", "FA-300×1", bw("H-24070", "W-24", 6), H24, "-Z (roll 90)", "P01", "rear-sole",
  notes="Rear carrier hangs on its integral locating spigots, then six bolts up into the rails at X+-560, Y-670/170/1040 (heads in Ø56 counterbores). {uses: Sole carrier mounts×6}")
s("P03", S, "rig", "forefoot-sole", "bolt", "FA-301×1", bw("H-24070", "W-24", 4), H24, "-Z (roll 90)", "P01;H05", "forefoot-sole",
  notes="Forefoot carrier on the moving rails (spigots, then four bolts). {uses: Sole carrier mounts×4}")
for sid, pid, label, carrier in [
    ("P04", "FA-302", "Outer heel pad", "P02"), ("P05", "FA-302", "Inner heel pad", "P02"),
    ("P06", "FA-303", "Outer midfoot pad", "P02"), ("P07", "FA-303", "Inner midfoot pad", "P02"),
    ("P08", "FA-304", "Outer forefoot pad", "P03"), ("P09", "FA-304", "Inner forefoot pad", "P03")]:
    grp = "forefoot-sole" if pid == "FA-304" else "rear-sole"
    s(sid, S, "rig", grp, "bolt", f"{pid}×1;FA-305×4", bw("H-24120", "W-24", 4), H24, "-Z (roll 90)", carrier, grp,
      notes=f"{label}: hangs on the carrier's locating lip, four sleeves into its bores, four recessed bolts. Pair copies interchange. {{uses: Sole pad mounts×4}}")
s("P10", S, "rig", "rig", "engage", tool=JOG, access="-", prereq="P01",
  notes="ROLL 90->0 deg: upright.")

# ---------------- S10 handover and armour ----------------
S = "S10 armour"
s("R01", S, "rig", "rig", "engage", tool=JOG, access="-", prereq="P04;P05;P06;P07;P08;P09;P10",
  notes="SOLE SUPPORT (B5 sole cradle, parked in the rig base with pallet #1's highest point, its twist-lock heads, at most 0.10 m above the floor) jogs up on RAISE carrying the pallet to HANDOVER. It turns green with all six pads in the pallet's seat pockets (sole datum 0.55 m) and the twist locks shut: each seat's two heads enter that pad's underside slots, and the sole support turns the pallet's two lock shafts and the heads turn 90° and draw down.")
s("R02", S, "rig", "rig", "engage", tool=SW, access="-", prereq="R01;D07",
  notes="REAR CLAMPS handle -> open: the jaws open. The foot now sits on the sole support: cradle-to-rig handover.")
s("R03", S, "rig", "rig", "engage", tool=JOG, access="-", prereq="R02",
  notes="CLAMP BEAMS lever on the roll head -> UP (lamp): the empty clamp beams tip up on end about the hinge on the roll head's yoke, clearing the shells' approaches and the foot's way up to travel. They come down again once the right foot has left for the leg rig.")
def shell(sid, pid, label, access, prereq, group, note):
    s(sid, S, "rig", "armour", "bolt", f"{pid}×1;FA-405×4", bw("S-12050", "W-12", 4), H12, access, prereq, group,
      notes=f"{label}: {note} Two tabs engage; four collars, then washers and captive screws (S-12050), through the shell lands. {{uses: Armor captive bolts×4}}")
shell("A01", "FA-402", "Heel cover", "-Y", "R02", "heel-cover", "slides forward onto the rear frame (rig's rear roll head stands >=1.2 m behind the heel).")
shell("A02", "FA-401-L", "Upper plate", "+Z", "R02;E02;E03;E04;E05", "upper-plate",
      "lowers around the adapter through its rear-open notch and closes over the box and harnesses. Must precede both guards.")
shell("A03", "FA-400", "Toe cap", "+Z", "R03;D08", "toe-cap", "lowers onto the forefoot.")
shell("A04", "FA-403-L", "Inner guard", "+X", "A02;K06", "inner-guard", "moves in sideways onto the cradle receiver arms, above the plate skirt.")
shell("A05", "FA-404-L", "Outer guard", "-X", "A02;D02", "outer-guard", "moves in sideways from the outer aisle, above the plate skirt.")

# ---------------- S11 transfer ----------------
S = "S11 transfer"
s("T01", S, "rig", "rig", "engage", tool=JOG, access="-", prereq="A01;A02;A03;A04;A05",
  notes="RAISE to the B5 travel height, set by the leg rig's lying axis (2.35 m with the holder's Revision 3; 2.70 m in today's game). The foot travels finished on pallet #1: armour is part of the foot design.")
s("T02", S, "rig", "rig", "engage", tool=JOG, access="-", prereq="T01", notes="TRAVEL to the leg rig (B5).")
s("T03", S, "rig", "rig", "engage", tool=JOG, access="-", prereq="T02",
  notes="TURN 90 deg so the adapter flange faces the shin's landing position on the leg rig (B5).")
s("T04", S, "leg-rig", "rig", "engage", tool=JOG, access="-", prereq="T03",
  notes="SEAT: the foot arrives at the shin's landing position on the leg rig, 0.35 m lower than today (lying axis 2.35 m), with the sole support and pallet #1 still carrying it; the pallet's lug pins (|x| 0.80-1.05) sit on the axis for the tailstock fork. LAST FOOT-OWNED STEP BEFORE WITHDRAWAL. The shin lands on the adapter key next (leg:S01), then the leg fits the four shin bolts (leg:S02), brings the tailstock IN onto the lug pins (leg:S03) and mates the parked FA-605-L shin plug.")
s("T05", S, "leg-rig", "rig", "engage", tool=JOG, access="-", prereq="T04;leg:S02;leg:S03",
  notes="WITHDRAW: the sole support draws its back bolts from pallet #1, withdraws (B5 0..1 stroke, 0.45 m in 2 s) and lowers below 1.0 m, leaving the pallet on the tailstock fork; then the rig returns home under the portal carriage. Needs the leg's shin bolts in (leg:S02) and the tailstock IN on the lug pins (leg:S03).")
s("T06", S, "leg-rig", "rig", "engage", tool=JOG, access="-", prereq="T05;leg:D02",
  notes="RECOVER pallet #1 once the left leg has left the station (leg:D02; since leg:D01 the tailstock has held the pallet 0.6 m off the old sole plane). Tailstock IN first returns the pallet to the seat pose (allowed with no leg at the station). The foot rig runs in under the portal carriage, raises its sole support and advances 0.45 m to the pallet's back; the capture shoots the back bolts. Tailstock OPEN (only while the back bolts are shot) retracts the latches and backs the fork off. The rig withdraws, lowers and returns to the dispatch with pallet #1 at HANDOVER. The crane's empty-pallet trip then sets pallet #1 on the rest beside the right-foot store, leaving the sole support bare for the right foot's trip on pallet #2 (which needs this and the fork empty).")

with open(OUT, "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
    w.writeheader()
    w.writerows(rows)
print(f"wrote {len(rows)} steps to {OUT}")
