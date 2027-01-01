ROUTINE = (
    'arm_palm_test',
    'arm_finger_swap_test',
    'arm_finger_mount_test',
    'arm_finger_drives_test',
    'arm_fingers_test',
    'arm_thumb_drives_test',
    'arm_thumb_sweep_test',
    'arm_thumb_lift_test',
    'arm_palm_covers_test',
    'arm_bench_exit_test',
    'arm_grip_test',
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
)

ROUTINE_FINGER = (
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
)

STAGED = {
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
}

CUE_WALKS = {
    "cue_finger_1": "arm_finger:1:4",
    "cue_finger_2": "arm_finger:5:8",
    "cue_finger_3": "arm_finger:9:9999",
}

CUE_WALKS_DELIVERY = {
    'cue_left_arm_1': 'left_arm:1:4',
    'cue_left_arm_2': 'left_arm:5:9999',
    'cue_right_arm_1': 'right_arm:1:4',
    'cue_right_arm_2': 'right_arm:5:9999',
    'cue_pauldrons': 'pauldrons',
}
