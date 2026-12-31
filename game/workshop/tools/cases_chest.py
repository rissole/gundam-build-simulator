ROUTINE = (
    'belly_pull_input_test',
    'front_join_input_test',
    'hatch_seal_input_test',
    'hatch_input_test',
    'intake_input_test',
    'chest_cup_box_input_test',
    'chest_cup_bolts_input_test',
    'chest_cup_cable_input_test',
    'chest_cup_lead_input_test',
    'chest_cup_lid_input_test',
    'chest_cup_saddle_input_test',
    'chest_cup_marry_input_test',
    'chest_cup_inside_input_test',
    'chest_cup_rim_input_test',
    'chest_cup_crown_input_test',
    'chest_cup_petal_input_test',
    'chest_cup_side_1_input_test',
    'chest_cup_side_2_input_test',
    'chest_cup_side_3_input_test',
    'chest_walls_hand_input_test',
    'chest_window_hand_input_test',
    'chest_walls_hoist_input_test',
    'chest_second_wall_hoist_input_test',
    'chest_wall_aside_hoist_input_test',
    'chest_foot_hand_input_test',
    'chest_foot_crane_input_test',
    'chest_neck_on_crane_input_test',
    'chest_neck_cover_input_test',
    'chest_ring_nut_input_test',
    'chest_neck_trolley_input_test',
    'chest_neck_crane_input_test',
    'chest_neck_carrier_input_test',
    'chest_cross_webs_hoist_input_test',
    'chest_neck_hoist_input_test',
    'chest_nest_hand_input_test',
    'chest_neck_hand_input_test',
    'chest_lower_pads_input_test',
    'chest_rail_lower_input_test',
    'chest_hub_power_input_test',
    'chest_hub_brake_input_test',
    'chest_hub_input_test',
    'chest_turn_brake_input_test',
    'chest_turn_tongue_input_test',
    'chest_turn_planets_input_test',
    'chest_turn_stops_input_test',
    'chest_turn_race_input_test',
    'chest_turn_drum_input_test',
    'chest_turn_plate_corner_input_test',
    'chest_turn_plate_route_input_test',
    'chest_turn_drum_corner_input_test',
    'chest_turn_drum_route_input_test',
    'chest_turn_plate_hoist_input_test',
    'chest_turn_drum_hoist_input_test',
    'chest_turn_input_test',
    'crane_neck_controls_test',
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
)

ROUTINE_FRAME = (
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
    'chest_rail_hoist_input_test',  # Both front rail halves off the trolley's side rack in two straps, pushed together on the floor stands; saved.
    'chest_frame_hand_input_test',  # Both top bands by hand on the stands, their pins on the chest, the brackets' screws; saved.
    'chest_rail_hand_input_test',  # The front rail's screws and risers on the floor stands, and its pins on the bands, by hand; saved.
    'chest_posts_input_test',  # The front lifting posts from rack A into their brackets, let go and screwed in from the floor; saved halfway.
    'chest_rear_posts_input_test',  # The rear pair of lifting posts.
    'chest_pads_hoist_input_test',  # Both upper backpack pads off the trolley onto their keys, by the floor hoist; saved.
    'chest_covers_trolley_input_test',  # Both rail covers off the parts trolley into place.
    'chest_covers_hand_input_test',  # Rib covers, rail blocks, rail covers and lower pads, every piece by hand.
    'chest_lids_hand_input_test',  # The upper pads' keys, the posts' washers, nuts and pins, column plates and header lids by hand; saved.
    'chest_beam_hand_input_test',  # Every pin, web and screw of the shoulder beam on its stands by hand; saved.
    'chest_beam_fixings_input_test',  # Every wedge, cap, pin and screw round the shoulder beam on the chest by hand; saved.
    'chest_base_ledges_input_test',  # The chest base's hand-built spine and ledge pages, from the spine nuts to the ledge pins, by real input.
    'chest_base_spine_input_test',  # The chest base's spine blocks and heads flown from the chest rack down over the tie rods, and its front floor, by real input.
    'chest_base_hand_input_test',  # The chest base's hand-built pages by real input: every piece from its shelf into its place on the raised chest lift.
)

STAGED = {
    'hatch_seal_input_test': 'hatch_works',
    'front_join_input_test': 'front_join',
    'hatch_input_test': 'foot',
    'intake_input_test': 'foot',
    'chest_cup_box_input_test': 'chest_cup',
    'chest_cup_bolts_input_test': 'chest_cup',
    'chest_cup_cable_input_test': 'chest_cup',
    'chest_cup_lead_input_test': 'chest_cup',
    'chest_cup_lid_input_test': 'chest_cup',
    'chest_cup_saddle_input_test': 'chest_cup',
    'chest_cup_marry_input_test': 'chest_cup',
    'chest_cup_inside_input_test': 'chest_cup',
    'chest_cup_rim_input_test': 'chest_cup',
    'chest_cup_crown_input_test': 'chest_cup',
    'chest_cup_petal_input_test': 'chest_cup',
    'chest_cup_side_1_input_test': 'chest_cup',
    'chest_cup_side_2_input_test': 'chest_cup',
    'chest_cup_side_3_input_test': 'chest_cup',
    'chest_walls_hand_input_test': 'chest_neck_walls',
    'chest_window_hand_input_test': 'chest_neck_walls',
    'chest_walls_hoist_input_test': 'chest_neck_walls',
    'chest_second_wall_hoist_input_test': 'chest_neck_walls',
    'chest_wall_aside_hoist_input_test': 'chest_neck_walls',
    'chest_foot_hand_input_test': 'chest_neck_on',
    'chest_foot_crane_input_test': 'chest_neck_on',
    'chest_neck_on_crane_input_test': 'chest_neck_on',
    'chest_neck_cover_input_test': 'chest_neck_walls',
    'crane_neck_controls_test': 'chest_neck',
    'chest_hub_power_input_test': 'foot',
    'chest_hub_brake_input_test': 'foot',
    'chest_hub_input_test': 'foot',
    'chest_turn_brake_input_test': 'chest_turn',
    'chest_turn_tongue_input_test': 'chest_turn',
    'chest_turn_planets_input_test': 'chest_turn',
    'chest_turn_stops_input_test': 'chest_turn',
    'chest_turn_race_input_test': 'chest_turn',
    'chest_turn_drum_input_test': 'chest_turn',
    'chest_turn_plate_corner_input_test': 'chest_turn',
    'chest_turn_plate_route_input_test': 'chest_turn',
    'chest_turn_drum_corner_input_test': 'chest_turn',
    'chest_turn_drum_route_input_test': 'chest_turn',
    'chest_turn_plate_hoist_input_test': 'chest_turn',
    'chest_turn_drum_hoist_input_test': 'chest_turn',
    'chest_turn_input_test': 'chest_turn',
    'chest_ring_nut_input_test': 'chest_neck',
    'chest_neck_trolley_input_test': 'chest_neck',
    'chest_neck_crane_input_test': 'chest_neck',
    'chest_neck_carrier_input_test': 'chest_neck',
    'chest_cross_webs_hoist_input_test': 'chest_neck',
    'chest_neck_hoist_input_test': 'chest_neck',
    'chest_nest_hand_input_test': 'chest_neck',
    'chest_neck_hand_input_test': 'chest_neck',
    'chest_lower_pads_input_test': 'chest_covers',
    'chest_rail_lower_input_test': 'chest_frame',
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
    'chest_rail_hoist_input_test': 'chest_frame',
    'chest_frame_hand_input_test': 'chest_frame',
    'chest_rail_hand_input_test': 'chest_frame',
    'chest_posts_input_test': 'chest_covers',
    'chest_rear_posts_input_test': 'chest_covers',
    'chest_pads_hoist_input_test': 'chest_covers',
    'chest_covers_trolley_input_test': 'chest_covers',
    'chest_covers_hand_input_test': 'chest_covers',
    'chest_lids_hand_input_test': 'chest_covers',
    'swap_hands_mount_test': 'chest_mounts',
    'pedal_air_test': 'cockpit_pedals',
    'pedal_finish_test': 'cockpit_pedals',
    'pedal_save_test': 'cockpit_pedals',
    'pedal_stage_test': 'cockpit_pedals',
    'pedal_reload_test': 'cockpit_pedals',
    'pedal_plate_test': 'cockpit_pedals', 'pedal_stomp_test': 'cockpit_pedals',
}

STAGED_FRAME = {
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
    'mount_latch_test': 'foot',
    'chest_base_ledges_input_test': 'chest_base',
    'chest_base_spine_input_test': 'chest_base',
    'chest_base_legs_input_test': 'chest_base',
    'chest_base_refusals_input_test': 'chest_base',
    'chest_lift_ground_test': 'foot',
    'chest_lift_guard_input_test': 'foot',
    'chest_lift_input_test': 'foot',
}

# A fresh workshop and a second one to reload in for each page.
INTAKE_CUES = {
    f"cue_intake_{side}_{section}_{page}": f"intake_{side}_{section}:{page}:{9999 if page == length else page}"
    for side in ("right", "left")
    for section, length in (("vanes", 10), ("fan", 14), ("filter", 4))
    for page in range(1, length+1)
}
CUE_WALKS = {
    **INTAKE_CUES,
    **{f"cue_{stage}_{i}": f"{stage}:{i}:{9999 if i==count else i}"
       for stage, count in (("back_right",8),("back_left",5),("belly_rails",13))
       for i in range(1,count+1)},
    **{f"cue_top_nose_{i}": f"top_nose:{i}:{9999 if i == 5 else i}" for i in range(1, 6)},
    **{f"cue_top_collar_{i}": f"top_collar:{i}:{9999 if i == 3 else i}" for i in range(1, 4)},
    **{f"cue_top_roof_{i}": f"top_roof:{i}:{9999 if i == 4 else i}" for i in range(1, 5)},
    **{f"cue_top_frame_{i}": f"top_frame:{i}:{9999 if i == 4 else i}" for i in range(1, 5)},
    **{f"cue_front_join_{i}": f"front_join:{i}:{9999 if i == 4 else i}" for i in range(1, 5)},
    **{f"cue_front_tunnel_{i}": f"front_tunnel:{i}:{9999 if i == 4 else i}" for i in range(1, 5)},
    **{f"cue_front_left_{i}": f"front_left:{i}:{9999 if i == 7 else i}" for i in range(1, 8)},
    **{f"cue_front_plates_{i}": f"front_plates:{i}:{9999 if i == 7 else i}" for i in range(1, 8)},
    **{f"cue_front_frame_{i}": f"front_frame:{i}:{9999 if i == 6 else i}" for i in range(1, 7)},
    **{f"cue_hatch_works_{i}": f"hatch_works:{i}:{9999 if i == 10 else i}" for i in range(1, 11)},
    **{f"cue_hatch_frame_{i}": f"hatch_frame:{i}:{9999 if i == 7 else i}" for i in range(1, 8)},
    **{f"cue_hatch_opener_{i}": f"hatch_opener:{i}:{9999 if i == 6 else i}" for i in range(1, 7)},
    **{f"cue_hatch_catch_{i}": f"hatch_catch:{i}:{9999 if i == 2 else i}" for i in range(1, 3)},


    'cue_chest_neck_walls_1': 'chest_neck_walls:1:9999',
    'cue_chest_neck_on_1': 'chest_neck_on:1:9999',
    'cue_chest_cup': 'chest_cup:1:6',
    'cue_chest_cup_later': 'chest_cup:7:9999',
    'cue_chest_hub_motor_end': 'chest_hub_motor:6:9999',
    'cue_chest_hub_motor': 'chest_hub_motor:1:5',
    'cue_chest_turn_4': 'chest_turn:15:9999',
    'cue_chest_turn_3': 'chest_turn:11:14',
    'cue_chest_turn_2': 'chest_turn:6:10',
    'cue_chest_turn_1': 'chest_turn:1:5',
    'cue_chest_neck_2': 'chest_neck:7:9999',
    'cue_chest_neck_1': 'chest_neck:1:6',
    'cue_chest': 'chest',
    'cue_chest_base': 'chest_base',
    'cue_chest_base_legs_1': 'chest_base_legs:1:9',
    'cue_chest_base_legs_2': 'chest_base_legs:10:15',
    'cue_chest_base_legs_2_later': 'chest_base_legs:16:9999',
    'cue_chest_base_floor_1': 'chest_base_floor:1:9',
    'cue_chest_base_floor_2': 'chest_base_floor:10:9999',
    'cue_cockpit_pedals_1': 'cockpit_pedals:1:4',
    'cue_cockpit_pedals_2': 'cockpit_pedals:5:10',
    'cue_cockpit_pedals_3': 'cockpit_pedals:11:9999',
    'cue_chest_mounts_1': 'chest_mounts:1:8',
    'cue_chest_mounts_2': 'chest_mounts:9:16',
    'cue_chest_mounts_3': 'chest_mounts:17:20',
    'cue_chest_mounts_3_later': 'chest_mounts:21:24',
    'cue_chest_mounts_4': 'chest_mounts:25:28',
    'cue_chest_mounts_4_later': 'chest_mounts:29:9999',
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
}

CUE_WALKS_FRAME = {
    'cue_chest_ribs_1': 'chest_ribs:1:5',
    'cue_chest_ribs_2': 'chest_ribs:6:8',
    'cue_chest_ribs_2_later': 'chest_ribs:9:9999',
    'cue_chest_beam_1': 'chest_beam:1:7',
    'cue_chest_beam_2': 'chest_beam:8:9999',
    'cue_chest_frame_1': 'chest_frame:1:4',
    'cue_chest_frame_2': 'chest_frame:5:8',
    'cue_chest_frame_2_later': 'chest_frame:9:9999',
    'cue_chest_covers_1': 'chest_covers:1:6',
    'cue_chest_covers_2': 'chest_covers:7:9999',
}

# Each section gets its own workshop and command line.
PARTS = {
    'hatch_input_test': ('catch', 'motor', 'planets', 'output'),
    'intake_input_test': ('right_frame', 'right_rails', 'right_vanes', 'right_duct', 'right_rods', 'right_motor', 'right_hub', 'right_fan', 'right_filter', 'left_frame', 'left_rails', 'left_vanes', 'left_duct', 'left_rods', 'left_motor', 'left_hub', 'left_fan', 'left_filter'),
    'chest_walls_hand_input_test': ('tray', 'first', 'plates'),
    'chest_window_hand_input_test': ('cover', 'spoke', 'window'),
    'chest_foot_hand_input_test': ('key', 'pins', 'strap'),
    'chest_foot_crane_input_test': ('turn', 'landing'),
    'chest_second_wall_hoist_input_test': ('pickup', 'fasten'),
    'chest_base_beams_input_test': ('first', 'last'),
    'chest_base_deck_input_test': ('first', 'last'),
    'chest_base_down_input_test': ('descent', 'hardware'),
    'chest_base_legs_input_test': ('first', 'last'),
    'chest_base_refusals_input_test': ('route', 'rack', 'landing'),
    'chest_beam_back_input_test': ('first', 'second'),
    'chest_lift_guard_input_test': ('plate', 'pit'),
    'chest_lift_input_test': ('down', 'up'),
    'chest_nest_hand_input_test': ('flange', 'spoke', 'plates'),
    'chest_posts_input_test': ('first', 'second'),
    'chest_ribs_hand_input_test': ('header', 'forks'),
}
