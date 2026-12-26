# CP1, CP5: the chest's base, playable

Branch `swarm/CP5` in worktree `CP1`. Resume from [Current shift](board.md#current-shift) and [Dispatch and recovery](../../christmas-swarm-plan.md#dispatch-and-recovery) in the main checkout. Checkpoint `afd09f06`, batch 31 merge `c6e4383f`. Batch 30 included the first two pages.

**All 215 pieces are in the game on 49 pages in three stages.** The finished floor goes down with the lift. No player verdict or rendered review for this packet.

| Stage and chapter | Pages | Brought by |
| --- | --- | --- |
| `chest_base` | first beam to shear keys, 10 | crane 4, trolley 3 (keel, two floors), hands |
| `chest_base_legs` | rear feet to ledge pins, 20 | hoist 6 (feet, posts), trolley 2 (front feet), crane 6 (spine), hands |
| `chest_base_floor` | track arms to gap strips, 19 | trolley then hoist 4 (track beams), crane 1 (front floor), the lift, trolley 2 (treads), hands |

## Where it is written
- `tools/author_chest_build.py` writes `chest-build.json` and the chapters, then `tools/author_workshop_blockout.py` the crane's trips. The kit's `waits` allow shoes or tie rods first, T-nuts or pins first, and any order above the lowered floor. Within a split kit page the manual steps stay in order. Each piece of a later lot needs the nearest piece of the lot before. `STAGES` names the page each stage ends with and its milestone (`build_stages.gd` `BASE_BUILT`, `_base_up_to`). `GATES` names pages worked only with the lift up or only down.
- `AIMS`, `WINDOW`: where a place is aimed at when the part's middle is hidden. `SOLIDS`: hollow or stepped parts; the rest is a box round the part. **Look at both first when a place "isn't in sight" or a load is refused.**
- A crane piece: `CRANES`, `POINTS` (magnets), `STRAIGHT` (how high over its place it comes down straight), `chest_racks.TRIPS`, and the platform's side in `chest_base_tasks`. `crane_ride_routes_test`, `crane_teleporter_test` and `crane_ride_clearance_test` judge it in every stage.

## What brings heavy parts (`component_interaction.gd` MOVERS)
- Parts trolley: `carry: trolley` slides from the shelf onto the top deck and from there into the work. Beside it means 1.1 m from the deck's edge.
- Floor hoist: `carry: hoist`. The slot's `way` says how the part goes in: level from the side (feet) or from above (posts, beams). Loads, eyes and lift pin: `floor_hoist()` in the blockout tool.
- The posts stand in aisle 6; the hoist goes into their bay (`hoisted` columns). Their neighbours in that bay are drawn back while a post hangs there.
- **What stands where the hoist can't roll goes by trolley to the hoist** (`RELAYED`, the track beams): the hoist takes it off the trolley's deck. Aisle 6's other hoist parts (201, 204, 222, 224, 351 to 353) can do the same.
- What hangs over its own place doesn't hide it (`hung_body`).

## The lift
Down is refused until the milestone `floored` (all pages to the kerb screws). The base carries its rider. The page "Send it down" stays done once any top fitting is in. Each height condition is `fitting_only` so that fitting and undo need the working height, while an installed piece can travel. Later stage starts supply both heights to avoid leaving the dowels, treads and strips in stock.

## Crane magnets in the part's own frame
Weights below are from the batch 31 game data. The magnet positions and offsets are from the lift design.
| Part | kg | Magnets | Off the middle |
| --- | --- | --- | --- |
| CH-101 | 290 | 0 0.050 ±0.680 | 1 mm |
| CH-102 | 320 | ±0.400 0.050 0 | 0 |
| CH-127 | 140 | 0 0.020 ±0.215 | 2 mm |
| CH-131 | 160 | 0 0.165 ±0.080 | 5 mm |
| CH-132 | 260 | 0 0.300 0, one | 1 mm |

- `rig_clearance` 1.5: with less the platform hangs in the floor. The deck is .07 over the floor at the rack, .70 to .84 at the lift: off only, the crane teleporter brings the player back.
- The rider's way: west of the left lift, before the closed gantry, then north. Straight there the ride says "Steer the crane round the left lift."
- `crane.aside`: with the manual turned to another trip, the crane passes the base's loads over.
- Two pieces one on the other don't work in a rack: what keeps them apart lies in the crane's way.
- A part's solid must be open where the lift's keys come up through it.

## How the later stages go on
`build_stages.gd` `_pass_base_over` completes the base and puts it in the unseen support `chest_passed`; `kept_out` is all the manual and the crane's save ask.

## Next after review
Stop at the base. For a later skeleton and neck packet see `swarm/R1` (`CH11-handoff.md`, copy files only). Final models came with batch 31. See [CM1](CM1-handoff.md) for assigning stock.

## Open
- The mallet, the turned-in rod and the quarter turn of the T-nuts are plain placing now.
- The design's clamp that holds a track arm until its screw is in isn't modelled: an arm stays where it is put.
- New texts and what to try: [playtest checklist](../../robot-workshop-playtest-checklist.md#chest-base--2026-12-26).

## Tests
The audit matched all 60 kinds and 215 distinct physical slots against the design order, available items, source poses, objectives, diagrams and chapter boundaries. The three chapters use 29, 82 and 104 pieces including the first beam.

Real input: `chest_base_input`, `_cross`, `_spine` (crane), `_trolley`, `_hoist`, `_posts`, `_beams`, `_hand`, `_legs`, `_ledges`, `_track`, `_deck` (hands), `_down`, `_refusals`; every row's cue: `cue_chest_base*`.

Recovery from failed run 51934755261 moved the front-floor platform clear of the parked hoist. The rear track beams approach between the feet, turned to match their sockets. Aiming through the hanging load works within the turn distance. The hoist can cross a narrow seam with flat ground on both sides.

Local targeted runs passed the stage-list, runner, text and chest data checks. The beam, spine and front floor, lift, crane clearance and parts hall tests passed before the final height rules and batched test setup. Fixtures and the beam test exceeded 60 s locally. The hoist and crane tests now supply the preceding pages together.

After `7aadc62b`, the cue walk checks that the pendant is available and supplies the requested height. A single press cannot work a held control. Locally `cue_chest_base_floor_2` passed through Gap strips, including 15 save loads. `chest_base_down_input_test` passed 106 checks in 41 s including real pendant holds, rider motion and undo conditions. `core_shell_input_test` passed 170 checks. No restored-save warnings. The combined run took 168 s, over budget. Check the final branch commit's Workshop tests before review.

Run 51945413130 on `aa2dc9e8` had one failure. The new D-16250 pin starts at the inner end, 125 mm from its old origin. Its target now sits on the outer rail opening. With earlier pages supplied in one batch, `chest_base_ledges_input_test` passed 135 checks in 21 s locally, including all four pins and undo. `cue_chest_base_legs_2` also passed. Together with fresh fixtures this took 103 s, over budget.

Run 51947429543 passed on `d884d9c8`. Independent review added tests of the tread's E action at both heights and a stale request, the hook cue before pumping, every spine flight and the independent orders above. The crane panel test now samples small loads more finely to keep its original minimum. The hoist says “Pump the <part> clear, or unhook it.” at stock. Local chest data and text checks passed in 29 s. Check Workshop tests on the branch tip for the input results.
