extends "res://tests/chest_neck_hand_input_test.gd"
## The neck's walls by hand and real input: cable tray, the side plates' screws and plugs, the underside cover and its seal
## from below, key and bush on the spoke, the window. Supplied: both side plates (chest_walls_hoist_input_test) and the
## cover's turn (chest_neck_cover_input_test).

func named() -> String:return "CHEST_WALLS_HAND_INPUT"
func builds() -> Array:return ["chest_neck"]
func stage() -> String:return "chest_neck_walls"
func end() -> String:return "ready"
