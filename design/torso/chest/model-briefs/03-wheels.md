# Run 3: the cockpit's wheels, their drive and brake

Read [README.md](README.md) first; with it this brief is complete. RUN is `chest_wheels`. Size: about 40 steps.

The cockpit rolls into the chest on four hand-size wheels while the player sits in it. The rear pair is driven: motor, rubber coupling, three gears in a housing, a brake with a release ring. All of it is built at the bench, seen from half a metre, so this run is small machinery with real detail. Gears, shafts, bearings and screws are made elsewhere.
**Where they go,** view once: `design/torso/chest/parts/wheels-apart.jpg`.

## Parts

| CH- | Part | Copies | Finish | Size, mm | Triangles | Shape it as |
| --- | --- | --- | --- | --- | --- | --- |
| 401 | Drive housing | 2 | Frame | 250 × 228 × 34 | 1960 | Cast iron gear housing: an open tray with a rim 10 wide where the cover lands, wider at every screw, thick bosses round the three shaft bores joined by two ribs on the blank outer side, wings that taper into the body |
| 411 | Drive wheel | 2 | Frame | 144 × 144 × 70 | 1760 | Cast wheel with a hub. Between hub and rim a dished web with five round-cornered windows, clear of its six holes, if the check allows; else five shallow pockets. Rim with a small lip each side of the tyre |
| 412 | Plain wheel | 2 | Frame | 144 × 144 × 42 | 1480 | Its plain sister: same web, same rim, a bearing hub instead of the key |
| 413 | Tyre | 4 | Rubber | 180 × 180 × 32 | 900 | Hard rubber tyre: flat tread with two shallow grooves 2 deep, shoulders rounded 4 |
| 418 | Motor bracket | 2 | Frame | 250 × 132 × 84 | 1260 | Cast bracket: a round flange for the motor on two arms. Gussets from the flange into both arms, bosses round the screw holes, arms tapering outwards |
| 419 | Coupling half | 4 | Steel | 32 × 32 × 17 | 450 | Half a jaw coupling: a round aluminium hub with three driving teeth on the inner face where the star leaves room, a clamp slit and a flat for its screw |
| 420 | Rubber star | 2 | Red | 31 × 27 × 6 | 420 | Rubber star between the halves: six rounded lobes round a small hub instead of the hexagon drawn; keep both flat faces and its width |
| 423 | Brake plate | 2 | Steel | 69 × 69 × 6 | 510 | Steel plate with three ears round the screws, the rim cut back between them; a ground ring where the disc rubs |
| 426 | Brake release ring | 2 | Red | 72 × 28 × 9 | 420 | Red pull ring on a stem: a round wire ring, a small shoulder where the stem starts |
| 427 | Drive cover | 2 | Grey | 228 × 90 × 15 | 1260 | The face of the whole drive, so the best-looking plate of the run. Cover of the housing, the drive's face to the player: pressed aluminium, a raised panel following the three shafts, rounded corners, small sunk seats round the four screws |
| 428 | Gear hood | 2 | Grey | 154 × 153 × 13 | 420 | Thin sheet hood over the gears: one thickness, rounded bends, a rolled lip along the free edges |
| 434 | Stub axle | 2 | Chrome | 108 × 34 × 34 | 900 | Ground stub axle: lead-in at both ends, a thread relief groove beside the collar, otherwise plain |
| 435 | Wheel bracket | 2 | Frame | 184 × 160 × 61 | 1020 | Cast bracket: T-shaped foot, an arm tapering towards the axle in both views, an I in section: 12 deep on its free sides with a rib to the boss. The end round the axle is a round boss, not a square corner |
| 436 | Wheel cap | 2 | Grey | 47 × 47 × 5 | 450 | Pressed cap: a shallow dome with a flat rim and a small grip dimple |
| 451 | Ear | 2 | Frame | 1200 × 220 × 100 | 1780 | Long welded aluminium shelf that carries the whole cockpit on its mounts. Plates of even thickness, the cross walls cut away in a curve at their free corners, a folded lip along the free long edge, a round doubler under each mount's seat |

## In this run

- **Mirrored copies** come by themselves.
- **Relieve** (401, 418, 435, 451): the parts that take `r.relieve`. No other: a wheel, a brake plate, a coupling and an axle need their whole seat.
- **On every side:** 401's flat back, 435's foot, 418's arms and the long underside of 451 are where this run could stay a box. 451 underneath: two long pressed swages between its seats, 8 deep.
- **Paint `K.Steel`:** the bores and the flat joint face of 401, the rim where the tyre sits on 411 and 412, the motor's seat on 418, the axle's boss face on 435. Nothing else.
- **Round things** have 32 sides or more here: the player holds them close.
- 420, 419 and 411 may change outline inside the design's solid; what is red keeps its place wherever metal or rubber is left there. If the check refuses a lobe or a window, keep the red and shape beside it.
- **Order:** 411 and 412 first, as a pair; 401 with 427; 418, 435; 451; the small ones.

## Done

`r.finish()` prints PASS for all 15, in at most 2 rounds after the first full sheet. Report as the shared page says.
