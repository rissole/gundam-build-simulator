extends "res://tests/chest_beam_hoist_input_test.gd"
## Both back plates by the floor hoist: out of their rack and pushed against the shoulder beam on the chest from
## behind, by real input. The rest as in chest_beam_hoist_input_test.

func named() -> String:return "CHEST_BEAM_BACK_INPUT"
func pages() -> Array:
	var plates: Array=[]
	if test_part("first"):plates.append("First back plate")
	if test_part("second"):plates.append("Second back plate")
	return plates
