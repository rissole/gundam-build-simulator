# Workshop: current state

Updated 2026-12-23. Read this before continuing workshop development. Keep it short:
current state, active rules and open decisions. Record player findings in the
[playtest checklist](robot-workshop-playtest-checklist.md) (its "Open now" index lists what is unresolved). When a
piece of work finishes, move its narrative and evidence into [history/](history/) and
leave a one-line summary here. Earlier versions of this file, with the full dated
narratives: [2026-12-18](history/workshop-state-20261218.md),
[2026-10-25](history/workshop-state-20261025.md) (last before consolidation) and
[2026-10-24](history/workshop-state-20261024.md).

## Where things stand

**Playtest 2026-12-19:** the user played the Next 1 list and said "all of 1 feels good". That covers the orientation room, manual drawings, cue system, destination marker, text cuts, parts hall and workbenches, and the stage picker. The crane hook ride "feels good". Treat these as **accepted** overall; their per-item checklist boxes were not ticked one by one. The stage picker covers playtest checkpoints, so that deferred item is closed. Hook-ride rollout beyond the hip is unblocked.

Status: **accepted** = the user said so; **checked** = routine suites only; **awaiting** =
player response pending. Newest first; full narratives in the
[2026-12-18 archive](history/workshop-state-20261218.md).

- **Faster branch reviews, tier 1 (2026-12-23):** reviewers run `python3 game/workshop/tools/run_review.py` (data and player-text rules in about a second, the routine cases the diff touches, the geometry review per affected stage once `geometry_review.py` lands, and a list of targeted real-input checks), then judge look, wording and intent; no whole-stage play-throughs, and the lead runs `stage_sequence_test` once per merge batch ([review process](review-process.md)). The text rules flagged 325 existing strings, listed by owner and awaiting the user's rewording decisions ([checklist](robot-workshop-playtest-checklist.md#wording-backlog-from-the-text-rules--2026-12-23)). Checked.
- **Foot hand controls (rig redesign, 2026-12-23):** the foot jig's 8-key panel and the foot rig's NEXT / BACK / STOP / SOLE keys are gone: five handles on the foot cradle (Foot roll, Core prop, Toe carriage wheel, Toe clamp, Rear clamps) and three console levers (Foot rig lift / drive / turn), each one mechanism, each with one lamp, each glowing when cued. No "jig" in player text (sign FOOT CRADLE). B2 (crane pallet #1 straight off the Foot clamp) wasn't feasible as approved (the pallet stands on end in the clamp; the crane lifts only flat loads): the user chose to keep T06. Checked: routine suite, generator checks, zone check; **awaiting playtest** and approval of 4 new refusal strings ([checklist](robot-workshop-playtest-checklist.md#tactile-controls-pilot-foot-jig--2026-12-23)).
- **F01 placement and named errors (2026-12-23):** a held part reaches any green ghost a person could reach: straight from the hand, or drawn back, lifted over and lowered in (`SolidHandling.approach_contact`); F01 had refused the rail from most stands. Refusals name the carried part and what it hits (`scripts/player_names.gd`), never "it"; the foot rails lost their positive-X/negative-X names and `test_player_text_axes` guards player text. Checked; new strings **await the user's approval** ([checklist](robot-workshop-playtest-checklist.md#f01-rail-refused-at-its-seat-errors-name-things--2026-12-23)).
- **Platform kit (2026-12-23, rig redesign 2B):** one builder (`scripts/platform_kit.gd`) draws the hip galleries and the leg rig walkways from layout data: decks on posts or on telescopic rams, rails on both sides, and stairs of open treads over hidden ramps (the leg stairs stay 41°, decision B14). Two drop bars close a leg walkway's stair head whenever the walkway is off LOW. The lift call boxes sit on the guide mast or on a post, and the car panels reach the floor (C3). The hip galleries are put away once the hip is on the gantry, because seven later core, backpack and head crane trips end where they stand. New routine tests: `platform_kit_test` walks up and down every stair with real input, and `rig_support_chain_test` counts floating rig pieces (67 → 29 with the foot pilot; the count only goes down). No strings or save changes. Checked; **awaiting playtest** ([checklist](robot-workshop-playtest-checklist.md#platform-kit-galleries-walkways-and-lifts--2026-12-23)).
- **Rig hardware kit, models only (2026-12-23, checked, not in the game):** `models/rig-kit/build.py` builds 25 GLBs in the B13 palette: the five hand controls (grab handle with lock pin and brace slide, jog lever for a post and for a console, two gated selectors, hand wheel, push and hold-down toggle clamps), the post and console, the shared fittings (cylinder, clevis, lead screw, slewing ring, rail carriage, valve block, status lamp) and the platform fittings. `check.py` finds nothing loose in any of them. Mount points, pivots and hand points are in [NOTES](../../models/rig-kit/NOTES.md). Reviewed; the review's fixes are in.
- **Rig and platform redesign (decided 2026-12-23):** every rig control becomes a hand control (hold E and move it), and every rig piece is carried to the floor in one palette. The user went with the recommendations except: no stair tower (the gantry panels keep a button, restyled as an industrial mushroom button with a state display); no "jig" in player text (Foot cradle, Foot roll); no cylinder jig (sub-components, including the hip cylinders, are built on the workbench); every stair is visual treads over an invisible ramp. Being built ([decisions](rig-redesign/README.md#decisions-2026-12-23), [checklist](robot-workshop-playtest-checklist.md#rig-redesign-decisions--2026-12-23)).
- **Gantry mushroom stations (2026-12-23):** the LOWER and UPPER GANTRY panels are one rail-mounted station each: a mushroom button that toggles Open/Close, a lamp ring (green rest, dark moving, red only while a trip is held) and a mimic display whose leaves lie across when closed and stand raised when open (user, rig redesign C2). The OPEN/CLOSE key faces are cut (approved); prompts unchanged. Checked; awaiting play ([checklist](robot-workshop-playtest-checklist.md#gantry-mushroom-stations--2026-12-23), [model](../../models/gantry-button/README.md)).
- **Hip gallery stairs (2026-12-23):** the right gallery had no stair (deck 1.2 m, a jump lands at about 1.1 m) and the left stair was solid box steps the player had to hop. Both now have a blockout stair: a hidden 30° ramp under visual treads; the right one mirrors the left. No demo page strictly needed the right deck, but the right-hand bolts of HF-04, HF-16, HW-01, HW-03 and HA-04 were otherwise reachable only from the mobile platform. `hip_reach_audit_test` now counts a deck only after walking up its stair, and checks the waist lock pins. Checked; the right stair has the user's yes (2026-12-23); **awaiting playtest** ([checklist](robot-workshop-playtest-checklist.md#hip-gallery-stairs--2026-12-23)).
- **Crane magnets engage, carry step (2026-12-22):** the pickup snap seats the spreader with the magnets off; the blue magnet switch reads **Magnets · Engage** and clamps them (clang), and Space is refused with "Engage the magnets first." until then. Every ride page now reads call → ride onto the load → **Engage the magnets** → (upper gantry) → **Carry the load into position** → hold C → release. Checked: routine suite; **awaiting playtest** ([checklist](robot-workshop-playtest-checklist.md#crane-magnets-engage-and-carry-step--2026-12-22)).
- **Cone points at the part's bin (2026-12-22):** player finding: the cone didn't show when a part had to come off a shelf. With nothing the fitting objective takes in hand or pocket, the cone points at the nearest stocked bin, drawer or shelf (or a loose part, or a loose or stand-held build) holding a part the recipe would take now, and the source glows; empty bins never; once the part is in hand or any pocket, the cue moves to its destinations. No new strings, no save change. Checked: routine suite incl. the new `manual_pickup_cue_test` (foot, hip and leg pickups by desktop input); **awaiting playtest**, with an open question on the bin glow ([checklist](robot-workshop-playtest-checklist.md#cone-points-at-the-parts-bin--2026-12-22)).
- **Ankle braces resized for FA-02 (2026-12-22):** user-approved resize, same mechanism. Shoes and fore-aft bars out 65 mm onto the FA-02 rail faces, shorter and ahead of the heel cover; lock link out 89 mm (9 mm outside the shells); crossarms lengthened; handle out with the link; parked stop up 30 mm. Stowed and engaged they clear every foot mesh (≥ 4.9 mm), asserted in `leg_aim_visibility_test` (both legs) with the handle aims. Open: the slide between the stops still passes through the armour; fixing it is a mechanism change awaiting a yes. Checked; **awaiting playtest** ([checklist](robot-workshop-playtest-checklist.md#ankle-braces-resized-for-the-fa-02-foot--2026-12-22)).
- **Crane ride clearance, foot to hip (2026-12-22):** the foot, leg and hip crane trips are judged in their own stages by routine tests (`crane_ride_clearance_test`, new `crane_ride_hip_frame_test`, `crane_ride_hip_waist_test`, `crane_ride_legs_test`, `crane_ride_right_leg_test`): C01 and every trip whose platform moved (both sockets, the bearing, yoke and cradle, both shins, the left fork) are ridden end to end; the spars, the right fork, the right foot and the empty pallet are checked at their ends; the hip delivery stays `crane_ride_test`'s. Ride data only, no equipment moved: the waist bearing, yoke and cradle hang the platform 2.6 m behind the load (3.3 put it over the socket stands; the bearing's descent stalled); the sockets hang it 2.15 m in front, turned 10° in, boarding at the console spot (behind, it hung over the stored head parts); the left fork takes the right fork's place between the walkway leaves; both shins hang it 5.15 m out at 33.5° from +x toward +z, seated outside the right walkway (they sat on the walkways). The platform now follows route() as the parked crane moves on (a stage run had closed the upper gantry on a stale offset). The forefoot rail rests on the kit table (0.86 → 0.921 m). No new strings, no save-shape change. Checked: routine suite, `stage_sequence_test`, every generator `--check`; **awaiting playtest** ([checklist](robot-workshop-playtest-checklist.md#crane-ride-clearance-foot-legs-and-hip--2026-12-22)).
- **Foot on FA-02, Phase 5: the 08b mounts and stops (2026-12-23):** the accepted 08b models of clevises C, E and F and the six stops replace their placeholders (the 08b hardware came in Phase 2). Only the leg-owned flange washers and bolts (W-36`__021–024`, H-36090`__001–004`) are still placeholders, a separate Opus job; 1 clash is left (H-36090`__003` in FA-201; 45 before). Part numbers, kit slots, homes and the layout are unchanged; the nine drawer images show the models. H06's stops no longer wait for the lever clevis (FA-220-F has no lever; the design step now follows the axle only) and its goal "Bolt both forefoot stops to FA-102." awaits approval. K07 and K08 draw their bolts going up from below under the faint ring, H06 from inboard with FA-102 faint, and D03 and D06 have a view per eye ("Base/Rod • pin and keeper", reused titles awaiting approval), each pin set backed out toward its head inside its faint clevis, so clevis C's reversed pin shows going in from below. The identity test is now the pending-id contract (`fa02_identity_map.py --check`; the FA-01 rebuild is `--audit`). No save change. Checked: routine suite (`workshop_surfaces_test` misses only its 5 s timing under load, as main's assets do), `stage_sequence_test`; drawings rendered at game size and inspected by the agent, not the user; **awaiting playtest** ([plan](fa02-identity-switch-plan.md) §9, [checklist](robot-workshop-playtest-checklist.md#foot-on-fa-02-phase-5-the-08b-mounts-and-stops--2026-12-23)).
- **Foot on FA-02, Phase 3: right-foot shells (2026-12-22):** the prepared right foot wears the FA-02 toe cap, upper plate, heel cover, ankle guards and 20 captive collars, mirrored as context (user: "mirror the shells"; no -R numbers, no new strings). The shells collide through their mirrored bounds boxes, the collars don't; same finish as the left and faces outward (`workshop_smoke_test`). No right-leg aim is buried (washers 0.43–0.62, bolts 0.53–0.66, plug 0.43 of viewpoints); pallet lugs, spreader, foot rig, foot clamp and the docked gantry stay 0.10 m or more clear, as on the left. Found, pre-existing on both feet: the engaged ankle braces sit inside the rear rails, FA-101, the cradle and the shells; the user approved a resize (2026-12-22), now built (entry above). +26k triangles on the right foot; no save change. Checked: routine suite, `stage_sequence_test`; **awaiting playtest** ([plan](fa02-identity-switch-plan.md) §9, [checklist](robot-workshop-playtest-checklist.md#foot-on-fa-02-phase-3-right-foot-shells--2026-12-22)).
- **Foot on FA-02, Phase 2: the 08a ankle core (2026-12-22):** the accepted 08a models (ring, adapter, clevises A, B and D, pins, bushings, washers, caps, keepers and their bolts; 57 ids) replace their placeholders; with the 08b simple parts (pins, keepers, fasteners) synced too, 17 placeholders remain (clevises C, E, F, the six stops, the leg-owned flange hardware) and 45 clashes, each with one of them. D01's clevis A hangs under the cradle pad and its bolts go up from below (aims and drawing). Clevis B is pinned to the pitch actuator's rod eye on a new bench page and bolted to the ring at D02; K08 keeps the roll clevis C. The core prop became a plate with five posts that rises between the FA-02 cradle's cross beams (pin line 1.268 → 1.49 m), FA-103-L got fitted collision boxes so the K03 bushings can be aimed at, and a clevis and pin bore check returns. Review fix: the adapter got fitted boxes and the prepared right foot's mirrored parts now use the left parts' authored collision, so the right leg's ankle washers and plug are no longer buried; the new routine `leg_aim_visibility_test` and `leg_aim_visibility_right_test` cover the left and right legs. Ring and adapter frames and the leg dock are unchanged; their kit-table homes now rest on the table (ring 0.86 → 0.958 m, adapter 1.12 → 1.13 m, and the adapter 0.15 m along it, clear of C01's empty spreader bar); old saves are discarded. Its six strings were approved by the user (2026-12-22). Checked: routine suite, `stage_sequence_test`; **awaiting playtest** ([plan](fa02-identity-switch-plan.md) §9, [checklist](robot-workshop-playtest-checklist.md#foot-on-fa-02-phase-2-the-08a-ankle-core--2026-12-22)).
- **Foot Bay tidy, FA-02 Phase 4 (2026-12-22):** option A. The Foot Bay's floor pad, corner marks, roof light and FOOT sign moved from x −11.5…−3.5, z 5…16 to the jig (x 8.85…24.95, z 1.15…7.7; the sign faces the walk in from the west). The ankle cradle rack moved from (−7.03, 7.3) to (9.55, 2.2), west of the kit table, so C01 is a 7.2 m carry. The FOOT RIG panel moved off the kit table to just past its end (z 5.3 → 6.255; the review moved it from 6.7, where it left a slot narrower than the player and sent the walk to the tailstock's Foot clamp through the LIMB sign), and the ring, forefoot and adapter start on the table again (the adapter had fallen to the floor since Revision 3.2). Workbenches 1–2, storage and the right-foot staging stay. The route check found C01 un-ridable (pre-existing: deck under the floor, spreader on the post tops); fixed with the beam 0.50 m over the pads and deck_y −1.40, and `crane_ride_clearance_test` now rides it. The review found the right foot and empty pallet rides hanging the platform in the foot kit racks (pre-existing; the pallet's pickup stalled): the middle kit rows now stand back to back, widening both kit aisles to 2.5 m, and both rides land the platform in the first aisle. Dead pad code is gone. No new strings; the two right-leg goals that named the Foot Bay wrongly were reworded with the user's approval (2026-12-22): "from its store" and "beside the right foot". Checked: routine suite, `stage_sequence_test`, control sight/standing and walk probes, the pallet and right-foot rides once each in their stage; **awaiting playtest** ([checklist](robot-workshop-playtest-checklist.md#foot-bay-tidy-fa-02-phase-4--2026-12-22)).
- **Foot switched to FA-02 identities, Phase 1 (2026-12-22):** the game's foot sources are the FA-02 model GLBs in their part frames (`assets/foot-fa02/`, `sources.json`); 126 parts not modelled yet are FA-01 placeholders (51 expected clashes until 08a/08b). Pitch pages carry the 40 approved part-number strings. The jig jaws, clamp beams, STOW stop, sole end stops and C01 crane points moved to fit FA-02; the forefoot rails, hinge beam and toe crossmember have fitted collision boxes (review: their coarse boxes buried F10/F14/F15), checked by the new routine `foot_aim_visibility_test`. Homes, the C01 receiver and the leg's foot dock are unchanged (pinned within 5 mm). The foot left the visual-model registry, `foot-fa01.glb` and the FA-01 pitch review/merge tools are gone, and old saves are discarded. No new player strings. Checked: routine suite, `stage_sequence_test`, `leg_rig_input_right_test`; **awaiting playtest** ([plan](fa02-identity-switch-plan.md), [checklist](robot-workshop-playtest-checklist.md#foot-on-fa-02-identities-phase-1--2026-12-22)).
- **Leg rig pass 2: step cuts (2026-12-22):** the foot rig's Next runs to the seat and Back to dispatch in one tap (STOP halts either); at the clamp page (T05) Back withdraws and goes home; T06 is one Next and one Back; the seat page shows "Hip clamp: open it" only while the clamp is closed; the right foot's crane refusal names the leg rig's real next step. Those pages over both legs: 30 → 16 presses. Machines and layout unchanged, no save-shape change; one new refusal awaits approval. Proposals for the user, not built: GRAB folded into NEXT LEG (kept separate under the one-control rule), the walkway stow before TO BAY, a T06 redesign, the rear-work roll. Checked: routine suite, `stage_sequence_test` and `leg_rig_input_right_test`; **awaiting playtest** ([checklist](robot-workshop-playtest-checklist.md#leg-rig-pass-2--step-cuts--2026-12-22)).
- **Pitch actuator on the FA-02 eye (2026-12-22):** superseded the same day by the FA-02 identity switch (above): the pose overlay below is gone. The game's FA-01 pitch sources took the accepted FA-02 model's poses (`source_poses` in `pitch-workshop.json`, from `author_pitch_actuator.py`): base eye (−540, 850, 540), rod 4.38 mm in, BP08 key screws heads-out, the 07c socket/sensor re-clock. All 91 node origins agree with the model within 0.001 mm. By whole-mesh box, 84 are within 5 mm (routine check in `visual_models_test`). Seven sit apart because FA-02 re-made their meshes: the FA-528 sensors by 78–130 mm (captive wiring), the FA-521 key by 20 mm and FA-516–519 by 5–9 mm. The FA-524 collar halves had been drawn crossed since the pitch was first mapped; they now map crosswise, because the model numbers them the other way round. The cradle-end eye stack moves with the eye; the FA-01 clevis can't hang from the FA-02 pad. FA-220-E stays (raising it to the Z440 boss lifts its eye off the forefoot pin). Roll and forefoot models stay deferred (the game's parts aren't where 06b puts them); the switch of the whole foot to FA-02 is scoped in [fa02-game-foot-scope.md](fa02-game-foot-scope.md) (decisions needed there). Frame GLB gains the ring/adapter motion groups. No save-shape change. Checked: routine pitch/foot/visual cases and `stage_sequence_test`; **awaiting playtest** ([checklist](robot-workshop-playtest-checklist.md#pitch-actuator-on-the-fa-02-eye--2026-12-22)).
- **Leg rig made playable, pass 1 (2026-12-22):** player finding: the tailstock couldn't be moved back and "players don't know what a tailstock is"; the holder stays. The tailstock and headstock grips are now E taps named "Foot clamp" and "Hip clamp" (each tap runs the one stroke its state allows; refusals on the prompt); galleries read "Walkway"; the table stick and walkway levers follow the aim along their gate from any stand. New routine `leg_rig_input_test` works every rig control through desktop input. The renamed strings were approved by the user (2026-12-22), and so were the renames of earlier approved names: the bogie is the "Leg cart" (LEG CART sign) and the transfer table lever the "Table lever". The LEG CLAMPS switch stays where it is, to be judged in playtest. Step-cut candidates for pass 2 are listed ([checklist](robot-workshop-playtest-checklist.md#leg-rig-made-playable-pass-1--2026-12-22)). **Awaiting playtest.**
- **Hip armour on the PV-01 layout (2026-12-22):** the hip build's armour sits at the accepted models' positions, so all hip armour maps part by part (front 41, rear 85 instances); PV-521 side skirts and PV-510 outer plates are new game parts on the dock pages (HL/HR-19/20); the front guards are visual-only until a `hip_guards` stage exists; the hip frame stays the older blockout, with coarse visual lugs and skirt stand-offs. Old saves are discarded (the pelvis gained 20 slots and the stock 20 identities). New player strings approved by the user (2026-12-22). This branch also registers the re-exported FA-02 foot GLBs: 07b in `foot-frame-left` (maps), and the actuator GLB with 06b's roll/forefoot actuators present but deferred (unmapped until 06b's fixes land). Checked: routine suite, hip reach audit, stage sequence, pelvis delivery, gantry grip; **awaiting playtest** ([checklist](robot-workshop-playtest-checklist.md#hip-armour-on-the-pv-01-layout--2026-12-22)).
- **Look-demo models: hip frame and right side (2026-12-22):** the accepted hip frame GLB is registered (crossbeam, braces, baseplate, outriggers, keel housing, both socket housings, catches, service blocks; pedestal, liners and manifold keep the blockout because their true-size models don't fit the hip-kit shelves, and most frame fasteners because the game's holes differ). `R-` parts show their left model mirrored (reflection baked into the vertices, as for the blockouts): right pitch actuator, prepared right foot frame and heel parts, right knee and pins; the right leg gets the left leg's visual-only armour mirrored. The prepared right foot's FA-300 plate was drawn twice, once 1.06 m off by the context loop (which ignores the right foot's frame offset): fixed, the loop skips sources the body already shows and builds context collision from the blockout; the plate now mirrors. Checked: `visual_models_test`, `test_visual_model_rules`, `parts_hall_test`, the context and foot-rig cases, booted pose probes; **awaiting playtest** ([checklist](robot-workshop-playtest-checklist.md#look-demo-models-hip-frame-and-right-side--2026-12-22)).
- **Look-demo models in the game (2026-12-21):** the accepted foot, knee, leg armour and hip GLBs are registered ([visual models](../../game/workshop/assets/robot-look/README.md), `tools/author_visual_models.py`). Same-part items show their real mesh (pitch actuator 91, FA-02 frame 19 and shells 25, PV-200 cartridge with LOD1 in the pelvis, six pins, six hip armour parts, 14 knee parts); leg armour and new knee parts are visual-only on the docked left leg. Unmapped parts keep the blockout, listed with reasons (FA-01 layout, pre-PV-01 hip layout, renamed LG-110-L). Split GLB pieces now map. Checked: routine suite; **awaiting playtest** ([checklist](robot-workshop-playtest-checklist.md#look-demo-models-in-the-game--2026-12-21)).
- **Gantry hip grip (2026-12-21):** the gantry holds the hip by the PV-100 horns (3.60 m) at the rear outer corners: per side an arm, bearing head and nose with dowel, two posts with pin-locked hooks and two handle levers under the arm, worked from the closed 8.4 m rear leaves ([Part 2](leg-holder-and-gantry-grip.md#part-2-the-gantry-grip-at-the-rear-outer-corners-p2)). One handle stroke: pin out, lift, swing 90° rearward, pin into a keeper; obstructions pause and Resume finishes. Per side the back hook works only behind its closed front hook, and one hook moves at a time (review fixes, 2026-12-21; refusal text approved 2026-12-22, saying front/back, never fore/aft). The hip rides in 1.30 m above its seat and descends vertically. The old arms and rear-skirt jaws are gone. No save fields added (pin and swing are phases of one stroke). Checked: routine suite (new `gantry_grip_test`; clearance P2 resolved) and author checks with a housing-crown audit. Coarse boxes; no HL-* frame-up docking pages yet. **Awaiting playtest** ([checklist](robot-workshop-playtest-checklist.md#gantry-hip-grip--2026-12-21)).
- **Leg holder Revisions 3.1 and 3.2, leg side (2026-12-21):** the leg rig is the one-sided outboard holder: a strongback per hand whose noses reach the structure through the outer pad windows; the bare-leg turnover on the headstock and tailstock portal (lying axis 2.35, roll axis 3.6); galleries STOW/LOW/HIGH with stairs; a tower per lane stands the leg up and lifts it into the hip; one sole pallet hands the foot to the tailstock (foot T05), comes back to the foot rig after the left leg docks ("Recover the sole pallet", T06) and carries the right foot. Revision 3.2: the foot dispatch (jig, pit, kit table, panels, foot rig source) moved 1.70 m south, the tailstock faceplate is fixed with telescoping arm slides, the arm parking moved to z −7.75 and the arm cassette crosses the portal 7.0 m up. Review fixes: a player on a gallery, stair or the table rides only motions that move it (a roll or fold waits for them), and the strongback-side gallery leaves STOW only with the bogie home. The old masts, side yokes, bolster, crossbars and transverse table are gone. Saves: rail shape 4 and foot rig version 4 (old saves discarded). Checked: routine suite, `stage_sequence_test` and `equipment_clearance_test` (ratchet empty). **Awaiting playtest** ([checklist](robot-workshop-playtest-checklist.md#leg-holder-revision-31-leg-side--2026-12-21)). Deviations and open items listed there. **Revision 3.3 (2026-12-21):** the right foot waits on lifting pallet #2 on its store's pallet stand and rides the crane by four side lift lugs and a four-leg spreader; after foot T06 a new crane trip, "Empty pallet" (right leg's first page), takes pallet #1 to a rest of four low pads beside the store; pallet places are derived (`sole_pallets.gd`). Old saves discarded (new `sole_pallet` record). **Awaiting playtest** ([checklist](robot-workshop-playtest-checklist.md#leg-holder-revision-33-right-foot-lifting-pallet--2026-12-21)).
- **Frame-up hip, rig side (2026-12-20):** the hip is built from parts on the heavy module rig (stages `hip_frame`, `hip_waist`, `hip_armour`), and its six cylinders on a floor jig (`hip_cylinders_a`/`_b`, after each leg build). It flies to the gantry only once built (`rig_built`). New equipment: `hip_rig` (side galleries, socket turnover stands, keel slide, heavy-part rack, cylinder jig, couplings, captive armour screws), all coarse boxes. The front bridge and rear deck were dropped because the head stores and the backpack need that space. Checked: routine suite and the stage-sequence diagnostic to `complete`. **Awaiting playtest** ([checklist](robot-workshop-playtest-checklist.md#frame-up-hip-build-rig-side--2026-12-20)).
  - **Known, deferred:** the built hip carries ~10× the collision shapes of the old prepared hip, so crane sweeps and stage setup are slower (`crane_ride_test` +77%); a coarse sweep proxy for flying assemblies and a shared staged-save fixture are next.
  - **Storage:** hip kit is a fourth separate area (a ~23 m kit line at the rig, the cylinder jig cart, plus the hall's Hip & legs section); folds into the storage consolidation pass (Next 5).
- **Frame-up foot build (2026-12-20):** the left foot is built from bare rails on the foot jig at dispatch (roll, core prop, toe carriage, sole support), 101 pages in four stages (`foot`, `actuator`, `foot_drives`, `foot_sole`), every bolt and washer one at a time; the cradle is the foot's only crane trip; bench interludes for the pitch, roll and forefoot actuators, junction box and adapter. The Foot Bay turning fixture and heel-pad benches are gone; kit racks stand in the Foot Bay. The finished foot drives to the current leg rig on the sole support. Checked: routine suite incl. `foot_build_content_test` and `foot_rig_test`. **Played 2026-12-21** ([checklist](robot-workshop-playtest-checklist.md#frame-up-foot-build--2026-12-20)):
  - **Bug (fixed 2026-12-22, FA-02 Phase 4):** the old foot rigs and benches were still in the hangar. What stood was the old Foot Bay's dressing and the cradle rack; both moved to the jig. Workbenches 1–2 stay until the storage pass.
  - **Known, deferred:** rolling the complete unarmoured foot drops to ~5 FPS. Expected to be fixed by the model-unification/merge pass; don't optimise ahead of it.
  - **Next (later pass):** the new kit racks are well organised but in a separate area from the existing FA shelves. Parts organisation matters to the user: adding shelves or drawers may mean redesigning, expanding or consolidating existing storage. Fine while prototyping; a storage consolidation pass is owed.
- **Look demo plan (2026-12-20):** user chose a demo of foot → both legs → hip in the gantry, in the approved look with full engineering detail, modelled by Astra in Blender (real models, not generator scripts); finished subassemblies merge for performance. Phase 0 is next: a shared parts kit for approval, an outline-match check against the sheets, then a thigh-armour pilot ([plan](look-demo-plan.md)).
- **Equipment resized for the look-demo parts (2026-12-20):** coarse 0.5 m clearance around the approved-look foot, legs and hip, checked by the routine `equipment_clearance_test`. Changed: leg table axis 2.70 m and turnover axis 3.6 m (leg build design R2, settled), with the holder's rear members behind the calf (interim, until the one-sided holder); FA-02 foot rig; 8.4 m leaves, fingers and rear leaves; heavy module rig panel and jaws. P1–P3 (leg holder inner side, gantry hold through the hip's rear skirts, holder base kinematics) are resolved in design by the [leg holder and gantry grip](leg-holder-and-gantry-grip.md) Revision 3, look changes approved 2026-12-21; not built, and building it discards saves. Fork-bolt reach from the floor drops to 4–6 standing spots; Revision 3 adds rig galleries. Stage-replay diagnostics not run; reach **awaiting playtest** ([audit](equipment-clearance-2026-12-20.md), [checklist](robot-workshop-playtest-checklist.md#equipment-resized-for-the-look-demo-parts--2026-12-20)).
- **Movable crane places (2026-12-20):** crane trips are planned from places, not hand-placed waypoints: lift and approach are offsets from the source and receiver, the carry between is generated ([crane_routes.py](../../game/workshop/tools/crane_routes.py)). Heavy Module Bay, stores, leg racks, arm parking and the transfer lane are each defined once in the blockout author; gantry hold bands follow the front wings; ride boarding, lamps and call paths are relative. 26 of 31 routes regenerate unchanged; the five head-to-fixture trips now land over the fixture, as the spatial study intended. The gantry and robot are not anchored yet. Checked: routine suite; resolved ride data, bands and lane equal the old values; stage setup reaches `complete`; the windowed `crane_ride_journey_test` (user-requested) rode all 31 trips and its 93 rider views match the 2026-12-19 run apart from the glow pulse and the five new head landings. Also fixed: stage setup opened the upper gantry for the crown's fixture trip, so `--stage=complete` stopped there. Head landings **awaiting playtest** ([README](../../game/workshop/README.md#equipment-controls)).
- **Orientation room (2026-12-19):** raised onboarding annex west of the hangar with a balcony and stair, orientation manual, drive-cog build that opens the door, robot manual past it. **Built** (stage `orientation`, where a new workshop starts; later stages supply it); mechanical checks only, not yet played, no sound ([plan](orientation-room-plan.md), [spatial study](orientation-room/spatial-study.md), [checks](robot-workshop-playtest-checklist.md#orientation-room--2026-12-19)).
- **Manual drawings in shelf colours (2026-12-19):** every drawing shows the step's parts in their own materials under neutral white light with a grey reflection sky; the rest is translucent context. Checked, **awaiting playtest** ([checklist](robot-workshop-playtest-checklist.md#playtester-findings--2026-12-19)).
- **One manual cue system (2026-12-19):** control cues, part destinations and ghost targets share one glow shader, one amber and one cone + edge arrow marker; any control can declare the action it performs (`performs`), so every control that does a step is cued. Checked, **awaiting playtest** ([checklist](robot-workshop-playtest-checklist.md#crane-hook-ride-hip-slice--2026-12-19)).
- **Destination marker (2026-12-19):** a constant-size amber cone above the held part's destinations and an off-screen edge arrow, alongside the glow; checked, **awaiting playtest** ([checklist](robot-workshop-playtest-checklist.md#held-part-destination-glow--2026-10-31)).
- **Crane hook ride, every route (2026-12-19):** all 31 crane trips are ridden; the console only calls the platform. Every seat holds its landed load, so the rider releases before fastening. Arms upend over their rig and the shoulder takes the arm on release. The rider drives the core into its dock with held C. The backpack closes on its own hinge drive. The hip slice is **accepted** ("the crane feels good"). The rollout is checked: routine suites, the user-approved `crane_ride_journey_test` (whole build, every trip ridden) and Astra's headless sweeps ([rollout study](crane-hook-ride/rollout-study.md)). **Awaiting playtest** ([checklist](robot-workshop-playtest-checklist.md#crane-hook-ride-every-route--2026-12-19), [brief](handoff/crane-hook-ride/README.md)). Next in the brief: the crane remote (Send).
- **Receiver and layout cleanup (2026-12-19):** core guide, backpack hinge and shoulders take prerequisites and occupancy as data on the shared `CraneReceiver` and `game.zones`, with no pairwise machine checks. Their guided insertion, hinge/strut and weight-transfer mechanisms stay machine code: the staged receiver's seat → retain → release sequence can't express them without a generic motion/condition framework. The single-task crane copy and top-level `rail` are gone, and the unused `crane.runway` too; checked.
- **Mobile platform model (2026-12-18)** — player approved the [concepts](mobile-platform/README.md). The [Blender assembly](../../models/mobile-platform/README.md) is in game with rolling wheels, a moving basket and a tubular gate. Cart and surface checks passed. In-game appearance awaits player review.
- **Too much text (2026-12-18):** player finding; rule in AGENTS.md ("Player-facing text") with a smoke-test guard. World signs, toasts, the name leak, HUD prompts, the step panel footer, refusals and menus are cut. Errors always show text, and a held machine toasts its reason. Manual goals, bodies and notes are shortened. Checked, **awaiting playtest** ([checklist](robot-workshop-playtest-checklist.md#too-much-text--2026-12-18)).
- **Parts hall and workbenches (2026-12-18):** built:
  - five body-part aisles in build order, a Fasteners end cap and full-size panel racks;
  - two orange fabrication benches (concept B) with four magnetic stands;
  - right-drag the suspended part or left-drag a single control with the camera fixed;
  - pauldron stands moved beside the Arms aisle, and the spawn faces the benches.

  **Awaiting playtest** of bench recognition and rotation after the redesign ([plan](parts-hall-plan.md), [checklist](robot-workshop-playtest-checklist.md#parts-hall-and-workbenches--2026-12-18)).
- **Stage picker (2026-12-18):** on launch without `--stage` and at pause **Reset to stage…**; data in `assets/build-stages.json`. Awaiting ([checklist](robot-workshop-playtest-checklist.md#stage-picker--2026-12-18)).
- **Approved silhouette (2026-11-01):** revised whole-robot silhouette ([proportions](../proportions.md), [mannequin](../../models/silhouette-mannequin/README.md)); the game still builds the earlier envelopes. Revising components and clearances is open design work.
- **Left leg 3D model (2026-11-01):** [LG-01-3D-01](../../models/leg-lg01/README.md) and a [69-step viewer](../legs/viewer/); not in the game; its open questions need the user (Next, 4).
- **Crane streamlining, aim-point audit, backpack strut/pin aim, control cues, pockets saved, held-part glow, manual walk guard (2026-10-31):** checked; pockets, glow and walk guard **accepted**; the rest awaiting. See the checklist's [Open now](robot-workshop-playtest-checklist.md#open-now-as-of-2026-12-18) index; the aim-point audit is the diagnostic `aim_point_audit_test` (~47 s, run after major changes).
- **Recheck sweep (2026-10-31):** left leg, gantry v2, ramp, free drive, docking smoothness and coplanar repair all **accepted**. Crane and rigs still feel "not great" ([sweep](robot-workshop-playtest-checklist.md#recheck-sweep-passed--2026-10-31)).
- **Elevators (2026-10-27/30):** 0.9 s landing calls and jumping on lifts, **accepted** ([archive](history/playtest-checklist-archive-20261218.md#jumping-on-the-elevators--2026-10-30)).
- **Rope swinging (2026-10-30):** **accepted** ("love it"), 1.5 m cap; rope cues awaiting ([swinging](robot-workshop-playtest-checklist.md#rope-swinging--2026-10-30), [cues](robot-workshop-playtest-checklist.md#chest-waist-hardware-and-rope-cues--2026-10-30)).
- **Mobile platform, free driving (2026-10-28):** **accepted** via the sweep ([archive](history/playtest-checklist-archive-20261218.md#free-drive-mobile-platform--2026-10-28)).
- **Interchangeable heel pads, part numbers (2026-10-28):** checked; awaiting ([checklist](robot-workshop-playtest-checklist.md#interchangeable-heel-pads--2026-10-28)).
- **Operated leg rig v2, split gantry controls (2026-10-28):** **accepted**, merged ([notes](robot-workshop-playtest-checklist.md#operated-leg-rig-v2-and-gantry-fronts--ready-to-play-2026-10-28)); foot rig and other machines not converted.
- **Gantry v2 rope access (2026-10-27):** merged; rope checks accepted via the sweep ([archive](history/playtest-checklist-archive-20261218.md#gantry-v2-rope-access--2026-10-27), [implementation](gantry-v2/overhead-access.md)). Backpack hinge access and lowering/departure stay open.
- **Left-leg feedback (2026-10-26):** nine repairs done, recheck accepted via the sweep ([brief](history/left-leg-feedback-20261026.md), [rechecks](history/playtest-checklist-archive-20261218.md#left-leg-completed--2026-10-26)).
- **Performance (2026-10-25/26):** docking lag fix **accepted**; rail-travel lag, gantry hitch ([rail](robot-workshop-playtest-checklist.md#rail-travel-lag--2026-10-26), [hitch](robot-workshop-playtest-checklist.md#gantry-jaw-hitch--2026-10-26)), shadow cascades and targeting culling (~43 FPS, **60 not achieved**) and Retina render scale awaiting.
- **Visual uplift, full gantry detail (2026-10-25):** player reports better looks and speed, gantry "looks great"; no FPS figure ([uplift](robot-workshop-playtest-checklist.md#visual-uplift-spike--2026-10-25), [gantry](robot-workshop-playtest-checklist.md#full-gantry-detail--2026-10-25)). Progress films **accepted** ([README](../../game/workshop/README.md#progress-videos)).
- **Manual redesign (2026-10-25):** whole robot converted; pilot **accepted**; progression defects repaired, re-check awaiting ([plan](manual-plan.md), [checklist](robot-workshop-playtest-checklist.md#manual-redesign-check--2026-10-25)).
- **Workshop save (2026-10-25):** manual Save / Save & quit / window close; position and pockets kept; crane saved stopped; invalid saves deleted, no migrations. Checked by `save_roundtrip_test` and `save_roundtrip_stages_test`; reload feel awaiting ([design](robot-workshop-plan.md#saves-and-checkpoints)).
- **One workshop, one command (2026-10-25):** `./play.command` only, `--stage=<name>` only flag; direct startup; foot-only workshop, trials and old save systems removed; fast routine runner ([testing](../../game/workshop/tests/TESTING.md)).
- **Robot workshop (2026-10-24):** foot build through head and crown; `--stage=complete` is the end. Awaiting the full playtest ([plan](robot-workshop-plan.md), [spatial](final-assembly-plan.md)).
- **Equipment, visuals, guarded motion (2026-10-24/25):** movement-only crane console ([evidence](history/equipment-ui-20261024.md), [check](robot-workshop-playtest-checklist.md#focused-controls-check--2026-10-24)); calmer palette and lighting, brightness **accepted** ([refresh](history/workshop-visual-refresh-20261024.md)); obstructions pause and resume, never refuse ([evidence](history/shared-equipment-motion-20261025.md)); waiting/resuming awaiting.

## Next

The cleanup, FPS and architecture refactors chosen by the 2026-12-18 review are done
(equipment factory table, phased startup, split HUD, shared `CraneParticipant`/`CraneReceiver`,
crane and leg-rig helpers, size-based tessellation, no shadows on small hardware, browser
shader warm-up). Checked only: no FPS has been measured since (last ~43 FPS, Oct 2026);
the user reports frame rate in the next playtest.
Playtests can run from the [web build](../../game/workshop/README.md#web-build), published by
the manual "Deploy web build" action.

1. The user playtests the robot workshop with the [playtest checklist](robot-workshop-playtest-checklist.md), from the foot build
   in the hangar onward; record results there. Start with the "Open now" index.
2. Full playthrough on why the crane and rigs feel "not great"
   ([notes](robot-workshop-playtest-checklist.md#recheck-sweep-passed--2026-10-31)); design goals in
   [final-gantry milestones](robot-workshop-playtest-checklist.md#final-gantry-milestones-and-crane-feel--2026-10-31)
   (robot puts on its own head, core last, a satisfying crane). Crane direction chosen 2026-12-19: [hook ride brief](handoff/crane-hook-ride/README.md). The hip slice is accepted and every route is now ridden; playtest the rollout, then build the crane remote (Send, brief task 6).
3. Answer the left leg model's open questions in
   [OPEN_QUESTIONS.md](../../models/leg-lg01/OPEN_QUESTIONS.md) (11 open, 6 working defaults,
   1 partly resolved), then confirm or overturn the defaults. Also decide its
   [remaining concept mismatches](../../models/leg-lg01/MODELING_NOTES.md#remaining-mismatches-with-the-concept-sheets).
4. [Look demo](look-demo-plan.md): Phase 0 kit, outline check and thigh-armour pilot, then look approval, breakdowns, models and integration for foot, legs and hip.
5. Workshop reorganise (2026-12-22): **merged 2026-12-23** after the user approved the before/after plan, signs and the torso stores' kept home; awaiting playtest ([result](workshop-reorganise-plan.md#reorganise-built), [checklist](robot-workshop-playtest-checklist.md#workshop-reorganise--2026-12-22)). It supersedes the consolidation pass below (option A: one parts hall). Earlier note: workshop storage consolidation pass (user, 2026-12-21): bring the foot kit racks, the FA shelves and any later kit (hip, legs) into one organised parts layout; redesign or expand existing storage rather than adding separate areas. The old Foot Bay dressing already moved to the jig (FA-02 Phase 4); Workbenches 1–2 wait for this pass. Not before the look-demo prototyping settles. Two options from the hip review: **A** grow the parts hall into stage-ordered Foot, Hip and Legs sections and remove the kit lines; **B** one compact parts bay at each rig (≤8 m of shelving at the hip rig) holding all of that module's parts including dock parts, retiring the matching hall columns. Either way each part code lives in one place; remove the empty PV-200 shelf level in the hall's Hip column.
6. Playtest holder Revision 3.3 (built 2026-12-21): the right foot on lifting pallet #2 and the `empty_pallet` crane trip ([checklist](robot-workshop-playtest-checklist.md#leg-holder-revision-33-right-foot-lifting-pallet--2026-12-21)).
7. Generator drift: **fixed 2026-12-22.** `robot-definitions.json` and `robot-content.json` regenerate byte-identically from `author_leg_prototype.py` again (order and `--check` in the [workshop README](../../game/workshop/README.md#data-model-and-project-structure)); every crane page's ride steps come from `author_crane_ride.py`, and the sole pallet is a chain step. The visual-models check and `author_hip_build.py`'s header were brought up to date on 2026-12-22 (07b registered; 06b copied but deferred: its roll and forefoot don't match the game's FA-01 parts).
8. Switch the in-game foot to FA-02 identities (user decisions 2026-12-22): follow the [identity switch plan](fa02-identity-switch-plan.md).
   - Phases 0, 1, 2 (08a arrival, D01 bolts upward), 3 (right-foot shells), 4 (Foot Bay tidy, option A) and 5 (08b arrival) are built and await playtest.
   - Left: the leg-owned flange washers and bolts (W-36, H-36090) stay placeholders until their own Opus modelling job.
9. Crane ride blockers found by `crane_ride_clearance_test` (2026-12-22): the foot, leg and hip ones are fixed and judged in their own stages (see above). Left in the test's KNOWN table, out of scope until the head, arms and backpack are built: the backpack and three head pickups (the hip gallery's east deck), head_crown's landing approach, the head baseplate's seat at the fixture (the hall's PV-111 shelf), and, judged in the foot world only, the arm pickups and two head store-to-fixture pickups (leg galleries, clear once the legs dock). The right shin's pickup is listed there too: the left spar still waits on its rack in that world; `crane_ride_right_leg_test` judges it in its own stage ([checklist](robot-workshop-playtest-checklist.md#foot-bay-tidy-fa-02-phase-4--2026-12-22)).
10. Pick from the deferred items below only after a decision.

## Active rules

- **Mobile platform (user, 2026-10-28):** one red Operate button takes W/S drive,
  A/D steering, free mouse look and held Space/C height input. This replaces
  destinations and separate height/Stop buttons; driving/turning ramps briefly. It nudges loose parts through clear space; it stops for
  pinned piles, held/mounted loads and fixed equipment. Driving is allowed with
  the deck raised; full raised geometry remains guarded. Other equipment retains
  guarded waiting rather than pushing.

- **Crane hook ride (user, 2026-12-19):** keep the player's own view; no sway, tag
  lines or one-key automation. Every trip is ridden; ridden routes are data in
  `crane.ride` (side, offset, deck_y, boarding_offset from the crane park,
  captures, lamp_offsets from the receiver, optional `hook_above`, `call_lane`
  front/park, `lift_through`, `exit_y`). Every ridden seat holds its
  landed load (`seat_holds`, default true), so the magnets go before retention
  closes; this overrides the holder rule below for crane deliveries. The
  magnets engage only on the platform's magnet switch, and Space lifts nothing
  until they do (user, 2026-12-22); the manual has an engage step and a carry
  step before the landing.

- **Operated machines (user, 2026-10-27/28):** one control operates one mechanism;
  no machine operates another, and nothing enters the gantry unless the player has
  opened it (machines query and wait). Looking at a control, the player should see
  the machinery it operates. The manual's gold glow marks only small on-rig
  controls (pins, latches, handles, the foot support, the leg clamps switch). Panel
  buttons, consoles and the transfer stick never glow, and a control's glow rests
  while E holds it. E reports a refusal only for an action its prompt offered.
- **Player language:** the component is **Hip assembly** (lowercase in prose); `pelvis` remains its internal ID. A bay is a crane destination (Heavy Module Bay, Limb Bay, Foot Bay, Final Assembly Bay, Parking bay). Every holder except the gantry is a rig. The gantry is the only named machine. Crane lines are crane cables; the ends are magnetic connectors. Internal ids stay as they are.
- **The user owns playtesting** of walking, visibility, reach and connection access.
  Automated checks cover content, equipment movement, support ownership and
  interlocks. Don't run automated walked acceptance, reach/visibility sweeps or
  rendered review unless the user asks for them. Runtime reach and obstruction
  rules stay active; a pending playtest is no reason to allow remote fastening.
- **Report evidence by kind.** Keep mechanical checks, inspected presentation and
  player responses separate. A test pass or elapsed time never counts as acceptance.
  At a human checkpoint, finish the coherent work, stop, present it and wait for
  explicit go-ahead.
- **One workshop.** Don't add launch profiles or separate scenarios. Development
  and tests reach later progress through `--stage` / `boot_workshop(stage)`; players
  also through the stage picker.
- **Saves are snapshots at rest.** A normal launch saves each set component; a
  machine's `capture()`/`apply()` must round-trip its at-rest state, including its
  supported load. No migrations or serialized mid-motion state. Keep shared
  schema checks; rope attachment is the narrow exception requiring station,
  line-length and player/leaf consistency checks before any live restore. Do not
  expand that safeguard into a wider per-machine validation framework.
  `--stage=<name>` gives supplied progress and is not playtest evidence. It never
  loads the save, but Save overwrites the slot with the stage plus the player's
  progress (user decision, 2026-10-25); closing the window saves only after a build
  change since the stage, and Restart re-runs the stage without deleting the save.
- **New sections are data.** Add them on the shared staged receiver and the
  `game.zones` occupancy register. Don't add bespoke receiver controllers,
  pairwise machine checks or new crane-contract flags.
- **Check the full rigging envelope first.** Before expanding a delivery, compare
  source geometry, parked equipment, adapters, the spreader and every cable
  against the measured route. Record a real design discrepancy before changing a
  selected route.
- **Process.** Use one fresh session and one commit per task. Before work that adds
  part icons, ask the user to run `./play.command --headless --editor --import --quit`
  (no sandbox escalation). Regression runner:
  `python3 game/workshop/tools/run_regressions.py` (or `--only <cases>`).
  Expensive `run_diagnostics.py --only <cases>` runs require an explicit user request.
  Do not run every diagnostic or use diagnostics as automatic fallback.
- **Where answers go.** Put decisions in the existing component documents and the
  shared plan. Keep temporary evidence outside the design-document tree.
- **Preserve:** the robot workshop's scale, supported handling and local
  correction. Reversing is for correcting mistakes; full teardown is outside
  acceptance. Keep the head-on-neck sequence.
- **Riding is shared.** Anything the player stands on carries them and the load in
  their hands as it moves (`EquipmentRegistry.physics`). Equipment treats its rider
  and hand load as part of its moving envelope (`WorkshopEquipment.passengers()`),
  not as obstacles. Stable loose components resting on declared moving decks
  also ride, retaining loose ownership; their full envelopes still stop for real
  obstacles. Shelf-owned cargo stays separate. Don't add per-platform rider code.
- **Handling rules kept from the leg-bay trials:** the lift shelf holds two one-hand
  parts or one two-hand part, on the side opposite the hip working corner. Keep
  the accepted boarding and hip approach clear. Source and receiver support stay
  distinct from fastening, and decorative cables can't stand in for a supported
  transfer. Fitted retention blocks Return, and the holder stays engaged until a
  complete ring is secured. Don't reintroduce the external capture/stabilizer
  command rejected in the layout-trial correction.

## Frame-up build data (engine, 2026-12-20)

Shared features for the hip, leg and foot build designs. The frame-up hip
(`assets/hip-workshop.json`) is the first content to use them. Tests: `slot_state_gate_test`, `render_separation_test`,
`nested_crane_mount_test`.

- **Slot state gate.** A slot may declare `requires_state` (the manual condition
  grammar: `{machine, state}`, `{owner, slot}`, `{all: […]}`, `{any: […]}`; machine
  leaves must compare states) and `state_refusal`, one reason of six words or fewer.
  `EquipmentRegistry.slot_state_error(owner, slot)` refuses while the condition fails
  or a machine it reads is moving. It covers hand placement and hand mounting (on
  the aimed slot's prompt; gated slots are not preferred snap targets), crane trips
  into an *empty* slot (offer, travel, lowering, every descent tick and the seat
  itself; never lift-off, return or reacquire) and `SuppliedProgress.fill`.
  Equipment-driven seats (leg rig, foot rig) and stage-runner direct requests are
  not gated. **Holds:** while a gated slot is filled, a control may not leave a
  state its gate needs, and an undo (or crane lift-off) may not empty a slot it
  names, even on another owner. The refusal is "Remove the <slot label> first."
  A machine declares what each control leaves with `action_effect(action)` (null
  = may change) or `neutral_action(action)`. Module supports, captive controls,
  joint restraints and the leg rig have overrides, and `workshop_smoke_test` checks
  their coverage (`gate_coverage_errors`). Gates are not save invariants: stage
  starts list contradictions as a development check, and a save that has one still
  loads with a warning.
- **Render.** A definition with `"render_groups": true` batches its frames, as the
  foot and FA- parts already do (`configure_assembly_rendering`). A slot authored
  `"render": "separate"` (a moving part) never batches, even when it is installed
  after setup. A slot's `"merge_group"` names its group. Such a group merges only
  once its last member slot is installed, in any order. Until then its members
  batch by cell, and an undo reopens the group. GLB `merge_group` tags without slot
  data still merge at once.
- **Nested crane mounts** already existed: core, arms, pauldrons and head into the
  chest, which is mounted in the pelvis. The hip yaw and lean mounts are the same
  case. `access_policy: mounted` on a child *definition* now also allows undo, not
  only placement. A mounted owner's own frame has no shapes, so a non-exact route
  into one may opt in with `"mate_top_level": true` to allow contact with the
  top-level compound within 0.30 m of the receiver (and connector aim through it);
  by default only the owner's own body is exempt. Every seat still holds its
  landed load.

## Deferred: needs a decision

- The chest's 60° bare-frame service tilt. It only matters once chest preparation
  is built; the prepared chest stays upright.
- The arm's lower 1.13 m pre-seat approach, which clears a fixed front drive clevis.
  The user was offered this or later bracket installation. The lower approach is
  the current implementation choice, not an explicit user approval.
- Eventual whole-robot lowering (the raised workshop pose is the planning baseline).
- The partial reverse/fork-return investigation is
  [archived](history/leg-workshop-m3-plan.md#deferred-reverse-investigation). It is
  not required work.
- Foot rig conversion to driven joints (user, 2026-12-19): deferred until detailed
  foot and leg models exist, because its joint ranges, ghost and SEAT pose depend on them.
  The frame-up foot jig (`foot_jig.gd`) already uses hold-E jogs for roll, prop,
  carriage and the sole support; the carrier's Next/Back travel is unchanged.
  The leg rig already proves the control scheme. Design: [B5](robot-workshop-plan.md#foot-rig--b5-design-after-checkpoint-b).
- A later PDA could reduce console walks; how it is acquired and unlocked is open.
- Out of scope for now: loose-chain physics, powered mechanisms, more robot
  branches and AR. Detailed internals, finished art and armor are in scope for the
  foot, legs and hip only ([look demo](look-demo-plan.md)).

## Human checkpoints

| Checkpoint | Status |
| --- | --- |
| Leg-bay layout and scale | Corrected layout accepted 2026-10-23. Trial retired; its geometry lives on in the hangar. |
| Leg-bay equipment interactions | Accepted 2026-10-23; the trials were removed in the 2026-10-25 consolidation. |
| Original leg-to-robot journey | Forward-verified; the user called it “largely satisfying”, 2026-10-24. Replaced in place by the robot workshop. [Archived plan and evidence](history/leg-workshop-m3-plan.md). |
| Robot workshop (foot build + structure) | Implemented and mechanically verified; **awaiting the user's playtest**, starting with the two foot rows of the [checklist](robot-workshop-playtest-checklist.md). |
| Expanded workshop acceptance | Not started. Needs the earlier checkpoints and explicit acceptance. |

## Documents: what to read when

Read only what the task needs. Specific sections are linked from the rules above.

| Document | Read it when |
| --- | --- |
| [look-demo-plan.md](look-demo-plan.md) | Working on the foot/leg/hip look demo, detailed models or their integration |
| [robot-workshop-playtest-checklist.md](robot-workshop-playtest-checklist.md) | Playtesting, or recording findings |
| [review-process.md](review-process.md) | Reviewing a branch, or briefing a reviewer |
| [parts-hall-plan.md](parts-hall-plan.md) and [layout](parts-hall-layout.svg) | Changing part storage, aisles, workbenches or the preparation stands |
| [orientation-room-plan.md](orientation-room-plan.md) | Working on the onboarding room, its build, the door or the manual pickups |
| [manual-plan.md](manual-plan.md) | Changing manual steps, the current-step panel or the manual view |
| [robot-workshop-plan.md](robot-workshop-plan.md) | Changing the robot workshop's stages, equipment or verification scope |
| [final-assembly-plan.md](final-assembly-plan.md) and [layout](final-assembly-layout.svg) | You need coordinates, routes, equipment dimensions or the assembly order |
| [leg-holder-and-gantry-grip.md](leg-holder-and-gantry-grip.md) | Changing the leg holder, turnover, galleries, bay towers, sole-pallet hand-off or the gantry's hip grip (Revision 3.3; leg side and grip built 2026-12-21, coarse) |
| [gantry-v2/README.md](gantry-v2/README.md) | Reviewing the gantry v2 design and its superseded C6 study |
| Component documents (`design/torso/`, `design/arms/`, `design/head.md`, `design/legs/`) | You need mounting interfaces. Each one's “Robot workshop … — 2026-10-24” section records what was built |
| [leg-prototype-interface.md](leg-prototype-interface.md) | Touching structural-leg parts, ownership or manual dependencies |
| [foot-prototype-plan.md](foot-prototype-plan.md) | Changing the shared assembly architecture, or doing a requested rendered review |
| [pitch-interface-repair.md](pitch-interface-repair.md) | Touching the pitch actuator |
| [fa02-game-foot-scope.md](fa02-game-foot-scope.md) and [fa02-identity-switch-plan.md](fa02-identity-switch-plan.md) | Switching the in-game foot to FA-02 identities: the measurements and decisions, then the phased plan |
| [Workshop README](../../game/workshop/README.md) | Launch commands, controls and the test runner |
| [history/](history/) | Archives only. Open a file there only when a current document links to it |

Contents of `history/`: the [playtest checklist archive](history/playtest-checklist-archive-20261218.md), [left-leg feedback briefs](history/left-leg-feedback-20261026.md), the [wide-workshop handoff tasks 01–10](history/m3-wide-handoff/README.md),
[wide-workshop evidence and ledger](history/m3-wide-evidence-20261024.md), the
[original leg-journey plan](history/leg-workshop-m3-plan.md), the
[structural-leg milestone](history/leg-milestone.md),
[layout and equipment trial handoffs](history/leg-workshop-m1-m2-handoffs.md), the
[removed save design](history/save-resume.md), and the state snapshots from
[2026-10-23](history/workshop-pre-consolidation-state-20261023.md),
[2026-10-24](history/workshop-state-20261024.md), [2026-10-25](history/workshop-state-20261025.md) and
[2026-12-18](history/workshop-state-20261218.md).
