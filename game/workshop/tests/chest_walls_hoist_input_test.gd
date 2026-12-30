extends "res://tests/chest_neck_hoist_input_test.gd"
## The neck's east side plate by the floor hoist and real input: out of its slot in rack B1, pushed against the box and held
## there until four of its screws are in. The west one: chest_second_wall_hoist_input_test. The rest is supplied.

func named() -> String:return "CHEST_WALLS_HOIST_INPUT"
func stage() -> String:return "chest_neck_walls"
func way_in(_sid: String) -> Vector3:return Vector3.RIGHT
func pages() -> Array:return ["First side plate"]
func jobs() -> Array:return [["chest_neck","First side plate","side plate",{}],["chest_neck","Second side plate","side plate",{}]]
## Off to one side of the hoist, clear of the plate as it is turned.
func before(sid: String) -> Vector3:
	var out:=way_in(sid)
	return game.components.slot_point(BASE,sid)*Vector3(1,0,1)+out*.5+out.cross(Vector3.UP)*1.3+Vector3.UP*.05
