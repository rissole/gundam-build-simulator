extends "res://tests/chest_neck_hoist_input_test.gd"
## Both side plates of the neck by the floor hoist and real input: out of their slots in rack B1, pushed against the box
## and held there until four of their screws are in. The rest is supplied.

func named() -> String:return "CHEST_WALLS_HOIST_INPUT"
func stage() -> String:return "chest_neck_walls"
## The west plate from the south-west: straight out from it stands the empty pair of trestles.
func way_in(sid: String) -> Vector3:return Vector3.RIGHT if sid.begins_with("CH-367-R") else Vector3(-1,0,1).normalized()
func pages() -> Array:return ["First side plate","Second side plate"]
func jobs() -> Array:return [["chest_neck","First side plate","side plate",{}],["chest_neck","Second side plate","side plate",{}]]

func bring(sid: String, last: bool) -> bool:
	# Further out, where it clears the box as it is turned.
	off=.6 if sid.begins_with("CH-367-R") else 1.1
	return await super(sid,last)
