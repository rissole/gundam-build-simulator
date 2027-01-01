ROUTINE = (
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
)

ROUTINE_ENGINE = (
    'leg_engine_bench_test',  # A calf engine from its bare bulkhead to the crank's first turn by real input: every place seen from the bench's front, turned only where the page says so; saved and lifted.
    'leg_engine_throttle_test',  # The same engine from its metering valves to the carbon lining; the plug's rings go on at the next bench and it is carried over.
    'leg_engine_interlock_test',  # Free spring return before the chamber is pinned, proof with it secured and retest.
    'leg_engine_chamber_test',  # Its chamber sealed, carried over and pinned all round; the throat opened by the knob and shut by its spring; saved.
    'leg_engine_bell_test',  # Its bell from the bare liner on the next bench to the clamp round its joint.
    'leg_engine_trolley_test',  # The twelve carbon bricks on one parts trolley, from aisle 1 to the engine on the bench.
    'leg_engine_arc_test',  # The manual's turn arc on the half-built engine, followed by hand until each place is in sight.
    'calf_engine_ride_test',  # Ridden pickup, tipped approach, release and the ring screws on both real engines.
    'leg_engine_head_test',  # Its belt, motor, ignition, cover and valve block, then turned upright for crane pickup.
)

STAGED = {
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
    'cable_run_input_test': 'left_leg_build',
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
}

STAGED_RIG = {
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
}

CUE_WALKS = {
    'cue_left_leg_build_6_end': 'left_leg_build:50:53:left_leg_lugged',
    'cue_left_leg_build_5_end': 'left_leg_build:41:45:left_leg_lugged',
    'cue_foot_end': 'foot:10:9999',
    'cue_foot': 'foot:1:9',
    'cue_actuator_1': 'actuator:1:7',
    'cue_actuator_1_later': 'actuator:8:14',
    'cue_actuator_2': 'actuator:15:21',
    'cue_actuator_2_later': 'actuator:22:25',
    'cue_actuator_2_end': 'actuator:26:9999',
    'cue_foot_drives_1': 'foot_drives:1:8',
    'cue_foot_drives_1_later': 'foot_drives:9:16',
    'cue_foot_drives_2': 'foot_drives:17:20',
    'cue_foot_drives_2_later': 'foot_drives:21:25',
    'cue_foot_drives_3': 'foot_drives:26:9999',
    'cue_foot_sole_1': 'foot_sole:1:9',
    'cue_foot_sole_2': 'foot_sole:10:9999',
    'cue_hip_frame': 'hip_frame:1:8',
    'cue_hip_frame_later': 'hip_frame:9:9999',
    'cue_hip_waist_1': 'hip_waist:1:5',
    'cue_hip_waist_1_later': 'hip_waist:6:9',
    'cue_hip_waist_2': 'hip_waist:10:9999',
    'cue_hip_armour': 'hip_armour',
    'cue_pelvis': 'pelvis',
    'cue_left_leg_build_1': 'left_leg_build:1:9',
    'cue_left_leg_build_2': 'left_leg_build:10:13',
    'cue_left_leg_build_2_later': 'left_leg_build:14:17',
    'cue_left_leg_build_3': 'left_leg_build:18:19',
    'cue_left_leg_build_3_later': 'left_leg_build:20:21',
    'cue_left_leg_build_4': 'left_leg_build:22:28:left_leg_lugged',
    'cue_left_leg_build_4_later': 'left_leg_build:29:35:left_leg_lugged',
    'cue_left_leg_build_5': 'left_leg_build:36:40:left_leg_lugged',
    'cue_left_leg_build_6': 'left_leg_build:46:49:left_leg_lugged',
    'cue_left_leg_build_7': 'left_leg_build:54:55:left_leg_lugged',
    'cue_left_leg_build_7_end': 'left_leg_build:56:9999:left_leg_lugged',
    'cue_left_calf_1': 'left_calf:1:3',
    'cue_left_calf_2': 'left_calf:4:8',
    'cue_left_calf_3': 'left_calf:9:10',
    'cue_left_calf_4': 'left_calf:11:12',
    'cue_left_calf_5': 'left_calf:13:15',
    'cue_left_calf_6': 'left_calf:16:18',
    'cue_left_calf_7': 'left_calf:19:20',
    'cue_left_calf_8': 'left_calf:21:23',
    'cue_left_calf_9': 'left_calf:24:25',
    'cue_left_calf_9_later': 'left_calf:26:26',
    'cue_left_calf_10': 'left_calf:27:27',
    'cue_left_calf_10_later': 'left_calf:28:28',
    'cue_left_calf_11': 'left_calf:29:9999',
    'cue_hip_cylinders_a': 'hip_cylinders_a:1:14',
    'cue_hip_cylinders_a_later': 'hip_cylinders_a:15:9999',
    'cue_left_leg_dock_1': 'left_leg_dock:1:10',
    'cue_left_leg_dock_2': 'left_leg_dock:11:16',
    'cue_left_leg_dock_2_later': 'left_leg_dock:17:22',
    'cue_left_leg_dock_3': 'left_leg_dock:23:9999:left_leg_plated',
    'cue_right_leg_build_1': 'right_leg_build:1:7',
    'cue_right_leg_build_2': 'right_leg_build:8:10',
    'cue_right_leg_build_2_later': 'right_leg_build:11:9999',
    'cue_hip_cylinders_b': 'hip_cylinders_b',
    'cue_right_leg_dock_1': 'right_leg_dock:1:10',
    'cue_right_leg_dock_2': 'right_leg_dock:11:9999',
}

CUE_WALKS_ENGINE = {
    'cue_leg_engine_1': 'leg_engine:1:5',
    'cue_leg_engine_1_later': 'leg_engine:6:9',
    'cue_leg_engine_2': 'leg_engine:10:17',
    'cue_leg_engine_3': 'leg_engine:18:22',
    'cue_leg_engine_3_later': 'leg_engine:23:9999',
}

# Each section gets its own workshop and command line.
PARTS = {
    'calf_engine_ride_test': ('upper', 'lower'),
    'front_plate_input_test': ('delivery', 'screws'),
    'hip_rig_cue_test': ('frame', 'waist'),
    'knee_cylinder_bench_test': ('rod', 'lift'),
    'leg_engine_chamber_test': ('seal', 'knob'),
    'shin_wiring_input_test': ('socket', 'harness'),
}
