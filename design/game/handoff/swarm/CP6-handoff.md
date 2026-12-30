# CP6: the chest after its base

Slices 1 to 5 are in main (merges 51, 55 and 60). Slice 6 is pushed as `swarm/CP6`, merged with main's pilot's seat (merge 61); in the stage order the neck stands between the skeleton and the seat. Slice 7a ("Neck walls") is on the local branch `swarm/CP6-s7`, 7b ("Neck on") on `swarm/CP6-s8`. Goes on from [CP1](CP1-handoff.md) (how the base's pages are written) and [CM1](CM1-handoff.md) (how a kind gets its shelf).

## The pages up to the end of the skeleton
484 pieces. All of them are stocked, on shelves or racks, already: no shelf is missing. H hand, T parts trolley, F floor hoist, C crane. A number is pieces.

| Slice, stage | Pages, in order | Missing |
| --- | --- | --- |
| **1 Cockpit mounts** `chest_mounts`, 132 | On the workbench, one mount: base 3, rubber 4, latch body 4, slide and jaws 5, flag and cap 6, pull ring 2 and its first pull, cone 5 and the test stud. The other three the same, or by Swap. Then on the lowered base: 4 mounts, 16 deck screws. All H | Test stud, a small tool |
| **2 Ribs and spine** `chest_ribs`, 80 | Rib feet 8 (F 4, H), spine header 14 (C 2, H), leaning ribs 8 (T 4, H), knees 12 (F 4, H), rear forks 4 (C 2, H), spine foot 17 (C 1, H), column 17 (T 2, F 1, H) | |
| **3 Shoulder beam** `chest_beam`, 66 | On two floor stands: beam 14 (C 1, F 3, H). Over to the ribs by crane, wedges 2, rib caps 8, front ribs 10 (C 2, H), beam back 14 (F 2, H), backpack rails 18 (F 2, H) | |
| **4 Top frame** `chest_frame`, 42 | Band floors 2 (C), top bands 14 on the stands (C 2, H), bands on 2 (C 2 units, H), brackets 12 (F 4, H), front rail 10 on the stands (F 2, H), rail on 2 (C 1 unit, H) | |
| **5 Skeleton closed** `chest_covers`, 72 | Rib covers 12, rail blocks 12, backpack pads 20 (T 2, F 2, H), lifting posts 16 (C 4, then wound), spine covers 12 (H) | |
| **6 Neck box** `chest_neck`, 32 and 8 of the workshop's | On the west trestles: nest 9 (F 5, H), top plate and flange 4 (C 2, H), flange screws 4, spoke 2 (C 1), ring nut 2 (wound from below). On the east ones: walls 11 (F 1, C the nest, T 2, H) | |
| **7 Neck on** `chest_neck_on`, 60 | Foot and key 4 (T 1, H), tray 3, side plates 22 (F 2, H), foot up 8 (C, twice), cover 3 (turn), strap 3, front key 3, window 6, over to the lift (C 1 unit), neck screws 8 | |

- **Neck last, not first** (agreed). Nothing waits for it until the spine covers are on, so the chest grows on the lift first.
- **No test lines** (agreed 30 Dec): the skeleton's page 18 and the neck's page 14, "Cable line (test)", are left out, they build nothing. The pull belongs to the
  real "Neck cable", page 1 of the core dock (`dock.md`). Its way stays open in all that is built before: header holes (|X| 0.35, Z 12.82), spine foot, rungs,
  the beam's top at (0, -0.90), diameter 0.10.
- The front ties (14 pieces) wait for the cockpit's ride in, as designed: not in this packet.
- **Models:** the lifting bar is finished on `swarm/R1` (never merge that branch: copy the file). Every magnet and eye place holds on main's final models (`eyes_on_models.py`).

## Slice 1, Cockpit mounts: how it is made
- `tools/chest_mounts.py` is the recipe, `author_chest_build.py` calls it: one definition `chest_mount`, four builds of it, and the base's own pages with the mounts and their screws. Milestone `ready` of the base stays its 215 pieces; `mounted` is what the mounts add.
- `scripts/mount_latch.gd` works the latch and shows the test stud and the finished mount for Swap. All places are seen from straight in front of stand C without a turn (`mount_bench_test`, `mount_latch_test`).
- CH-301 lies in a closed drawer, so a build's first piece can now start in a drawer (`drawer_of`, `target_object`, the cue on the drawer's front).
- The pass-over of the base to `chest_passed` moved from `chest_base_floor` to the last chest stage (`build_stages.gd` `_pass_base_over`). Each further slice moves it to its own stage.
- `assets/rig-kit/test_stud.glb` is copied from `models/rigs/chest-stands/output/`.
- `manual_progress.gd`: of two builds alike in pieces, the one already in its place counts as further on. Without it a load took the manual back to the mount before.

## Slice 2, Ribs and spine: how it is made
- `tools/chest_frame.py` holds the skeleton's pages, crane loads, magnets, solids and stages; `author_chest_build.py` grows them onto `chest_base` after the mounts (`grow`, the same for the base). **The next slices go in there:** add the pages to `PAGES`, a row to `STAGES` (title, last page, milestone), the loads to `CRANES` and `POINTS`, a hoist load to `floor_hoist()` in `author_workshop_blockout.py`, then run `author_chest_build.py` and `author_workshop_blockout.py`.
- A page takes one crane load at most, so header and forks are two pages each, split by side (`SIDED`).
- 201, 204 and 214 stand in aisle 6, where the hoist can't get them by the top: `RELAYED`, by trolley to the hoist.
- The hoist and trolley reach every place from beside the pit. Pushed over its edge with the base down they say "Go round the pit" (`chest_lift.gd` `pit_error`), so nothing on wheels ever stands on the chest's floor.
- `chest_lift.gd` `start_error` asks for the height the load's own place needs, once the player tries that load. Up is held while the magnets still stand on a load (`chest_ribs_crane_input_test`).
- **The hook is flown off after the spine foot.** The empty crane stays where it let go, and the spine goes up right under it. New manual command `ride_clear` (`service_crane.gd`, `crane_ride.gd` `clear_beam()`, `clear()`; phase `cleared`), given to a trip by a place in `chest_frame.CLEARED`. Any later trip with work under its hook gets one too.
- `manual_objectives.gd` `evaluate`: a row proven by its `completed_by` also ends the page's crane scope. Without it a page with a trip and hand pieces went back to "Teleport to crane" once the crane had its next load to fetch (`manual_completion_test`).
- `manual_placement_guidance.gd`: with a part in the hands that can't go in yet, the machine the page waits for stays lit.
- `floor_hoist.gd`: a part pumped up to 0.30 m too high still goes down onto its place; a part whose drawing is larger than its solid counts as lying on the trolley. `parts_trolley.gd`: what the hoist takes on from the trolley rides upright, eyes up.
- The stage passes the chest over (`_chest_grown(..., true)`); the next slice takes that `true`.
- **Lights, as rules for every load:** the arrow goes to the place the hoist holds its load over (`manual_placement_guidance.gd` `ready`); whatever the
  hoist takes off the trolley stays lit through the whole way, and with the trolley's bar in hand its place shows (`floor_hoist.gd` `heavy_sources`); a
  part lies on the trolley with its eyes up (`parts_trolley.gd` `attitude`, checked over every kind in `parts_trolley_test`).
- With a part on the hook, the hoist's own next control glows as well: handle, knob, bar or the part to turn (`floor_hoist.gd` `next_controls`, asked by
  `manual_control_guidance.gd`). It is what the place would say, so it never lights a control that refuses. No new words.
- A part hooked on the trolley's deck and saved comes back there; "Unhook" lets go only where something carries the part (`_carried`).
- A part sliding to or from the trolley's deck never meets the player: its whole way is looked at first ("Step back", nothing green), and walked into on
  its way it waits (`parts_trolley.gd` `_strikes`, `_draw_slides`). For every slide, in every stage.
- What stands in the crane's way down has arrow and light as long as it does (`crane_ride.gd` `held_up`, looked at again twice a second, and only after C
  was refused).
- **Which way the hoist's knob opens** shows from when E is offered at it until it turns: arrowheads round its far rim (`floor_hoist.gd` `_show_way`). It is the
  only valve worked that way. Once the booster lane's `scripts/way_arrows.gd` is in main, `_show_way` can call its `along()`.
- Played on 2026-12-30 from the stage's start, by real input, 19 parts each from the save of the one before, nothing supplied: all 53 rows got done, each
  with its light and arrow. Five checks failed in three of the parts, all where the script put trolley or hoist or took the stairs west of the pit; the
  hoist left in the spine foot's way became a fix (`held_up`). That play is older than the last fixes: since then only the tests ran. Found on the way:
  "Unhook" worked with full hands, and lost its press to a screw's place behind it.
- "Step back" holds for the base too: from between the trolley and a ledge tread's place it refuses, from beside the trolley the tread slides in
  (`chest_base_down_input_test`; a slide's test has to stand beside the trolley, off the lift).
- **What carries a part is always solid** (`chest_racks_test`, and `floor_hoist_rack_input_test` for all that waits for the hoist). The tall rail channels
  CH-231 stood on rubber over nothing between the skid's rails: they have bearers now, level with the skid (`chest_racks.gd` `_bed`). One function answers it for
  the hoist and both tests: `floor_hoist.gd` `rests`.
- Judge a test on this Mac with `run_regressions.py --only NAME`, not by its own last line: that runner also fails a case for an `ERROR:` in its log. And
  look first who inherits a test you change (`grep -rn 'extends "res://tests/NAME' tests`).
- Tests: `chest_ribs_crane_` (header), `chest_forks_crane_`, `chest_ribs_hoist_`, `chest_hoist_deck_` (hooked, not lifted), `chest_ribs_trolley_`, `_hand_input_test`, `chest_spine_hand_input_test`, `cue_chest_ribs_1` and `_2`.
- To try one on this Mac without the runner's limit: make the saves once with `tests/kit/stage_fixtures.gd` (its two environment variables) and start the test by itself.

## Slice 3, Shoulder beam: how it is made
- **A build of its own** on the floor stands: `tools/chest_beam.py` (14 pieces, 4 pages), then one crane load onto the chest. The chest's own pages after it
  are in `chest_frame.py`. Two trips have it for a load: `beam_channel` brings the bare channel, `shoulder_beam` takes the finished beam.
- **The stands:** `scripts/chest_stands.gd`, model from `models/rigs/chest-stands`. One press of the pedal raises or lowers both. They don't rise with anyone
  or anything on a pad, sink again under what comes in on the way, and stay up under a beam. The shafts are cut out of the floor's picture only.
- **The lifting bar and its straps:** `scripts/beam_sling.gd`, model copied from `swarm/R1` (never merge that branch). It comes and goes with the crane, as the
  gear of other trips does: `arm_cassette.gd`, `shoulder_support.gd`, `ring_shoes.gd`.
- **The hook's height is the limit for the rail channels.** Over the beam the hoist has 8.9 cm left, their way in is 6 cm. A higher seat won't go.
- The second rail channel comes out of its rack only a hand's width before something stands behind the hoist; it turns there and drives out.
- The second CH-227 stands in its rack turned over, as it goes on (`chest_racks.py` `STAYS`, `over`).
- `workshop-layout.json` in a merge conflict: start from the other side's file, then regenerate. The braces (`restraints`) are kept as the file has them, no script writes them.
- `Staging.fill` with an empty list fills the whole build: a test that supplies a finished page has to ask first what is open.
- A platform's side is chosen for the rack; look at the landing too (`beside` in `author_workshop_blockout.py`: the first front rib's hung over the chest).
- **Fitted but still hooked:** a part that only its own screws hold stays on the hoist's hook until so many are in. The design's words ("the floor hoist
  ... until two of its screws are in") become `held` in `chest-parts.json`; `tools/hoist_hold.py` writes `hold` {count, screws, short} into the connection
  and the row "unhook" into the page; `scripts/hoist_hold.gd` is the game's side (state `holds:SLOT`, saved in the hoist as `holds`). `short` lets the part hang
  short of its place until the screws draw it home. Hoist, crane, lift: `floor_hoist.gd` `keeps(build)`. A new page gets it by itself from the design's words;
  the test is `chest_base_hoist_input_test.gd` `released()`, which every hoist test calls.
- **An empty crane starts a trip in the manual only if that load is ready to leave** (`service_crane.gd` `trip_begun`): moved out of the hoist's way it
  stands at the finished beam's trip while the beam is only begun. Holds for every trip with a load that is built first.
- **Empty hands hear only of the current step** on the build it works on (`targeting.gd` `_later_step`); a part tried early is still told what comes first.
- **One weight for each part:** `kg` in `chest-parts.json`; the hoist's loads take it from there.
- Tests: `chest_stands_`, `chest_beam_crane_`, `_hoist_` and `_pad_` (on the stands), `_back_`, `_rails_` and `_second_rail_` (on the chest), `_hand_` (stands) and `_fixings_input_test` (chest), `cue_chest_beam_1` and `_2`.

## Slice 4, Top frame: how it is made
- **Three builds of their own on the floor stands:** `tools/chest_bands.py` (`chest_band_r`, `_l`, two alike, side by side) and `tools/chest_rail.py`
  (`chest_rail`). What lies there keeps every other build off: `chest_stands.gd` `_taken` ("Crane the band off"), manual state `ready_ID`.
- **A build with no first piece** (`chest_rail`): the two halves go into each other, either may come first. It has no `root_slot`; its frame comes from the
  parent's record (`frame_offset`), its place on the chest is known by the slot `child_anchor_slot`. Only a scenario's `parents` may do that.
- **The band floors lie on the front end of chest rack A,** one on the other (moved there from row B; agreed; noted in the aisle plan). Proven by the sweep:
  the flight from there, the beam channel and the spine blocks behind in any order with the pair there or gone (`crane_ride_clearance_test`
  `_off_the_racks`), sight and glow from the floor (`chest_frame_crane_input_test` `seen`).
- **One webbing for long and flat loads:** `scripts/load_straps.gd`, drawn from the hoist's own strap, used by the hoist (one strap for a bracket, two for a
  rail half) and by the beam's lifting bar. A load gets it by its row in `floor_hoist()` of `author_workshop_blockout.py` (`eyes`, `loop`, `round`).
- **From the trolley's side rack to the hook:** long parts ride there; a mirrored one (`copies`) lies face up (`parts_trolley.gd` `_turned_over`). Of two,
  the lower one is offered only with room over it for sling and arm (`_over_on_rack`); a light part in the way is named and lit (`_buried`). Hooked and
  let go, it is the trolley's again.
- **Every load reaches the floor from the lowest hook** (tested for all of them), so the hook always comes free. `keeps()` holds chest lift, stands and
  crane while a part is home on the hook.
- **`stood`** in a slot: from which side the hoist stands before it, where that isn't its way in (brackets: before and behind the chest). `chest_frame.STOOD`.
- **The pit's edge** counts for the hoist's wheels only (`WHEELS`), its toes may reach a hand's width over. The rear brackets need that.
- **Unhook at the rear brackets** is in sight only from the hoist's outer side, 1.2 behind and 1.3 out (map of the floor: `chest_frame_hoist_input_test` `beside`).
- The riser's tongue goes through a hole in band and rib head: `HOLE` in `chest_bands.py`, `RIB_HEAD` in `chest_frame.py`. A new solid over it shuts it.
- **The crane's trips stand in the manual's order** in `author_chest_build.py`: the crane offers the first one that can go. A `ride_clear` row counts only with
  hand work after it on its page (both in `test_chest_parts.py`). `ends_clear` looks at the place it is flown to as well.
- **Aim points of sunk heads** lie in the mouth of the bore (`AIMS`): buried ones say "Can't see from here" from nearly everywhere.
- The neck cable's way stays open: `test_chest_parts.py` runs it past every fitted piece's own model.
- Tests: `chest_frame_crane_` (floors), `chest_bands_crane_`, `chest_rail_crane_`, `chest_frame_hoist_`, `chest_rear_hoist_` (brackets), `chest_rail_hoist_`,
  `chest_frame_hand_`, `chest_rail_hand_input_test`, `cue_chest_frame_1` and `_2`.

## From here to the chest on the robot
**The user's rule (30 Dec):** a section's last step puts the built section onto the robot in place of the block, and not before the section is complete.
Playable are 535 of the chest's 4,475 pieces (base, cockpit mounts, skeleton up to the front rail). Still to come are 634 pages, 3,940 pieces, 625 minutes
by the design's count, both of a pair counted (`design/torso/chest/parts/whole.csv`). Steps as in `design/torso/chest/direction.md`, "How it goes together":

| | What, in order | Pages | Pieces |
| --- | --- | --- | --- |
| B | Skeleton: rib covers to spine covers (slice 5) | 5 | 72 |
| B | Neck box on the bench, then onto the skeleton (slices 6 and 7) | 17 | 92 |
| C | Core dock and its power: neck cables with the skeleton down, the dock itself with it up | 38 | 333 |
| D | Core frame round the core's door, without its corner covers | 22 | 210 |
| 1, 2 | Down again; both shoulders: hub motors, turning joints, sockets | 137 | 652 |
| 3 | Back plates | 14 | 92 |
| 4 | Cockpit: wheels 12, floor 14, cage 15, seat 36, sticks 50, pedals 19, door 30. Seat and pedals are being built on `swarm/SE1` | 176 | 1,009 |
| 5, 6 | Ride the cockpit in, plug it in, close the door; screens | 54 | 413 |
| 7 to 11 | Front ties 3, chest front 28, both intakes 56, hatch 29, top 18, and the intakes into the front 2 | 136 | 825 |
| 12, 13 | Up; try intakes and hatch; belly, under-chest panel and side covers | 30 | 242 |
| **14 to 16** | **Fly it to the waist, four waist bolts, two service plugs, corner covers, pull the belly down** | 5 | 0 |

- **Today it is the other way round:** the stage "Chest delivery" (`chest`, the pelvis's pages 26 to 29) hangs the finished block on the waist, and `chest_base`
  comes after it. Steps 14 and 15 take that flight over when the chest is complete: then `chest` moves behind the last chest stage, and the block, its stand and
  its trip go. The crane's landing, the four bolts and the two plugs stay as they are.
- **What waits for `chest` today** moves with it: `core_shell`, `core_coils`, `core`, then the boosters, backpack, arms, pauldrons, head and face.
- **Equipment first:** `design/torso/chest/parts/README.md`, "Equipment without a model", lists what the design had no model for (check it against `models/rigs`
  first). The chest's socket stand is another one than the hip's socket stands in the game. Steps 15 and 16 also need the second line of front ropes.

## The next slices: where things go
- Design: `design/torso/chest/parts/skeleton.md`, order in `chest-parts.json` `order`.
- Pages into `PAGES`, a row into `STAGES` (title, last page, milestone), loads into `CRANES` and `POINTS` of `tools/chest_frame.py`, hoist loads into
  `floor_hoist()` of `author_workshop_blockout.py`. Then `author_chest_build.py`, `author_workshop_blockout.py`, `review_rules.py`,
  `tests/test_chest_parts.py`. The pass-over's `true` goes on to the newest stage (`build_stages.gd`), the cases into `test_inventory.py` and `run_review.py`.
- **Magnets**, in the piece's own frame, checked on the final models: CH-241 (0, .047, .305) (0, .047, -.335); CH-244 (0, .005, .296) (0, .005, -.304);
  CH-261 (0, .365, 0); CH-354 (0, .005, .505) (0, .012, -.585); CH-355 (0, .014, +-.330). Eyes for the hoist: `design/torso/chest/parts/eyes.csv`.

What cost time in slice 2: the manual asks every machine for its `manual_state()` on every check, so nothing that plans a trip may run in there or in a `controls()` row (`clear_beam()` called `route()`: 2.8 ms a check, and every long walk ran into its time limit); a rider's platform has to clear the floor and the pit's kerb (`beside`, `deck_y`); two loads on one trolley deck need the hoist's room on either side of the stair's posts (W of the lift, x -11.94, z 8.90 and 10.66); an aim point inside a pin is hidden, its outer end isn't (`AIMS`).

## Slice 5, Covers and posts: how it is made
- Recipe: `tools/chest_frame.py`, as slice 4. Pads are split by height (`LEVELS`): what the hoist brings has a page of its own.
- **Wound by hand after the crane:** a slot with `wind` {rise, turns, at, radius} is set down `rise` over its place and screwed home by `scripts/thread_wind.gd`
  (equipment `thread_wind`, the union nuts' shared motion). What goes on after it waits on `wound:OWNER.SLOT`. `chest_frame.WOUND` lists the kinds; the ring
  nut of the neck (slice 6) can use it.
- **The posts lie on chest rack A** behind the band floors (`POSTS_AT` in `chest_racks.py`), each hanging by its shoulder between two bearers.
- **The column plates** (CH-272, 45 kg) go on by hand (`BY_HAND` in `author_chest_parts.py`): before the column the trolley's floor has the seat's runner on it,
  70 mm high, and from behind the front plate would have slid through the column.
- **The upper pads** (CH-236) lie in the bay at the far end of aisle 6 where the posts were: too heavy for a drawer, and the trolley needs the room before it.
- **A part on the floor hoist's hook goes to its place first**; pocket parts of the same row stay dark until then (`manual_placement_guidance.gd`).
- Tests: `chest_posts_`, `chest_rear_posts_`, `chest_pads_hoist_`, `chest_covers_trolley_`, `chest_covers_hand_`, `chest_lids_hand_input_test`, `cue_chest_covers_1` and `_2`.
- Every case of the chest stays under 120 s here and under 180 s on GitHub: a stage's hand test and its cue walk are split by pages (`--walk=stage:first:last`).

## Slice 6, Neck box: how it is made
- Recipe: `tools/chest_neck.py`, three builds. `chest_gear`: the workshop's own four trestles and four shoes (`WG-11`, `WG-10`, drawn from the rig kit:
  a source with `kit` instead of `model`). They wait behind chest rack B1 (`GEAR` in `chest_racks.py`, a rack without a frame), the player carries them to
  place Q, and they stay. `chest_nest`: webs, carrier, top plate, flange, spoke, ring nut, in the shoes on the west pair at (-8.2, 19.6). `chest_neck`: bottom
  plate, nest and end plates on the east pair at (-5.5, 19.6).
- **Two pairs, not one.** In `neck.md` the nest hangs from the crane while the shoes come off and the bottom plate goes under it. The game has no such pause, so
  the nest flies from one pair to the other. The ring nut goes on before that, as in the design: over the bottom plate its underside is 75 mm up a 0.4 m hole,
  and a crouched player (eye 0.93, plate at 1.0) can't see it.
- **Place Q is free only after the legs:** both legs' knee forks and upper-leg beams wait there for the crane, so the trestles say "Finish the legs first" until
  those four are fitted.
- **The trestles' place ends where the crane's platform comes down for the booster:** with its zones it reaches x -4.88, at the first axle's pickup and the second one's landing
  on the engine cart. The box stood 1.2 m further east at first, and the second axle could not be landed while it was there (`axle_ride_test`).
- `scripts/chest_trestles.gd` keeps each build in its place and answers the crane; the floor hoist gets their bodies from its `hardware`.
- **A turned part that can't be taken hold of from here** leads the player instead of glowing (`_come_to` in `manual_control_guidance.gd`, for every control that is a
  place on the work): off the crane's platform onto the floor it is turned from, round to where it shows, or, where crouching is enough, marked from below.
- **A lit control answers wherever the player stands:** hidden from here, the one with the arrow says "Crouch", "Stand up" or "Can't see from here"
  (`_marked_on_work` in `targeting.gd`; `seen_from` where the side it is held by moves with the eye). The crane, sent too early, names what can be done now
  (`why_not` in `service_crane.gd`; it follows the whole build back, so only for an answer that is shown).
- **What the first full run found:** the shoes stand against the last trestle (one island); the neck's trips are judged on their own stage, since the legs'
  beams stand on place Q until then (`crane_neck_controls_test`, `NECK` in `crane_ride_clearance_test`); the hoist's hook goes down 5 mm further, so that the
  bottom plate reaches the floor; the walk through the whole manual is six cases now (`manual_order_4_` to `_6_test` a twelfth each), and gets to its own pages
  straight through (`through` in `manual_order_test.gd`).
- **The crane's coarse shapes are only a first look:** what they touch and the real solids don't is no obstacle (`_sweep` in `service_crane.gd`). The nest is a cage
  over the cross webs' lugs and could not land before that. Case: a ring over a post, in `equipment_motion_test`.
- **Wound from below:** `rise` below zero. `thread_wind.gd` then turns the other way, and takes hold wherever round the nut the player sees it.
- `_pass_base_over` still ends the newest chest stage, now this one. The neck stays on its trestles after it.
- **The order after this slice changed in the design** (`neck.md`, coordinator's yes): the neck's foot goes onto the chest first, the finished neck comes down over
  its lugs last, held by the crane until all four pins are in. Hung on the neck from below, the foot's lugs would have to pass the plate.
- Tests: `chest_neck_crane_`, `chest_neck_carrier_`, `chest_neck_hoist_`, `chest_neck_hand_`, `chest_nest_hand_`, `chest_cross_webs_hoist_`, `chest_neck_trolley_`, `chest_ring_nut_input_test`, `cue_chest_neck_1` and `_2`.

## Slice 7a, Neck walls: how it is made
- Same recipe, stage `chest_neck_walls`: cable tray, both side plates (floor hoist, held on the hook until four screws are in), underside cover (turned shut
  from below, `wind` with `rise` .001), spoke's key and bush, window. The box stays on the east trestles.
- `STOOD` in `chest_neck.py`: the hoist brings the west plate from the south-west, since the empty pair stands straight out from it.
- **Led round to the way in** (`come_round` in `floor_hoist.gd`, for everything the hoist brings in level): while the player pushes it from another side, the
  arrow stands on the floor where the pusher has to be. Where the place names its own side (`stood`), from 8 degrees off, else from 35. "Turn" lines the part
  up with the hoist as it stands, once it is turned for the right side; before, it could go on in a circle.
- **Turned, not screwed:** `verb` in a slot's `wind` and the command `shut` give the cover "Turn" and "Turn the cover".
- A supplied wound part is left undone in the cue walk now (`placed` in `manual_walk.gd`), so the walk looks at its cue.
- `LATE` and the asserts in `chest_neck.py` hold that the pages name exactly the design's pieces and each screw belongs to its own part.
- **The turn shows by two painted marks** (`MK1-handoff.md`): one on the cover, one on the bottom plate, in line when shut. The cover's lugs stand left and right then,
  across the plate's slots at front and rear.
- Tests: `chest_walls_hoist_`, `chest_second_wall_hoist_`, `chest_wall_aside_hoist_`, `chest_neck_cover_`, `chest_walls_hand_`, `chest_window_hand_input_test`,
  `cue_chest_neck_walls_1`.

## Slice 7b, Neck on: how it is made
- Stage `chest_neck_on`, 4 pages. `chest_foot`: CH-361 off the parts trolley onto the empty west pair, upside down, so its key goes in from above. Then two
  flights onto `chest_base`: "Foot on" and "Neck on", and the earth strap over the joint.
- **The foot turns over in its straps.** `scripts/foot_sling.gd` (a `beam_sling.gd`) draws them through the pin holes of its lugs; the route's `lift_through` 2
  lets the load turn between its first two points while Space is held. Nothing new for the player to work.
- **The crane holds on until it is fastened:** a route with `seat_holds` false waits for the milestone in `secured`: the foot for its four M24 with washers
  ("Fasten the neck foot"), the neck for its four pins ("Fasten the neck box"). Parts are fetched meanwhile, the teleporter brings the player back up.
- **Reach, measured on the lowered chest (REACH 2.35):** the M24 from the crane's platform (its deck lies over the floor behind the chest, so from below only at its west end); pins and their screws
  from the floor at each side (1.1 out, the rear ones .2); the strap 0.65. No new platform.
- `_pass_base_over` ends this stage now. The next one is the core dock (table above).
- Tests: `chest_foot_crane_`, `chest_neck_on_crane_`, `chest_foot_hand_input_test`, `cue_chest_neck_on_1`.
