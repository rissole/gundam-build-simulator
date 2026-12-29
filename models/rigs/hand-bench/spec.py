#!/usr/bin/env python3
"""Writes spec.json, the hand bench structure's places and rooms, from the design's own numbers.
Run it again when AWAY, the bench's travel, changes: python3 -B models/rigs/hand-bench/spec.py"""
import json, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2]/"design/game/rig-redesign"))
import hand_cart_frame as F
OUT = F.AWAY
SLOTS = 4.262, 4.96, 5.04
def r(*v): return [[round(min(v[i], v[i+1]), 4) for i in (0, 2, 4)], [round(max(v[i], v[i+1]), 4) for i in (0, 2, 4)]]
def both(*v): return [r(*v), r(-v[0], -v[1], *v[2:])]
A, B = F.SILL
bench = (both(A, B, 2.96, 5.12, .245, .365) + both(A, B, 2.98, 3.08, .365, 2.63) + both(A, B, 5.02, 5.12, .365, 2.63)      # sills, legs
    + both(A, B, 2.98, 5.12, 2.63, 2.75)                                                                                 # tracks
    + both(.775, .835, 3.08, 3.26, .365, .425) + both(.775, .835, 4.82, 5.02, .365, .425)                                # foot ribs
    + both(.775, .835, 3.08, 3.23, 2.48, 2.63) + both(.775, .835, 4.87, 5.02, 2.48, 2.63)                                # head ribs
    + both(A, B, 3.08, 3.23, 2.605, 2.63) + both(A, B, 4.87, 5.02, 2.605, 2.63)                                          # head plates and bolts
    + [r(-.44, .44, 3.0, 4.0, .325, .365), r(-.44, .44, 4.05, 5.10, .325, .365)]                                         # castings
    + [r(-A, A, 3.004, 3.076, .235, .325), r(-A, A, 4.814, 4.886, .235, .325)]                                           # cross rails
    + both(.745, A, 2.97, 3.11, .245, .325) + both(.745, A, 4.78, 4.92, .245, .325)                                      # their end plates
    + both(.415, .475, 3.076, 4.814, .235, .325)                                                                         # keels
    + both(.44, A, 4.23, 4.35, .325, .365) + both(.44, A, 4.91, 5.09, .325, .365)                                        # steps
    + both(.44, .465, 3.28, 3.76, .335, .353) + both(.74, A, 3.28, 3.76, .335, .353)                                     # shelf ledges
    + both(.767, .777, 3.09, 3.19, .06, .245) + both(.833, .843, 3.09, 3.19, .06, .245)                                  # front forks
    + both(.767, .777, 4.90, 5.09, .06, .245) + both(.833, .843, 4.90, 5.09, .06, .245)                                  # back forks
    + both(.767, .853, 3.115, 3.165, .075, .125) + both(.767, .853, 4.925, 4.975, .075, .125)                            # axles, caps
    + both(.79, .82, 5.12, 5.28, 1.0, 1.04) + both(.77, .84, 5.12, 5.132, .96, 1.08) + [r(-.82, .82, 5.259, 5.301, .999, 1.041)]     # push bar
    + [r(-.03, .03, 4.82, 4.88, .07, .235)]                                                                              # latch housing
    + both(A, .837, 4.505, 4.55, 2.638, 2.742) + both(A, .837, 3.09, 3.128, 2.638, 2.742)                                # track stops
    + both(B, .855, 3.00, 3.06, 2.49, 2.55))                                                                             # chain wheel caps
bench += both(.768, .79, 5.168, 5.192, 1.008, 1.032) + both(.767, B, 5.06, 5.08, .18, .20)                                    # bail pins, brake pins
spare = [r(-.767, -.735, 5.08, 5.12, .26, 1.03), r(-.80, -.735, 5.08, 5.27, .98, 1.03), r(-.767, -.735, 4.886, 5.12, .26, .30),
         r(-.767, .767, 4.886, 4.912, .20, .30), r(-.05, -.02, 4.84, 4.912, .18, .24)]                                   # cables from bail to latch and brakes
spare += both(.735, .80, 4.886, 5.09, .20, .30)
spare += [r(-A, A, f-.02, f+.02, .325, .365) for f in SLOTS]                                                             # T-slots, lips in one piece; void guards the slots
spare += (both(.83, .855, 2.96, 5.12, .245, .365) + both(.83, .855, 5.02, 5.12, .355, 2.64) + both(.83, .855, 2.98, 5.12, 2.62, 2.75)      # 10 proud: welds, flanges, plates
    + both(A, B, 2.96, 2.995, .35, .465) + both(.46, .505, 3.06, 3.106, .235, .325) + both(.46, .505, 4.784, 4.83, .235, .325))  # front legs' feet, keel to rail
P, home = F.THUMB_REAR, F.THUMB_REAR
bridge = ([r(-.733, .733, P-.045, P+.045, 2.52, 2.63)] + both(.733, .745, P-.17, P+.17, 2.52, 2.735) + both(.69, .745, P-.03, P+.03, 2.63, 2.735)
    + both(.733, .965, P-.03, P+.03, 2.53, 2.62) + both(.925, .97, P-.03, P+.60, 2.53, 2.62) + both(.9265, .9685, P+.549, P+.591, 1.45, 2.62)
    + both(.925, .97, P+.56, P+.625, 1.785, 1.815))
nodes = {"Bench": dict(parent=None, at=[0, 0, 0], rooms=bench, spare=spare),
         "Bail": dict(parent="Bench", at=[0, 5.18, 1.02], rooms=[r(-.787, .787, 5.166, 5.262, .935, 1.034)]),
         "Latch": dict(parent="Bench", at=[0, 4.85, 0], rooms=[r(-.016, .016, 4.834, 4.866, -.04, .18)]),
         "Bridge": dict(parent="Bench", at=[0, P, 2.575], rooms=bridge, spare=both(.87, .94, P+.01, P+.09, 2.53, 2.62))}     # gusset at each handle's first turn
for s, n in ((1, "R"), (-1, "L")):
    nodes["Brake_"+n] = dict(parent="Bench", at=[s*.805, 5.07, .19], rooms=[r(s*.781, s*.829, 5.03, 5.085, .07, .205)])
    nodes["Track_Pin_"+n] = dict(parent="Bridge", at=[s*.75, P, 2.689], rooms=[r(s*.70, s*.85, P-.012, P+.012, 2.677, 2.701)])
    nodes["Trigger_"+n] = dict(parent="Bridge", at=[s*.9475, P+.61, 1.80], rooms=[r(s*.936, s*.959, P+.598, P+.665, 1.50, 1.812)])
    for e, f in (("F", 3.14), ("B", 4.95)):
        nodes["Wheel_%s%s" % (e, n)] = dict(parent="Bench", at=[s*.805, f, .10], rooms=[r(s*.785, s*.825, f-.113, f+.113, -.013, .213)])
    for e, d in (("F", -.12), ("B", .12)):
        nodes["Roller_%s%s" % (e, n)] = dict(parent="Bridge", at=[s*.785, P+d, 2.689], rooms=[r(s*.745, s*.825, P+d-.0505, P+d+.0505, 2.6385, 2.7395), r(s*.728, s*.75, P+d-.0155, P+d+.0155, 2.6735, 2.7045)])
low, high = .75, 2.46
void = {"Bench": [r(-.4, .4, 3.08, 3.92, .32, .366), r(-.425, .425, 3.055, 3.945, .3535, .366)]
    + [r(-A, A, f-.006, f+.006, .3415, .366) for f in SLOTS] + [r(-A, A, f-.011, f+.011, .3415, .3525) for f in SLOTS]
    + both(.4405, .7645, 3.28, 3.76, .3535, .366) + both(.4755, .739, 3.12, 4.22, .10, .334)
    + [r(-.4145, .4145, 3.0765, 4.8135, .02, .3245)] + [r(-.764, .764, 3.0, 5.05, .3655, 2.519)]
    + [q for f in (P, F.THUMB_FRONT) for q in both(.836, .846, f-.0075, f+.0075, 2.6815, 2.6965)]
    + both(.766, .844, 3.27, 4.81, .43, 2.47)
    + both(.798, .812, 3.045, 3.085, .50, 2.44)
    + both(.754, .858, 2.959, 2.9795, low, high) + both(.754, .858, 3.0805, 3.101, low, high) + both(.754, .7645, 2.959, 3.101, low, high) + both(.8455, .858, 2.959, 3.101, low, high)
    + both(.8455, .97, 2.94, 4.89, .43, 2.48),
  "Bridge": [r(-.45, .45, P-.046, P-.037, 2.5695, 2.5805), r(-.45, .45, P+.037, P+.046, 2.5695, 2.5805), r(-.45, .45, P-.036, P-.028, 2.565, 2.585), r(-.45, .45, P+.028, P+.036, 2.565, 2.585)]}
empties = {"Mount_Arm_R": ["Bench", [.805, 3.03, 0], 0], "Mount_Arm_L": ["Bench", [-.805, 3.03, 0], 0], "Mount_Table": ["Bench", [0, 4.05, .365], 0],
    "Mount_Front_Post": ["Bench", [0, 4.29, .365], 0], "Mount_Finger_Post": ["Bench", [0, 5.0, .365], 0],
    "Mount_Lifting_Head": ["Bridge", [0, P, 2.575], 0]}
covers = {"Cover_Near": dict(parent=None, at=[0, 3.5, .353], rooms=[r(-.424, .424, 3.056, 3.944, .353, .365)])}
for s, n in ((1, "R"), (-1, "L")): covers["Shelf_"+n] = dict(parent=None, at=[s*.6025, 3.52, .353], rooms=[r(s*.442, s*.763, 3.281, 3.759, .353, .365)])
end = 5.05+OUT; grooves = [(3.08, 7.31-2.30+OUT)]
rails = both(.775, .835, 3.0, end, -.03, .0015)
rails += [r(-.06, .06, f-.06, f+.06, -.012, .0015) for f in (4.85, 4.85+OUT)] + [r(-.03, .03, f-.03, f+.03, -.06, .0015) for f in (4.85, 4.85+OUT)]
rvoid = [q for a, b in grooves for q in both(.7985, .8115, a+.002, b-.002, -.0165, .003)] + [r(-.013, .013, f-.013, f+.013, -.042, .003) for f in (4.85, 4.85+OUT)]
spec = {"away": OUT, "bridge_run": round(F.THUMB_FRONT-F.THUMB_REAR, 4),
 "hand_bench": dict(limits=[14000, 30000, 1600], nodes=nodes, empties=empties, void=void),
 "hand_bench_covers": dict(limits=[300, 3000, 200], nodes=covers, empties={}, void={}),
 "hand_bench_rails": dict(limits=[800, 7000, 400], nodes={"Rails": dict(parent=None, at=[0, 0, 0], rooms=rails)}, empties={}, void={"Rails": rvoid}),
 "kneeling_mat": dict(limits=[150, 2500, 150], nodes={"Mat": dict(parent=None, at=[0, 0, 0], rooms=[r(-.25, .25, -.3, .3, 0, .015)])}, empties={}, void={})}
for d in spec.values():        # a free way ends half a millimetre inside the faces round it
    if isinstance(d, dict): d["void"] = {n: [[[round(v+.0005, 4) for v in lo], [round(v-.0005, 4) for v in hi]] for lo, hi in q] for n, q in d["void"].items()}
text = json.dumps(spec, separators=(", ", ": "))
for k in ('"hand_bench', '"kneeling', '"nodes', '"empties', '"void', '"Wheel', '"Roller', '"Brake', '"Track', '"Trigger', '"Bridge": {', '"Bail', '"Latch', '"Cover', '"Shelf'): text = text.replace(k, "\n"+k)
(HERE/"spec.json").write_text(text+"\n")
print("spec.json written, AWAY %.2f" % OUT)
