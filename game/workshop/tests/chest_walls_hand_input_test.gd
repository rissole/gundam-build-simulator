extends "res://tests/chest_neck_hand_input_test.gd"
## The neck's walls by hand and real input: the cable tray, then the side plates' screws and plugs; saved. Supplied: both side
## plates (chest_walls_hoist_input_test) and the pages after them (chest_window_hand_input_test).

func named() -> String:return "CHEST_WALLS_HAND_INPUT"
func builds() -> Array:return ["chest_neck"]
func stage() -> String:return "chest_neck_walls"
func end() -> String:return "ready"
func mine() -> Array:return ["Cable tray","First side plate","Second side plate"]
