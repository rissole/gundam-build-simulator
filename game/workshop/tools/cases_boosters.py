ROUTINE = (
    'bell_fill_test',
    'bell_mouth_test',
    'bell_lower_ride_test',
    'bell_hoops_test',
    'bell_tubes_test',
    'bell_driver_test',
    'bell_fittings_test',
    'bell_table_test',
    'bell_ride_test',
    'engine_star_test',
    'engine_swap_test',
    'frame_pump_test',
    'chamber_ports_test',
    'turbine_way_test',
    'engine_covers_test',
    'engine_leads_test',
    'barrel_screws_test',
    'barrel_test',
    'flange_screws_test',
    'shoes_guard_test',
    'joined_ride_test',
    'engine_trips_test',
    'service_ride_test',
    'chamber_vanes_test',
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
    'chamber_pipes_test',  # The first chamber's mounting ring, its guide vanes knocked home, and both pipes by hand, their nuts wound tight, one half wound over a load.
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
)

STAGED = {
    'bell_fill_test': 'booster_bell_fill',
    'bell_mouth_test': 'booster_bell_mouth',
    'bell_lower_ride_test': 'booster_bell_mouth',
    'bell_hoops_test': 'booster_bell_hoops',
    'bell_tubes_test': 'booster_bell_tubes',
    'bell_driver_test': 'booster_bell_wall',
    'bell_fittings_test': 'booster_bell',
    'bell_table_test': 'booster_bell',
    'bell_ride_test': 'booster_bell',
    'engine_star_test': 'booster_axles_second',
    'engine_swap_test': 'booster_covers',
    'turbine_way_test': 'booster_armoured',
    'engine_covers_test': 'booster_armoured',
    'engine_leads_test': 'booster_covers',
    'barrel_screws_test': 'booster_barrelled',
    'barrel_test': 'booster_met',
    'flange_screws_test': 'booster_landed',
    'engine_trips_test': 'backpack',
    'shoes_guard_test': 'booster_hung',
    'joined_ride_test': 'booster_hung',
    'chamber_ports_test': 'booster_served',
    'service_ride_test': 'booster_engine_chamber',
    'frame_pump_test': 'booster_engine_pump',
    'chamber_vanes_test': 'booster_pipes',
    'chamber_bed_test': 'booster_chambers',
    'chamber_haul_test': 'booster_chambers',
    'chamber_swap_test': 'booster_chambers',
    'swap_hands_test': 'booster_bands',
    'swap_hands_chamber_test': 'booster_rings',
    'chamber_jacket_test': 'booster_chambers',
    'chamber_injector_test': 'booster_injectors',
    'chamber_casing_test': 'booster_casing',
    'chamber_pipes_test': 'booster_pipes',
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
    'chamber_ride_test': 'booster_rings',
    'chamber_wedge_test': 'booster_rings',
    'chamber_second_test': 'booster_rings',
}

CUE_WALKS = {
    'cue_booster_bell_fill': 'booster_bell_fill',
    'cue_booster_bell_mouth': 'booster_bell_mouth',
    'cue_booster_bell_hoops': 'booster_bell_hoops',
    'cue_booster_bell_tubes': 'booster_bell_tubes',
    'cue_booster_bell': 'booster_bell',
    'cue_booster_bell_wall': 'booster_bell_wall',
    'cue_booster_covers_second': 'booster_covers_second',
    'cue_booster_base_second': 'booster_base_second',
    'cue_booster_engine_pump_second': 'booster_engine_pump_second',
    'cue_booster_engine_chamber_second_bed': 'booster_engine_chamber_second:1:2',
    'cue_booster_engine_chamber_second_join': 'booster_engine_chamber_second:3:3',
    'cue_booster_engine_chamber_second_barrel': 'booster_engine_chamber_second:4:9999:booster_met_second',
    'cue_booster_axles_second': 'booster_axles_second',
    'cue_booster_frame_second': 'booster_frame_second:1:3',
    'cue_booster_frame_second_later': 'booster_frame_second:4:9999',
    'cue_booster_beams_second': 'booster_beams_second',
    'cue_booster_pumps_3_end': 'booster_pumps:19:21',
    'cue_booster_covers': 'booster_covers',
    'cue_booster_engine_chamber_2': 'booster_engine_chamber:4:9999:booster_met',
    'cue_booster_engine_chamber_1': 'booster_engine_chamber:1:2',
    'cue_booster_engine_chamber_1_later': 'booster_engine_chamber:3:3',
    'cue_booster_engine_pump': 'booster_engine_pump',
    'cue_booster_rings': 'booster_rings',
    'cue_booster_chambers': 'booster_chambers',
    'cue_booster_injectors': 'booster_injectors',
    'cue_booster_casing': 'booster_casing',
    'cue_booster_pipes': 'booster_pipes',
    'cue_booster_valve': 'booster_valve',
    'cue_booster_turnover': 'booster_turnover',
    'cue_booster_chamber_second_1': 'booster_chamber_second:1:10',
    'cue_booster_chamber_second_2': 'booster_chamber_second:11:14',
    'cue_booster_chamber_second_2_later': 'booster_chamber_second:15:17',
    'cue_booster_chamber_second_3': 'booster_chamber_second:18:9999:booster_valved',
    'cue_booster_axles': 'booster_axles',
    'cue_booster_frame': 'booster_frame:1:3',
    'cue_booster_frame_later': 'booster_frame:4:9999',
    'cue_booster_beams': 'booster_beams',
    'cue_booster_base': 'booster_base',
    'cue_booster_bands_1': 'booster_bands:1:5',
    'cue_booster_bands_2': 'booster_bands:6:9999',
    'cue_booster_pumps_1': 'booster_pumps:1:7',
    'cue_booster_pumps_2': 'booster_pumps:8:14',
    'cue_booster_pumps_3': 'booster_pumps:15:18',
    'cue_booster_pumps_4': 'booster_pumps:22:25',
    'cue_booster_pumps_4_later': 'booster_pumps:26:9999',
    'cue_backpack': 'backpack',
}

# Each section gets its own workshop and command line.
PARTS = {
    'chamber_bed_test': ('first', 'second'),
    'chamber_rings_on_test': ('level', 'screws'),
    'chamber_turnover_test': ('chamber', 'rings'),
    'pump_volute_test': ('volute', 'ring'),
}
