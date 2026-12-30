extends "res://tests/chest_walls_hand_input_test.gd"
## The neck closed, by hand and real input: the underside cover and its seal from below, key and bush on the spoke, the window;
## saved. Supplied: the cover's turn (chest_neck_cover_input_test).

func named() -> String:return "CHEST_WINDOW_HAND_INPUT"
func mine() -> Array:
	var pages: Array=[]
	if test_part("cover"):pages.append("Underside cover")
	if test_part("spoke"):pages.append("Spoke's top")
	if test_part("window"):pages.append("Window")
	return pages
