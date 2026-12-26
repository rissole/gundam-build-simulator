# CP1, CP5: the chest's base, playable

Branch `swarm/CP5` (the first two steps went to main as batch 30 from `swarm/CP1`). **State: all 215 pieces of the base are in the game, 49 pages in three stages; the finished floor goes down with the lift and is walked on. Not played by a person.** Results of the tests: last section.

| Stage and chapter | Pages | Brought by |
| --- | --- | --- |
| `chest_base` | first beam to shear keys, 10 | crane 4, trolley 3 (keel, two floors), hands |
| `chest_base_legs` | rear feet to ledge pins, 20 | hoist 6 (feet, posts), trolley 2 (front feet), crane 6 (spine), hands |
| `chest_base_floor` | track arms to gap strips, 19 | trolley then hoist 4 (track beams), crane 1 (front floor), the lift, trolley 2 (treads), hands |

## Where it is written
- `tools/author_chest_build.py` writes `chest-build.json` and the chapters; then `tools/author_workshop_blockout.py` the crane's trips. `PAGES`: a page's `lots` go in one after the other, each piece of a later lot needs the nearest piece of the lot before. `STAGES`: the page each stage ends with, and the milestone it reaches (`build_stages.gd` `BASE_BUILT`, `_base_up_to`). `GATES`: pages worked only with the lift up, or only down.
- `AIMS`, `WINDOW`: where a place is aimed at when the part's middle is hidden. `SOLIDS`: hollow or stepped parts; the rest is a box round the part. **Look at both first when a place "isn't in sight" or a load is refused.**
- A crane piece: `CRANES`, `POINTS` (magnets), `STRAIGHT` (how high over its place it comes down straight), `chest_racks.TRIPS`, and the platform's side in `chest_base_tasks`. `crane_ride_routes_test`, `crane_teleporter_test` and `crane_ride_clearance_test` judge it in every stage.

## What brings heavy parts (`component_interaction.gd` MOVERS)
- Parts trolley: `carry: trolley` slides from the shelf onto the top deck and from there into the work. Beside it means 1.1 m from the deck's edge.
- Floor hoist: `carry: hoist`. The slot's `way` says how the part goes in: level from the side (feet) or from above (posts, beams). Loads, eyes and lift pin: `floor_hoist()` in the blockout tool.
- The posts stand in aisle 6; the hoist goes into their bay (`hoisted` columns). Their neighbours in that bay are drawn back while a post hangs there.
- **What stands where the hoist can't roll goes by trolley to the hoist** (`RELAYED`, the track beams): the hoist takes it off the trolley's deck. Aisle 6's other hoist parts (201, 204, 222, 224, 351 to 353) can do the same.
- What hangs over its own place doesn't hide it (`hung_body`).

## The lift
Down is refused until the milestone `floored` (all pages to the kerb screws). The base goes along, with whoever stands on it. The page "Send it down" stays done once a dowel is in, so the floor may come up again.

## Crane magnets, own frame of the part
| Part | kg | Magnets | Off the middle |
| --- | --- | --- | --- |
| CH-101 | 327 | 0 0.050 ±0.680 | 1 mm |
| CH-102 | 383 | ±0.400 0.050 0 | 0 |
| CH-127 | 189 | 0 0.020 ±0.215 | 2 mm |
| CH-131 | 182 | 0 0.165 ±0.080 | 5 mm |
| CH-132 | 286 | 0 0.300 0, one | 1 mm |

- `rig_clearance` 1.5: with less the platform hangs in the floor. The deck is .07 over the floor at the rack, .70 to .84 at the lift: off only, the crane teleporter brings the player back.
- The rider's way: west of the left lift, before the closed gantry, then north. Straight there the ride says "Steer the crane round the left lift."
- `crane.aside`: with the manual turned to another trip, the crane passes the base's loads over.
- Two pieces one on the other don't work in a rack: what keeps them apart lies in the crane's way.
- A part's solid must be open where the lift's keys come up through it.

## How the later stages go on
`build_stages.gd` `_pass_base_over` completes the base and puts it in the unseen support `chest_passed`; `kept_out` is all the manual and the crane's save ask.

## Next: the skeleton and the neck, as their own stage
From `swarm/R1` (`CH11-handoff.md`; copy files, no merge). The final models and every other chest part come with `swarm/CM1`; its handoff says how a kind gets a shelf and a step.

## Open
- The mallet, the turned-in rod and the quarter turn of the T-nuts are plain placing now.
- The design's clamp that holds a track arm until its screw is in isn't modelled: an arm stays where it is put.
- New texts and what to try: [playtest checklist](../../robot-workshop-playtest-checklist.md#chest-base--2026-12-26).

## Tests
Real input: `chest_base_input`, `_cross`, `_spine` (crane), `_trolley`, `_hoist`, `_posts`, `_beams`, `_hand`, `_legs`, `_ledges`, `_track`, `_deck` (hands), `_down`, `_refusals`; every row's cue: `cue_chest_base*`.
