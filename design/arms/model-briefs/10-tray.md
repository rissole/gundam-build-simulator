# Run 10: the valve tray

This brief is self-contained with the two shared pages that [README](README.md#what-every-run-shares) names. Don't open AGENTS.md skills, workshop state or other documents. RUN is `arms_tray`.

**What it is.** The forearm's brain: a cast bed with three oil valves on it, each with a spool that two copper windings pull from side to side. The player builds it on a bench, tests it, and lowers it onto the forearm by two ochre bars. Everything here is seen close, in the hand. Ten numbers, thirty pieces.

**Look.** View once each: `design/arms/parts/tray-together.jpg` and `tray-apart.jpg` (which part is where; plain solids), `models/arms/output/arms_bone_box.jpg` (this arm's metal), `models/chest/output/chest_base_mounts.jpg` (accepted: this depth, these edges). Dark forged and cast bodies, ochre only on what a hand works, copper windings that look wound.

| AR- | Part | Copies | Finish | Size, mm | Holes | Triangles | Shape it as |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 381 | Valve bed | 1 | Frame | 595 × 412 × 106 | 100 | 8800 | A cast manifold: thick bosses, ribs between them, cored from behind. The part of the run |
| 387 | Twist valve block | 1 | Frame | 184 × 184 × 84 | 12 | 2400 | A forged valve body: **the bore shows outside as a barrel, the ports as fins that run down to the bed** |
| 388 | Ram valve block | 2 | Frame | 184 × 184 × 84 | 14 | 2400 | Its brother, with two hose ports in front |
| 385 | Valve power strip | 1 | MotorGreen | 411 × 373 × 106 | 4 | 1400 | A circuit board cut to an H, with copper tracks and six pairs of sprung wipers |
| 396 | Tray grab bar | 2 | Ochre | 368 × 205 × 90 | 4 | 1400 | A bent bar with a grip, on two screwed feet |
| 395 | Tray lifting eye | 4 | Ochre | 97 × 54 × 30 | 0 | 900 | A drop-forged eye bolt: round ring, collar, thread |
| 393 | Selector winding | 6 | Copper | 68 × 68 × 52 | 0 | 900 | A bobbin: two dark flanges, a wound copper coil between |
| 390 | Armature tube | 6 | Steel | 79 × 51 × 44 | 2 | 1100 | A turned tube with a hexagon and a thread at each end |
| 389 | Balance spool | 3 | Steel | 250 × 24 × 24 | 0 | 2560 | A ground spool: six lands, thin waists |
| 382 | Dock spigot | 4 | Steel | 63 × 36 × 36 | 2 | 940 | A turned oil tail: nose, shoulder, thread |

All numbers below are millimetres in arm axes, for the copy that is there. `|X|` means the same on both sides. A field's edges are given at its mouth: draft its walls 2 inwards, round its corners in plan by 8 to 14.

## Part by part

**381.** Rear Y 250, front Y 356, 106 thick. Oil runs inside, radius 7: nearest the rear at Y 294 (X 0, Z −3870 to −4130, and Z −3965 from X 0 to 125), nearest the front at Y 340 (Z −3965 from X −139 to −28; Z −4050 from X −80 to 28).

- *Rear, 26 deep,* |X| ≤ 205, Z −3810 to −4182, floor at Y 276. Bosses stay full: radius 34 at the four oil ports (−138.6, −3965), (−80, −4050), (125, −3965), (65, −4050); radius 32 at the four pilot bores (±202, −3916) and (±202, −4122); radius 58 round the plug (0, −4143), down to the bottom edge. Ribs 12 to 16 wide join boss to boss and run out to the rim. Nothing outside |X| 205: the bars' taps lie there.
- *Front:* columns beside the blocks, 16 deep. Both sides: |X| 150 to 190, Z −3844 to −3888. Left: X −222 to −156, Z −3942 to −4096, one rib across. Right: X 150 to 222, Z −3942 to −3980 and −4020 to −4096. The board lies on |X| 116 to 140, on X 140 to 261 at Z −3991 to −4009, and across Z −4180 to −4198: full height there. Bosses stay: radius 22 at the four screw heads (±202, −3916 and −4122), 20 at the four eyes (±169, −3814 and −4174). Between the upper two blocks: |X| ≤ 104, Z −3917 to −3949, 9 deep.
- *Ends |X| 240,* 10 deep, Y 262 to 344: left Z −3868 to −4132, with two ribs; right Z −3868 to −3942 and −4058 to −4132.
- *Ends Z −3790 and Z −4202,* 12 deep, |X| 92 to 224, Y 262 to 318. The middle |X| ≤ 90 stays flat: the bench jaws hold there.
- *Wing,* X 240 to 355: its underside Y 280 cored 14 deep, X 256 to 344, Z −3962 to −4038, one rib, its two outer corners cut back 20. The wing's own outer corners cut back 22. The socket, radius 40 at X 310, Z −4000, stays as drawn, with the 5 of wall the design leaves beyond it at X 355.

**387 and 388.** Bore along X at Y 480, radius 12.1; port drillings radius 4 in the middle plane, at X 0, ±28, ±56. Four long screws at X ±73, 28 either side of the middle.

- *Both large flanks, 42 from the middle:* 14 deep over |X| ≤ 60, Y 370 to 526. **Left standing: a round barrel, 44 wide, along the bore, and the fins, 12 wide, over the ports:** on 387 five from the barrel down to the bed; on 388 three down (X 0 and ±56), and two up to the front (X ±28). Everything stands as high as the flank was, or 2 lower.
- *Ends |X| 92, below the tube:* 8 deep, Y 370 to 440, 26 either side of the middle.
- *Front Y 540:* 387: one field 12 deep, |X| ≤ 56, 22 either side. 388: 8 deep, |X| ≤ 8 and |X| 48 to 58, 26 either side, corners rounded by 3: the hoses screw into the ports at X ±28 and need a flat of radius 18.
- Bed face Y 356 stays flat and whole; its edge is broken by 3 like every other. Bore, its two threaded mouths and the flat round them stay.

**385.** Board 8 thick, Y 356 to 364. A track of copper runs down both long strips, along the foot and out to the side contact: raise nothing, sink the board beside it 2.6, 3 in from its edges, and paint the track `K.Copper`. Six wipers, 16 × 10, Y 364 to 446: split each into two leaves by a slot 3 wide from Y 380 up, leave a foot 16 high, and round their tips, which must still reach Y 446. Thin the leaves to 6 over Y 386 to 438 **from one side only, the side that looks toward Z −4000 (the middle pair, which stands on it, from either one side)**: the board's outermost faces Z −3865 and −4135 and |X| 136 stay. Break the wipers' long upright edges by 1.3: left square, 82 mm in one piece are refused. Two facets round a tip are enough, the triangles are tight. Paint the wipers `K.Copper`. Four screw holes at |X| 128, Z −3836 and −4181 keep a flat of radius 7.

**396.** Shape the one that is there. Bar radius 20, X 425, Y 300, Z −3836 to −4164; two arms along X; two feet, X 240 to 258. Close both open corners at X 425 with a round bend, bar and arm one forging. Grip: Z −3890 to −4110, **eight long flutes, 2.5 deep and 10 wide, with rounded ends;** the eight ribs between them stay on radius 20, one of them facing each of ±X and ±Y. The check refuses a bar that steps back all round, so no waist and no deeper grip. The arms stay round on radius 20: a screw stands close on either side, at Y 270 and 330, and its driver comes along the arm. Nothing is added there. **The round bend stands at most 10 past the drawing:** a ball of radius 22 at each corner (X 425, Z −3836 and −4164), cut by the 45° plane that meets each arm's axis 18 beyond the corner, does it; a full ball stands nearly 16 out. Feet: rounded ends, else as drawn; break their long edges by 1.5 **before the arms are joined on,** so the break runs on past the arm. 24 sides round the bar, plain slopes at the flutes' ends: 1400 triangles are tight here.

**395.** Ring axis along X at Y 400, outer radius 27, inner 15: a forged ring whose four edges are broken by 3.5, so its section has eight sides, 18 at its thickest. Collar radius 15, Y 356 to 380, **full to where it meets the ring, no waist:** the check refuses a neck thinner than drawn. Its seat Y 356 flat. Thread Y 330 to 354, crests on radius 8, at least seven turns, 0.5 deep.

**393.** Outer radius 34, bore 18.2, X 101 to 153. Flanges 4 thick at both ends, full radius, painted `K.Frame`; beside each flange a groove 1.2 wide, 1.5 deep, and between the grooves the coil, wound: **four even ridges round it,** crests on radius 33.9, hollows 0.8 deeper and no more: the check refuses a coil that stands 1 back all along, and more ridges cost too many triangles. Break the outer edge of both flanges by 1.5. **The wipers bear at Y 446: a smooth contact shoe stands there, round on radius 34 like the coil, not flat,** X 118 to 138, 14 across, painted `K.Steel`. Copper is what the player must read from two metres.

**390.** Along X. Threads, crests on radius 18: X 83 to 91 and X 146 to 160, 0.5 deep. Hexagon X 92 to 101, chamfered at 30° on both sides. Between them the tube stays true, radius 18, X 102 to 144: the winding slides over it.

**389.** Six lands stay as drawn: radius 12 at |X| 22 to 34 and 72 to 88, radius 11 at |X| 106 to 125. On every land of radius 12, three balance grooves round it, 0.8 wide, 0.5 deep. Waists radius 6 swell to the lands with a cone 2 long, no more: oil is measured at those edges.

**382.** Along Y. Nose Y 204 to 250, radius 11, stays true, a lead of 2 at its tip. Shoulder radius 18, Y 250 to 254: two wrench holes, its edge broken by 0.8. Thread Y 254 to 266, crests on radius 12, four turns, 0.5 deep. Bore radius 7.

## In this run

- **Break the outer edges,** one clear 45° facet that catches the light. The runner measures it and names what is still square: 4 on 381, but 1.3 on the wing's end X 355 and beside the plug's key at Z −4202, where little metal is left: 1.3 is the least that counts as broken; 3 on 387 and 388, 1.5 on 396's feet, 1.4 on 385's board. On the solid, before the holes go back in: `r.body(o)` first, `r.holes(o)` last.
- **Threads** are rings or a helix whose crests stay on the drawn radius, **never deeper than 0.5:** the neighbour's thread touches there and the check refuses a face that moved 0.6. The frame's run failed on that. Break the corners of every hexagon by 1.
- **Relieve:** 381. **Paint `K.Steel`:** the flat ring round the bore on both ends of 387 and 388.
- `r.as_drawn(389, 'a ground spool')`, `r.as_drawn(390, 'a turned tube')` and `r.as_drawn(382, 'a turned oil tail')` are allowed; grooves, threads and chamfers are cut all the same.
- **No scatter.** Bays on one face line up, mirror each other and are of a kind: no slivers, no leftover triangles, none under 30 long on 381. Paint by the direction a face looks as well as by its place, so no stray triangle turns steel. The frame's wrist seat was sent back for both.
- **Walls the design already has stay as drawn, however thin; that is no contradiction.** On 381: 5 at the wing's end X 355 beside the socket (4 at its broken edge), 3 to 6 at Z −4202 beside the plug's key, 7 at the two valve ports (±28, −3991 and −4009). What you newly cut leaves at least 6 on 381, 5 on 387 and 388, 1.5 on the small ones. No hole, turn, piece or label is added, moved, merged or left out. Nothing stands out past the drawing but the two bends of 396 and the cones of 389.
- **Order:** 381 and look at it; 387, 388; 385; 396, 395; 393, 390, 389, 382.
- **Budget:** triangles as listed, use 60 to 90%. **Export at most 1550 KB** (22,800 triangles at 60 bytes, and the names; the plain solids of 381, 389, 390 and 382 alone take 5,514, 1,590, 680 and 580).

## Rounds and evidence

`start.jpg` and `facts.txt` are in `models/arms/work/arms_tray/`. Each round: `python3 models/arms/src/run.py arms_tray`. At most two full rounds, a third only for a failed hard check. View `output/arms_tray.jpg` once a round, and at the end `python3 models/arms/src/run.py arms_tray look 381 387 385 393`.

**Pass:** the runner prints PASS for all ten, and `python3 models/arms/src/accept.py arms_tray 1550` prints PASS, or "PASS, but 1 left plain".

**A refusal doesn't stop the run:** do [what the README says](README.md#when-the-check-refuses-what-a-brief-asks-for).

**Stop and report** when two numbers here or in `facts.txt` contradict each other (a thin wall of the design's own doesn't count), the context passes 180k, or a fix needs a file other than `models/arms/src/arms_tray.py`. Save and write `CHECKPOINT.md` first. End as the chest's page says, in at most ten lines.
