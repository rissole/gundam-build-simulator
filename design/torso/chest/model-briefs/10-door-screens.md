# Run 10: the cockpit door's skin, latch and hinges; the screens' latch and corners

Read [README.md](README.md) first; with it this brief is complete. RUN is `chest_door_screens`. Size: about 40 steps.

The door swings up in front of the pilot on two gas springs. One lever, inside or out, turns a gear that pulls two bolts through racks: the player builds that works part by part and closes a cover over it. The screens hang in slim frames on both walls and click down with a tongue and three thumb latches.
**Where they go,** view once: `design/torso/chest/parts/door-apart.jpg` and `screens-apart.jpg`.

## Parts

| CH- | Part | Copies | Finish | Size, mm | Triangles | Shape it as |
| --- | --- | --- | --- | --- | --- | --- |
| 622 | Outer skin | 1 | Grey | 1146 × 994 × 4 | 2020 | Door's outer sheet, 4 thick. Pressed: two fields stand 7 proud, hollow behind, each with a 15 wide sloped shoulder, one above and one below the door's cross rail. The rail's screws sit at x ±150, z 13.92: stay 40 clear of them, 70 in from the edges and clear of the two upper notches. In each field two upright beads, 25 wide and another 3 proud, no more than 10 past the sheet in all |
| 621 | Latch cover | 1 | Grey | 994 × 321 × 29 | 2020 | Shallow pan over the latch, the skin's lower fourth: three long beads 26 wide and 3.5 proud at a quarter, half and three quarters of its height, round ends, the middle one parted by the lever; a round seat 4 proud for the lever's shaft. Outside only: its inside stays, so `r.plain(621, 'its inside covers the latch work', '-Y')` |
| 623 | Pad | 4 | Leather | 270 × 250 × 39 | 960 | Leather cushion inside the door, by the same saddler as the cockpit's walls: `def pad` and `PILLOW` in `models/chest/src/chest_cockpit.py` made those (the brown pads in `models/chest/output/chest_cockpit.jpg`, look once); copy them. Two by two cushions, each a curve from seam to seam, never a flat top between cut lines; a round pipe along the edge, the hem folded over a board behind, `r.plain` |
| 620 | Handle | 2 | Ochre | 171 × 48 × 20 | 960 | Door lever, one inside and one out: a boss clamped round the square shaft, an arm with a waist, a palm-wide grip rounded in front and at its sides; the back of its end is a seat and stays flat. Cast, as on a ship's door |
| 612 | Gear case | 1 | Frame | 237 × 110 × 16 | 1170 | Cast base of the latch works: a plate 5 thick with two racks' guide ribs, a turned seat round the shaft, bosses at the screws, shallow pockets between |
| 628 | Hinge plate | 2 | Frame | 160 × 90 × 68 | 1320 | Plate with two hinge eyes at its ends and a fork for the gas spring in the middle: forged; eyes run into the plate with gussets, fork ears round |
| 626 | Hinge arm | 4 | Frame | 80 × 46 × 31 | 990 | Eye with a long foot: the eye's boss thick, the arm a T in section |
| 631 | Spring foot | 2 | Frame | 76 × 36 × 31 | 1050 | Small fork on a plate for the spring's lower end: ears round at the pin, a rib between plate and ear |
| 637 | Rod eye | 2 | Frame | 62 × 24 × 22 | 960 | Eye screwed on the gas spring's rod: a round eye, a neck, a hexagon to hold it by |
| 611 | Push block | 2 | Steel | 57 × 28 × 27 | 990 | Block that pushes a bolt: machined, fork arms with their outer corners cut 3, a spring's seat turned in, the flat back milled 2 deep |
| 653 | Corner key | 8 | Steel | 120 × 100 × 6 | 480 | L of 6 mm plate, all of it inside a frame's corner: its outline stays; down each leg, on both faces, a stiffening groove 1.2 deep with round ends |
| 654 | Tongue | 1 | Ivory | 1170 × 41 × 20 | 1050 | Long nylon tongue a screen's edge drops on: a rounded lead-in along its top, lightening bays below between the screws, tapered ends |
| 655 | Latch knob | 3 | Ochre | 76 × 28 × 28 | 420 | Thumb knob on a shaft: it turns in a round hole, so its side stays; a dished face with a thumb bar left standing across it, a neck turned in the shaft's free stretch, a chamfered end |
| 656 | Latch arm | 3 | Steel | 44 × 16 × 14 | 450 | Cam that catches the rail: an eye, a hooked nose with a sloped lead-in |
| 671 | Glass clip | 12 | Ochre | 24 × 21 × 16 | 320 | Spring clip that holds glass: the leaf hollowed 1 deep on both faces inside a rim, its free lower edge rounded, the round foot with a domed end |

## In this run

- **Sheet is sheet.** 622 keeps one thickness everywhere, 3 to 4: what stands out in front is hollow behind. 622 and 621 are seen from outside for the whole game, one above the other: the same bead ends, the same broken edges, an even gap.
- **Grooves keep one width** from end to end and run parallel to an edge or round a screw: 653, 621 and 671 are nothing but their lines.
- **The works,** 612, 611, 656 and 653, are hand-size steel: 1 mm broken edges, crisp pockets with corners of radius 3 to 5.
- **Paint `K.Steel`** on the bores of 626, 628 and 637 and the shaft seat of 612. Nothing else.
- **Relieve** 622, 621, 612, 623, 628, 626, 631, 653, 654, 655 and 671.
- **On every side:** the back of 628 and 631 and the underside of 612 are where this run could stay a box.
- **Order:** 622 with 621; 628, 626 and 631; 620; 612 and 611; 623; the screens' five; 637.

## Done

`r.finish()` prints PASS for all 15, in at most 2 rounds after the first full sheet. Report as the shared page says.

**Coordinator,** from the root of the worktree `swarm/M3`, one Blender at a time:
- Before launch: `python3 models/chest/src/run.py chest_door_screens start`
- Each round: read `models/chest/src/chest_door_screens.py`, then `python3 models/chest/src/run.py chest_door_screens`. Send back what it prints and `models/chest/output/chest_door_screens.jpg`. A script that breaks before the first `ok` or `NO` line isn't a round.
- To see parts large, after a run: `python3 models/chest/src/run.py chest_door_screens look 622 628` draws `models/chest/work/chest_door_screens/look.jpg`.
