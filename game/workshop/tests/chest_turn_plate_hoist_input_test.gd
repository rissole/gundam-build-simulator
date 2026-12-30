extends "res://tests/chest_turn_drum_hoist_input_test.gd"
func run() -> void:await place_load_on_joint(13)

# Stand clear of the long plate's sweep while reading the socket prompt.
func before(sid: String) -> Vector3:
	return super.before(sid)+way_in(sid).cross(Vector3.UP)*.52
