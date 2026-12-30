# BPI5 booster chambers: handoff

Worktree `.claude/worktrees/BPI5`, branch `swarm/BPI5`, from `swarm/BPI4` `2b645d65`. Pages c1 to c6 are done and reviewed; c7 to c15 are built (below).

## Where it stands, 30 Dec

- `swarm/BPI5k` is main (merge 62) with t10 to t18 of the first engine: stages Booster pump mounting, Booster chamber mounting, Booster engine covers. The coordinator pushes it; `swarm/BPI5g` to `j` are all in it.
- **Next:** what the full run, the pictures and the Astra review find. No page beyond t18 before this is in main; then the second engine.
- **Platforms:** no later trip's platform comes down where the finished engine stands (`engine_trips_test`, `crane_ride_arm_store_test`, `crane_ride_pauldrons_test`, `crane_ride_head_test`). The cart's own trips need x -4.55 to -1.45 free at z 17.7 to 19.3 and x -4.35 to -2.05 at z 20.0 to 21.65, above 1.2 m: the neck box's trestles were in the first.
- **Workbench 3:** its first stand is empty once pump 1 is in the engine, so the eye, the range finder and the finger hang there: nearer than Workbench 4. `eye_bench_test` works out the nearest empty stand itself.
- **Shoes and magnets:** with the chamber on the bed `engine_bed.release_error()` answers for every trip: full sole pressure, or the magnets stay. The shoes wait for the head's grip (`shoes_guard_test`). None of the engine's other loads is lifted off a support that moves under it.
- **Joining the neck box branch:** it brings its own `_come_to()` in `manual_control_guidance.gd`. Take that one, drop `_step_round()` and `from_below`, and have it look with `entry.get("sight_depth",.065)`; `turbine_way_test` says whether it still leads.
- **Later, from review RVB3:**
  - The shoes' bar is dragged almost along the line of sight, so half the way looked at moves it 12%. Project the drag onto its rail, or turn the handle across the rider.
  - The bar's clamp stands in the rail block over its last 5 mm.
  - The two flat port seals (OR-080 and BP-230) stand 2.6 mm into the faces they lie between. A question for the models, before the second engine: compressed, or recessed?

## From c7 to the chamber's end

| Slice | Page | Pieces per chamber | How each gets there | Missing |
| --- | --- | --- | --- | --- |
| 1 | c7 Air swirler | 14 | Both rings lie flat on the low bed, where the jacket stood; twelve vanes drop into their slots | Nothing |
| 1 | c8 Injector | 19 | The finished swirler is lowered in, the plate on it, eighteen injectors screwed in by hand | Nothing |
| 1 | c9 Igniters | 10 | Seal, cover, six bolts, two igniters | Nothing |
| 2 | c10 Air casing | 5 | Casing in both hands, two band halves hooked on the lips, two screws draw the band shut | Nothing |
| 2 | c11 Crossover pipes | 8 | Two seals rolled onto each pipe on the low bed, pipe pushed in, one screw | Nothing |
| 3 | c12 Mounting ring | 17 | Elbows and leads in the notches, ring over them, guide vanes driven with the mallet | Nothing |
| 3 | c13 Fuel and hot gas | 12 | Tap and sensor screwed in, nuts and copper rings loose, pipes pushed in, nuts tightened | Nothing |
| 4 | c14 Main valve | 10 | Valve built on the low bed, its disc swung open by hand; then over the elbow, staple, actuator | Nothing |
| 4 | c15 Turn it over | 16 | Crane turns the chamber, then brings the wedge pair turned over; sixteen screws from below | The flare's two paint marks aren't used: the frame finds its own way round |

- **Shelves:** every number has its place kept in aisle 8 by WB3's plan. No limit goes up.
- **Order:** all of chamber 1 first, then chamber 2, which its Swap finishes in one go, as in `chamber.md`. Each slice gets its own stage, so c7 can be played without building c3 to c6, and chamber 2 gets a stage where the Swap shows at once.
- **Agreed with the coordinator:** "Booster chambers" still starts in the picker and ends on a finished page; the checklist's items get their new stage, step and title in the same commit; the Swap glows on the second chamber when its stage loads. The turning frames come with the hook; none is parked on the floor. The second chamber's Swap finishes all of it, c15 included.

## Injector pages: c7 to c9 of chamber 1, and chamber 2's own stage

- Three stages now: "Booster chambers" (chamber 1, c3 to c6), "Booster injectors" (c7 to c9, starts with the chamber lined) and "Second booster chamber" (starts with chamber 1 done). `build_stages.gd CHAMBER_BUILT` says how far each start is built.
- **The swirler** is a build of its own (`booster_swirler_1/2`), laid flat on the low bed where the jacket and liner stood. Rings, then twelve vanes, then both hands lower it in.
- `chamber.json`'s `inner` lists what goes into a chamber whole (jacket, liner, swirler); the bed and the Swap both read it.
- The Swap on the second chamber glows from its page's start while it is offered (`chamber_build.gd manual_control_entries`), until the player picks up the first piece by hand.
- **The review of `2b645d65`:** fixed on `swarm/BPI4`, one commit a fault, and merged here.
- Test: `chamber_injector_test`; cue cases `cue_booster_injectors` and `cue_booster_chamber_second` on GitHub.

## Air casing and crossover pipes: c10 and c11

- Stage "Booster air casing" (`booster_casing`), starts with chamber 1's injector closed. The milestone is `closed`.
- **The band:** each half stands 8 mm off the joint and comes in 4 mm for each of its two screws (`chamber_build.gd _band_pose`, slots in `chamber.json`'s `band` and `band_screws`). Nothing is saved for it: it follows from the screws.
- **The crossover pipes** are four builds of one drawing (`booster_crossover_1..4`). They stand on their backs, plugs up, on two places of their own on the bed's north edge (`chamber_bed_pipe_1/2`), clear of the wedge rings, the jacket's place and the flare, so nothing there is ever in their way.
- A build made in one place may have a second one like it: the station's meta `same_as` (`workshop.gd makes`).
- The second chamber's Swap picks a different free build for each slot (`_inner`).
- Shelves (c7 to c13): all the small pieces are in the first cabinet of aisle 8's east side (`chamber_storage.py SMALL`), across from the first ones; in the west cabinet they took looks meant for the pumps' shelf beside it (`shelf_aim_test.gd`). BP-177 stands over BP-159, BP-171 beside BP-164, BP-172 in the next bay on the east side with the four BP-173 side by side over it, OR-037 in the drawer beside D-10030.
- Of two alike, the one in the hands goes on its own place beside the lit one (`manual_placement_guidance.gd _back`). Where the casing hides a pipe's socket, the arrow moves to the pipe's outer limb if that shows (`outside` in the slot, `_seat_point`).
- Test: `chamber_casing_test`; cue case `cue_booster_casing`.

## Mounting ring and the two pipes: c12 and c13

- Stage "Booster engine pipes" (`booster_pipes`), starts with the casing closed. The milestone is `cased`.
- **Guide vanes:** each stands 15 mm proud when set in and goes home with three taps of E. Only the next vane glows, the one last tapped until it is seated, then one already begun, then the neighbour round the ring (`chamber_build.gd _next_vane`). Every proud vane may be tapped.
- **The mallet** hangs in its clip on the bed's south side (`WM4-handoff.md`). It swings itself over the vane; nobody carries it. Each tap queues one strike (`taps`), and a third is home, and saved, only as its strike lands.
- **Union nuts:** a copper ring first, then its nut over it, then the pipe through both. A nut waits 7 mm out, two turns loose, and is wound with E held and the mouse circled, as on the leg. The gesture is in `nut_wind.gd`; `line_couplings.gd` has its own copy, which could use it.
- Saved: how far home each vane and nut is (`home` in the chamber's save), and the vane last tapped (`next`). A stage, or the Swap, sets them home as the vane or the nut's pipe is supplied.
- The second flare offers its Swap only once the first chamber's vanes and nuts are all home.
- While the manual lights a control on a build, that build's connections with nothing in hand for them stay quiet (`targeting.gd _control_lit`): no "Get the copper ring" among the vanes.
- A proof (`completed_by`) of a machine that works on builds names `@self`. A build's own id is only good where no other is made from the same definition (`manual_objectives.gd _check_proof`).
- Pieces that move on the chamber need `render` = `separate` in `chamber.json`, or the drawing batches hold them still.
- Test: `chamber_pipes_test`; cue case `cue_booster_pipes`.

## Main valve: c14

- Stage "Booster main valve" (`booster_valve`), starts with both pipes on. The milestone is `piped`. The second chamber has 19 steps with c15.
- **Two pages, not one.** On the chamber the bore is at eye level, so the disc can't be seen there. The valve is a build of its own (`booster_valve_1/2`): body, spindle, disc and two screws on the low bed, on the crossover pipes' places, where the player looks down into the bore. All workbench stands are taken in this stage.
- **The disc** (`scripts/chamber_valve.gd`): E held and dragged swings it, either way round. It stays where it is let go; within the last twentieth it stands edge-on, and let go there it is open. Saved as `open` and `made`.
- A valve that hasn't been opened is refused at the elbow: "Open the valve disc". A supplied or swapped valve is open (`finish()`).
- The staple goes in from the engine's axis, under the actuator, so both are seen from the bed's far long side.
- Test: `chamber_valve_test`; cue case `cue_booster_valve`.

## Turn it over: c15

- Stage "Booster turnover" (`booster_turnover`), starts with the main valve on. Two pages: "Turn it over" (a crane trip) and "Chamber rings" (the rings level on their stand, a crane trip, sixteen screws). The milestones are `valved` (up to the valve), `ringed` (the rings landed) and `ready`.
- **Four trips** in `chamber_crane.py turning_tasks()`: `chamber_over_1/2`, `rings_over_1/2`. The chamber lands where it stood, on six guide pads (`chamber_storage.py GUIDES`), on a second support `chamber_bed_over_1/2`.
- **The frames** (`scripts/chamber_frames.gd`, WM2's models): a crane participant that is rig adapter, receiver and, for the chamber, source. Everything it draws follows from the load's pose, so nothing of it is saved. Empty, it hangs folded and high under the hook (`reel`), opens on the way down, grips once the magnets are on, and the hook waits for it on both ends ("Wait for the frame").
- **The button** is the kit's `press` on a post on the platform's free corner; its collision goes along with the platform. It turns the load only over a least height (`clear`) and sweeps every step. The crane asks its adapter four new things, all with empty defaults in `guided_receiver.gd`: `hanging`, `empty_hook_error`, `turning_target`, `turn_ready`.
- **The rings' stand** swings its arm into the frame's gap once the finished rings are caught level (`ring_stand.gd FETCHED`); from the player's left the collar would come down through it.
- **The screws' holes** are 1.47 m up under the flare. From beside the bed or a pace along it, twelve show standing; the four at the outer end only from a crouch. The holes are all round, so a turn of the chamber wouldn't change that.
- **"Crouch" and "Stand up"** instead of "Can't see from here" come from swarm/L8 (`targeting.gd crouch_first`), "Stand up" is new here.
- **The Swap** (`chamber_build.gd _swap`) is offered on the bare flare and on a chamber built up to its valve, not while the crane is down on it. It leaves the chamber on `chamber_bed_over_2`. An offer beside a page's own control glows without the arrow (`manual_offers`, `equipment.gd`).
- **The arrow from below:** a place hidden from a standing eye and shown to a crouched one has the arrow under it, pointing up (`manual_placement_guidance.gd _from_below`, any page). It never turns round for the prompt: it steps aside, to the prompt's nearer side (`manual_cue_marker.gd _aside`). A look from another spot than where the player stands now doesn't count.
- **Which way it turns** is shown before the hand starts: `scripts/way_arrows.gd`, arrowheads along points the machine gives, as long as the control goes; near the end the last one stands alone (the hoop's own way in `chamber_frames.gd _show_way`, the disc's in `chamber_valve.gd _way`). On the hoop they stand where a whole arrowhead is on the screen; if none can be, the edge arrow leads there while the button is aimed at (`manual_way`). The jacket draws its own.
- **Hands full**: jacket, vanes, nuts, valve disc and pull knob refuse with a part in the hands. `manual_placement_guidance.gd _wants_hands` then lights that part's own shelf, for any machine whose `manual_refusal` is `Refusal.HANDS_FULL`.
- **Raise the crane** is an objective (`chamber_frames` "away", for the chamber itself "clear") after the release, on c2 as well: until it is up the holes refuse, and nothing was lit. The row names its trip, so the teleporter comes back to that hook until it is up (`service_crane.gd still_down`: it asks for an open row "Raise the crane" of that trip; without one, as after the hip, the console serves the next trip at once). Once the trip is over the crane may go on to its next one without the page asking for it again (`manual_objectives.gd evaluate`).
- **Driving**, nothing points at Operate, whatever a refusal names (`service_crane.gd way_controls`).
- **Which rings go on which chamber** comes from the builds' own data (`chamber_frames.gd pairs_in`), what a trip puts on a build from the crane's tasks.
- Tests: `chamber_turnover_test` flies both trips; `chamber_rings_on_test`; `chamber_swap_built_test`; stage saves `booster_over` and `booster_valved` (`tests/kit/stage_recipes.gd`); cue case `cue_booster_turnover`.

## The thrust frame: axles and fuel plug, t1 to t3 of the first engine

- Stage "Booster axles" (`booster_axles`), starts with both chambers finished. Five pages: Stub axle and Axle nut twice, then Fuel plug. Sources: `tools/author_thrust.py`, `thrust_storage.py`, `engine_stands.py`; run `author_thrust.py` after `author_chamber.py`, then `author_workshop_blockout.py`.
- **The service bed** (`scripts/engine_bed.gd`, WM5's models) carries the axle block as its end piece and comes up out of the floor by itself: once both chambers are finished, or as soon as an axle is anywhere but on its shelf. Nothing of it is saved. It waits while anyone or anything is over it ("Step back"). The floor the player walks on stays whole; only the drawn floor has the two holes (`hangar_dressing.gd _round_holes`).
- **Places are data:** `tools/engine_stands.py` ORIGIN moves all of it, SHOULDERS has four for both engines, of which 0 and 1 are used.
- **An axle is a build of its own,** both made as one drawing. It stands on its tongue, so gravity holds each piece as it goes on. BP-203 is carried by hand from the end wall of aisle 8 (52.8 kg, under the parts kit's 60 kg for two hands): nothing may lie out of sight on a sunk machine.
- **The nut** (`scripts/axle_nut.gd`): five free turns, on which it swings on by itself while held, then one that draws the side plate 6 mm home on the cone. The screws wait for it. Saved: `wound` and `made`.
- **The fuel plug** (`scripts/fuel_plug.gd`) hangs on stand G of Workbench 4: the spring holds what lies on it up, the seat ring is wound down against it, and E held on the valve opens it.
- The seals and the spring ring come from `booster-rest.json`; `author_thrust.py NODES` and `SQUEEZED` name the nodes that aren't their number's.
- Tests: `axle_build_test`, `axle_swap_test`, `fuel_plug_test`, `test_thrust_parts`; cue case `cue_booster_axles`.
- **The way round** (`scripts/floor_way.gd`, asked by `manual_placement_guidance.gd _walk_round`): within 3.5 m of a place that shows neither from here nor crouched, nor lies straight ahead, the arrow leaves it and leads over the floor to the nearest spot that shows it within reach, with a hand's breadth to spare. For every place, not for work on a stand that a turn brings round. A flood of 24 cells a frame over the floor they stand on; each step is walked through, and once they stand on a spot the arrow goes on to the next. Tests: `floor_way_test`, the axle key in `axle_build_test`.
- **The block's solid** ends under the axles' tongues (`engine_stands.py`): up to its drawn top it refused every axle ("Wrong side").

## The thrust frame on its cart: t4 of the first engine

- Stage "Booster thrust frame" (`booster_frame`), pages 1 to 3: Joint flange, Joint plugs, Air way. The frame is one parent, `booster_engine_1`, that starts as its joint flange (BP-201) on the plate rack and stands upside down on the engine cart. Later pages go on this build (`author_thrust.py engine()`).
- **Pit stands** (`scripts/pit_stand.gd`): lids, plate, and the wait while anyone is over them, for the service bed (`engine_bed.gd`) and the cart (`engine_cart.gd`). The cart comes up when both axles and the plug are finished. Two pins rise 27 mm once the flange lies there, 20 mm of that into its 25: any higher and they stand in the axles' side plates. Nothing of a stand's own stands in its way (`fuel_plug_test` waits for the cart straight after the plug).
- **Crane:** task `flange_1` from `tools/engine_crane.py`; its head is `scripts/engine_head.gd` (bridge, plate head with six chucks). The flight goes up to 10 m, north to the cart's z, then east.
- **Plate rack** (`scripts/engine_rack.gd`): the rests of a taken plate swing back for the one below. Its foot, posts and rests are solid each by itself, so a plate goes back onto its rests with C held near its place, and is stopped by them further off (`flange_ride_test`).
- **Spring ring** R-80 goes in squeezed (`insertion_node`) and springs open (`engine_cart.gd fitted`). BP-222 lies in the end wall's cabinet, R-80 in drawer 10, the air way and its seal in two new bays of aisle 8 (`thrust_storage.py`).
- **Where the crane's loads lie:** a parent's `home_rotation_degrees` isn't used by the game. `pit_stand.gd lay()` puts the flange where its trip says, on the rack and on the cart, at the start and after a load.
- Tests: `flange_ride_test`, `frame_build_test`, `test_thrust_parts`; cue case `cue_booster_frame`; save `booster_flange`.
- **Axles by crane, t5** (pages First axle, Second axle, same stage): tasks `axle_1/2`; the head's second kind, an axle head, swings the load from its tongue to lying while the platform's button is held. Everything that turns a load under the hook shares `scripts/turn_rig.gd` (this head and `chamber_frames.gd`); a trip's numbers are its `hanger`. Test `axle_ride_test`, save `booster_piped`. Held C puts an axle back on its block and the base plate back on its rests (`axle_ride_test`, `base_ride_test`).
- **Up off a load** (`crane_ride.gd raised_beam()`): while the rider drives and the page wants the hook up, or is on to another trip, the empty platform's place above is lit and the arrow leads there. For every load; `tests/kit/crane_ride_check.gd ride_route` checks it. `lands_clear` there checks the last 20 cm of a landing, drawn piece against drawn piece.

## The thrust frame's beams: t6 and t7 of the first engine

- Stage and chapter "Booster cross beams" (`booster_beams`), four pages: Cross beams, Beam dowels, Fuel pipe, Rear socket, all on `booster_engine_1` (`author_thrust.py BEAMS` is where the chapter begins).
- **What has a way to go** once it is set in place is data: `moves` in the build's `engine` (how, how far, along what). `scripts/engine_frame.gd` does all four kinds: a beam dragged down, a dowel tapped, a pipe pushed with E held, a socket screwed in. Each stays where it is let go and is saved as a share of its way.
- **The mallet** (`scripts/mallet.gd`) is the one of `chamber_build.gd` as a piece of its own; the chambers still have theirs.
- **Beam rack** (`scripts/engine_hand_rack.gd`, WM6's model): one bin a number, at the next piece; the first engine's on the upper shelf. Its back stands against the west wall, its end tied to the wall column (free it makes an island and a sliver, `layout_limits`): beside chest rack A it hid the band floors and lifting posts (`chest_frame_crane_input_test`). Numbers in `engine_stands.py hand_rack()`. The barrel halves (t14) get a line in `BAYS`.
- Tests: `frame_beams_test`, `frame_pipe_test`, saves `booster_beams` and `booster_beamed`; cue case `cue_booster_beams`.

## The thrust frame's base plate and pump brackets: t8 and t9 of the first engine

- Stage and chapter "Booster base plate" (`booster_base`), three pages: Base plate, Fuel elbow, Pump brackets. The plate (BP-212) is a loose piece on tier 2 of the plate rack and flies as `base_1` with the flange's plate head, 5 mm off its middle.
- The two large seals share a number and have a model each (`author_thrust.py NODES`).
- The fuel elbow is one more `push` of `engine_frame.gd`. The brackets are one part for three places; the first page row takes any of them.
- Test `base_ride_test`, save `booster_sealed`, cue case `cue_booster_base`.
- Test of t9: `frame_brackets_test`, save `booster_based`.

## The pump and its wiring loom: t10 and t11 of the first engine

- Stage and chapter "Booster pump mounting" (`booster_engine_pump`), two pages: Pump, Wiring loom. The finished `booster_pump_1` goes by hand from its stand on Workbench 3 onto the three brackets, then a washer and a screw at each foot.
- The loom is a move of its own kind in `engine_frame.gd` (`snap`, `scripts/loom_clips.gd`): a stiff piece that lies in the clips it has been pressed into and stands 12 mm off the others, tilted in between. Each open clip is a control. Which clips are in is saved.
- Test `frame_pump_test`, cue case `cue_booster_engine_pump`.

## The chamber on the service bed: t12 of the first engine

- Stage and chapter "Booster chamber mounting" (`booster_engine_chamber`), five pages, the first two of `booster_chamber_1` after its own thirteen (`author_chamber.py served()`): Service bed, Under the chamber. The chamber's `ready` is as before, `hung` is with these. The pieces are the thrust frame's stock (`thrust.json`).
- The trip is `service_1` (`engine_crane.py`), the head WM5's `transfer_head`, a third kind in `engine_head.gd`. It starts once the wiring loom is in.
- **The shoes** (`scripts/engine_bed.gd`): the load lands at its own height and stays on the magnets (`seat_holds` false). The rider pushes the bar on the platform's inboard rail 174 mm; slide and ram each take half of it, then the soles rise 14 mm under the flare. Only then do the magnets let go. How far they are in is saved.
- A load counts as turned over wherever a later trip takes it (`turn_rig.gd _is_over`).
- Tests `service_ride_test` and `chamber_ports_test` (save `booster_served`), cue case `cue_booster_engine_chamber_1`.

## The chamber on the pump, the barrel: t13 to t15 of the first engine

- Pages 3 to 5 of the same chapter, on `booster_engine_1`: Pump meets chamber, Barrel, Twelve big screws. The engine's milestones go on: `sealed_ports`, `met`, `barrelled`, `bolted`. What waited for `ready` before asks for `loomed` now.
- **No towers.** The trip is `joined_1`; the crane holds the chamber until `bolted` (`engine_cart.gd support_secured`), and says "Fasten the booster chamber" at the magnets until then. The reason is in [engine cart](../../rig-redesign/engine_cart.md).
- **The shoes come out first:** with the chamber on the magnets the same bar pulls them back; until then it isn't lifted ("Pull the shoes out"). `engine_bed.gd _leaves()` turns the arrows round.
- **The six flange screws** belong to the chamber. `chamber.json` gives them moves of their own (`engine.on`), and `engine_frame.gd` works them once the chamber hangs on that engine: the landing pushes all six up 12 mm, held E winds each in. The barrel halves wait for them (`engine.waits`).
- The barrel halves stand on their rims in the beam rack (`engine_stands.py BAYS`) and are pushed in 0.30 m. The seam pins slide down 0.42 m.
- Saves `booster_hung`, `booster_landed`, `booster_met`; tests `joined_ride_test`, `flange_screws_test`, `barrel_test`, cue cases `cue_booster_engine_chamber_1` and `_2`.
- A `seat` row that hand work follows on the same page needs its own `completed_by` (author_thrust.py, page t13), or the page goes back to it as soon as the crane leaves for its next trip.
- The game saves the landed chamber's screws up even when it is saved before its first tick there (`engine_frame.gd capture`).
- `barrel_test` closes the barrel, `barrel_screws_test` (save `booster_barrelled`) drives the big screws.
- **Open:** OR-080 overlaps BP-130 and BP-185 by 1.3 mm in the models (both port faces lie flat on each other).

## The first engine's covers: t16 to t18

- Stage and chapter "Booster engine covers" (`booster_covers`), three pages: Outside leads, Armour ring, Last spin and covers. The engine's `ready` is with these.
- Moves in `engine_frame.gd`: the leads hang 30 mm over their sockets and are plugged in (`grips`: each has its own place to hold), the ring's dowels are tapped, the studs are turned a quarter (`outs`: each its own way).
- **The last spin** is `pump_drive.gd`'s: `last`, once the pump is in the engine and the armour ring is on, through the one window that shows it (`WINDOW`). The exhaust ring covers the turbine from above, so its rim only shows to a player who crouches 1.15 m or more before the window; standing, a press says "Crouch" and the cue's arrow points up at it.
- **Shared, for that:** a control entry may carry `sight_depth` (`targeting.gd`, as a connection does) and `from_below` (`manual_control_guidance.gd`, the arrow under it). Entries without them behave as before.
- **When the neck box joins** (`swarm/CP6-s6` changes the same line of `manual_control_guidance.gd`): its `_come_to()` finds out by itself that a control shows crouched, so take its line, drop `from_below` here and in `pump_drive.gd`, and let `_come_to()` see with `entry.get("sight_depth",.065)`, or the turbine is led round to instead of under.
- A control that needs both hands isn't lit while a part is held (`manual_control_entries` of `engine_frame.gd`, `pump_drive.gd` `last`, `engine_bed.gd`).
- Aisle 8: the arcs and window covers in a new bay on the east side behind the air way's; the small pieces in drawers left open in the first three cabinets.
- Save `booster_armoured`; tests `engine_leads_test`, `engine_covers_test`, cue case `cue_booster_covers`.
- **Next:** the second engine.

## Slice three: pages c5 and c6 of both chambers

- Same stage, "Booster chambers", now 12 pages: Flare, Armour ring, Jacket seals, Cooling jacket, Liner seal, Copper liner, for chamber 1 then chamber 2.
- **Seals first, on the low bed.** No workbench stand is free in this stage, and in the chamber the grooves are out of reach. The jacket and the liner are builds of their own (`booster_jacket_1/2`, `booster_liner_1/2`). They stand upside down on the bed's deck where wedge ring 2 lay (`chamber_bed_rest`, made in `scripts/chamber_build.gd`), and are refused there while that ring still lies on it.
- **The turn.** The jacket goes in 30° short of home and is dragged round by its top rim from either long side of the bed. A round part shows no turn, so arrowheads outside its rim show the way and what is left, on the player's side; the last one is green at home. It counts when it is let go. Early lock screws are refused: "Turn the cooling jacket". Turn and proof are saved (`chamber_build` in the save).
- **Swap** on the second flare completes and mounts its jacket and liner too. The stage picker fills them with `fill_whole`; a build with its own station is hung there (`build_stages.gd _on_stand`).
- **Fetch cue:** a build that hands take to a place of its own is lit where it lies, on a workbench or not (`manual_placement_guidance.gd _bench_build`).
- `tools/geometry_snapshot.gd` refreshes the manual before each judgement; it fills a stage in one frame, and a refusal may ask what is lit.
- **Collision** of the two funnels is a few millimetres slimmer than drawn (`author_chamber.py chamber_solids`), or they can't pass one another.
- **The flares' joints:** turned stretches that share an edge are one outline now (`models/tools/solids.py`). BP-212, the thrust frame's base plate, gets the same cure when it is next built.
- `author_lettering.py` rewrites `assets/lettering/booster_engines.png` on every run. Put it back only if the run added no card; with new cards the sheet grows and `regions.json` goes with it.
- Tests: `chamber_jacket_test` (chamber 1's c5 and c6 by real input), `chamber_swap_test`, `test_chamber_parts`, `cue_booster_chambers` on GitHub.

## Slice one: pages c1 and c2 of both chambers

- Stage "Booster chamber rings", `./play.command -- --stage=booster_rings`. Four pages: Screw ring and Wedge ring, for ring 1 on stand G and ring 2 on stand H of Workbench 4.
- Sources: `tools/author_chamber.py`, `chamber_storage.py`, `chamber_crane.py`; then `author_workshop_blockout.py`, then `author_lettering.py`. `restraints` in `workshop-layout.json` is kept by hand.
- The catch is `scripts/ring_catch.gd`. It has a say in how the ring turns (`work_stands.gd` MACHINES), like the pump:
  - Turned within 0.3 rad of level once the catch is proved and the dowel is in, the ring catches level and holds still for the crane.
  - With the wedge ring only resting on the dowel, the pair spins and never tips, so a click brings each far screw round. Nobody walks round the bench.
  - Bolted, it turns any way.
- The wedge trips' landing lamps stand on the bench top's front corners (`landing_lamps`).
- Any build with its own workbench stand is cued where it lies (`manual_placement_guidance.gd _bench_build`), with no list of builds.

### After the review of `9c0323df`

- **Pickup marks** lie on the load, for every lift (`scripts/lift_marks.gd`): the shared cue takes the magnets' points and finds the load's own top there or close by. A point with no load near it gets no plate.
- **Wrong stand:** "Use stand G", with that stand lit, for any build with an `only_station` (`workshop.gd own_place`, `work_stands.gd send`).
- **The ring's lifting gear** is in `scripts/ring_shoes.gd`; `ring_catch.gd` is the lift's rig adapter, like the arm rig. The crane keeps two general things: the adapter calls it already had, and `level_contact` in the task data (a load that may touch its rests and its seat only straight over them).
- **Refusals light what comes next:** the pull, else the place of the ring's next piece. The wedge ring's page opened with the catch untried shows the pull, and no level place.
- **The screw ring was dark on the bench** because K.Steel mirrors the dark hall; its shelf in aisle 8 is outside the hall's reflection probe and mirrors the bright painted sky. It is K.Machined in the game now (`author_chamber.py BRIGHT`), as the calf engine's works are.
- **The stand and the low bed are WM1's models** (`WM1-handoff.md`). `scripts/ring_stand.gd` holds the ring: the yoke goes round with the arm, and the arm comes back to the player's left when the ring is level. `chamber_storage.py bed()` hides the boxes and lists the kit models in the layout's new `models`, which `workshop_blockout.gd` draws; any later stand can use it.
- **Measured in the game:** changing sides takes 0.2 s. For ten frames the arm's bearing stands off the yoke, by 0.08 m with the ring tipped 9° and 0.58 m at 69°. In 3,834 ways to hold the ring with the knob in sight, the arm never hides it; the cradle or the yoke does in 92, mostly from underneath, and turning the ring by at most 30° always shows it again. Nothing a page asks for is hidden, and the crane's lifting gear is clear of the stand.
- `render_part_images.py` now knows K.Machined, K.Milled and K.Cast. Sixteen of the calf engine's pictures would come out lighter; they are left as they are.

## The left leg's cue cases, split with slice one

- Seven cases instead of eight. `_4` to `_7` start from `left_leg_lugged`, a save made once at page 22 (`tests/kit/stage_recipes.gd`). All 58 pages are in exactly one range.
- `tests/case_seconds.json` has the times of GitHub run 52430683514 (`ci_seconds.py`).

## Slice two: pages c3 and c4 of both chambers, on `swarm/BPI3b`

- Stage "Booster chambers", `./play.command -- --stage=booster_chambers`, after the chamber rings and before the backpack. Four pages: Flare and Armour ring, chamber 1 then chamber 2.
- Same generator chain as slice one, with `render_part_images.py` before `author_lettering.py` for new pieces. That script also redraws calf engine pictures that differ from main's: put those back.
- The flares stand on the low bed from the start, on six pads each. They are parents on a support (`chamber_bed_1`, `chamber_bed_2`), as the chest base is on its lift, so hands can't lift them and the crane can take them for page c15.
- The player works from the bed's two long sides. Each flare has eight screws, spokes and armour screws all round, and the aim points of the rings lie on the rim to the east.
- Aisle 8: BP-160 and H-10035 in the west drawers (H-10035 to the right, or it hides the inlet elbow from the side), BP-161 in its own rack, BP-159 on the next shelf, BP-158 on the east side.
- The bed and its stools are WM1's models here too: six of the same stools under each flare, at radius 0.425, where its foot is flat from 0.392 to 0.475. Steel and frame pieces show K.Machined and K.Cast (`author_chamber.py BRIGHT`).
- Finished work that its bench keeps for a later step offers no "E Carry" (`targeting.gd _done_and_kept`), for every bench.
  Only the pumps, clamp bands and chamber rings hold finished work so. `pump_swap_test` presses E on a finished pump (nothing) and on a finished pitch actuator (carried).
- The flare's three shelves add 76 right picks of 84 looks to aisle 8. Looked at one by one, all 273 other shelves answer as on main.
- Flares aren't stock: they are counted as `parents` of `chamber.json` in `robot_content_test`, `core_parts_test`, `parts_hall_test` and `review_rules.py`. Later parents need nothing more.
- `chamber_haul_test` walks both wide rings from aisle 8. The parts trolley parks across WB3's way at z -0.22, so the walk goes west at z 0.5.

## Dead ends

- Stepping round the bench for the far screws: replaced by spinning the ring.
- Letting the levelled ring spin before the wedge ring lands: the crane's route has one exact seat, so the ring holds still.
