ROUTINE = (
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
)

ROUTINE_BUILD = (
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
)

STAGED = {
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
}

CUE_WALKS = {
    'cue_core_coils_4_end': 'core_coils:37:39',
    'cue_core_coils_4_end_later': 'core_coils:40:41',
    'cue_core_shell_ring_end': 'core_shell:21:25',
    'cue_core_shell': 'core_shell:1:6',
    'cue_core_shell_beds': 'core_shell:7:9',
    'cue_core_shell_beds_later': 'core_shell:10:11',
    'cue_core_shell_panel': 'core_shell:12:13',
    'cue_core_shell_panel_later': 'core_shell:14:15',
    'cue_core_shell_ring': 'core_shell:16:20',
    'cue_core_shell_contact': 'core_shell:26:28',
    'cue_core_shell_contact_later': 'core_shell:29:9999',
    'cue_core_coils_1': 'core_coils:1:11',
    'cue_core_coils_2': 'core_coils:12:23',
    'cue_core_coils_3': 'core_coils:24:32',
    'cue_core_coils_4': 'core_coils:33:36',
    'cue_core_panel_near': 'core_close:1:4',
    'cue_core_lid': 'core_close:5:7',
    'cue_core_hooks': 'core_close:8:9',
    'cue_core_pads': 'core_close:10:9999',
    'cue_core_heart': 'core_heart:1:6',
    'cue_core_heart_glass': 'core_heart:7:9',
    'cue_core_heart_glass_later': 'core_heart:10:11',
    'cue_core_heart_start': 'core_heart:12:18',
    'cue_core_heart_rig': 'core_heart:19:9999',
    'cue_core_door': 'core_door:1:7',
    'cue_core_door_later': 'core_door:8:13',
    'cue_core_door_latches': 'core_door:14:18',
    'cue_core_door_latches_later': 'core_door:19:23',
    'cue_core_door_latches_2': 'core_door:24:32:door_latches',
    'cue_core_door_bolts': 'core_door:33:40:door_tails',
    'cue_core_door_star': 'core_door:41:47:door_tails',
    'cue_core_door_windows': 'core_door:48:55:door_star',
    'cue_core_door_seals': 'core_door:56:59:door_star',
    'cue_core_door_lever': 'core_door:60:9999:door_star',
    'cue_core_coils_rig': 'core_coils:42:43',
    'cue_core_coils_rig_later': 'core_coils:44:9999',
    'cue_core': 'core',
}

# Each section gets its own workshop and command line.
PARTS = {
    'core_contact_input_test': ('bench', 'rig'),
    'core_cradles_input_test': ('saddles', 'walls'),
    'core_panel_input_test': ('bench', 'rig'),
    'work_turn_input_test': ('lead', 'coil'),
}
