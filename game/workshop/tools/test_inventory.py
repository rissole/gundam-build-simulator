"""Explicit inventory. Unclassified runnable tests fail before execution.

Add robot cases in cases_<section>.py, shared cases here. The expansions
keep the original order used to break ties when dealing CI shards.
"""
import cases_arms as arms
import cases_boosters as boosters
import cases_chest as chest
import cases_core as core
import cases_head as head
import cases_legs as legs

ROUTINE = (
    'test_pages',
    'hand_motion_test',
    'access_lift_test',
    'assembly_model_test',
    'assembly_render_lifecycle_test',
    'centered_carry_test',
    'chest_content_test',
    'clamp_beams_test',  # The Foot cradle's clamp beams go up by themselves: the Rear clamps handle by real input, the timed swing, holds by a player and a part, drawn pieces through the tip, saves.
    'clamp_beams_return_test',  # They draw down once both feet are on their legs: holds by the crane, a player and a part, the timed swing, saves.
    'connection_discovery_test',
    'crane_gantry_test',
    'crane_policy_test',
    'crane_ride_test',
    'crane_ride_landing_test',
    'crane_ride_release_test',
    'crane_ride_routes_test',
    'crane_ride_clearance_test',  # C01 flown end to end (FA-02 Phase 4 review).
    'crane_ride_hip_frame_test',  # The sockets' trips: ends and rides in hip_frame (crane ride clearance).
    'crane_ride_hip_waist_test',  # The bearing, yoke and cradle: ends and rides in hip_waist (crane ride clearance).
    'crane_ride_legs_test',  # The left leg's members' ends; the shin and fork ridden (crane ride clearance).
    'crane_ride_arm_rig_test',  # The arm rig flown to the Limb Bay by the controls: ghost, lamps and held C over its receiver.
    'crane_ride_arm_store_test',  # The right arm fetched from its store, ridden end to end (the deck hung outside the east wall).
    'crane_ride_pauldrons_test',  # Both pauldrons ridden from behind the gantry to the shoulders (crane ride clearance).
    'chest_base_input_test',  # Both of the chest's side beams flown onto its lift by real input; saves and the lift's refusals on the way.
    'chest_base_refusals_input_test',  # What the beams' crane trips say with the lift lowered, the gantry in the way, or a trolley where the platform lands, by real input.
    'chest_lift_ground_test',  # Nothing stands in the chest lift's ground in any stage of the picker.
    'chest_lift_guard_input_test',  # What stops the chest lift and the open pit's edge; a save on its moving plate.
    'floor_hoist_edge_input_test',  # A part on the floor hoist swung onto low crates, the mobile platform and the parts trolley: never inside, S and the pump take it off, not stood on what rolls.
    'floor_hoist_input_test',  # The floor hoist by real input: rolled, pumped, a part hooked, carried, saved and set down.
    'floor_hoist_rack_input_test',  # A part hooked out of an open-fronted rack under a deck, drawn out touching nothing, stood on the floor.
    'floor_hoist_roof_input_test',  # A plate hooked off a stack whose neighbour is 100 mm away, turned in a narrow aisle and pulled out of it.
    'floor_hoist_slot_input_test',  # A plate taller than the player lifted out of a rack's slot.
    'floor_hoist_stops_input_test',  # What stops the floor hoist: the player under its arm, the open pit, a crate; its part on the lift's plate.
    'chest_lift_input_test',  # The chest lift by real input: Down held onto the plate, the ride, the ladder out, Up, the cable's end.
    'crane_ride_right_leg_test',  # The right leg's trips' ends; the right shin ridden (crane ride clearance).
    'crane_keys_test',  # The crane's key caps by real keys: each gone once it has moved the crane, the rest back next ride, clear of the rest of the screen (playtest 2026-12-29).
    'crane_teleporter_test',  # The teleporter walked onto from the hall by real keys, pressed, and the player on the crane; the rail stops who comes from behind; no waiting crane over the pad.
    'crane_teleport_test',  # The crane teleporter brings the player aboard from every phase of the hip's trip, live and reloaded (softlock, playtest 2026-12-24).
    'crane_teleport_input_test',  # The report itself by real input: the shin picked up, a jump off at height, the console, E, and the shin landed.
    'crane_console_refusal_test',  # The console names the place its hook needs, and tells a rolling leg to go on (teleport review, 2026-12-24).
    'crane_controls_test',  # The platform's controls from the arrival spot on every trip: beside the rider, in reach, hiding neither load nor receiver (playtest 2026-12-24).
    'equipment_clearance_test',
    'foot_rig_test',
    'foot_build_content_test',
    'foot_aim_visibility_test',  # Foot pages' aim points visible (FA-02 Phase 1 review).
    'leg_aim_visibility_test',  # Left leg's ankle and plug aims clear of the foot (FA-02 Phase 2 review); its ankle braces clear the foot (phase 3 review).
    'leg_armour_test',  # Left leg armour: order, coverage, each plate's path and its model (playtest 2026-12-24: it popped on).
    'leg_armour_gantry_test',  # The plates fitted on the hanging leg: way in, and real aim and clicks from the deck.
    'gantry_bracket_input_test',  # Hip pins in, both front outriggers fastened at the lower gantry.
    'front_plate_input_test',  # The front thigh plate ridden in between both open fronts, then screwed on from the shut lower one.
    'leg_armour_ride_test',  # The outer thigh plate ridden in to the hanging leg and screwed on from the decks.
    'leg_save_test',  # The left leg part-built, finished on the rig and docked through the game's own save and load.
    'leg_save_docked_test',  # leg_save_test's finished leg goes on to its dock, saved and loaded at both ends.
    'shin_wiring_input_test',  # The shin's socket, harness, clamps and latches by real aim, clicks and E; refusals and the clamp's drawn latch.
    'calf_armour_input_test',  # The left calf's side stays, inner shell and inner hatch by real input, a half-fastened save, and what holds what.
    'knee_bracket_input_test',  # The knee cylinders' upper brackets, carried in under the beam and bolted on from the floor by hand.
    'rear_up_ride_test',  # The engine cradle's trip by hand: the left leg turned rear up, the ride, both walkways climbed and ridden HIGH, its bolts, saves on the hook and half bolted.
    'rear_up_return_test',  # The way back by hand: both front stays from under the leg, then the leg rolled front up and lowered.
    'leg_armour_input_test',  # The hip end, both thigh stays by hand and the inner plate by crane, by real input; part-built save.
    'leg_armour_knee_input_test',  # Its second half: the knee's plates and the kneecap bracket, their merged drawing.
    'leg_aim_visibility_right_test',  # The same for the right leg on the prepared right foot.
    'hip_cylinder_aim_visibility_test',  # Barrels carried onto the workbenches' long holds by the player; cartridge aims visible and in reach (playtest, 2026-12-22).
    'model_location_writes_test',
    'equipment_motion_test',
    'eye_bearing_access_test',
    'gantry_dressing_test',
    'hangar_shell_clear_test',  # The hall's wall steel is clear of equipment, decks and crane trips in the foot stage.
    'gantry_fronts_test',
    'gantry_grip_test',
    'gantry_layout_test',
    'geometry_surface_audit_test',
    'interaction_outline_test',
    'held_control_test',
    'foot_jig_input_test',  # The foot jig's hand controls by real input, foot_drives to the hand-off (tactile controls pilot).
    'foot_prop_input_test',  # The core prop's hand chain by real input over its whole travel: PREP, then the hard stop at the pin line (K01-K04).
    *arms.ROUTINE,
    'rig_control_kit_test',  # The rig control kit's handle types worked through real input (tactile controls pilot).
    *core.ROUTINE,
    *chest.ROUTINE,
    *head.ROUTINE,
    *arms.ROUTINE_FINGER,
    *head.ROUTINE_RANGE,
    *chest.ROUTINE_FRAME,
    'leg_engine_storage_test',  # Aisles 1 and 5: loose EA parts on their shelves, EB prepared on its stand.
    *core.ROUTINE_BUILD,
    'shelf_aim_test',  # Every stocked shelf: a first look at its card takes it, and 28 looks at its middle (split from core_storage_test).
    'shelf_aim_deep_test',  # The other half of those looks: the hips', the limbs', the core shell's and the legs' shelves.
    'hip_build_content_test',
    'hip_build_drive_test',
    'hip_order_freedom_test',
    'hold_report_test',
    *legs.ROUTINE,
    'manual_diagram_cache_test',
    'manual_diagram_models_test',
    'manual_completion_test',
    'manual_control_guidance_test',
    'manual_placement_guidance_test',
    'keel_manifold_input_test',  # The hip manifold from its shelf into the pulled-out keel by real input (2026-12-25: its housing hid the seat from everywhere).
    'adapter_stand_input_test',  # The roll adapter lit on its table, taken by E, a stand lit and clicked onto (2026-12-25: every stand refused it).
    'placement_approach_test',  # F01's rail reaches its green seat from stands round the Foot cradle; refusals name things (playtest 2026-12-23).
    'sole_placement_test',  # P04's heel pad clicks in with the foot rolled: parts pushed in level under a clamp (geometry review, 2026-12-23).
    'manual_load_cue_test',  # A build set on a machine by hand (foot F03, K02) glows where it lies, then its place glows and turns green (playtest 2026-12-25).
    'manual_load_cue_ring_test',
    'manual_pickup_cue_test',  # Every bin of a step's hand work glows at once, the cone at the nearest, then the destination (playtests 2026-12-22, 2026-12-23).
    'cue_arrow_input_test',  # Foot STEP 9's washers by real input: the arrow on one exact place, from afar to the click (playtest 2026-12-29).
    'cue_arrow_control_input_test',  # Core STEP 1 by real input: the arrow on the hand chain until it is in hand, then the ghost; the edge arrow clear of the HUD; STEP 12, still between two alike places (playtest 2026-12-29).
    'manual_objectives_test',
    'manual_panel_test',
    'feedback_input_test',  # A refused click's red tag and shake, the quiet prompt, and the chapter's bar at each bolt, by real input (second playtest, PT5 and PT8).
    'payoff_input_test',  # The hall dims and the light runs along the last bench part and the finished foot by real input, and every light comes back exactly (second playtest, PT11).
    'manual_progress_test',
    'manual_walk_test',
    'mobile_platform_test',
    'nested_crane_mount_test',
    'nested_runtime_test',
    'orientation_test',
    'part_variants_test',
    'deep_aisles_input_test',  # The parts hall's deep aisles on foot: in, a two-handed part from its shelf, on to the end wall, back out.
    'deep_aisles_longest_input_test',  # The same for the longest hand part, from and to the hall's front.
    'parts_hall_test',
    'pickup_surfaces_test',
    'pitch_model_test',
    'platform_kit_test',  # Every stair a hidden ramp, walked up and down with W and Shift+W; rails; walkway drop bars (rig redesign 2B).
    'parts_trolley_cart_test',  # The leg cart with its leg stops short of a parked parts trolley, by the player's keys.
    'parts_trolley_floor_test',  # The parts trolley run with Shift into shelves and ramps, mashed about in corners and brought out, reached from a bench, saved from the menu and launched again.
    'parts_trolley_input_test',  # The parts trolley by keys and mouse: loaded at the hall, pushed to the benches, a part taken off and fitted, walls, a shelf stop.
    'parts_trolley_machines_test',  # The foot rig, mobile platform, hip rig drawer, crane and work lift stop short of a parked parts trolley and name it.
    'parts_trolley_test',  # The parts trolley's packing, model rules, saves, lamps and its clear place.
    'parts_trolley_look_test',  # Its model: own nodes for what moves, parts lie on it with no gap, casters trail and roll, surfaces and triangles.
    'pockets_model_test',
    'rail_endpoint_test',
    'receiver_contract_test',
    'render_separation_test',
    'render_masks_test',
    'test_render_masks',
    'rig_target_test',
    'rig_support_chain_test',  # Every rig piece carried to the floor; floating pieces only go down (rig redesign 2B).
    'rig_handle_models_test',  # Every rig handle is a kit model: moving part under its grip, triangle and draw-call budget (handle kit).
    'robot_content_test',
    'runner_contracts',
    'rope_access_test',
    'save_roundtrip_test',
    'shoulder_content_test',
    'shelf_storage_test',
    'slot_state_gate_test',
    'refusal_test',  # Which control a refusal lights, whatever its words (refusal.gd).
    'refusal_light_test',  # Two machines' same words in the workshop: each toast lights its own control, a plain one none.
    'source_assets',
    'stage_contract_test',
    'stage_picker_test',
    'stage_sound_test',  # A player's launch into a stage: no machine or chime is heard while it builds, the first press after it is (playtest 2026-12-29).
    'staging_policy_test',
    'targeting_candidates_test',
    'forgiving_aim_input_test',  # The same on the left foot's first steps from the floor, by mouse and keys, with the foot rig's controls beside the work.
    'forgiving_aim_test',  # Rough aim with the right part in hand, by exact angles: near misses, neighbours, wrong hole, control, dropped part (playtest 2026-12-29).
    'wrong_part_refusal_test',  # Every page's pocket parts clicked with each lookalike: the refusal names the right part (playtest 2026-12-24).
    'wrong_part_input_test',  # The wrong screw at a highlighted hole on the live game: prompt, click, card mark, lit control.
    'test_chest_parts',
    'test_finger_parts',
    'test_head_parts',
    'test_band_parts',
    'test_pump_parts',
    'test_chamber_parts',
    'test_leg_engine_parts',
    'test_thrust_parts',
    'test_core_parts',
    'test_foot_sources',  # FA-02 identity contract, part frames and placeholders (fa02-identity-switch-plan.md §8).
    'test_play_command',
    'test_progress_video',
    'visual_models_test',
    'test_visual_model_rules',
    'test_geometry_review',  # The tier-2 geometry review's rules over hand-made snapshots (faster reviews, 2026-12-23).
    'test_player_text_axes',  # No positive-X / -Z / X+ in player-facing titles, labels, goals, signs or script strings (playtest 2026-12-23).
    'test_workshop_layout',  # Zone grid, aisles, corridors, flow and fixed bin slots on the generated layout (organisation strategy).
    'test_review_rules',  # Tier-1 review rules: pages, stages and player-text rules against their shrinking exceptions (review process, 2026-12-23).
    'state_test',
    'supported_model_test',
    'wide_elevators_test',
    'lift_landings_test',
    'workshop_smoke_test',
    'workshop_surfaces_test',
    'workshop_paint_test',
    'zone_register_test',
    # Last: GitHub deals the staged cases out in this order, and one put in the middle moves all those
    # after it to another part (the long stage fixtures then ran out of time together).
    # These five go one to each part: the longer three to its lightest parts, the shortest to its heaviest.
    'foot_rig_refusals_dock_test',  # The same through the left leg's dock and the right leg's build.
    'foot_rig_refusals_right_dock_test',  # The same with the right leg turned over and docked.
    'knee_cylinder_fit_test',  # Both finished knee cylinders carried up the walkways and pinned into the leg by hand; unpinned, they hold the leg still.
    'keeper_rope_input_test',  # Both backpack hinges' pins and keepers lit and fitted from the rear ropes by keys and mouse (2026-12-26: the keepers were hidden from everywhere).
    'drive_keeper_input_test',  # Shoulder drive 1's lower keeper, the same from a front rope.
    'backpack_struts_input_test',  # "Attach the backpack struts" from the rear ropes by keys and mouse; stands for the page's nine known reach findings.
    'calf_armour_outer_input_test',  # calf_armour_input_test's second half: the outer shell and hatch by real input, a half-fastened save.
    'manual_order_test',  # The whole robot manual followed row by row from a fresh workshop: the open page is always the first unfinished one.
    'manual_order_2_test', 'manual_order_3_test', 'manual_order_4_test', 'manual_order_5_test', 'manual_order_6_test', 'manual_order_7_test', 'manual_order_8_test', 'manual_order_9_test', 'manual_order_10_test',  # Its later parts.
    'knee_cylinder_bench_test',  # A knee cylinder built from its bare rod by real input: every place seen from the floor, the far side rolled round with R.
    *boosters.ROUTINE,
    *legs.ROUTINE_ENGINE,
    # Split from the coil suites.
    'rack_last_coil_input_test',  # The last untouched coil at the rack: built by hand, swapped, parts taken off the floor and the trolley, refused by name.
    'coil_bench_room_input_test',  # Room on the benches: what to move glows, then where it goes; never a stand in the locked room.
    'coil_cap_input_test',  # The earth cap built and locked by drag; its locks and a supplied lead's saved and reloaded.
    'coil_winding_save_input_test',  # The inner layer part wound, saved and reloaded by real input, then stopped at twelve.
    'coil_terminals_input_test',  # The first coil's two terminals pushed in and screwed down by real input.
    'service_block_input_test',  # The leg's service block, clips and service loop carried up the walkways and bolted on by hand, front up.
    'chest_services_input_test',  # Both chest service plugs from their drawer to the hip's side from the rear ropes, by keys and mouse; the manual goes on.
    'lift_load_input_test',  # The left gantry lift carries what is clicked onto its shelf or let go anywhere in its car (user, 2027-01-01).
    'lift_load_right_input_test',  # The same on the right gantry lift.
    'quiet_rigs_input_test',  # Rigs the step doesn't use are silent at a glance and answer a press (user, 2027-01-01).
    'manual_list_chest_test',  # Its list with every pocket full of leftovers, and with a crane trip begun (review, 2027-01-01).
    'manual_list_foot_test',  # Its list for work on a rig asks for no part that would lie on the floor (user, 2027-01-01).
    'manual_list_test',  # The parts a chapter opens with: every load fits one fetch, and one list fetched by real input (user, 2027-01-01).
    'walkway_fetch_input_test',  # The left leg's pages up on a walkway light the part's shelf first, and the lever once it is in hand; the lever thrown with it held (2026-12-25).
    'cylinder_bench_room_input_test',  # All four benches full of finished hip cylinders: the one to move glows, then its place on the parts table, or on the floor in front with that full (2026-12-26).
    'cylinder_set_down_input_test',  # A cylinder out of the way comes down when the part under it is taken, a filled place passes its glow on, and a washer pocketed looks for no room (2026-12-26).
    'save_player_place_test',  # The next launch puts the player where they saved: mid-hall, and where the parts trolley was before it was pushed (2026-12-26).
    'foot_rig_crane_input_test',  # The foot rig stopped by the crane on the right leg's dock: its refusal lights the crane teleporter, whose E clears it (2026-12-26).
    'work_turn_input_test',  # Work on a workbench turned by hand: R held from three sides, Shift, release, hidden click refusal, tap and right-drag, long work, the pose saved.
    'work_turned_load_test',  # Work saved turned hangs there as it was after a load, no machine's catch going off with it; a new strip pulls its coil straight in .4 s.
    'work_arrow_input_test',  # A hidden place on each machine whose work turns, found with R held along the bent arrow alone; the chamber rings' screws; the prompt with empty hands.
    'coil_strap_tilt_input_test',  # A coil strap's seat under the winding from every place along the bench: holding R reveals it and a click fits it.
    'empty_stands_test',  # A crane rack or store is gone once its part has left and back before the part returns; the finished hall, saved and reloaded.
    'bridge_input_test',  # A bridge across the shroud, a rail each flank, final turnover and transfer to the clamps.
    'shroud_input_test',  # Second turnover, shroud flown and released, both pairs through the recessed holes at HIGH.
    'walkway_recovery_input_test',  # Bring the taller rear-closure walkways down again from the stair head.
    'rear_lug_input_test',  # Turn rear up, ride the rear hip lug up, fit both bolts and return to LOW before the cradle.
    'manifold_input_test',  # The feed manifold, the outer hoses and the inner lower knee bracket ridden up to HIGH and fitted by hand, the leg rear up.
    'thigh_lines_input_test',  # The thigh pipes and harness carried up to LOW and pushed in by hand, the harness off and on again.
    'lower_feeds_input_test',  # V14 from the parts hall to the parked position behind the shin.
    'engine_feeds_input_test',  # E03 and E06 on the bolted engines.
    'knee_harness_input_test',  # V12, V09 both harness collars and all six cable guard bolts from the walkways.
    'cable_run_input_test',  # V12 shin first, drape, drop, reload and finish on the walkway.
    'cable_drape_test',  # An abrupt movement folds the loose line over a shelf edge.
    'knee_feed_input_test',  # V10 both pairs of feed nuts from the outer walkway.
    'thigh_clamps_input_test',  # V08 from the two side clamp drawers through the last clamp bolt.
    'line_couplings_input_test',  # The inner hoses' ride: their drawer lit before the lever up the stair, pipe and hose nuts wound on with the mouse.
    'coupling_return_input_test',  # A hose nut half wound saved and reloaded; one loosened and tightened again.
    'hose_ends_input_test',  # Hose ends and sensor leads pushed on from the floor under the knee, the leg front up.
    'arm_preflight_test',  # Both arms' whole paths to the shoulder with all their tackle, from the staged save.
)

DIAGNOSTIC = (
    'arm_route_input_test',  # Continuous walk through both cart loads and the hold return.
    'hangar_shell_stages_test',  # hangar_shell_clear_test in every build stage.
    'hip_reach_audit_test',  # Expensive: reach and sight for every hip connection and rig control.
    'hip_order_probe_test',  # Expensive: two staged runs with the hip and first leg out of stage order.
    'foot_render_test',  # Cheap isolated fixture; explicitly opt-in, never routine.
    'aim_point_audit_test',  # Expensive: whole stage sequence; run after major changes.
    'crane_ride_journey_test',  # Expensive: the whole build with every crane trip ridden.
    'arm_cassette_test',
    'arm_delivery_test',
    'backpack_delivery_test',
    'backpack_fixture_test',
    'backpack_preflight_test',
    'chest_delivery_test',
    'core_content_test',
    'core_delivery_test',
    'crane_pickup_test',
    'leg_rig_input_right_test',  # The right leg's rig controls by real input; stages to right_leg_build.
    'mirrored_leg_content_test',
    'orientation_playthrough_test',  # Scripted real-input playthrough of the orientation room; explicit request only.
    'parent_sequence_test',
    'pauldron_delivery_test',
    'pauldron_preflight_test',
    'pelvis_delivery_test',
    'pitch_desktop_test',
    'pitch_swapped_desktop_test',
    'pockets_desktop_test',
    'robot_workshop_test',
    'save_roundtrip_stages_test',  # Every stage boundary; explicit request only.
    'stage_launch',
    'stage_sequence_test',
    'stock_test',
    'wide_access_test',
    'wide_foundation_test',
)


# Routine tests that start at a stage boundary load the runner's staged save for
# it (tests/kit/stage_fixtures.gd, made once per run) instead of each staging
# from scratch. Name -> the stage they start at. Diagnostics always stage.
STAGED = {
    **boosters.STAGED,
    **core.STAGED,
    'crane_ride_test': 'pelvis',
    'crane_ride_landing_test': 'pelvis_flight',
    'crane_ride_release_test': 'pelvis_seated',
    'crane_ride_routes_test': 'left_leg_build',
    'crane_ride_clearance_test': 'foot',
    **chest.STAGED,
    **head.STAGED,
    **arms.STAGED,
    **head.STAGED_RANGE,
    **chest.STAGED_FRAME,
    'floor_hoist_edge_input_test': 'foot',
    'floor_hoist_input_test': 'foot',
    'floor_hoist_rack_input_test': 'foot',
    'floor_hoist_roof_input_test': 'front_tunnel',
    'floor_hoist_slot_input_test': 'front_tunnel',
    'floor_hoist_stops_input_test': 'foot',
    'crane_ride_hip_frame_test': 'hip_frame',
    'crane_ride_hip_waist_test': 'hip_waist',
    'crane_ride_legs_test': 'left_leg_build',
    'crane_ride_right_leg_test': 'right_leg_build',
    'chest_content_test': 'chest',
    'shoulder_content_test': 'chest',
    'crane_ride_arm_rig_test': 'left_arm',
    'arm_preflight_test': 'left_arm',
    'crane_ride_arm_store_test': 'right_arm',
    'crane_ride_pauldrons_test': 'pauldrons',
    'crane_teleporter_test': 'pelvis',
    'crane_teleport_test': 'pelvis',
    'crane_teleport_input_test': 'left_leg_build',
    'crane_keys_test': 'pelvis',
    'crane_console_refusal_test': 'left_leg_dock',
    'crane_controls_test': 'foot',
    'parts_trolley_test': 'foot',
    'parts_trolley_look_test': 'foot',
    'parts_trolley_floor_test': 'foot',
    'parts_trolley_input_test': 'foot',
    'leg_engine_trolley_test': 'foot',
    'parts_trolley_machines_test': 'left_leg_build',
    'parts_trolley_cart_test': 'left_leg_dock',
    **legs.STAGED,
    'backpack_struts_input_test': 'backpack',
    'keeper_rope_input_test': 'backpack',
    'drive_keeper_input_test': 'left_arm',
    'chest_services_input_test': 'chest',
    'lift_load_input_test': 'chest',
    'quiet_rigs_input_test': 'chest',
    'manual_list_chest_test': 'chest',
    'manual_list_foot_test': 'foot',
    'manual_list_test': 'chest_corners',
    'lift_load_right_input_test': 'chest',
    **legs.STAGED_RIG,
    'wrong_part_input_test': 'foot_drives',
    'foot_prop_input_test': 'actuator',
    'manual_load_cue_test': 'foot',
    'manual_load_cue_ring_test': 'actuator',
    'manual_pickup_cue_test': 'foot',
    'cue_arrow_input_test': 'foot',
    'cue_arrow_control_input_test': 'actuator',
    'placement_approach_test': 'foot',
    'forgiving_aim_input_test': 'foot',
    'sole_placement_test': 'foot_sole',
    'clamp_beams_test': 'foot_sole',
    'clamp_beams_return_test': 'right_leg_build',
    'deep_aisles_input_test': 'foot',
    'deep_aisles_longest_input_test': 'foot',
    'platform_kit_test': 'foot',
    'rig_support_chain_test': 'foot',
    'rig_handle_models_test': 'foot',
    'manual_order_test': 'foot',
    'manual_order_2_test': 'foot',
    'manual_order_3_test': 'foot',
    'manual_order_4_test': 'foot',
    'manual_order_5_test': 'foot',
    'manual_order_6_test': 'foot',
    'manual_order_7_test': 'foot',
    'manual_order_8_test': 'foot',
    'manual_order_9_test': 'foot',
    'manual_order_10_test': 'foot',
    'empty_stands_test': 'complete',
}


# Routine cases that build merged meshes in full, with LODs and welded shadow
# meshes. Every other routine case runs with GUNDAM_LEAN_MESHES=1 and skips that
# render-only work (assembly_render_group.gd `lean`); the merged surfaces they
# see are the same. Diagnostics and direct launches always build in full.
FULL_MESHES = (
    'arm_preflight_test',
    'parts_hall_test',
    'visual_models_test',
)


# Every manual page shows the player where to go (tests/kit/manual_walk.gd): one
# routine case a stage, from its staged save, long stages in page ranges (`stage:from:to`).
# The work before `from` is done first, so a long stage's later ranges start from a save
# partway (`stage:from:to:state`, tests/kit/stage_recipes.gd). A page
# or objective never reached fails. Stages new to build-stages.json go here too.
CUE_WALKS = {
    **legs.CUE_WALKS,
    **chest.CUE_WALKS,
    **arms.CUE_WALKS,
    **head.CUE_WALKS,
    **chest.CUE_WALKS_FRAME,
    **core.CUE_WALKS,
    **boosters.CUE_WALKS,
    **arms.CUE_WALKS_DELIVERY,
    **legs.CUE_WALKS_ENGINE,
}
# Keep the full page map for the coverage audit. Split only the runnable cases.
CUE_CASES = {}
for walk_name, walk_spec in CUE_WALKS.items():
    breaks = chest.CUE_BREAKS.get(walk_name, [])
    for i, first in enumerate([0, *breaks]):
        name = walk_name if not i else f"{walk_name}_from_{first}"
        stop = breaks[i] if i < len(breaks) else 9999
        CUE_CASES[name] = (walk_name, first, stop)
ROUTINE += tuple(CUE_CASES)
STAGED |= {name: (walk.split(':')[3:] or walk.split(':'))[0] for name, walk in CUE_WALKS.items()}
STAGED.update({name: STAGED[base] for name, (base, _, _) in CUE_CASES.items()})

# Both barrel insertion and the slung transfer, split by ram.
ARM_LIFTS = {
    "lift_cooler": "arm_cooler:0,25",
    "lift_joint": "arm_joint:10,11,25,26,27,28",
    "lift_ram_inner": "arm_rams:5,26",
    "lift_ram_outer": "arm_rams:32,53",
    "lift_wrist_rear": "arm_wrist_rams:5,26",
    "lift_wrist_outer": "arm_wrist_rams:35,56",
}
ROUTINE += tuple(ARM_LIFTS)

# One save per group. Complete intervening stages in picker order so later
# probes see everything built earlier. Skip the gaps between groups.
# Only the boundaries are scheduling decisions. Newly inserted stages
# inside a range inherit the same trip checks.
TRIP_RANGES = (
    ("foot", "pelvis"),
    ("left_leg_build", "left_calf"),
    ("left_leg_dock", "right_leg_build"),
    ("chest_base", "chest_base"),
    ("chest_base_legs", "chest_base_floor"),
    ("chest_ribs", "chest_ribs"),
    ("chest_beam", "chest_beam"),
    ("chest_frame", "chest_covers"),
    ("chest_neck", "chest_dock_cage"),
    ("chest_frame_on", "chest_shoulder"),
    ("left_chest_turn", "chest_backs"),
    ("cockpit_hinges", "front_tunnel"),
    ("hatch_frame", "top_nose"),
    ("chest_front_on", "chest"),
    ("core", "booster_chamber_second"),
    ("booster_frame", "booster_axles_second"),
    ("booster_frame_second", "backpack"),
    ("left_arm", "pauldrons"),
)

def trip_groups():
    from regression_support import stage_order
    order = stage_order()
    return tuple(tuple(order[order.index(first):order.index(last)+1]) for first, last in TRIP_RANGES)


TRIP_GROUPS = trip_groups()
TRIPS = {f"trips_{group[0]}": group for group in TRIP_GROUPS}
ROUTINE += tuple(TRIPS)
STAGED.update({name: group[0] for name, group in TRIPS.items()})

# Each section gets its own workshop and command line.
PARTS = {
    'crane_controls_test': ('foot', 'hatch'),
    'deep_aisles_input_test': ('west', 'middle', 'east', 'bells', 'wall', 'hoops'),
}

SECTIONS = {}
for source, labels in {**PARTS, **legs.PARTS, **chest.PARTS, **head.PARTS, **core.PARTS, **boosters.PARTS}.items():
    names = [source] + [source.removesuffix("_test") + "_" + label + "_test" for label in labels[1:]]
    SECTIONS[source] = dict(zip(names, labels))
    ROUTINE += tuple(names[1:])
    for name in names[1:]:
        if source in STAGED:
            STAGED[name] = STAGED[source]
        if source in FULL_MESHES:
            FULL_MESHES += (name,)
STAGED["crane_controls_hatch_test"] = "hatch_frame"
STAGED["deep_aisles_input_hoops_test"] = "booster_bell_hoops"
STAGED["chamber_turnover_rings_test"] = "booster_over"
STAGED["bell_table_second_test"] = STAGED["bell_ride_second_test"] = "booster_bell_second"
STAGED["bell_lower_ride_second_test"] = "booster_bell_mouth_second"
STAGED["bell_turnover_second_test"] = STAGED["bell_seal_second_test"] = "booster_bell_turn_second"
STAGED["hip_rig_cue_waist_test"] = "hip_waist"
