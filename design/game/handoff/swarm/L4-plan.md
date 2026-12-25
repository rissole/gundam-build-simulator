# L4 plan: the knee cylinders

Turn 1 of [L4](L4.md), 2026-12-25. Measured in the headless game on `f7004c55` (L3 in, F6b not); nothing built, nothing played.
Places are a 0.1 m grid of real floors, standing and crouched, within the 2.35 m reach. "Seen" means nothing drawn hides the point: the leg, cradle, braces, brackets and both cylinders all count.

## Three findings that shape the plan
1. **The trip has to come before the thigh stays.** Today's pages 18 to 22 (thigh stays, inner thigh plate, covers, guards) go on first and bury the inner upper pin. With them on, it shows from 7 places,
   the 0.28 m pin has 0.18 m to go in, and its keeper bolt has 0.06 m; the guards leave the lower pins 0.16 m. Without them every pin and keeper shows from 374 or more walkway places (walkways HIGH) with 0.50 m clear. `build-steps.csv` already has this order (A03 to A12 after K).
2. **The cylinders go in from LOW walkways.** Riding up with a 2 m cylinder in hand stalls the walkway at 1.71 m while the player still looks at the lever ("Step out of the travel area."). From LOW no ride is needed.
3. **At rear up the leg's outer side faces the right walkway**, its inner side the left one.

Also: the packet says the cylinders "stop appearing at docking". The game draws no knee cylinders on either leg today, so the right leg needs them added to what it is supplied with.

## Page order (Left-leg construction; pages 1 to 17 stay)

| Page | What the player does | Control that stands out |
| --- | --- | --- |
| 18 Deliver the Engine cradle | As today's 23: wheel, clamps, chain, ring, crane | – |
| 19 Fasten the Engine cradle | As today's 24, and each walkway ride also takes that side's two brackets: right = outer (K01, K03), left = inner (K02, K04) | Walkway levers, the same four throws as today |
| 20 to 23 First knee cylinder | Bench, below | Slide, snap, half turn, pull |
| 24 Fit the outer knee cylinder | Right walkway LOW: drop it in, two pins, two keepers (K05 to K07) | Weight: it drops into open forks |
| 25 to 28 Second knee cylinder | Bench | As the first |
| 29 Fit the inner knee cylinder | Left walkway LOW (K08 to K10) | – |
| 30 Front calf stays | As today's 25; the leg turns back down here | Ring, chain |
| 31 to 35 | Today's 18 to 22, unchanged | – |
| 36 to 43 | Today's 26 to 33, unchanged | – |

The leg goes rear up once. Either cylinder fits either side.

## Repetition
- **One cylinder, then the leg, then the other.** The walk is the same as building both first (one carry each), but pins and forks break up the bench work. It also needs only one free bench: the left hip batch may hold three of the four.
- **No bolt is driven on the bench.** Each part comes with its small hardware already in it, drawn with it (`drawn_with`, as the heat shield on the cradle): valve block, sensor, collar and rail with their bolts, gland with its wiper,
  bearings with their rings, keepers with their bolt. 11 placements a cylinder instead of 34, on 4 pages against the hip's 9.
- **Brackets:** washers and two bolts come in each bracket; the player drives the two that can be seen. 12 placements for all four instead of 36.
- **A different ending (slice 4):** the rod starts pushed in. The player takes the rod eye and pulls it out 0.60 m, the rail sliding with it, until the index pin drops into its hole. That is how the real lock works.

## Bench
The hip build gives the long hold, TILT, one long part per bench, pockets, the cue and the carry. A knee cylinder (1.989 x 0.265 x 0.21 m) needs:
- **A longer hold.** Today's refuses it: radius 1.01 m against 0.80. Lying along the bench it leaves 0.305 m at each end and hangs 1.49 m or more above the floor at any roll.
- **TURN refused** while it hangs there: "Tilt the knee cylinder instead."
- **One half turn.** The valve and sensor are opposite the rail, so work goes valve side first, then TILT, then rail side. Of 9 standing places along the bench front, 0.3 m apart; a 0.1 m grid would give about three times as many:

| Rolled | Seen from |
| --- | --- |
| Valve side to the player | valve 9, sensor 9, their bolts 4 to 9 |
| Rail side to the player | both bearings and rings 9, rail 9, index pin 9 |

- The collar's own centre shows from nowhere: aim at its outer face, as the hip's collar does. Barrel, rod, gland and rod eye go on from the open end and were not surveyed.
- Pages: (1) hang the barrel, rod, gland, rod eye; (2) valve block, sensor; (3) half turn, two bearings, collar, rail; (4) neutral and index pin.

## On the leg, rear up, in the new order

| Joint | LOW: seen from walkway | HIGH: seen from walkway | Clear for the tool |
| --- | --- | --- | --- |
| Lower bracket bolts (8) | 302 to 343 | 278 to 314 | 0.50 m |
| Upper bracket bolts, near and far row, driven by hand (2 each) | 0 | 115 and 165 | 0.50 m |
| Upper bracket bolts, the other two | 0 | 24 and **1** | 0.50 m; so they come in the bracket |
| Upper pins / keepers | 280 / 297 | 440 / 428 | 0.50 m |
| Lower pins / keepers | 292 / 314 | 387 / 374 | 0.50 m |

- **Brackets need HIGH**, in the ride the cradle's bolts already take. Best view of an upper bolt is 65 degrees off straight-on.
- **Dropping it in from LOW:** 168 places reach the seat and 165 see it. The way in, up at least 0.30 m over the seat from 0.60 m or more out, across and down, touches nothing. The game already tries that path. Coming in lower or closer, only the fork's coarse
  collision box is touched; the game leaves the receiving leg out of that check. Seated, the cylinder also sits up to 0.05 m in that box.
- **Carry:** walked with a stand-in of the right size from bench 1, not caught anywhere: 7.9 m to the right stair, 13.5 m to the left one round the leg's foot end (z 8.3; the line at z 6.2 is blocked), then up the stair. With the left hip batch waiting on benches 1 to 3, bench 4 is the free one, about 3 m further.
- **Fetching:** aisle 1's new half to the benches is about 24 m each way (estimate). Barrel and rod need both hands, the rest fits pockets, so two trips a cylinder. This is the plan's longest walk; judge it in rough play.

## Rules it needs
- **Order:** `waits_on` becomes `requires`: outer stay K07, inner stay K10, guards all four pins. `crane.order` puts the cradle before the inner thigh plate (today the crane refuses it: "next pickup is inner_cheek"). A thigh stay asked for too early says "Pin the knee cylinders first."
- **Seated but not pinned:** lift and roll wait ("Pin the knee cylinder before turning the leg."), walkways still move, as for the unbolted cradle.
- **Undo:** newest first, rear up only, as the front stays. The cylinder goes back to a free bench; with none free the game already says "Clear a workbench before undoing the mount."
- **Refusal names:** "Move the hip cylinder off that bench first." must name whichever cylinder hangs there.
- **Saves** to prove: half built on the bench (either roll), in hand on the walkway, seated with one pin, one side done.
- **Docking gate:** both cylinders pinned with keepers. A00 waits for the pins as well as the flange bolts.
- **Holes:** `drill_knee_holes.py` must run on the shin and spar before the brackets show (one Blender slot).

## Storage
Aisle 1 west, as [F6-storage.md](F6-storage.md) row L4. F6b reads `hall_bays` from `leg-armour.json` and `leg-wiring.json` only, so list the bays in `leg-armour.json` or add the new file there. LG-340 keeps no place: a ready cylinder stays on its bench.

## Slices for turn 2 (one after another; all touch the leg's generators; F6b merged first)

| # | Slice | Files |
| --- | --- | --- |
| 1 | Holes, models, brackets; the trip moved before the thigh stays; right leg supplied with its cylinders | `shin.blend`, `spar.blend` and GLBs; `author_leg_armour.py`, `author_workshop_blockout.py` (crane order), `author_visual_models.py`, `author_right_leg.py`, `build_stages.gd`; `rear_up_*`, `calf_armour_input_test`, `hip_order_freedom_test` |
| 2 | Bench build: longer hold, TURN refused, four pages, storage | New `author_knee_cylinders.py` and its JSON; `work_stands.gd`, `workshop_world.gd`, `workshop.gd`, `player_names.gd`, `build_stages.gd`; new `knee_cylinder_bench_test` |
| 3 | Carry, drop, pins, keepers; roll held until pinned; undo, saves, docking gate | `indexed_leg_rail.gd`, `leg_rig_interlocks.gd`, slice 2's generator, `build_stages.gd`; new `knee_cylinder_fit_test` |
| 4 | The pull to neutral. Can be left out: the rod then goes in at neutral, as the hip's does | `rig_controls.gd` data, a small bench script, the save shape |

## Not proven
Look, feel and minutes. The real placement rule with the real cylinder (a box stood in for it). Lifting brackets in from the walkway. The inner thigh plate's crane ride with the cylinders on. The other pages' views in the new order.
Whether the covers alone could stay before the trip: they were moved with the guards and not tested apart. Pages 26 on with cylinders on.
