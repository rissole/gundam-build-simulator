# Run 2a: base plate, pump brackets, armour arcs, covers (from group 02)

**Plain test shapes of all six parts passed, through the export too** (2026-12-26). Take the numbers, not the plain look: `work/boosters_barrel_a/rough.jpg`.

Read [the chest's shared page](../../chest/model-briefs/README.md), then [runs.md](runs.md); with them this brief is complete. RUN is `boosters_barrel_a`. Size: about 25 steps. Booster axes, engine upright.

What closes the thrust frame below: a base plate with a round rim, brackets under it for the pump, the elbow that feeds it, and round the barrel (its own run, [2b](02b-barrel.md)) a ring of four arcs for the armour and the covers of the barrel's two windows. Base plate and arcs are **drawn at the depth of the frame the user chose:** feet, tops and knots as below.
**The look:** view once `models/boosters/output/boosters_thrust_forged.jpg`: the frame's box, passed, which the base plate closes. Same hand, same weight.
**Where they go,** view once each: `design/torso/backpack/parts/thrust-apart.jpg`, `design/torso/backpack/parts/engine-together.jpg`.

| BP- | Part | Copies | Finish | Size, mm | Triangles | Shape it as |
| --- | --- | --- | --- | --- | --- | --- |
| 212 | Base plate | 2 | Frame | 1280 × 905 × 77 | 6900 | A forged lid, 20 thick, with a round rim below. Under two of its wings, at (+X, -Y) and (-X, +Y), a rail 30 deep with ribs 26 deep to the rim. **The other two wings stay flat below: the barrel's halves close right under them,** so give them a field 6 deep; their ribs stand on top, inside the box, with fields 3 deep between. Bosses round the sunk screws. The rim and its groove stay exact |
| 214 | Pump bracket | 6 | Frame | 215 × 210 × 70 | 640 | A titanium stirrup, bent from thick plate and milled: rounded outer bends, both legs waisted, each with a window, the pump's pad a machined boss, the feet drawn in between their screws |
| 237 | Armour arc | 8 | Frame | 519 × 518 × 30 | 1500 | A quarter of a ring, a channel open to the barrel: two flanges, a web, solid at its post and both joints, four stiffeners. Tongue and fork crisp machined joints, bays with rounded ends, the outer edges broken 4 so the armour's ribs find them |
| 238 | Window cover | 4 | Ochre | 333 × 229 × 196 | 860 | A curved titanium door, opened again later. Only 7.5 thick, so nothing is sunk: outside a frame and a cross of ribs standing 5 to 8 proud and a forged grip across the middle, clear of the four studs; inside two low ribs along it |
| 220 | Fuel elbow | 2 | Steel | 214 × 118 × 89 | 2020 | Cast stainless steel, bent like a knee: a smooth swept body, thick at the bends, a flat foot with two ears, a turned mouth with its seal groove |
| 233 | Socket block | 4 | Ochre | 68 × 64 × 48 | 560 | Sealed connector block: a moulded body with cut corners, two raised collars round the plug holes, a tongue with a lead-in |

## What makes it forged (212, 237, and 214 where it fits)

- **Feet.** Each rib's foot is a true fillet of two or three facets, 10 to 12 radius (237: 3 to 4), that runs round the rib's end and into its neighbour's. Where ribs meet, a rounded knot, no sharp crossing.
- **Tops.** Every rib and rail has a flat land with both edges broken 2 to 3. Rails 30 deep, ribs 26: keep that step, so that one runs into the flank of the other.
- **Outer corners** broad and round: 8 to 10 radius in two facets on 212, less on the small ones.

## In this run

- **Relieve:** 212, 214, 237.
- **Paint `K.Steel`:** on 212 the rim; on 214 the pump's pad and both feet. Nothing else.
- **No `r.as_drawn`, no `r.plain`.**
- **214** stands turned on the engine; you shape it as drawn at bearing 0, where `facts.txt` tells it.
- **220:** `r.together(220)` isn't needed if nothing stands out of its tube between Y 298 and 372: the front bracket goes over it there.
- **Order:** 212 first and look at it beside the frame's box; then 214, 237, 238, 220, 233.

## Numbers that passed, booster millimetres (radius and Z round the axis; bearing from +X towards +Y)

- **212.** Below, field 6 deep, floor Z -354: (478, 20) (585, 20) (585, 212) (468, 296) (400, 296) (375, 275), and on the other side (-478, -20) (-585, -20) (-585, -262) (-440, -430) (-400, -430) (-330, -330). Trough 10 wide, 5 deep along the rails at X ±590. On top, floor Z -343, both sides: (330, 50) (560, 50) (560, 205) (330, 120) and (330, -10) (540, -10) (560, -200) (330, -140). **Below Z -360 nothing new outside the drawn rails and ribs.**
- **214.** A window X 317..345, Z -545..-415 through both legs; a bay 5 deep in the pad's inner end (X 300), Y ±40, Z -592..-573. The pad's underside is a seat.
- **237.** Bays 4 deeper, floor r 489.5, Z -556.5..-543.5, bearings 7.5..16, 19..27, 30..38.5 and the same from the other end.
- **238.** Frame inside the studs: Z -829 and -661, b ±19.5, 14 wide, 7 proud; uprights b ±7; the grip Z -756..-734, b ±13, 8 proud.
- **220** collars r 22 at Y 228..246 and 276..294.
- **233** field 1.5 deep in the outer face.
- **Triangles** used by the test shapes: 212 5,404, 214 456, 237 1,114, 238 854, 220 1,682, 233 424. On 212 about 1,500 are left for the feet: spend them on the ribs on top first, which you look down on, and count before you round everything.

## Traps

- **212, two wings are flat below on purpose.** The barrel's halves close along bearings 60 and 240 right under them: a rib there blocks the barrel. Their ribs stand on top.
- **212's rim and groove, 214's pad underside** are seats: exact.
- **237 stays solid at its post and at both joints:** the bays end before them, as in the numbers.
- **238 is 7.5 thick:** never sink anything in it, and stay clear of the four studs.

## Done

`r.finish()` prints PASS for all 6, in at most 2 rounds after the first full sheet. Report as the shared page says.
