# EN4 • Left calf installation

After any restart or compaction read [Current shift](board.md#current-shift) in the main checkout at `design/game/handoff/swarm/board.md` and [Dispatch and recovery](../../christmas-swarm-plan.md#dispatch-and-recovery) in `design/game/christmas-swarm-plan.md`. Keep the weekly 15-minute guard in force. At PAUSE or 50% remaining, checkpoint and stop until explicitly resumed.

The [calf engine decisions](calf-engine-checkpoint.md) apply to items 1 and 2. This branch builds on EN3 and batch 32 at `a0f93ea5`. Batch 33 at `c165d250` was merged in `63ce0c9f` for the core pickup and return rules. The build and both rides first worked together in `22001c1a`. Use the branch tip for the flange adapters and final checks.

## Work and ownership

1. Left-leg construction ends at Inner hoses. **Calf engine** (`./play.command -- --stage=leg_engine`) starts with the cradle and runs fitted, rear up. EA starts as 203 loose pieces including its four starters. The main build uses Workbench 2 from first placement. The plug, chamber and bell remain hand transfers on free stands. The 27th page, Valve block, ends by indexing the finished engine with TURN and TILT. The saved index restores the crane pickup pose. Earlier work returns facing forward on load.
2. EB starts on its own stand with all 203 actual EB pieces, including three child assemblies and all pooled fasteners. Factory slots create no player history or substitute pages. There is no LG-450 inventory. A right-leg-only mirrored mesh carries both rings on that side. The left uses both real builds and their own rings.
3. **Left calf** (`./play.command -- --stage=left_calf`) starts with EA indexed. Steps 1–6 of 21 alternate the two ridden crane deliveries and the six individually fitted W-24 and LG-H24100 pairs per engine, then the two LG-444 hanger rails with four W-24 and H-24090 pairs. The overlay adds 36 slots, 34 new stock items, no replacement engine. Raise each walkway to work the ring. An unbolted engine blocks rail travel and turnover. Both walkways remain operable. Lower each walkway after its rail is secure. The previous hose pages stay done.
4. Brighter metal only. No lamp. Heavy transfers between benches remain open. No new player keys or panel controls.

## Handling checks

- The proposed stand at (24.5, 9.2) left a narrow gap at the rig. The final stand adjoins Workbench 1 at (23.64, 4.4) in the parts hall. A 640 mm opening clears the 636 mm head. Rubber pads support the LG-628 shoulder, inboard of the loose LG-441 ring. Startup and zone checks cover the final placement.
- The crane takes EA from the Workbench 2 long hold and EB from the floor stand. It lifts 1.1 m upright, tips 12° in the clear, then slides 550 mm down the bore. Upper ports face the knee and lower ports the foot. Each rider stands 3.8 m to the side. The switch extends both adapter tongues onto the steel LG-453 clamp ears at the joint of the chamber and bell flanges. Release retracts them before lift-off. The contact face stands 45.5 mm above the ring. The vertical bars pass outside the bronze lip and both collar bands. The checks cover geometry and ownership. No load rating is implied.
- `tools/author_engine_fit.py` authors seats, stock, both routes and the chapter split. Regenerate the armour and engine build first, then the fit, workshop blockout and visual models. `tests/test_leg_engine_parts.py` checks actual source vertices, the interrupted facets of both bores, six holes per ring, adapter landing surfaces, prepared serials, stock counts and mirrored attachments. The leg's coarse collision shape allows mating only on the aligned final stroke. `calf_engine_ride_test` also sweeps the cables, spreader, rider and platform along that stroke.
- Setup, stock in pockets and player standing points are staged. The route test flies with the shared swept driver, uses the magnet switch and held C and Space, then aims and clicks each washer, bolt and rail. It does not walk the player between stations. Player ease and appearance remain unverified. No rendered review or diagnostics. The coordinator owns the stage sequence at batch integration.

## Text for the coordinator's checklist

- Calf engine stage changed from “Build a calf engine on a workbench: injectors, throttle, chamber and bell.” to “Build a calf engine on Workbench 2.”
- Rod guide changed from “Fit the rod guide to the bulkhead, press in both guide bushes, then bolt down the guide.” to “On Workbench 2, fit the rod guide to the bulkhead, press in both guide bushes, then bolt down the guide.”
- New Valve block objective “Turn and tilt the bell upright for the crane”. New stage and chapter “Left calf”, with “Crane both engines into the left calf and fit the armour.”
- New Upper calf engine and Lower calf engine goals “Crane the engine from Workbench 2 into the seat nearest the knee.” and “Crane the second engine from the stand into the seat nearest the foot.”
- New Upper engine bolts and Lower engine bolts goals “Fit a W-24 washer and an LG-H24100 bolt in each hole in the upper ring.” and “Fit a W-24 washer and an LG-H24100 bolt in each hole in the lower ring.”
- New Outer hanger rail and Inner hanger rail goals “Bolt the outer hanger rail to the engine cradle.” and “Bolt the inner hanger rail to the engine cradle.” New part “LG-444 · Shroud hanger rail” and place “Engine stand”. Existing bolt, washer and rear-up wording reused.
- New refusals “Set the %s on Workbench 2.”, “Move the %s with the crane.”, “Finish the calf engine on Workbench 2.” and “Turn and tilt the bell upright on Workbench 2.”

## Local evidence

- `run_review.py c165d250...HEAD --no-regressions --no-geometry` passed data and text rules and ten generator checks. Local geometry review of `left_leg:56` through `left_leg:61` passed both placements with 0 failures in 141 findings. Walkability warnings still include the core rack decks. GitHub runs the branch geometry and routine jobs. Independent review follows a green run.
- `run_regressions.py --jobs 1 --only …` covered engine storage, bench, trolley, head and indexed reload, both rides, leg docking, the stage picker, selected cue walks, manual objectives, order, walk and completion, workshop smoke, shelf aim, parts hall, armour, engine mesh and robot content. The whole manual order test followed 1,240 rows. The robot content audit passed 1,278 checks. Some combined serial invocations exceeded 60 seconds. No individual case exceeded 60 seconds locally. The ride took 74.5 seconds on its GitHub worker. No budget change. The six existing cue timing records follow their pages into Left calf. Two new cue timings and the ride timing use the passing individual cases in run 51958846562.
- The crane checks the bench source only on its own route and retains the core start check before pickup and lift, leaving the return path clear. The GLB writer rounds the two JSON quaternions to 12 decimals before a strict byte check, avoiding differences in the last libm digit.
