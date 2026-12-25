# Run 18: the frame round the core's door

**Every row was tried on this data with a plain test shape; all fifteen can pass within these numbers.**

Read [README.md](README.md) first; with it this brief is complete. RUN is `chest_core_frame`. Size: about 35 steps.

The middle of the robot's back: a gunmetal frame with an eight-sided opening for the reactor's door, ivory armour left, right and below, and clamps that hold it all on two spine legs nobody may drill. The user chose this look from a picture: **dark, engineered frame, calm ivory plates, a few honest dark screw heads.** It stays in view for the whole game, and the player opens the door in it often.
**Where they go,** view once: `design/torso/chest/parts/finished-back.jpg` and `coreframe-apart.jpg`. Behind is Y−, towards the viewer of these pictures.

## Parts

| CH- | Part | Copies | Finish | Size, mm | Triangles | Shape it as |
| --- | --- | --- | --- | --- | --- | --- |
| 335 | Side skin | 2 | Ivory | 1210 × 840 × 220 | 2800 | 20 mm armour beside the opening, leaning: see Ivory. Inside, between the four rubber strips, three pockets 6 deep with corners of radius 20, a land 15 wide round every hole |
| 333 | Sill skin | 1 | Ivory | 1400 × 130 × 20 | 1840 | The long sill under the door: see Ivory. Inside cored 6 deep between the screws and the two square holes, also past the last screw, so that a frame 12 wide and seven bosses' walls stay |
| 345 | Sill corner | 2 | Ivory | 351 × 290 × 20 | 1050 | The sill's raised end: see Ivory. Its inside is hollow by design; relieve the rest 4 deep |
| 323 | Frame plate | 2 | Frame | 1300 × 1200 × 45 | 4800 | Forged plate, its depth drawn already: see Forged |
| 343 | Cover plate | 2 | Frame | 642 × 572 × 34 | 3000 | The frame's missing corner, same forge: see Forged |
| 325 | Window rim | 4 | Frame | 210 × 210 × 38 | 1400 | Turned rim, screwed in by hand: eight finger notches 5 deep in the flange's edge, a step 3 deep and 7 wide turned round its face, the mouth broken 2, three fine rings near the free end where the thread runs out. The opening stays clear |
| 326 | Ring nut | 4 | Steel | 204 × 204 × 8 | 900 | Its nut: fourteen grip notches 18 wide, 3.2 deep from the outside and 4 deep from the free face, so that the ring on the seat's side stays whole; the free edge broken 1 between them |
| 327 | Rib | 2 | Frame | 225 × 45 × 35 | 1020 | Bar that stiffens the frame beside the door, its web, boss and pad drawn already: on both sides of the web, between boss and pad (X 0.707 to 0.793), a pocket 4 deep with sloped ends, 3 clear of the foot; the pad's two outer corners cut back 7; boss and web meet in a radius of 5. The front keeps its seat whole |
| 330 | Kerb strip | 1 | Frame | 770 × 150 × 31 | 1200 | Forged strip above the opening, edges and ribs drawn already: see Forged |
| 321 | Clamp bar | 4 | Frame | 395 × 120 × 52 | 1780 | Forged bar across the leg, 13 kg: behind a pocket 12 deep between the two big threads (X 1.140 to 1.240), in front one 5 deep; above and below a waist 12 deep (X 1.206 to 1.300) that leaves the front 9 of the thickness whole; thick round the two hook rods' holes, the step's outer corner broken 6 |
| 338 | Hanger | 2 | Steel | 220 × 123 × 80 | 1840 | Hook the whole side plate, 65 kg, hangs by: machined block, three pockets 42 deep from above with ribs between them, 15 kept towards the leaning seat; the plate below cut back 30 between the slots like two legs, a recess 3.5 deep across its front; the block's upper outer corners cut back 8. No gussets: the clamp bar passes close behind |
| 346 | Key guide | 2 | Steel | 36 × 36 × 20 | 900 | Turned bush: `r.as_drawn(346, 'a turned bush with a flange')`, its edges broken 0.5 |
| 347 | Cover key | 2 | Ochre | 59 × 33 × 33 | 600 | Key pushed and turned with two fingers: the wing's ends round, the head scooped 4 deep on both sides of the wing, the shaft's end a blunt cone, a groove 1 deep in its free stretch |
| 334 | Sill wedge | 2 | Ochre | 115 × 16 × 8 | 420 | Wedge driven with a mallet: a struck head 12 long at its outer end, 3 proud all round with broken corners, both flanks hollowed 1 between head and point. The two slopes stay |
| 344 | Cover hook | 6 | Steel | 38 × 20 × 14 | 450 | Forged hook: its back above cut away at 45°, a hollow 1.5 deep in both sides, a lead-in 3 high at the lip's tip. The lip's face to the plate stays flat |

## Ivory

335, 333 and 345 are armour plate and one shop's work with the back plates above them:
- **One sunk field** in the face behind, 2.7 to 3 deep, floor flat, its wall sloped over 8 to 10, so that it shows under smooth shading. It leaves a border: 60 wide on 335, 23 to 27 on 333 and 345, where the borders of all three run on over the joints, line on line.
- **335:** every dark screw head keeps a round land 48 across at full height, or the border goes round it. In the field grooves 16 wide at the top, 6 at the bottom, 4 deeper than the floor, for a narrow one reads as a hairline: one upright at X 1.360, for there the plates above have theirs; two level ones, at Z 12.140 from the inner edge to the upright and at Z 11.760 right across, where the upright ends. They miss the threads, which end 7 under the face.
- **Outer edges** keep the design's slope; break the edge behind it 2.
- Nothing pasted on: no text, arrows, vents, extra screws.

## Forged

323, 343 and 330 come from one forge. The design draws all their depth on the **rear** face (Y−): web, edge frame, ribs, ring round the window, post, gussets, sides drafted, feet swelling into the web. Left and right are mirror images. Keep every height and place; add no rib, take none away. Your work is to make one forging of stacked blocks:
- **Work in this order:** `r.body(o)`, fields, corners, broken edges, `r.holes(o)`. With the holes in, the same steps tear the mesh.
- **Corners:** where a rib runs into the ring, a filler of radius 14 to 18 in three facets, both sides, 1 under the rib's top, down into the web: eight on 323 (three ribs up, one down), two on 343 (its slanted rib) and four at its upright rib and the edge frame; on 330 one of radius 6 to 8 in each acute corner of the truss. Make each as **one** closed mesh with its hollow outline, its ends biting 3 into ring and rib: wedges laid side by side leave open seams.
- **Broken edges:** 2 along the tops of ribs, ring, edge frame, post and gussets, nothing at the feet.
- **323, web:** seven fields sunk 3 (floor Y −1.107), walls sloped over 4, 8 clear of every foot and rib: three between the ribs above the window and right of them up to X 1.175, one each side of the lower rib, one beside the opening's slope, one in the wing X 0.965 to 1.175, Z 11.64 to 12.15. Keep 40 clear of the hook rods' holes, and Z 11.872 and below left of X 0.945 whole: the cover lies there.
- **343, web:** four fields sunk 3 (floor Y −1.115): each side of the slanted rib, each side of the upright one, pads of 22 round the two upper screws. The low corner under 345 is all seat: leave it. `r.as_drawn(343, 'the design draws its ribs and ring')`, because four fields alone are 4.5% of it.
- **330:** its web is 6 thick, so no fields: corners and broken edges only, `r.as_drawn(330, 'the design draws its truss')`.
- **The front faces stay flat,** also what a neighbour hides: behind the sunk web no metal is left for a second pocket, and clamps, strips and spine legs lie there. The check wants no `r.plain` for 323 and 343.

## In this run

- **Room for the reactor,** which the check doesn't know: nothing may stand further into the opening than the design, nothing higher than the design's rib tops (inside X ±0.65 nothing behind Y −1.146). 323, 343, 327 and 330 may grow 8 to 12 only for the fillers between their ribs; four others not at all.
- **Relieve** 321, 323, 327, 333, 343, 344 and 345.
- **330:** `r.together(330, 'its two screws go in after it')`, or the check slides it down over them, and `r.plain(330, 'lies on both frame plates', '+Y')`.
- **Paint `K.Steel`** on 321: the front seat and the faces round the hook rods' holes. Nothing else.
- **Order:** 323 with 343; 335, 333 and 345; 321, 338, 327; 330; the small ones. 323, 343, 335 and 345 decide how the back looks: spend the second round there.
- **No more `r.as_drawn`:** 343, 330 and 346 are the three a run may have.

## Done

`r.finish(budgets={'CH-335': 2800, 'CH-323': 4800, 'CH-343': 3000, 'CH-325': 1400, 'CH-346': 900, 'CH-347': 600}, grow={'CH-333': .001, 'CH-335': .001, 'CH-345': .001, 'CH-347': .001, 'CH-323': .008, 'CH-343': .008, 'CH-327': .008, 'CH-330': .012})` prints PASS for all 15, in at most 2 rounds. Report as the shared page says.

**Coordinator,** from the root of the worktree `swarm/M3`, one Blender at a time:
- The start sheet and the facts are drawn already, on this data: `start.jpg` and `facts.txt` in `models/chest/work/chest_core_frame/` (not in git).
- Each round: read `models/chest/src/chest_core_frame.py`, then `python3 models/chest/src/run.py chest_core_frame`. Send back what it prints and `models/chest/output/chest_core_frame.jpg`. A script that breaks before the first `ok` or `NO` line isn't a round.
- To see parts large, after a run: `python3 models/chest/src/run.py chest_core_frame look 323 335` draws `models/chest/work/chest_core_frame/look.jpg`.
