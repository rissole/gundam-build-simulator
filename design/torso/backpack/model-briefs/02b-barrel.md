# Run 2b: the barrel and its small parts (from group 02)

**Plain test shapes of all six parts passed, through the export too** (2026-12-26). Take the numbers, not the plain look: `work/boosters_barrel_b/rough.jpg`.

Read [the chest's shared page](../../chest/model-briefs/README.md), then [runs.md](runs.md); with them this brief is complete. RUN is `boosters_barrel_b`. Size: about 25 steps, most of them for one part. Booster axes, engine upright.

What holds the fire: a barrel of two equal halves that grips the base plate's rim, and the posts, studs, clips and screws round it. **The half is the piece this run is for, so spend your care there.** It is drawn at the depth of the frame the user chose. Its two windows show the pump until their covers go on.
**The look:** view once `models/boosters/output/boosters_thrust_forged.jpg`: the frame's box right above it, passed. Same hand, same weight.
**Where they go,** view once each: `design/torso/backpack/parts/thrust-apart.jpg`, `design/torso/backpack/parts/engine-together.jpg`.

| BP- | Part | Copies | Finish | Size, mm | Triangles | Shape it as |
| --- | --- | --- | --- | --- | --- | --- |
| 231 | Barrel half | 4 | Frame | 857 × 693 × 570 | 9800 | The best part of the run, 0.6 m high and seen from all sides. Milled from a forged ring: wall 8, inside upright ribs and a hoop 31 deep, outside two bands 24 proud, a frame round the window that runs up to the upper band, a post beside each seam, an A of slanting ribs in each bay, 20 to 22 proud. The block-out shows them as plain strips: give each a foot, a flat land with broken edges, rounded knots where ribs meet a band; round the slanting ribs' facets into one curve; the seams' knuckles as barrels; ribs and hoop inside with a swept foot |
| 236 | Armour post | 8 | Steel | 57 × 57 × 26 | 280 | A turned stud: thread end, hexagon, collar. Nearly all of it is seat: break its edges, no more |
| 240 | Quarter-turn stud | 16 | Ochre | 28 × 18 × 16 | 700 | A button head with a wide screwdriver slot, 3.2 by 2 deep, its cross pin |
| 226 | Wire clip | 10 | Chrome | 35 × 23 × 14 | 320 | Bent spring strip on a peg: one thickness, rounded folds, a lip turned out |
| 241 | Clip nut | 2 | Ochre | 32 × 31 × 19 | 320 | A hexagon on a bent spring ear, one thickness |
| 228 | Flange screw | 12 | Ochre | 34 × 15 × 13 | 300 | A screw with its key's socket in the tip: right as drawn, with a chamfered head and a lead-in |

## What makes it forged (231)

- **Feet.** Each rib's foot is a true fillet of two or three facets, 10 to 12 radius, that runs round the rib's end and into its neighbour's. Where a slanting rib meets a band the metal heaps up: a rounded knot, no sharp crossing.
- **Tops.** Every rib, post and band has a flat land with both edges broken 2 to 3. Bands at radius 464, posts and window frame 462, slanting ribs 460: keep those steps, so that one runs into the flank of the other.
- **Walls** 8 thick: nothing is sunk into the bare wall. All depth comes from what stands out, and from troughs in it.

## In this run

- **Paint `K.Steel`:** on 231 the grip round the rim, the bottom flange and the window's ledge. Nothing else.
- **`r.as_drawn`:** 236, 228 and 240, stock parts of which nearly every face is a seat or a thread; 240 still gets its slot.
- **No `r.relieve`, no `r.plain`.**
- **226 and 240** stand turned on the engine; you shape them as drawn at bearing 0, where `facts.txt` tells them.
- **Order:** 231, from the outside in, and look at it; then 226, 241, the three stock parts.

## Numbers that passed, booster millimetres (radius and Z round the axis; bearing from +X towards +Y)

The half that is there looks to bearing 60; "b" is the bearing from its middle.

- **231.** Bands Z -450..-414 and -903..-864, top r 464; window frame b ±29.2 and Z -626..-600; posts b ±84.6; the A's feet b -83, -34, 37, 83 at Z -868, tips near b ±57 at Z -446. Troughs 5 deep, floor r 459: Z -439..-425 and Z -892..-876, not over the socket block's notch at b 23..37; 5 deep in the window frame's top rail, Z -617..-609; inside a trough in the hoop, floor r 409.5, Z -556..-544, not at the two posts' bosses (b -21..-9 and from 69). Feet 13 to 17 high along both bands and beside the posts.
- **240** slot 3.2 wide, 2 deep; the stem is a seat all along.
- **226, 241** the strip waisted 2 on both edges, lengths as in `probe.py`.
- **Triangles** used by the test shapes: 231 7,512, 236 168, 240 502, 226 292, 241 256, 228 180. On 231 about 2,300 are left, for the feet, knots and slanting ribs outside.

## Traps

- **Nothing over r 464 outside:** the armour arcs close 6 outside it. Round each armour post, at bearings 45 and 135, Z -550, 52 all round stays the bare wall, its foot 25.
- **The two halves are one number.** One half's knuckles fit between the other's: what you add at one seam must leave room at the other. The check tries it.
- **A lip beside a trough** is a wall, 6 at least: the window frame's top rail is 26 high, so its trough is only 8.
- **Slanting ribs:** build a tool that crosses several facets of the round wall as **one closed solid.** Several lengths that share an end face leave slivers there, the fast boolean refuses the part, and a check of one minute becomes five.
- **231 alone takes about a minute in the check:** shape it with `run.py boosters_barrel_b only 231`.

## Done

`r.finish()` prints PASS for all 6, in at most 2 rounds after the first full sheet. Report as the shared page says.
