"""Explicit inventory. Unclassified runnable tests fail before execution."""

ROUTINE = (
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
    'crane_ride_clearance_test',  # Every ridden route's glide ends; C01 flown end to end (FA-02 Phase 4 review).
    'crane_ride_hip_frame_test',  # The sockets' trips: ends and rides in hip_frame (crane ride clearance).
    'crane_ride_hip_waist_test',  # The bearing, yoke and cradle: ends and rides in hip_waist (crane ride clearance).
    'crane_ride_legs_test',  # The left leg's members' ends; the shin and fork ridden (crane ride clearance).
    'crane_ride_arm_rig_test',  # The arm rig flown to the Limb Bay by the controls: ghost, lamps and held C over its receiver.
    'crane_ride_arm_store_test',  # The right arm fetched from its store, ridden end to end (the deck hung outside the east wall).
    'crane_ride_pauldrons_test',  # Both pauldrons ridden from behind the gantry to the shoulders (crane ride clearance).
    'crane_ride_crown_test',
    'crane_ride_head_test',  # The head's first four pieces ridden from behind the gantry to the Heavy Module Bay (crane ride clearance).
    'chest_base_input_test',  # Both of the chest's side beams flown onto its lift by real input; saves and the lift's refusals on the way.
    'chest_base_refusals_input_test',  # What the beams' crane trips say with the lift lowered, the gantry in the way, or a trolley where the platform lands, by real input.
    'chest_lift_ground_test',  # Nothing stands in the chest lift's ground in any stage of the picker.
    'chest_lift_guard_input_test',  # What stops the chest lift and the open pit's edge; a save on its moving plate.
    'floor_hoist_edge_input_test',  # A part on the floor hoist swung onto low crates, the mobile platform and the parts trolley: never inside, S and the pump take it off, not stood on what rolls.
    'floor_hoist_input_test',  # The floor hoist by real input: rolled, pumped, a part hooked, carried, saved and set down.
    'floor_hoist_rack_input_test',  # A part hooked out of an open-fronted rack under a deck, drawn out touching nothing, stood on the floor.
    'floor_hoist_stops_input_test',  # What stops the floor hoist: the player under its arm, the open pit, a crate; its part on the lift's plate.
    'chest_lift_input_test',  # The chest lift by real input: Down held onto the plate, the ride, the ladder out, Up, the cable's end.
    'crane_ride_right_leg_test',  # The right leg's trips' ends; the right shin ridden (crane ride clearance).
    'crane_keys_test',  # The crane's key caps by real keys: each gone once it has moved the crane, the rest back next ride, clear of the rest of the screen (playtest 2026-12-29).
    'crane_teleporter_test',  # The teleporter walked onto from the hall by real keys, pressed, and the player on the crane; the rail stops who comes from behind; no waiting crane over the pad.
    'crane_teleport_test',  # The crane teleporter brings the player aboard from every phase of the hip's trip, live and reloaded (softlock, playtest 2026-12-24).
    'crane_teleport_input_test',  # The report itself by real input: the shin picked up, a jump off at height, the console, E, and the shin landed.
    'crane_console_refusal_test',  # The console names the place its hook needs, and tells a rolling leg to go on (teleport review, 2026-12-24).
    'crane_neck_controls_test',  # The same view over the controls to what is built on the neck's trestles.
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
    'arm_mast_input_test',  # Empty mast, walked from the stage start.
    'arm_mast_cue_test',  # Physical overlays and destinations at every stop.
    'arm_cart_input_test',  # First bone by bar, jaws and hand chain.
    'arm_bone_input_test',
    'arm_bone_lugs_test',
    'arm_bone_cable_test',
    'arm_bone_lift_test',
    'arm_bone_resume_test',
    'shoulder_motor_test',
    'arm_ring_post_test',
    'arm_ring_walk_test',
    'arm_ring_drive_test',
    'arm_ring_cap_test',
    'arm_elbow_test',
    'arm_frame_test',
    'arm_joint_test',
    'arm_press_test',
    'arm_bend_test',
    'arm_ram_test',
    'arm_tray_test',
    'arm_tray_lift_test',
    'arm_cooler_test',
    'arm_matrix_test',
    'arm_fan_test',
    'arm_grip_test',
    'arm_bench_exit_test',
    'arm_palm_covers_test',
    'arm_thumb_lift_test',
    'arm_thumb_sweep_test',
    'arm_thumb_drives_test',
    'arm_fingers_test',
    'arm_finger_drives_test',
    'arm_finger_mount_test',
    'arm_finger_swap_test',
    'arm_palm_test',
    'arm_wrist_rams_test',
    'arm_wrist_swap_test',
    'arm_wrist_pivots_test',
    'arm_wrist_sling_test',
    'arm_wrist_outer_test',
    'arm_wrist_rear_test',
    'arm_ball_test',
    'arm_wrist_power_test',
    'arm_wrist_supply_test', 'arm_wrist_drive_test',
    'arm_wrist_boot_test',
    'arm_wrist_test',
    'arm_ram_repeat_test',
    'arm_ram_guard_test',
    'arm_pin_test',
    'arm_lines_test', 'arm_tail_test', 'arm_thread_test', 'arm_loop_test', 'arm_power_test', 'arm_shells_test',
    'shoulder_run_test',
    'shoulder_hang_test',
    'shoulder_repeat_test',
    'shoulder_resume_test',
    'hand_bench_input_test',  # Standalone mast, empty hand bench.
    'arm_cart_inserts_test',  # Both trestles out and the three inserts in.
    'arm_forearm_input_test',  # Loaded second stop and six strokes.
    'arm_forearm_hold_test',  # Catcher, axle press and both shoes.
    'arm_forearm_bend_test',  # Release, trial, return and straighten.
    'arm_forearm_look_test',  # Parked grip sight lines and loaded camera poses.
    'rig_control_kit_test',  # The rig control kit's handle types worked through real input (tactile controls pilot).
    'core_build_content_test',  # Playable coils, leads and earth cap: stock, pages, poses, the core_coils stage.
    'core_parts_test',
    'coil_winder_input_test',  # The first coil's strip got on by real input: tube to stand, two pages, reel clipped on (refused while stand B holds work), what the reel holds.
    'coil_winding_input_test',  # Its inner layer by real input: rolled, the crank held, let go, the sleeve refused.
    'coil_outer_input_test',  # The layer sleeve by hand, then the outer layer from stock by the first hold, wound.
    'coil_winder_finish_input_test',  # Cover, shoe and straps by real input to the finished coil, all from the bench's front.
    'coil_leads_input_test',  # A lead built and locked by drag.
    'coil_second_input_test',  # With a coil finished, the last coil winds at three turns a second and its outer layer page ticks.
    'rack_coil_input_test',  # The waiting rack by real input, coils: bare tubes lift bare, one clicked back bare, a finished coil swapped for by E and clicked back.
    'rack_lead_input_test',  # The same for the leads and earth cap.
    'chest_racks_test',  # The chest's 39 largest pieces on their floor racks: each on its rack, offered from a walkway, room for the hoist, the pile going down piece by piece (W8).
    'chest_storage_test',  # Aisle 6's new half: every chest part on its shelf taken by real input from the aisle, the machine's ones refused by name (I1).
    'chest_base_cross_input_test',  # The chest base's cross beams flown from the chest rack into the side beams by real input.
    'chest_base_hoist_input_test',  # The chest base's rear feet hung on the floor hoist and rolled into the base by real input.
    'chest_base_posts_input_test',  # The chest base's leg posts off their shelf in aisle 6 on the hoist's lift pin, out of the aisle, over their blades and home by real input.
    'chest_base_trolley_input_test',  # The chest base's keel and flange floors from their shelves over the parts trolley into the base by real input.
    'chest_base_legs_input_test',  # The chest base's hand-built leg pages, from the feet's pins to the tie rods, by real input.
    'chest_base_track_input_test',  # The chest base's hand-built track pages, from the arms to the rails, by real input.
    'chest_base_stops_input_test',  # The rails' screws and the wheel stops.
    'chest_base_bearers_input_test',  # The bearers under the planks.
    'chest_base_beams_input_test',  # The chest base's track beams from their shelf over the parts trolley onto the hoist's hook and down onto the arms by real input.
    'chest_base_deck_input_test',  # The chest base's hand-built floor pages over the player's head, from the side floors to the kerb screws, by real input.
    'chest_base_down_input_test',  # The finished chest base lowered by hand with the lift, walked on, its last pages from above, and up again with the player on it.
    'pedal_air_test',
    'pedal_finish_test',
    'pedal_save_test',
    'pedal_stage_test',
    'pedal_reload_test',
    'pedal_plate_test', 'pedal_stomp_test',
    "eye_start_test",
    "head_hub_input_test",
    "head_posts_input_test",
    "head_rails_input_test",
    "head_gates_input_test",
    "head_shelf_input_test",
    "head_braces_input_test",
    "head_tub_input_test",
    "head_boards_input_test",
    "head_fan_input_test",
    "head_lid_input_test",
    "head_cable_input_test",
    "head_clips_input_test",
    "head_keepers_input_test",
    "head_jaw_input_test",
    "head_second_catch_input_test",
    "head_releases_input_test",
    "head_right_hoops_input_test",
    "head_right_hang_input_test",
    "head_left_hoops_input_test",
    "head_left_hang_input_test",
    "head_seats_input_test",
    "head_hook_input_test",
    "head_lugs_input_test",
    "head_release_test",
    "head_motion_test",
    "eye_bench_test",
    "finger_motors_test",
    "finger_gears_test",
    "finger_wheels_test",
    "finger_cheeks_test",
    "finger_screws_test",
    "finger_pins_test",
    "finger_curl_test",
    "finger_lead_test",
    "finger_pads_test",
    "finger_finish_test",
    "finger_plates_test",
    "range_foot_test",
    "range_swing_test",
    "range_window_test",
    "range_housing_test",
    "range_prism_test",
    "range_aim_test",
    "range_tubes_test",
    "range_mast_test",
    "range_hinge_test",
    "eye_iris_test",
    "eye_worm_test",
    "eye_storage_test",
    "eye_first_look_test",
    "eye_signal_test",
    "eye_lamps_test",
    "eye_housing_test",
    "eye_rods_test",
    "eye_focus_test",
    "eye_board_test",
    "eye_barrel_test",
    'mount_bench_test',  # The first cockpit mount on its workbench stand by real input: its base from the drawer, every piece to both jaws, without a turn.
    'seat_struts_test',
    'seat_rails_test',
    'seat_locks_test',
    'seat_slide_test',
    'seat_frame_test',
    'seat_harness_test',
    'seat_headrest_test',
    'seat_buckle_test',
    'seat_sit_test',
    'seat_back_test',
    'seat_web_test',
    'seat_reel_test',
    'chest_turn_input_test',
    'chest_turn_drum_hoist_input_test',
    'chest_turn_plate_hoist_input_test',
    'chest_turn_drum_route_input_test',
    'chest_turn_drum_corner_input_test',
    'chest_turn_plate_route_input_test',
    'chest_turn_plate_corner_input_test',
    'chest_turn_drum_input_test',
    'chest_turn_race_input_test',
    'chest_turn_stops_input_test',
    'chest_turn_planets_input_test',
    'chest_turn_tongue_input_test',
    'chest_turn_brake_input_test',
    'chest_hub_input_test', 'chest_hub_brake_input_test', 'chest_hub_power_input_test',
    'mount_latch_test',  # The rest of the first mount: the cap shuts the slide, the ring pulled and pushed, the cone refused until then, saved open, the test stud pressed in, lifted and freed.
    'swap_hands_mount_test',  # The finished cockpit mount with something in the hands: refused, cut short or used up, each saved and loaded.
    'mount_deck_test',  # Finished mounts carried to the chest's lowered floor and screwed down; the second one swapped on the stand; saved.
    'chest_ribs_crane_input_test',  # The header's halves flown from row A onto the lowered chest; the lift held down while the magnets hang in a load.
    'chest_forks_crane_input_test',  # Both rear forks and the spine's foot flown from row A onto the lowered chest.
    'chest_ribs_hoist_input_test',  # Rib feet from the shelf over the trolley onto the hoist and in from beside the pit; the pit's edge refused.
    'chest_hoist_deck_input_test',  # A rib foot hooked on the trolley's deck: full hands, a save and Unhook leave it there.
    'chest_knees_hoist_input_test',  # The rib knees by the same way.
    'chest_spine_hoist_input_test',  # The spine's head by the same way, and the crane's hook over the lift in the hoist's way.
    'chest_ribs_trolley_input_test',  # The rib channels and both sides of the spine from their shelves over the trolley into place beside the pit.
    'chest_ribs_hand_input_test',  # Every pin, washer and screw of the chest's ribs by hand from the chest's own floor; saved.
    'chest_spine_hand_input_test',  # The same for the chest's spine, with its rungs.
    'chest_stands_input_test',  # The floor stands by their pedal: up and down, everybody and every machine off the pads first, held while the beam lies on them; saved.
    'chest_beam_crane_input_test',  # The beam channel onto the raised stands, the finished beam off them in its two straps onto the chest, both front ribs.
    'chest_beam_hoist_input_test',  # Both shoulder blocks into the beam on its stands, by the floor hoist.
    'chest_beam_pad_input_test',  # The neck pad down into it, by the floor hoist.
    'chest_beam_back_input_test',  # Both back plates against the beam on the chest, by the floor hoist.
    'chest_beam_rails_input_test',  # The first backpack rail over the beam on the chest, by the floor hoist.
    'chest_beam_second_rail_input_test',  # The second backpack rail by the floor hoist, out of its tight corner and over the shoulder beam.
    'chest_frame_crane_input_test',  # Both band floors from rack A onto the ribs' ledges.
    'chest_bands_crane_input_test',  # Both top bands from the rack onto the raised floor stands, and finished over onto the ribs.
    'chest_rail_crane_input_test',  # The finished front rail from the floor stands down onto both bands.
    'chest_frame_hoist_input_test',  # The front lifting brackets in one strap, down on the floor and up again, swung into the bands' slots; saved.
    'chest_rear_hoist_input_test',  # The rear pair, from behind the chest.
    'chest_rail_hoist_input_test', 'chest_rail_lower_input_test',  # Both front rail halves off the trolley's side rack in two straps, pushed together on the floor stands; saved.
    'chest_frame_hand_input_test',  # Both top bands by hand on the stands, their pins on the chest, the brackets' screws; saved.
    'chest_rail_hand_input_test',  # The front rail's screws and risers on the floor stands, and its pins on the bands, by hand; saved.
    'chest_posts_input_test',  # The front lifting posts from rack A into their brackets, let go and screwed in from the floor; saved halfway.
    'chest_rear_posts_input_test',  # The rear pair of lifting posts.
    'chest_pads_hoist_input_test',  # Both upper backpack pads off the trolley onto their keys, by the floor hoist; saved.
    'chest_covers_trolley_input_test',  # Both rail covers off the parts trolley into place.
    'chest_covers_hand_input_test', 'chest_lower_pads_input_test',  # Rib covers, rail blocks, rail covers and lower pads, every piece by hand.
    'chest_neck_hand_input_test',  # The neck's trestles and shoes carried to their places, the spoke carrier's screws by hand; saved.
    'chest_nest_hand_input_test',  # Every other screw, dowel and key of the neck box by hand; saved.
    'chest_neck_hoist_input_test',  # Both long webs of the neck into their shoes, off the trolley by the floor hoist.
    'chest_cross_webs_hoist_input_test',  # Both cross webs of the neck into the long ones' slots, off the trolley by the floor hoist.
    'chest_neck_carrier_input_test',  # The spoke carrier held between the webs by the floor hoist, the bottom plate from its rack onto the trestles.
    'chest_neck_crane_input_test',  # Top plate, flange and spoke from the chest racks onto the nest, the nest onto the bottom plate.
    'chest_neck_trolley_input_test',  # Both end plates off the parts trolley against the webs.
    'chest_ring_nut_input_test',  # The ring nut wound up onto the spoke from below, crouched beside the trestles.
    'chest_walls_hand_input_test',  # The neck's cable tray, its side plates' screws and plugs by hand; saved.
    'chest_window_hand_input_test',  # The neck's underside cover and seal, the spoke's key and bush, the window by hand; saved.
    'chest_walls_hoist_input_test',  # The neck's east side plate against the box by the floor hoist, which holds it until four screws are in.
    'chest_second_wall_hoist_input_test',  # The west one, the hoist coming aslant past the empty trestles.
    'chest_wall_aside_hoist_input_test',  # The same plate pushed up from another side: the arrow leads round, and what the place asks for brings it in.
    'chest_dock_route_input_test',
    'chest_cage_push_rods_input_test',
    'chest_cage_bow_screws_input_test',
    'chest_cage_draw_input_test',
    'chest_dock_pull_input_test',
    'chest_dock_far_input_test',
    'chest_dock_jaws_input_test',
    'chest_dock_sleeves_input_test',
    'chest_dock_across_input_test',
    'chest_dock_plugs_input_test',
    'chest_dock_knobs_input_test',
    'chest_dock_front_ends_input_test',
    'chest_rails_chairs_input_test',
    'chest_rails_narrow_input_test',
    'chest_rails_wide_input_test',
    'chest_rails_insert_input_test',
    'chest_rails_start_left_input_test',
    'chest_rails_start_right_input_test',
    'chest_rails_contacts_input_test',
    'chest_rails_shutter_input_test',
    'chest_rails_arms_input_test',
    'chest_rails_arm_screws_input_test',
    'chest_rails_nose_input_test',
    'chest_rails_gauge_input_test',
    'chest_rails_tight_input_test',
    'chest_rails_wear_input_test',
    'chest_rails_tight_front_input_test',
    'chest_rails_tight_rear_input_test',
    'chest_rails_tight_ring_input_test',
    'chest_cage_shoes_input_test',
    'chest_cage_front_input_test',
    'chest_cage_rear_input_test',
    'chest_cage_bows_input_test',
    'chest_cage_trolley_input_test',
    'chest_cage_rods_input_test',
    'chest_cage_nuts_input_test',
    'chest_cage_tubes_input_test',
    'chest_cage_ring_input_test',
    'chest_cage_laps_input_test',
    'chest_cage_bosses_input_test',
    'chest_cage_bumpers_input_test',
    'chest_cage_seal_input_test',
    'chest_cage_hang_input_test',
    'chest_dock_plug_input_test',  # The first plug by hand.
    'chest_dock_sockets_input_test',  # Backpack sockets by hand.
    'chest_dock_shoulder_input_test',  # Shoulder cables by hand.
    'chest_dock_front_input_test',  # Front sockets on the band.
    'chest_dock_runs_input_test',  # Front cables under the band.
    'chest_dock_branches_input_test',  # Branches by hand.
    'chest_dock_coils_input_test',  # Cockpit coils by hand.
    'chest_foot_hand_input_test',  # The neck's foot by trolley and hand, then the pins' screws and the earth strap on the chest; saved.
    'chest_foot_crane_input_test',  # The foot over in its straps and onto the chest by crane, held until its four big screws are in.
    'chest_neck_on_crane_input_test',  # The finished neck down over its foot, held until its four pins are in.
    'chest_neck_cover_input_test',  # The underside cover turned shut from below, then its seal.
    'chest_lids_hand_input_test',  # The upper pads' keys, the posts' washers, nuts and pins, column plates and header lids by hand; saved.
    'chest_beam_hand_input_test',  # Every pin, web and screw of the shoulder beam on its stands by hand; saved.
    'chest_beam_fixings_input_test',  # Every wedge, cap, pin and screw round the shoulder beam on the chest by hand; saved.
    'chest_base_ledges_input_test',  # The chest base's hand-built spine and ledge pages, from the spine nuts to the ledge pins, by real input.
    'chest_base_spine_input_test', 'chest_base_heads_input_test',  # The chest base's spine blocks and heads flown from the chest rack down over the tie rods, and its front floor, by real input.
    'chest_base_hand_input_test',  # The chest base's hand-built pages by real input: every piece from its shelf into its place on the raised chest lift.
    'leg_engine_storage_test',  # Aisles 1 and 5: loose EA parts on their shelves, EB prepared on its stand.
    'core_coils_rig_input_test',
    'core_latch_return_test',
    'core_socket_test',
    'core_ropes_test',
    'core_heart_input_test',
    'core_press_input_test',
    'core_lid_input_test',
    'core_hooks_input_test',
    'core_bodies_input_test',
    'core_door_input_test',
    'core_cover_input_test',
    'core_nose_input_test',
    'core_cradles_input_test',
    'core_upstands_input_test',
    'core_panel_input_test',
    'core_ring_input_test',
    'core_contact_input_test',
    'core_shell_input_test',  # The core shell by real input: INSERT, the narrow keel rail onto the saddles and off, all three pages, refusals, save and load.
    'core_first_recovery_test',
    'core_recovery_test',  # Fit the last pad and fly the built core, reloading in flight.
    'core_clamps_input_test',  # The core's lid clamps by real input: INSERT, the grip, Down and Up, every refusal, and what the backpack and the crane wait for.
    'core_crane_ends_test',  # The crane's bridge and yoke on the core: on from behind the flange, clear in its notches, over the rig and into the chest.
    'core_pages_lit_test',  # The core's delivery pages ridden end to end: every objective has a control or target lit on every frame.
    'core_storage_test',  # The power core's shelves and waiting rack: every part taken by real input, each finished piece on and off its place (W3b).
    'shelf_aim_test',  # Every stocked shelf: a first look at its card takes it, and 28 looks at its middle (split from core_storage_test).
    'shelf_aim_deep_test',  # The other half of those looks: the hips', the limbs', the core shell's and the legs' shelves.
    'hip_build_content_test',
    'hip_build_drive_test',
    'hip_order_freedom_test',
    'hold_report_test',
    'leg_content_test',
    'leg_rig_controls_test',
    'leg_rig_input_test',
    'leg_rig_dock_input_test',  # The built left leg to the hip, the empty rig home and the pallet recovered, by real input.
    'leg_turnover_input_test',  # The left leg turned rear up and back by its hand controls (design/legs/turnover.md).
    'foot_rig_dock_input_test',  # Every foot rig run at its own speed by real input: the foot from its cradle to the leg, a lift stopped by a press, an obstacle and walking off.
    'foot_rig_home_input_test',  # The same: off the seated foot and home.
    'foot_rig_pallet_input_test',  # The same: the empty pallet fetched home.
    'foot_rig_refusals_test',  # Both feet, the whole cycle: no refusal of the foot rig, the foot cradle or the leg clamp handles names a control that is refused itself; each leg turned over, every refusal followed until its control goes. To the built and turned left leg.
    'foot_rig_ghost_test',  # Launched as a player launches: the ghost is all the foot rig moves in each row of the left leg's steps, and none is left on another machine's (playtest 2026-12-24).
    'foot_rig_ghost_dock_test',  # The same rules through the left leg's docking and its pallet's way home.
    'foot_rig_ghost_right_test',  # The same: the right leg's steps.
    'foot_rig_ghost_cradle_test',  # The same: the foot rig raised under the finished foot.
    'leg_ride_dock_test',  # The dock button's two holds and lowering, and the leg cart ridden home, by real input (left leg).
    'leg_ride_dock_right_test',  # The same with the right leg.
    'leg_ride_out_test',  # The leg cart boarded and ridden to the bay, with stops and saves on the way, by real input (left leg).
    'leg_ride_out_right_test',  # The same with the right leg.
    'leg_clamp_handle_test',  # The leg clamps' sprung handle by real input: refusals, a short pull, release and grab at the hip, and the grab at the table that starts the right leg.
    'leg_clamp_handle_right_test',  # The same at the right leg's hip.
    'leg_holder_look_test',  # The drawn strongbacks, bay towers, hip clamp and braces pass through nothing in any state, both hands (rig look pass).
    'leg_station_look_test',  # The leg rig's drawn station clears the leg, foot rig, strongbacks and itself in every state; its budget (rig look).
    'leg_station_look_right_test',  # The same with the right leg on the rig.
    'leg_dock_cue_test',  # Every rig row of the left leg's docking chapter cues a control the player can find and aim at (playtest 2026-12-23).
    'leg_clamp_cue_test',  # Clamp the foot (T05): the foot clamp lift's row and every rig row after it cue their control.
    'knee_ram_input_test',  # The left knee axle driven home by hand: weak and whole swings, the view, the cap's gate, the ram coming and going.
    'knee_ram_input_right_test',  # The same on the right leg.
    'knee_ram_carry_test',  # The right axle held turned for its leg, in from every spot on its walkway; saved and reloaded there.
    'knee_ram_stops_test',  # The ram let go, paused, stood in the way of, saved and reloaded.
    'brace_slide_input_test',  # Both ankle braces slid home by hand (grab handle, snap and lock), cued row by row (rig redesign ⑧).
    'hip_rig_cue_test',  # Every hip rig row on the normal path cued and worked by hand: wheels, keel slide, plugs, waist locks, screws (rig redesign step 4).
    'hip_rig_look_test',  # The hip rig's drawn structure passes through nothing along every stroke: sockets turned and lifted, keel on the drawer, handles, coplanar faces, budget (rig look).
    'hip_rig_look_built_test',  # The same against the finished hip on the rig, and the hip lifted off through nothing.
    'hip_rig_look_core_insert_test',  # The core's insert, with the built core lying on it.
    'hip_rig_look_inserts_test',  # The same with each later module's insert on the rig, each standing on a drawn seat.
    'hip_rig_clear_test',  # The hip rig's saddles and jaws clear the waist's crane routes and hide no aim point through the hip build; the rear centre skirt goes in between them (2026-12-24).
    'joint_restraints_test',
    'shin_fit_test',  # The shin model, both hands, seats on the ankle and knee braces, the holder, its rack and the crane magnet, and none enters it (Leg 3D-03).
    'fork_fit_test',  # The knee fork's model, both hands, seats on the knee and beam braces, its rack and the crane's magnets; the knee stops, covers, guards and axle sit on it with their screws in its holes.
    'spar_fit_test',  # The upper-leg beam's model, both hands, seats on the flange braces, its rack and the crane's magnets, and clears its bolts and the docked hip stop cage and cylinders (Leg 3D-03).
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
    'manual_order_2_test', 'manual_order_3_test', 'manual_order_4_test', 'manual_order_5_test', 'manual_order_6_test',  # Its later parts.
    'knee_cylinder_bench_test',  # A knee cylinder built from its bare rod by real input: every place seen from the floor, the far side rolled round with R.
    'chamber_ride_test',
    'chamber_wedge_test',
    'chamber_second_test',  # The second chamber ring on stand H by hand: its catch pulled, turned level, its four screws in.
    'chamber_carry_test',
    'chamber_catch_test',
    'chamber_bed_test',
    'chamber_haul_test',
    'shelf_draw_input_test',  # Take each first piece out of its shelf from both distances.
    'shelf_draw_booster_input_test',  # The same pickups for the boosters.
    'chamber_swap_test',
    'swap_hands_test',  # The finished band and pump with something in the hands: refused, cut short or used up, each saved and loaded.
    'swap_hands_chamber_test',  # The same for the ring catch and the chamber with what goes into it.
    'chamber_jacket_test',  # The first chamber's cooling jacket and copper liner by hand: seals on the low bed, the jacket turned home, half turned over a load.
    'chamber_casing_test',  # The first chamber's air casing, its band drawn shut, and both crossover pipes by hand, their seals rolled on at the bed.
    'chamber_pipes_test', 'chamber_vanes_test',  # The first chamber's mounting ring, its guide vanes knocked home, and both pipes by hand, their nuts wound tight, one half wound over a load.
    'chamber_valve_test',  # The first chamber's main valve: its disc screwed in at the bed and swung open by hand, half way over a load, then the valve on the fuel elbow with staple and actuator.
    'chamber_turnover_test',  # The first chamber turned over by crane and its rings after it, with the rider's keys and the platform's held button; not turned, neither lands.
    'chamber_rings_on_test',  # The chamber rings turned level with R for the crane, and their sixteen screws from the floor, the hidden ones crouched.
    'floor_way_test',  # A hole hidden from one side of the low bed: the arrow leads round over the floor to where it shows.
    'chamber_swap_built_test',  # The second chamber built by hand up to its valve, and swapped for the finished one on the page that turns it over.
    'chamber_finished_test',  # The second chamber's stage as it loads: its Swap lit and arrowed to, then pressed.
    'axle_build_test',  # The first engine's first axle by real input: the nut spun down, half way over a load, its screws after it.
    'axle_swap_test',  # The service bed out of its well round a player who stands on it, the axle block's empty place, the second axle by the Swap.
    'flange_ride_test',  # The thrust frame's joint flange by crane from the plate rack onto the engine cart; two pins hold it there.
    'axle_ride_test',  # Both finished axles by crane from their block onto the joint flange, laid down in the air on the way.
    'frame_beams_test',  # The cross beams slid down their slots by hand, the dowels tapped in and the screws.
    'frame_pipe_test',  # The fuel pipe pushed home on its seal and the rear socket screwed into its housing, each let go half way.
    'service_ride_test',  # The first chamber by crane onto the service bed, its four shoes slid in under it by hand before the magnets let go.
    'engine_trips_test',  # No later trip's platform comes down where the finished first engine stands.
    'joined_ride_test',  # The first chamber by crane onto the pump, its shoes pulled out first, and on the magnets until the last big screw.
    'shoes_guard_test',  # Over the service bed the chamber never hangs on nothing: shoes only after the grip, magnets until it stands on them again.
    'flange_screws_test',  # The chamber's six flange screws and the corner one wound in from the floor, the chamber on the crane.
    'barrel_test',  # The barrel's halves pushed in and its seam pins.
    'barrel_screws_test',  # Its washers and twelve big screws, the chamber on the crane.
    'engine_leads_test',  # The first engine's socket blocks, three leads plugged in, armour ring and its tapped dowels.
    'engine_covers_test',  # The turbine's last spin through a window, then both windows closed with quarter-turn studs.
    'turbine_way_test',  # From every side of the cart the arrow leads to where the last spin's turbine shows, then points up at it.
    'chamber_ports_test',  # Six flange screws, the clip nut and the actuator lead into the hanging chamber's ports, from under it.
    'frame_pump_test',  # The finished pump by hand onto its brackets, and the loom pressed into five clips.
    'frame_brackets_test',  # The fuel elbow pushed into the pipe on its seal, and the three pump brackets with their screws.
    'base_ride_test',  # The base plate by crane from under the first flange's empty rests, over the air way's end onto the frame.
    'frame_build_test',  # The fuel plug, its spring ring, the power plug and the air way into the flange by hand, from the floor round the cart.
    'fuel_plug_test',  # The first engine's fuel plug: its spring holds the rest up until the seat ring is screwed down, half way over a load; the valve pressed and let go.
    'chamber_injector_test',  # The first chamber's air swirler, injectors and igniters by hand; the bare swirler and the early plate refused.
    'pump_carry_test',
    'pump_wheel_test',
    'pump_bearings_test',
    'pump_spin_test',
    'pump_volute_test',
    'pump_elbow_test',
    'pump_hot_test',
    'pump_swap_test',
    'pump_sweep_test',
    'band_carry_test',
    'band_shoes_test',
    'band_link_test',
    'band_guide_test',
    'band_grip_test',
    'band_swap_test',
    'leg_engine_bench_test',  # A calf engine from its bare bulkhead to the crank's first turn by real input: every place seen from the bench's front, turned only where the page says so; saved and lifted.
    'leg_engine_throttle_test',  # The same engine from its metering valves to the carbon lining; the plug's rings go on at the next bench and it is carried over.
    'leg_engine_interlock_test',  # Free spring return before the chamber is pinned, proof with it secured and retest.
    'leg_engine_chamber_test',  # Its chamber sealed, carried over and pinned all round; the throat opened by the knob and shut by its spring; saved.
    'leg_engine_bell_test',  # Its bell from the bare liner on the next bench to the clamp round its joint.
    'leg_engine_trolley_test',  # The twelve carbon bricks on one parts trolley, from aisle 1 to the engine on the bench.
    'leg_engine_arc_test',  # The manual's turn arc on the half-built engine, followed by hand until each place is in sight.
    'calf_engine_ride_test',  # Ridden pickup, tipped approach, release and the ring screws on both real engines.
    'leg_engine_head_test',  # Its belt, motor, ignition, cover and valve block, then turned upright for crane pickup.
    # Split from the coil suites.
    'rack_last_coil_input_test',  # The last untouched coil at the rack: built by hand, swapped, parts taken off the floor and the trolley, refused by name.
    'coil_bench_room_input_test',  # Room on the benches: what to move glows, then where it goes; never a stand in the locked room.
    'coil_cap_input_test',  # The earth cap built and locked by drag; its locks and a supplied lead's saved and reloaded.
    'coil_winding_save_input_test',  # The inner layer part wound, saved and reloaded by real input, then stopped at twelve.
    'coil_terminals_input_test',  # The first coil's two terminals pushed in and screwed down by real input.
    'service_block_input_test',  # The leg's service block, clips and service loop carried up the walkways and bolted on by hand, front up.
    'chest_services_input_test',  # Both chest service plugs from their drawer to the hip's side from the rear ropes, by keys and mouse; the manual goes on.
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
    'head_closure_test',
    'head_crane_test',
    'head_preflight_test',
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
    'chamber_bed_test': 'booster_chambers',
    'chamber_haul_test': 'booster_chambers',
    'chamber_swap_test': 'booster_chambers',
    'swap_hands_test': 'booster_bands',
    'swap_hands_chamber_test': 'booster_rings',
    'chamber_jacket_test': 'booster_chambers',
    'chamber_injector_test': 'booster_injectors',
    'chamber_casing_test': 'booster_casing',
    'chamber_pipes_test': 'booster_pipes', 'chamber_vanes_test': 'booster_pipes',
    'chamber_valve_test': 'booster_valve',
    'chamber_turnover_test': 'booster_turnover',
    'chamber_rings_on_test': 'booster_over',
    'floor_way_test': 'booster_over',
    'chamber_swap_built_test': 'booster_valved',
    'chamber_finished_test': 'booster_chamber_second',
    'axle_build_test': 'booster_axles',
    'axle_swap_test': 'booster_axles',
    'fuel_plug_test': 'booster_axles',
    'flange_ride_test': 'booster_frame',
    'frame_build_test': 'booster_flange',
    'axle_ride_test': 'booster_piped',
    'frame_beams_test': 'booster_beams',
    'frame_pipe_test': 'booster_beamed',
    'base_ride_test': 'booster_sealed',
    'frame_brackets_test': 'booster_based',
    'frame_pump_test': 'booster_engine_pump',
    'service_ride_test': 'booster_engine_chamber',
    'chamber_ports_test': 'booster_served',
    'joined_ride_test': 'booster_hung',
    'shoes_guard_test': 'booster_hung',
    'engine_trips_test': 'backpack',
    'flange_screws_test': 'booster_landed',
    'barrel_test': 'booster_met',
    'barrel_screws_test': 'booster_barrelled',
    'engine_leads_test': 'booster_covers',
    'engine_covers_test': 'booster_armoured',
    'turbine_way_test': 'booster_armoured',
    'chamber_ride_test': 'booster_rings',
    'chamber_wedge_test': 'booster_rings',
    'chamber_second_test': 'booster_rings',
    'core_pages_lit_test': 'core',
    'core_crane_ends_test': 'core',
    'core_clamps_input_test': 'core_shell',
    'core_coils_rig_input_test': 'core_coils',
    'core_latch_return_test': 'core_door',
    'core_socket_test': 'core_heart',
    'core_ropes_test': 'backpack',
    'core_heart_input_test': 'core_heart',
    'core_press_input_test': 'core_close',
    'core_lid_input_test': 'core_close',
    'core_hooks_input_test': 'core_close',
    'core_bodies_input_test': 'core_close',
    'core_door_input_test': 'core_door',
    'core_cover_input_test': 'core_coils',
    'core_nose_input_test': 'core_shell',
    'core_cradles_input_test': 'core_shell',
    'core_upstands_input_test': 'core_shell',
    'core_panel_input_test': 'core_shell',
    'core_ring_input_test': 'core_shell',
    'core_contact_input_test': 'core_shell',
    'core_shell_input_test': 'core_shell',
    'core_first_recovery_test': 'core',
    'core_recovery_test': 'core_close',
    'hangar_shell_clear_test': 'foot',
    'core_build_content_test': 'core_coils',
    'coil_winder_input_test': 'core_coils',
    'coil_winding_input_test': 'core_coils',
    'coil_outer_input_test': 'core_coils',
    'coil_second_input_test': 'core_coils',
    'coil_winder_finish_input_test': 'core_coils',
    'coil_leads_input_test': 'core_coils',
    'coil_bench_room_input_test': 'core_coils',
    'coil_cap_input_test': 'core_coils',
    'coil_winding_save_input_test': 'core_coils',
    'coil_terminals_input_test': 'core_coils',
    'rack_coil_input_test': 'core_coils',
    'rack_lead_input_test': 'core_coils',
    'rack_last_coil_input_test': 'core_coils',
    'crane_ride_test': 'pelvis',
    'crane_ride_landing_test': 'pelvis_flight',
    'crane_ride_release_test': 'pelvis_seated',
    'crane_ride_routes_test': 'left_leg_build',
    'crane_ride_clearance_test': 'foot',
    'chest_base_input_test': 'chest_base',
    'chest_base_cross_input_test': 'chest_base',
    'chest_base_hoist_input_test': 'chest_base',
    'chest_base_posts_input_test': 'chest_base',
    'chest_base_trolley_input_test': 'chest_base',
    'chest_base_hand_input_test': 'chest_base',
    'chest_base_track_input_test': 'chest_base',
    'chest_base_stops_input_test': 'chest_base',
    'chest_base_bearers_input_test': 'chest_base',
    'chest_base_beams_input_test': 'chest_base',
    'chest_base_deck_input_test': 'chest_base',
    'chest_base_down_input_test': 'chest_base',
    'mount_deck_test': 'chest_mounts',
    'chest_ribs_crane_input_test': 'chest_ribs',
    'chest_forks_crane_input_test': 'chest_ribs',
    'chest_ribs_hoist_input_test': 'chest_ribs',
    'chest_hoist_deck_input_test': 'chest_ribs',
    'chest_knees_hoist_input_test': 'chest_ribs',
    'chest_spine_hoist_input_test': 'chest_ribs',
    'chest_ribs_trolley_input_test': 'chest_ribs',
    'chest_ribs_hand_input_test': 'chest_ribs',
    'chest_spine_hand_input_test': 'chest_ribs',
    'chest_stands_input_test': 'chest_beam',
    'chest_beam_crane_input_test': 'chest_beam',
    'chest_beam_hoist_input_test': 'chest_beam',
    'chest_beam_pad_input_test': 'chest_beam',
    'chest_beam_back_input_test': 'chest_beam',
    'chest_beam_rails_input_test': 'chest_beam',
    'chest_beam_second_rail_input_test': 'chest_beam',
    'chest_beam_hand_input_test': 'chest_beam',
    'chest_beam_fixings_input_test': 'chest_beam',
    'chest_frame_crane_input_test': 'chest_frame',
    'chest_bands_crane_input_test': 'chest_frame',
    'chest_rail_crane_input_test': 'chest_frame',
    'chest_frame_hoist_input_test': 'chest_frame',
    'chest_rear_hoist_input_test': 'chest_frame',
    'chest_rail_hoist_input_test': 'chest_frame', 'chest_rail_lower_input_test': 'chest_frame',
    'chest_frame_hand_input_test': 'chest_frame',
    'chest_rail_hand_input_test': 'chest_frame',
    'chest_posts_input_test': 'chest_covers',
    'chest_rear_posts_input_test': 'chest_covers',
    'chest_pads_hoist_input_test': 'chest_covers',
    'chest_covers_trolley_input_test': 'chest_covers',
    'chest_covers_hand_input_test': 'chest_covers', 'chest_lower_pads_input_test': 'chest_covers',
    'chest_lids_hand_input_test': 'chest_covers',
    'chest_neck_hand_input_test': 'chest_neck',
    'chest_nest_hand_input_test': 'chest_neck',
    'chest_neck_hoist_input_test': 'chest_neck',
    'chest_cross_webs_hoist_input_test': 'chest_neck',
    'chest_neck_carrier_input_test': 'chest_neck',
    'chest_neck_crane_input_test': 'chest_neck',
    'chest_neck_trolley_input_test': 'chest_neck',
    'chest_ring_nut_input_test': 'chest_neck',
    'chest_walls_hand_input_test': 'chest_neck_walls',
    'chest_window_hand_input_test': 'chest_neck_walls',
    'chest_walls_hoist_input_test': 'chest_neck_walls',
    'chest_second_wall_hoist_input_test': 'chest_neck_walls',
    'chest_wall_aside_hoist_input_test': 'chest_neck_walls',
    'chest_neck_cover_input_test': 'chest_neck_walls',
    'chest_dock_route_input_test': 'chest_dock_cables',
    'chest_cage_push_rods_input_test': 'chest_dock_cage',
    'chest_cage_bow_screws_input_test': 'chest_dock_cage',
    'chest_cage_draw_input_test': 'chest_dock_cage',
    'chest_dock_pull_input_test': 'chest_dock_cables',
    'chest_dock_far_input_test': 'chest_dock_cables',
    'chest_dock_jaws_input_test': 'chest_dock_cables',
    'chest_dock_sleeves_input_test': 'chest_dock_cables',
    'chest_dock_across_input_test': 'chest_dock_cables',
    'chest_dock_plugs_input_test': 'chest_dock_cables',
    'chest_dock_knobs_input_test': 'chest_dock_cables',
    'chest_dock_front_ends_input_test': 'chest_dock_cables',
    'chest_rails_chairs_input_test': 'chest_dock_rails',
    'chest_rails_narrow_input_test': 'chest_dock_rails',
    'chest_rails_wide_input_test': 'chest_dock_rails',
    'chest_rails_insert_input_test': 'chest_dock_rails',
    'chest_rails_start_left_input_test': 'chest_dock_rails',
    'chest_rails_start_right_input_test': 'chest_dock_rails',
    'chest_rails_contacts_input_test': 'chest_dock_rails',
    'chest_rails_shutter_input_test': 'chest_dock_rails',
    'chest_rails_arms_input_test': 'chest_dock_rails',
    'chest_rails_arm_screws_input_test': 'chest_dock_rails',
    'chest_rails_nose_input_test': 'chest_dock_rails',
    'chest_rails_gauge_input_test': 'chest_dock_rails',
    'chest_rails_tight_input_test': 'chest_dock_rails',
    'chest_rails_wear_input_test': 'chest_dock_rails',
    'chest_rails_tight_front_input_test': 'chest_dock_rails',
    'chest_rails_tight_rear_input_test': 'chest_dock_rails',
    'chest_rails_tight_ring_input_test': 'chest_dock_rails',
    'chest_cage_shoes_input_test': 'chest_dock_cage',
    'chest_cage_front_input_test': 'chest_dock_cage',
    'chest_cage_rear_input_test': 'chest_dock_cage',
    'chest_cage_bows_input_test': 'chest_dock_cage',
    'chest_cage_trolley_input_test': 'chest_dock_cage',
    'chest_cage_rods_input_test': 'chest_dock_cage',
    'chest_cage_nuts_input_test': 'chest_dock_cage',
    'chest_cage_tubes_input_test': 'chest_dock_cage',
    'chest_cage_ring_input_test': 'chest_dock_cage',
    'chest_cage_laps_input_test': 'chest_dock_cage',
    'chest_cage_bosses_input_test': 'chest_dock_cage',
    'chest_cage_bumpers_input_test': 'chest_dock_cage',
    'chest_cage_seal_input_test': 'chest_dock_cage',
    'chest_cage_hang_input_test': 'chest_dock_cage',
    'chest_dock_plug_input_test': 'chest_dock_cables',
    'chest_dock_sockets_input_test': 'chest_dock_cables',
    'chest_dock_shoulder_input_test': 'chest_dock_cables',
    'chest_dock_runs_input_test': 'chest_dock_cables',
    'chest_dock_front_input_test': 'chest_dock_cables',
    'chest_dock_branches_input_test': 'chest_dock_cables',
    'chest_dock_coils_input_test': 'chest_dock_cables',
    'chest_foot_hand_input_test': 'chest_neck_on',
    'chest_foot_crane_input_test': 'chest_neck_on',
    'chest_neck_on_crane_input_test': 'chest_neck_on',
    'swap_hands_mount_test': 'chest_mounts',
    "head_hub_input_test": "head_frame",
    "head_posts_input_test": "head_frame",
    "head_rails_input_test": "head_frame",
    "head_gates_input_test": "head_frame",
    "head_shelf_input_test": "head_frame",
    "head_braces_input_test": "head_frame",
    "head_tub_input_test": "head_signals",
    "head_boards_input_test": "head_signals",
    "head_fan_input_test": "head_signals",
    "head_lid_input_test": "head_signals",
    "head_cable_input_test": "head_signals",
    "head_clips_input_test": "head_signals_p12",
    "head_keepers_input_test": "head_signals_p13",
    "head_jaw_input_test": "head_arms_p4",
    "head_second_catch_input_test": "head_arms_p6",
    "head_releases_input_test": "head_arms_p7",
    "head_right_hoops_input_test": "head_arms_p8",
    "head_right_hang_input_test": "head_arms_p9",
    "head_left_hoops_input_test": "head_arms_p10",
    "head_left_hang_input_test": "head_arms_p11",
    "head_seats_input_test": "head_arms",
    "head_hook_input_test": "head_arms",
    "head_lugs_input_test": "head_arms",
    'pedal_air_test': 'cockpit_pedals',
    'pedal_finish_test': 'cockpit_pedals',
    'pedal_save_test': 'cockpit_pedals',
    'pedal_stage_test': 'cockpit_pedals',
    'pedal_reload_test': 'cockpit_pedals',
    'pedal_plate_test': 'cockpit_pedals', 'pedal_stomp_test': 'cockpit_pedals',
    "eye_start_test": "head_eye",
    "eye_bench_test": "head_sensors",
    "finger_motors_test": "arm_finger",
    "finger_gears_test": "arm_finger",
    "finger_wheels_test": "arm_finger",
    "finger_cheeks_test": "arm_finger",
    "finger_screws_test": "arm_finger",
    "finger_pins_test": "arm_finger",
    "finger_curl_test": "arm_finger",
    "finger_lead_test": "arm_finger",
    "finger_pads_test": "arm_finger",
    "finger_finish_test": "arm_finger",
    "finger_plates_test": "arm_finger",
    "range_foot_test": "head_range",
    "range_swing_test": "head_range",
    "range_window_test": "head_range",
    "range_housing_test": "head_range",
    "range_prism_test": "head_range",
    "range_aim_test": "head_range",
    "range_tubes_test": "head_range",
    "range_mast_test": "head_range",
    "range_hinge_test": "head_range",
    "eye_iris_test": "foot",
    "eye_worm_test": "foot",
    "eye_storage_test": "foot",
    "eye_first_look_test": "foot",
    "eye_signal_test": "foot",
    "eye_lamps_test": "foot",
    "eye_housing_test": "foot",
    "eye_rods_test": "foot",
    "eye_focus_test": "foot",
    "eye_board_test": "foot",
    "eye_barrel_test": "foot",
    'mount_bench_test': 'foot',
    'seat_struts_test': 'cockpit_seat',
    'seat_rails_test': 'cockpit_seat',
    'seat_locks_test': 'cockpit_seat',
    'seat_slide_test': 'cockpit_seat',
    'seat_frame_test': 'cockpit_seat',
    'seat_harness_test': 'cockpit_seat',
    'seat_headrest_test': 'cockpit_seat',
    'seat_buckle_test': 'cockpit_seat',
    'seat_sit_test': 'cockpit_seat',
    'seat_back_test': 'cockpit_seat',
    'seat_web_test': 'cockpit_seat',
    'seat_reel_test': 'cockpit_seat',
    'chest_turn_input_test': 'chest_turn',
    'chest_turn_drum_hoist_input_test': 'chest_turn',
    'chest_turn_plate_hoist_input_test': 'chest_turn',
    'chest_turn_drum_route_input_test': 'chest_turn',
    'chest_turn_drum_corner_input_test': 'chest_turn',
    'chest_turn_plate_route_input_test': 'chest_turn',
    'chest_turn_plate_corner_input_test': 'chest_turn',
    'chest_turn_drum_input_test': 'chest_turn',
    'chest_turn_race_input_test': 'chest_turn',
    'chest_turn_stops_input_test': 'chest_turn',
    'chest_turn_planets_input_test': 'chest_turn',
    'chest_turn_tongue_input_test': 'chest_turn',
    'chest_turn_brake_input_test': 'chest_turn',
    'chest_hub_input_test': 'foot', 'chest_hub_brake_input_test': 'foot', 'chest_hub_power_input_test': 'foot',
    'mount_latch_test': 'foot',
    'chest_base_ledges_input_test': 'chest_base',
    'chest_base_spine_input_test': 'chest_base', 'chest_base_heads_input_test': 'chest_base',
    'chest_base_legs_input_test': 'chest_base',
    'chest_base_refusals_input_test': 'chest_base',
    'chest_lift_ground_test': 'foot',
    'chest_lift_guard_input_test': 'foot',
    'chest_lift_input_test': 'foot',
    'floor_hoist_edge_input_test': 'foot',
    'floor_hoist_input_test': 'foot',
    'floor_hoist_rack_input_test': 'foot',
    'floor_hoist_stops_input_test': 'foot',
    'crane_ride_hip_frame_test': 'hip_frame',
    'crane_ride_hip_waist_test': 'hip_waist',
    'crane_ride_legs_test': 'left_leg_build',
    'crane_ride_right_leg_test': 'right_leg_build',
    'crane_ride_arm_rig_test': 'left_arm',
    'arm_preflight_test': 'left_arm',
    'crane_ride_arm_store_test': 'right_arm',
    'crane_ride_pauldrons_test': 'pauldrons',
    'crane_ride_head_test': 'head',
    'crane_ride_crown_test': 'head_sensors',
    'crane_teleporter_test': 'pelvis',
    'crane_teleport_test': 'pelvis',
    'crane_teleport_input_test': 'left_leg_build',
    'crane_keys_test': 'pelvis',
    'crane_console_refusal_test': 'left_leg_dock',
    'crane_controls_test': 'foot',
    'crane_neck_controls_test': 'chest_neck',
    'parts_trolley_test': 'foot',
    'parts_trolley_look_test': 'foot',
    'parts_trolley_floor_test': 'foot',
    'parts_trolley_input_test': 'foot',
    'leg_engine_trolley_test': 'foot',
    'parts_trolley_machines_test': 'left_leg_build',
    'parts_trolley_cart_test': 'left_leg_dock',
    'foot_rig_test': 'actuator',
    'foot_aim_visibility_test': 'foot',
    'leg_aim_visibility_test': 'left_leg_build',
    'leg_aim_visibility_right_test': 'right_leg_build',
    'shin_wiring_input_test': 'left_leg_build',
    'leg_armour_input_test': 'left_leg_build',
    'leg_armour_knee_input_test': 'left_leg_build',
    'calf_armour_input_test': 'left_leg_build',
    'knee_bracket_input_test': 'left_leg_build',
    'calf_engine_ride_test': 'left_calf',
    'rear_up_ride_test': 'left_leg_build',
    'rear_up_return_test': 'left_leg_build',
    'leg_save_test': 'left_leg_build',
    'leg_save_docked_test': 'hip_cylinders_a',
    'leg_armour_gantry_test': 'left_leg_hung',
    'leg_armour_ride_test': 'left_leg_hung',
    'gantry_bracket_input_test': 'left_leg_hung',
    'front_plate_input_test': 'left_leg_plated',
    'hip_cylinder_aim_visibility_test': 'hip_cylinders_a',
    'knee_cylinder_bench_test': 'left_leg_build',
    'knee_cylinder_fit_test': 'left_leg_build',
    'service_block_input_test': 'left_leg_build',
    'walkway_fetch_input_test': 'left_leg_build',
    'cylinder_bench_room_input_test': 'hip_cylinders_a',
    'cylinder_set_down_input_test': 'hip_cylinders_a',
    'save_player_place_test': 'pelvis',
    'foot_rig_crane_input_test': 'right_leg_build',
    'coil_strap_tilt_input_test': 'core_coils',
    'work_turn_input_test': 'core_coils',
    'adapter_stand_input_test': 'actuator',
    'keel_manifold_input_test': 'hip_frame',
    'bridge_input_test': 'left_calf',
    'shroud_input_test': 'left_calf',
    'walkway_recovery_input_test': 'left_leg_dock',
    'rear_lug_input_test': 'left_leg_build',
    'manifold_input_test': 'left_leg_build',
    'thigh_lines_input_test': 'left_leg_build',
    'knee_feed_input_test': 'left_leg_build',
    'lower_feeds_input_test': 'left_leg_build',
    'engine_feeds_input_test': 'left_calf',
    'knee_harness_input_test': 'left_leg_build',
    'thigh_clamps_input_test': 'left_leg_build',
    'line_couplings_input_test': 'left_leg_build',
    'coupling_return_input_test': 'left_leg_build',
    'hose_ends_input_test': 'left_calf',
    'hip_build_drive_test': 'hip_frame',
    'leg_rig_input_test': 'left_leg_build',
    'leg_rig_dock_input_test': 'left_leg_dock',
    'foot_rig_dock_input_test': 'left_leg_build',
    'foot_rig_home_input_test': 'left_leg_build',
    'foot_rig_pallet_input_test': 'right_leg_build',
    'foot_rig_refusals_test': 'foot_drives',
    'foot_rig_refusals_dock_test': 'left_leg_dock',
    'foot_rig_refusals_right_dock_test': 'right_leg_dock',
    'calf_armour_outer_input_test': 'left_leg_build',
    'foot_rig_ghost_test': 'left_leg_build',
    'foot_rig_ghost_dock_test': 'hip_cylinders_a',
    'backpack_struts_input_test': 'backpack',
    'keeper_rope_input_test': 'backpack',
    'drive_keeper_input_test': 'left_arm',
    'chest_services_input_test': 'chest',
    'foot_rig_ghost_right_test': 'right_leg_build',
    'foot_rig_ghost_cradle_test': 'foot_sole',
    'leg_ride_dock_test': 'left_leg_dock',
    'leg_ride_out_test': 'left_leg_dock',
    'leg_turnover_input_test': 'left_leg_dock',
    'leg_ride_dock_right_test': 'right_leg_dock',
    'leg_ride_out_right_test': 'right_leg_dock',
    'leg_clamp_handle_test': 'left_leg_dock',
    'leg_clamp_handle_right_test': 'right_leg_dock',
    'leg_dock_cue_test': 'left_leg_dock',
    'leg_holder_look_test': 'left_leg_dock',
    'leg_station_look_test': 'left_leg_dock',
    'leg_station_look_right_test': 'right_leg_dock',
    'leg_clamp_cue_test': 'left_leg_build',
    'knee_ram_input_test': 'left_knee_axle',
    'knee_ram_input_right_test': 'right_knee_axle',
    'knee_ram_carry_test': 'right_knee_axle',
    'knee_ram_stops_test': 'left_knee_axle',
    'brace_slide_input_test': 'left_leg_build',
    'hip_rig_cue_test': 'hip_frame',
    'hip_rig_look_test': 'hip_frame',
    'hip_rig_look_built_test': 'pelvis',
    'hip_rig_look_core_insert_test': 'core_close',
    'hip_rig_look_inserts_test': 'pelvis',
    'hip_rig_clear_test': 'hip_frame',
    'foot_jig_input_test': 'foot_drives',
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
    'cue_foot': 'foot:1:9',
    'cue_foot_end': 'foot:10:9999',
    'cue_actuator_1': 'actuator:1:14',
    'cue_actuator_2': 'actuator:15:9999',
    'cue_foot_drives_1': 'foot_drives:1:16',
    'cue_foot_drives_2': 'foot_drives:17:25',
    'cue_foot_drives_3': 'foot_drives:26:9999',
    'cue_foot_sole_1': 'foot_sole:1:9',
    'cue_foot_sole_2': 'foot_sole:10:9999',
    'cue_hip_frame': 'hip_frame',
    'cue_hip_waist_1': 'hip_waist:1:9',
    'cue_hip_waist_2': 'hip_waist:10:9999',
    'cue_hip_armour': 'hip_armour',
    'cue_pelvis': 'pelvis',
    'cue_left_leg_build_1': 'left_leg_build:1:9',
    'cue_left_leg_build_2': 'left_leg_build:10:17',
    'cue_left_leg_build_3': 'left_leg_build:18:21',
    'cue_left_leg_build_4': 'left_leg_build:22:35:left_leg_lugged',
    'cue_left_leg_build_5': 'left_leg_build:36:40:left_leg_lugged',
    'cue_left_leg_build_5_end': 'left_leg_build:41:45:left_leg_lugged',
    'cue_left_leg_build_6': 'left_leg_build:46:49:left_leg_lugged',
    'cue_left_leg_build_6_end': 'left_leg_build:50:53:left_leg_lugged',
    'cue_left_leg_build_7': 'left_leg_build:54:9999:left_leg_lugged',
    'cue_left_calf_1': 'left_calf:1:3',
    'cue_left_calf_2': 'left_calf:4:8',
    'cue_left_calf_3': 'left_calf:9:10',
    'cue_left_calf_4': 'left_calf:11:12',
    'cue_left_calf_5': 'left_calf:13:15',
    'cue_left_calf_6': 'left_calf:16:18',
    'cue_left_calf_7': 'left_calf:19:20',
    'cue_left_calf_8': 'left_calf:21:23',
    'cue_left_calf_9': 'left_calf:24:26',
    'cue_left_calf_10': 'left_calf:27:28',
    'cue_left_calf_11': 'left_calf:29:9999',
    'cue_hip_cylinders_a': 'hip_cylinders_a',
    'cue_left_leg_dock_1': 'left_leg_dock:1:10',
    'cue_left_leg_dock_2': 'left_leg_dock:11:22',
    'cue_left_leg_dock_3': 'left_leg_dock:23:9999:left_leg_plated',
    'cue_right_leg_build_1': 'right_leg_build:1:7',
    'cue_right_leg_build_2': 'right_leg_build:8:9999',
    'cue_hip_cylinders_b': 'hip_cylinders_b',
    'cue_right_leg_dock_1': 'right_leg_dock:1:10',
    'cue_right_leg_dock_2': 'right_leg_dock:11:9999',
    'cue_chest': 'chest',
    'cue_chest_base': 'chest_base',
    'cue_chest_base_legs_1': 'chest_base_legs:1:9',
    'cue_chest_base_legs_2': 'chest_base_legs:10:9999',
    'cue_chest_base_floor_1': 'chest_base_floor:1:9',
    'cue_chest_base_floor_2': 'chest_base_floor:10:9999',
    'cue_cockpit_pedals_1': 'cockpit_pedals:1:4',
    'cue_cockpit_pedals_2': 'cockpit_pedals:5:10',
    'cue_cockpit_pedals_3': 'cockpit_pedals:11:9999',
    'cue_chest_mounts_1': 'chest_mounts:1:8',
    'cue_chest_mounts_2': 'chest_mounts:9:16',
    'cue_chest_mounts_3': 'chest_mounts:17:24',
    'cue_chest_mounts_4': 'chest_mounts:25:9999',
    'cue_cockpit_seat_1': 'cockpit_seat:1:3',
    'cue_cockpit_seat_1b': 'cockpit_seat:4:6',
    'cue_cockpit_seat_2': 'cockpit_seat:7:11',
    'cue_cockpit_seat_3': 'cockpit_seat:12:13',
    'cue_cockpit_seat_3b': 'cockpit_seat:14:15',
    'cue_cockpit_seat_4': 'cockpit_seat:16:17',
    'cue_cockpit_seat_4b': 'cockpit_seat:18:19',
    'cue_cockpit_seat_5': 'cockpit_seat:20:20',
    'cue_cockpit_seat_5b': 'cockpit_seat:21:22',
    'cue_cockpit_seat_6': 'cockpit_seat:23:25',
    'cue_cockpit_seat_7': 'cockpit_seat:26:28',
    'cue_cockpit_seat_8': 'cockpit_seat:29:30',
    'cue_cockpit_seat_9': 'cockpit_seat:31:32',
    'cue_cockpit_seat_9b': 'cockpit_seat:33:33',
    'cue_cockpit_seat_10': 'cockpit_seat:34:9999',
    "cue_finger_1": "arm_finger:1:4",
    "cue_finger_2": "arm_finger:5:8",
    "cue_finger_3": "arm_finger:9:9999",
    "cue_head_frame_1": "head_frame:1:2",
    "cue_head_frame_2": "head_frame:3:4",
    "cue_head_frame_3": "head_frame:5:6:head_frame_p5",
    "cue_head_frame_4": "head_frame:7:7:head_frame_p7",
    "cue_head_frame_5": "head_frame:8:9999:head_frame_p8",
    "cue_head_signals_1": "head_signals:1:2",
    "cue_head_signals_2": "head_signals:3:5",
    "cue_head_signals_3": "head_signals:6:7:head_signals_p6",
    "cue_head_signals_4": "head_signals:8:9:head_signals_p8",
    "cue_head_signals_5": "head_signals:10:11:head_signals_p10",
    "cue_head_signals_6": "head_signals:12:9999:head_signals_p12",
    "cue_head_arms_1": "head_arms:1:2",
    "cue_head_arms_2": "head_arms:3:3",
    "cue_head_arms_3": "head_arms:4:5:head_arms_p4",
    "cue_head_arms_4": "head_arms:6:7:head_arms_p6",
    "cue_head_arms_5": "head_arms:8:9:head_arms_p8",
    "cue_head_arms_6": "head_arms:10:9999:head_arms_p10",
    "cue_head_eye_1": "head_eye:1:7",
    "cue_head_eye_2": "head_eye:8:13",
    "cue_head_eye_3": "head_eye:14:9999",
    "cue_head_range_1": "head_range:1:1",
    "cue_head_range_5": "head_range:11:9999",
    "cue_head_range_4": "head_range:9:10",
    "cue_head_range_3": "head_range:5:8",
    "cue_head_range_2": "head_range:2:4",
    'cue_chest_ribs_1': 'chest_ribs:1:5',
    'cue_chest_ribs_2': 'chest_ribs:6:9999',
    'cue_chest_beam_1': 'chest_beam:1:7',
    'cue_chest_beam_2': 'chest_beam:8:9999',
    'cue_chest_frame_1': 'chest_frame:1:4',
    'cue_chest_frame_2': 'chest_frame:5:9999',
    'cue_chest_covers_1': 'chest_covers:1:6',
    'cue_chest_covers_2': 'chest_covers:7:9999',
    'cue_chest_neck_1': 'chest_neck:1:6',
    'cue_chest_neck_2': 'chest_neck:7:9999',
    'cue_chest_neck_walls_1': 'chest_neck_walls:1:9999',
    'cue_chest_dock_rails_1': 'chest_dock_rails:1:1',
    'cue_chest_dock_rails_2': 'chest_dock_rails:2:2',
    'cue_chest_dock_rails_3': 'chest_dock_rails:3:3',
    'cue_chest_dock_rails_4': 'chest_dock_rails:4:4',
    'cue_chest_dock_rails_5': 'chest_dock_rails:5:5',
    'cue_chest_dock_rails_6': 'chest_dock_rails:6:6',
    'cue_chest_dock_rails_7': 'chest_dock_rails:7:7',
    'cue_chest_dock_rails_8': 'chest_dock_rails:8:8',
    'cue_chest_dock_rails_9': 'chest_dock_rails:9:9',
    'cue_chest_dock_rails_10': 'chest_dock_rails:10:10:chest_dock_rails:0:5',
    'cue_chest_dock_rails_10_front': 'chest_dock_rails:10:10:chest_dock_rails:5:10',
    'cue_chest_dock_rails_10_rear': 'chest_dock_rails:10:10:chest_dock_rails:10:15',
    'cue_chest_dock_rails_10_ring': 'chest_dock_rails:10:10:chest_dock_rails:15:20',
    'cue_chest_dock_rails_11': 'chest_dock_rails:11:11',
    'cue_chest_dock_cage_1': 'chest_dock_cage:1:1',
    'cue_chest_dock_cage_2': 'chest_dock_cage:2:2:chest_dock_cage:0:10',
    'cue_chest_dock_cage_2_end': 'chest_dock_cage:2:2:chest_dock_cage:10:9999',
    'cue_chest_dock_cage_3': 'chest_dock_cage:3:3',
    'cue_chest_dock_cage_4': 'chest_dock_cage:4:4:chest_dock_cage:0:9',
    'cue_chest_dock_cage_4_end': 'chest_dock_cage:4:4:chest_dock_cage:9:9999',
    'cue_chest_dock_cage_5': 'chest_dock_cage:5:5',
    'cue_chest_dock_cage_6': 'chest_dock_cage:6:6',
    'cue_chest_dock_cage_7': 'chest_dock_cage:7:7',
    'cue_chest_dock_cage_8': 'chest_dock_cage:8:8:chest_dock_cage:0:12',
    'cue_chest_dock_cage_8_end': 'chest_dock_cage:8:8:chest_dock_cage:12:9999',
    'cue_chest_dock_cage_9': 'chest_dock_cage:9:9:chest_dock_cage:0:6',
    'cue_chest_dock_cage_9_end': 'chest_dock_cage:9:9:chest_dock_cage:6:9999',
    'cue_chest_dock_cables_1': 'chest_dock_cables:1:2',
    'cue_chest_dock_cables_3': 'chest_dock_cables:3:4',
    'cue_chest_dock_cables_5': 'chest_dock_cables:5:6',
    'cue_chest_dock_cables_7': 'chest_dock_cables:7:8',
    'cue_chest_neck_on_1': 'chest_neck_on:1:9999',
    'cue_core_shell': 'core_shell:1:6',
    'cue_core_shell_beds': 'core_shell:7:11',
    'cue_core_shell_panel': 'core_shell:12:15',
    'cue_core_shell_ring': 'core_shell:16:20',
    'cue_core_shell_ring_end': 'core_shell:21:25',
    'cue_core_shell_contact': 'core_shell:26:9999',
    'cue_chest_turn_1': 'chest_turn:1:5',
    'cue_chest_turn_2': 'chest_turn:6:10',
    'cue_chest_turn_3': 'chest_turn:11:14',
    'cue_chest_turn_4': 'chest_turn:15:9999',
    'cue_chest_hub_motor': 'chest_hub_motor:1:5',
    'cue_chest_hub_motor_end': 'chest_hub_motor:6:9999',
    'cue_core_coils_1': 'core_coils:1:11',
    'cue_core_coils_2': 'core_coils:12:23',
    'cue_core_coils_3': 'core_coils:24:32',
    'cue_core_coils_4': 'core_coils:33:36',
    'cue_core_coils_4_end': 'core_coils:37:41',
    'cue_core_panel_near': 'core_close:1:4',
    'cue_core_lid': 'core_close:5:7',
    'cue_core_hooks': 'core_close:8:9',
    'cue_core_pads': 'core_close:10:9999',
    'cue_core_heart': 'core_heart:1:6',
    'cue_core_heart_glass': 'core_heart:7:11',
    'cue_core_heart_start': 'core_heart:12:18',
    'cue_core_heart_rig': 'core_heart:19:9999',
    'cue_core_door': 'core_door:1:13',
    'cue_core_door_latches': 'core_door:14:23',
    'cue_core_door_latches_2': 'core_door:24:32:door_latches',
    'cue_core_door_bolts': 'core_door:33:40:door_tails',
    'cue_core_door_star': 'core_door:41:47:door_tails',
    'cue_core_door_windows': 'core_door:48:55:door_star',
    'cue_core_door_seals': 'core_door:56:59:door_star',
    'cue_core_door_lever': 'core_door:60:9999:door_star',
    'cue_core_coils_rig': 'core_coils:42:9999',
    'cue_core': 'core',
    'cue_booster_rings': 'booster_rings',
    'cue_booster_chambers': 'booster_chambers',
    'cue_booster_injectors': 'booster_injectors',
    'cue_booster_casing': 'booster_casing',
    'cue_booster_pipes': 'booster_pipes',
    'cue_booster_valve': 'booster_valve',
    'cue_booster_turnover': 'booster_turnover',
    'cue_booster_chamber_second_1': 'booster_chamber_second:1:10',
    'cue_booster_chamber_second_2': 'booster_chamber_second:11:17',
    'cue_booster_chamber_second_3': 'booster_chamber_second:18:9999:booster_valved',
    'cue_booster_axles': 'booster_axles',
    'cue_booster_frame': 'booster_frame',
    'cue_booster_beams': 'booster_beams',
    'cue_booster_base': 'booster_base',
    'cue_booster_engine_pump': 'booster_engine_pump',
    'cue_booster_engine_chamber_1': 'booster_engine_chamber:1:3',
    'cue_booster_engine_chamber_2': 'booster_engine_chamber:4:9999:booster_met',
    'cue_booster_covers': 'booster_covers',
    'cue_booster_bands': 'booster_bands',
    'cue_booster_pumps_1': 'booster_pumps:1:7',
    'cue_booster_pumps_2': 'booster_pumps:8:14',
    'cue_booster_pumps_3': 'booster_pumps:15:18',
    'cue_booster_pumps_3_end': 'booster_pumps:19:21',
    'cue_booster_pumps_4': 'booster_pumps:22:9999',
    'cue_backpack': 'backpack',
    'cue_left_arm': 'left_arm',
    'cue_right_arm': 'right_arm',
    'cue_pauldrons': 'pauldrons',
    'cue_head_1': 'head:1:7',
    'cue_head_2': 'head:8:9999',
    'cue_head_sensors': 'head_sensors',
    'cue_leg_engine_1': 'leg_engine:1:9',
    'cue_leg_engine_2': 'leg_engine:10:17',
    'cue_leg_engine_3': 'leg_engine:18:9999',
}
ROUTINE += tuple(CUE_WALKS)
STAGED |= {name: (walk.split(':')[3:] or walk.split(':'))[0] for name, walk in CUE_WALKS.items()}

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
