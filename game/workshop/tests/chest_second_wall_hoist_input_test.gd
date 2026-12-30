extends "res://tests/chest_walls_hoist_input_test.gd"
## The neck's west side plate by the floor hoist and real input, from the south-west (`stood` in its slot): straight out from
## it stands the empty pair of trestles. The rest is supplied.

func named() -> String:return "CHEST_SECOND_WALL_HOIST_INPUT"
func pages() -> Array:return ["Second side plate"]
func way_in(_sid: String) -> Vector3:return Vector3(-1,0,1).normalized()
func slanted(_sid: String) -> bool:return true
