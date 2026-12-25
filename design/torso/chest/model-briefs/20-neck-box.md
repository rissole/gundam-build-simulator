# Run 20: the box under the head, its foot, walls and webs

**Plain test shapes with the numbers below passed for all eleven parts, export and all.** Take the numbers, not their plain look.

Read [README.md](README.md) first; with it this brief is complete. RUN is `chest_neck_box`. Size: about 20 steps.

The robot's neck stands on a steel box 1.4 m long that reaches forward from its foot like a small crane arm: 5 t of head at one end, two thick yellow pins a side at the other. The player builds it from single plates on the bench: crossed webs with half laps, a carrier for the spoke, six walls, and a forged foot pulled up from below until its teeth stand in their notches.
**Where they go,** view once: `design/torso/chest/parts/neck-apart.jpg`. Flange, spoke and ring nut are made already.

## Parts

Numbers in metres, robot places; ± means both sides of X 0.

| CH- | Part | Copies | Finish | Size, mm | Triangles | Shape it as |
| --- | --- | --- | --- | --- | --- | --- |
| 361 | Foot | 1 | Frame | 960 × 300 × 185 | 2700 | Dark forging in one piece, the strongest part here; see below |
| 367 | Side plate (the right one) | 1 | Frame | 1430 × 680 × 25 | 2700 | Outer wall that carries everything down to the pins. Outside (X .480) 8 deep: bays Y −.905 to −.645, −.612 to −.250, −.218 to .150, .182 to .442, Z 14.892 to 15.300, each in two triangles beside a slanting rib 18 wide that climbs forwards; one pocket between the pins, Y −.868 to −.755, Z 14.700 to 14.862. Inside (X .455) the same bays 5 deep, without the slants |
| 365 | Rear plate | 1 | Frame | 910 × 440 × 25 | 2000 | Wall with a window: beside it bays X ±(.278 to .405), Z 14.980 to 15.305, 7 deep on both faces. The strips at X ±.25 stay, the webs are screwed there; the window's rim stays flat, a seal lies on it |
| 364 | Front plate | 1 | Frame | 910 × 490 × 25 | 2000 | Its twin without a window: bays X ±(.278 to .405) and ±(.014 to .222), Z 14.895 to 15.295, 7 deep on both faces; the middle two may have slants |
| 354 | Top plate | 1 | Frame | 1380 × 910 × 25 | 2000 | Lid; the flange covers its front half. Above, behind the flange: bays Y −.890 to −.465, X ±(.150 to .405) and −.120 to .120. Below: X ±(.278 to .405) by Y −.890 to −.260 and .258 to .420, and X −.222 to .222 by Y −.890 to −.400. All 7 deep |
| 363 | Bottom plate | 1 | Frame | 1105 × 910 × 25 | 1800 | Below: bays Y −.615 to −.255, X ±(.028 to .222) and ±(.250 to .405), and corners X ±(.170 to .405), Y .250 to .420. Above: X ±(.064 to .222), Y −.615 to −.262. All 7 deep |
| 351 | Long web | 2 | Frame | 1380 × 440 × 24 | 2000 | Bent like a beam between front and rear: on both faces 7 deep, bays Y −.872 to −.580 and −.550 to −.265, Z 14.915 to 15.275, in triangles beside slanting ribs; ±(.012 to .195), Z 15.040 to 15.275, over the carrier; .265 to .402, Z 14.915 to 15.275 |
| 352 | Cross web | 2 | Frame | 880 × 440 × 24 | 1600 | The same family: bays X ±(.012 to .215), Z 15.040 to 15.275, and ±(.286 to .412), Z 14.915 to 15.275, 7 deep on both faces |
| 353 | Spoke carrier | 1 | Frame | 476 × 436 × 40 | 1600 | Square ring the ring nut pulls against: in each corner, above and below, a three-sided pocket 6 deep, corners (.222, .096), (.222, .202), (.074, .202); **no deeper,** screw holes run between them |
| 368 | Foot pin | 4 | Ochre | 60 × 40 × 40 | 700 | Turned pin with a tapered nose, right as drawn |
| 374 | Earth strap | 1 | Copper | 290 × 40 × 4 | 300 | Strip cut from sheet, right as drawn; round its corners |

**361.** Base 40 thick, two lugs a side, two teeth 25 × 25, the key's slot below. 42CrMo4, and worked hard: it is thickened, hardly cut.
- Top (Z 14.660), in front of the slot only: three bays 14 deep, Y −.766 to −.672, X −.395 to −.175, −.150 to .150, .175 to .395.
- **Whole stays** the strip Y −.95 to −.83 with its four M24 and the cable's hole, and the roots of the lugs: nothing sunk there.
- A low wall ties the two lugs of each side: X ±(.413 to .4425), Y −.862 to −.728, up to Z 14.695. A gusset inside each front lug, 14 thick: from X ±.386 at the base to Z 14.735 at the lug. A rib along the slot's rear edge, Y −.846 to −.830, up to Z 14.669, between the walls.
- Sole: four sunk fields 4 deep in front of the slot, Y −.764 to −.668, X ±(.045 to .215) and ±(.265 to .395).
- Lugs like forged horns: their block-out bevels stay, a radius at every root but beside the M24, where a washer needs the room.

## In this run

- **The tool for all these bays:** `r.cut(o, build(('hull', points), r.parts[o.name].at))`: the outline 20 outside the face, on the face, and at the floor, there smaller by 4 on every side; metres, robot places. For round corners take more points or `rounded` of run 1.
- **One family:** the same rib (12 to 30 wide), the same corner radius (12 to 16), the same broken edge. These are heavy plates milled and stiffened, so no field may read as a scratch: 7 is the least on the walls.
- **Walls:** 7 from both faces of a plate leaves 10 or 11; go no deeper. Screw holes run in from the plates' edges, 42 long: no bay comes nearer to an edge than the numbers say.
- **Order in each part:** `r.body(o)`, bays, walls and gussets, broken edges, `r.holes(o)` last. `broken(o, .003)` of `models/chest/src/curved.py` did it on every plate, .004 on 361, .001 on 368, .0006 on 374. On 368 the edge at the screw's end came out ragged in the test: look at it.
- `r.relieve(361, 353, 354, 363)`; `r.as_drawn(368, 'a turned pin')`, `r.as_drawn(374, 'a strip cut from sheet')`.
- **Paint `K.Steel`:** the outsides of 361's lugs and its sole; the edges of 351, 352 and 353 that bear. Nothing else.
- 367 is made as the right one; the left is mirrored later by a script.
- **Order of parts:** 361; 367, 365 and 364 as one look; 351, 352, 353; 354, 363; 368, 374.

## Done

`r.finish(budgets={'CH-361': 2700, 'CH-367': 2700, 'CH-365': 2000, 'CH-364': 2000, 'CH-354': 2000, 'CH-363': 1800, 'CH-351': 2000, 'CH-352': 1600, 'CH-353': 1600, 'CH-368': 700, 'CH-374': 300}, grow={'CH-361': .085})` prints PASS for all 11, in at most 2 rounds. Report as the shared page says.

**Coordinator,** from the root of the worktree `swarm/M3`, one Blender at a time: `start.jpg` and `facts.txt` in `models/chest/work/chest_neck_box/` are drawn on this data (not in git). Each round `python3 models/chest/src/run.py chest_neck_box`, then `run.py chest_neck_box look 361 367` to see parts large.
