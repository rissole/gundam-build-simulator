# BE2 · Second booster engine

## Decisions

Keep the first engine pinned on its own cart and roll the cart north in its lane. Bring up an identical cart at the existing well. This keeps the same landing datum and hand access without a new crane head, permanent island or extra transfer. The parked engine stays visible. The park is 2.65 m north of the well. The cart waits for the lane to clear.

Treat OR-080 and BP-230 as compressed at closure on both engines. The 2.6 mm intrusion is the nominal rubber squeeze at the port faces. Keep the free seal drawing and rigid faces unchanged. This represents compression by overlap and does not simulate seal deformation or prove a pressure rating.

## Progress

Seven stages, 27 manual steps between Booster engine covers and Backpack delivery. Use `./play.command -- --stage=booster_axles_second` for the choice, or substitute a stage ID below. No player or visual verdict.

### A · Cart and Swap

The second engine needs its entire stock and attachment graph for the exchange, so the shared authoring, chapters and stage boundaries are in this slice. Second engine axles (`booster_axles_second`) starts at the choice. Stand axle 3 on the block and use Swap before fitting the key. The exchange takes the actual prepared pump and chamber, including its own turned wedge ring. In continuous play taking axle 3 starts the loaded cart rolling after the first windows are fastened. The supplied start parks it directly. The second cart uses the same well. The loom shelf shows one at a time.

The seven picker titles, instructions and step lists are in the [checklist](../../robot-workshop-playtest-checklist.md#second-booster-engine--be2--2026-12-31).

### B · Axles through cross beams

Use Second engine axles, Second engine thrust frame (`booster_frame_second`) and Second engine cross beams (`booster_beams_second`). The second pair uses shoulders 3 and 4. A screw in either nut, a side plate, the beam feet or rear socket starts a timed sweep from the selected pocket. Changing pocket stops the sweep. Installed screws stay put. The new input case uses the actual shelf and block. The trip groups now split at the second frame and invoke `rider_faults` on engine head pickups.

### C · Base, pump and chamber

Second engine base plate (`booster_base_second`), Second engine pump mounting (`booster_engine_pump_second`) and Second engine chamber mounting (`booster_engine_chamber_second`) use the same landing datum and service bed. Hold one hanging flange screw to wind the set. The pocket sweeps include the base, pump feet, brackets and twelve M16 in opposing pairs. The magnet release still needs the barrel. The second chamber's own Swap stops at ready. Its hanging parts belong to the later service visit.

The second chamber walk splits at the crane-held save `booster_met_second`. The no-render layout audit passed all ten checks. The first trip group ends at the second axle stage. The second begins with its frame.

### D · Covers and delivery

Second engine covers (`booster_covers_second`) includes sweeps for the outside leads and armour ring. After the spin, fit the windows and turn the studs. Backpack delivery (`backpack`) starts with both engines up on their own pins. Fitting them to the booster frame is later work.

## Integration notes

- Keep the four pickup tiers together. The lowest plate originally overlapped the roof rack by 67 mm. The rack moved 230 mm north. The second service trip crosses at height over the vacated first bed before following the clear approach, avoiding the rope rig.
- The first support remains `engine_cart` even when parked. The second is `engine_cart_2`. One equipment controller owns travel and both poses. Force the parked body's transform current before asking the crane for clearance in the same staging frame.
- Remake stage fixtures after merging. Older saves lack the new inventory and cart travel field. Keep the generator order from [BPI5](BPI5-handoff.md). In particular, regenerate both catalogues after the layout. The second chamber's ready milestone excludes the underside fittings even when swapped.
- The first and second trip groups start at `booster_frame` and `booster_frame_second`. The latter checked the joint flange, both axles, base, service and joined chamber beside the first engine, then both backpack trips. All eight cleared.

## Headless results

- All ten walk ranges passed with 165 objectives and 59 loads across 27 steps. By stage in build order the objective counts were 22, 44, 16, 16, 7, 46 and 14. The walk supplies hand work. These counts do not claim human reach or usability.
- `engine_swap_test` passed 13 checks. Supplied the first covers and bare third axle, verified obstruction, travel and parking, then pressed E and checked stock, route and save restoration. `engine_star_test` passed 15 including actual shelf pickup, placement, bin access, interruption and resumption. `engine_trips_test` passed 24 including both engines and 13 later routes at their ends.
- Page, thrust, chamber, player axis wording, layout, geometry review unit tests, play command and runner contracts passed. Stage contract, picker, progress, objectives, robot content, pickup surfaces and targeting passed. The isolated manual tests needed both engine parents and cart locations in their complete state and the actual crane load ID on task changes. With those supplied, completion passed 79 and forward progression passed 1,611 checks.
- Ran the BPI5 generator sequence, including headless imports, thrust catalogue images, lettering and the final leg prototype audit. No scene renders, diagnostics, full suite or player review.
- Timing remains open. Walk time alone exceeded 60 seconds for frame steps 4–5 (106 s), base (69 s) and chamber step 3 (69 s). These include nine, nine and eight save loads respectively. Keep the existing time limits.

## Final route check and open findings

A fresh fixture run from the start through Backpack delivery and the held-chamber recipe passed 975 staging checks. On those saves `trips_booster_frame` judged 6 of 6, `trips_booster_frame_second` judged 8 of 8 and neither had a block. All twelve engine trips included the load, rider and platform check. Placement approach passed 38 checks. The serial route batch exceeded the 60-second warning threshold. The earlier manual walks used saves made during development, starting from a covers fixture given zero travel when that field was added. All new stages and the held load were written by the fixture runner. The clean rerun needed no adjustment.

One separate failure remains in `trips_foot`. With the fresh foot save, both runs found the foot cradle's platform in the intake stand by 110 mm at pickup and lift, and the rider by 60 mm at lift. Six other trips cleared. The foot task, ride route and intake stand geometry are unchanged from the branch base. The new rider check runs only on the engine head. Leave that collision for the foot and intake layout work. No contact allowance or timeout changed. The existing first-engine hand motions were not replayed.
