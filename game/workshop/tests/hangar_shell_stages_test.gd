extends "res://tests/hangar_shell_clear_test.gd"
## hangar_shell_clear_test in every build stage: about ten minutes, after a
## change to the hall's steel or to where equipment stands along a wall.
func stages() -> Array:
	return JSON.parse_string(FileAccess.get_file_as_string("res://assets/build-stages.json")).stages.map(func(stage):return stage.id)
