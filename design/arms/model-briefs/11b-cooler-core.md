# Run 11b: the cooler's tank, matrix and fan

This brief is self-contained with the two shared pages that [README](README.md#what-every-run-shares) names. Don't open AGENTS.md skills, workshop state or other documents. RUN is `arms_cooler_core`.

**What it is.** What cools the arm's oil and stores it: a long pressure barrel with a rubber bladder inside, eight finned tubes between two oil headers, and a six-bladed fan that pulls air through them. The player slides tube after tube into the header and screws on blade after blade. Eleven numbers, twenty-three pieces.

**Look.** View once each: `design/arms/parts/cooler-together.jpg` and `cooler-apart.jpg` (which part is where; plain solids), `models/arms/output/arms_bone_box.jpg` (this arm's metal), `models/chest/output/chest_base_mounts.jpg` (accepted: this depth, these edges).

| AR- | Part | Copies | Finish | Size, mm | Holes | Triangles | Shape it as |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 447 | Oil tank | 1 | Frame | 860 × 230 × 216 | 10 | 4400 | A forged pressure barrel with turned hoops, on three webbed feet |
| 449 | Gas head | 1 | Frame | 208 × 208 × 22 | 0 | 2000 | Its screwed lid: ribbed like a wheel, notched for the wrench |
| 448 | Tank bladder | 1 | Rubber | 823 × 194 × 194 | 0 | 1800 | A long soft bag with folds down its length and a thick bead |
| 443-A | Rear oil header | 1 | Frame | 400 × 80 × 40 | 15 | 2400 | A cast rail: **eight round bosses show where the eight tubes enter** |
| 443-B | Front oil header | 1 | Frame | 400 × 80 × 40 | 15 | 2400 | Its mirror brother. Its own number |
| 444 | Finned tube | 8 | Steel | 310 × 60 × 32 | 1 | 1640 | An extruded tube with ten thin fins |
| 451 | Fan bridge | 1 | Frame | 310 × 185 × 24 | 7 | 2400 | A cast T: a bar, a ribbed neck, a ring that holds the motor |
| 454 | Fan wheel | 1 | Frame | 102 × 102 × 19 | 12 | 1800 | A hub with six blade pads |
| 455 | Fan blade | 6 | Steel | 145 × 49 × 32 | 2 | 700 | A real blade: thick near the front edge, thin behind, on a flat root |
| 453 | Fan spindle | 1 | Steel | 138 × 14 × 14 | 0 | 700 | A ground shaft with splines and a thread |
| 456 | Fan locknut | 1 | Ochre | 24 × 24 × 12 | 0 | 320 | A slotted ring nut |

All numbers below are millimetres in arm axes. A field's edges are given at its mouth: draft its walls 2 inwards, round its corners in plan by 6 to 12.

## Part by part

**447.** Barrel axis along Z at X 822, Y −310, radius 108, bored 97: the wall is 11.

- Turn the barrel down to radius 104.5 between hoops. Hoops stay on radius 108: 30 wide at both ends, 48 wide at each of the three feet (Z −3835, −4007, −4144), 22 wide at Z −4300 and −4460. Shoulders at 45°. **Never deeper: 7.5 of wall is left.**
- Feet X 700 to 749, 60 × 40: their front X 700 is a seat, their sides stay too, the barrel's wall and the bolts lie right behind. A 45° fillet of 8 where they meet the barrel.
- Closed end Z −4620, 10 thick: at most 3.5 deep. A raised ring on radius 62 to 70 and a round boss of radius 26 stay, the rest sinks. Open end Z −3760: the lid's seat, its mouth broken by 1.

**449.** Axis as the tank. Cap Z −3748 to −3760, radius 104; plug to Z −3770, radius 97. Top: between a hub of radius 30, eight ribs 9 wide and a rim 12 wide, sink 5. The valve sits on radius 13 in the middle. Rim: eight notches 10 wide, 4 deep, in line with the ribs. **The first rib and notch stand 22.5° from the X axis, the rest every 45°,** so the rim is whole where it reaches farthest along X and Y. Plug: two turns of thread, 0.5 deep, crests on radius 97. Bore radius 9 stays.

**448.** Radius 79 outside, 76 inside, Z −3770 to −4593. Eight soft folds run down it from Z −3800 to −4560: rounded ribs 5 high, 14 wide at the foot, fading out at both ends over 30. They stand outwards only: the barrel leaves 18. The closed end is a dome 1.5 high inside the drawn end, no more: it is 3 thick. Bead Z −3770 to −3775, radius 97, stays; a neck fillet of 6 under it.

**443-A and 443-B.** Oil runs down X 660 in the middle of the rail, radius 7, Z −4240 to −4620. Tubes enter the inner face (Y −145 on A, Y 145 on B) at X 660, every 40 from Z −4280 to −4560: **that face stays.** Outer face Y −185 on A, 185 on B.

- *Outer face:* round bosses of radius 14 at X 660 at the eight tube heights stay at full height, joined by a rib from X 650 to 664 down the rail. In front of it 5 deep: X 664 to 680, Z −4262 to −4604. **Not deeper: 13 is all there is over the oil.**
- *Front face X 720:* a channel 20 deep, Z −4306 to −4602, 13 either side of the middle, with three slanting ribs. Above it the rail screws at Z −4270 and −4290: full there.
- *Rear face X 640:* 4.5 deep, 6.5 from the tubes' bores, 12 either side of the middle, Z −4262 to −4604, ribs at every second tube.
- Tie screws pass at X 695, Z −4255 and −4620: flat of radius 12 on both faces. Top Z −4240 seats under the casting and stays.

**444.** Tube along Y at X 660, Z −4280, radius 9, bored 7, its ends plain for 10. Ten fins 1.5 thick stand across it. Cut the four corners of every fin back 6. No slots: the oil's bore lies 7 from the axis. Fins stay thin, straight and apart.

**451.** Bar X 730 to 753, Y −85 to 100, Z −4180 to −4220; neck Y 8 to 42; ring at Y 25, Z −4440, radius 50, bored 13. The bar's rear X 730 is a seat all over and stays (screws at Y −65, 25, 80, Z −4200). From the front X 753: bar 10 deep between the screws; neck 12 deep, Y 14 to 36, Z −4228 to −4384, with cross ribs, leaving two flanges. Rear of the neck 4.5 deep: 6.5 stay between the two. The ring's front seats the motor out to radius 42: flat. Its rim: six scallops 4 deep, at most 21 wide, at 22.5°, −22.5°, −67.5°, −112.5°, −157.5° and 157.5° from +Y towards +Z: the rim stays whole at Y −25, Y 75 and Z −4490. Haunches of 10 from neck to bar and ring.

**454.** Axis X at Y 25, Z −4440, X 835 to 854. Front X 854: six flat pads for the blades stay, each 34 wide round a root of 30. Between them the front is sunk 6 and the rim scalloped 7 deep, no deeper, and at most 19 wide. The first pad points along +Y. Rear X 835: a ring 5 deep, radius 15 to 27. The screws, radius 35 to 41, end 4 under the rear: nothing there.

**455.** Shape the one that is there. The slab, Y 80 to 197, is 17 thick and 46 deep, set at 21°: **cut it to a wing section.** Its leading edge is the one at the front, X 868, Z −4422; its trailing edge the one at X 835, Z −4458. It is thickest 14 at a third from the leading edge, 3 at the trailing edge, both faces curved in at least four steps, the nose rounded but still 10 thick 3 behind its edge, thinner towards the tip, tip corners rounded by 12. The trailing edge ends square, not rounded: the check refuses a shorter blade, and a sharper nose. Root X 854 to 861, Y 52 to 95, stays flat on both faces round its two screws; blend it into the wing with a 45° gusset at Y 80 to 95.

**453.** Along X. X 730 to 753 ground true for the bearings, radius 7. Splines, sixteen, 0.5 deep, X 756 to 808 and X 836 to 852. Thread X 856 to 867, crests on radius 6, five turns, 0.35 deep. Undercut 1 wide at X 854. Lead of 1.3 at both ends.

**456.** Radius 12, X 854 to 866: four wrench slots 4 wide, 2 deep across the rim, at 45° to Y and Z, both edges broken by 1.5. Faces and bore stay.

## In this run

- **Break the outer edges,** one clear 45° facet that catches the light. The runner measures it and names what is still square: 2.5 on 447's feet and both ends, 2 on 443, 451 and 449's rim, 1.3 on 454 and 455's root: 1.3 is the least that counts as broken. On the solid, before the holes go back in: `r.body(o)` first, `r.holes(o)` last.
- **Relieve:** none. **Paint `K.Steel`:** the seats X 700 of 447's feet.
- `r.as_drawn(444, 'an extruded finned tube')` and `r.as_drawn(453, 'a ground spindle')` are allowed; corners, splines and thread are cut all the same.
- **No scatter.** Bays on one face line up and are of a kind: no slivers, no leftover triangles. Paint by the direction a face looks as well as by its place.
- **Walls the design already has stay as drawn, however thin; that is no contradiction.** The fins of 444 are 1.5, and 443-A and 443-B have 5 between tie screw and rail screw (X 695, Y −165 and 165, Z −4263). What you newly cut leaves at least 6 on 447, 443 and 451, 3 on 449, 454 and the blades. No hole, fin, piece or label is added, moved, merged or left out. Nothing stands out past the drawing but 448's folds and the fillets and haunches named here.
- **Order:** 447 and look at it; 443-A, 443-B; 451, 454, 455; 449, 448, 444, 453, 456.
- **Budget:** triangles as listed, use 60 to 90%. **Export at most 1350 KB** (20,560 triangles at 60 bytes; the plain solid of 444 alone takes 1,016).

## Rounds and evidence

`start.jpg` and `facts.txt` are in `models/arms/work/arms_cooler_core/`. Each round: `python3 models/arms/src/run.py arms_cooler_core`. At most two full rounds, a third only for a failed hard check. View `output/arms_cooler_core.jpg` once a round, and at the end `python3 models/arms/src/run.py arms_cooler_core look 447 443-A 451 455`.

**Pass:** the runner prints PASS for all eleven, and `python3 models/arms/src/accept.py arms_cooler_core 1350` prints PASS, or "PASS, but 1 left plain".

**A refusal doesn't stop the run:** do [what the README says](README.md#when-the-check-refuses-what-a-brief-asks-for).

**Stop and report** when two numbers here or in `facts.txt` contradict each other (a thin wall of the design's own doesn't count), the context passes 180k, or a fix needs a file other than `models/arms/src/arms_cooler_core.py`. Save and write `CHECKPOINT.md` first. End as the chest's page says, in at most ten lines.
