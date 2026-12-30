extends "res://tests/chest_neck_hand_input_test.gd"
## The rest of the neck box by hand and real input: dowels, screws, key and lock screw of the nest, the end plates' screws;
## saved. Supplied: the ring nut's winding (chest_ring_nut_input_test) and what the crane, the hoist and the trolley bring.

func named() -> String:return "CHEST_NEST_HAND_INPUT"
func mine() -> Array:
	var pages: Array=[]
	if test_part("flange"):pages.append_array(["Top plate","Flange"])
	if test_part("spoke"):pages.append_array(["Spoke","Ring nut"])
	if test_part("plates"):pages.append("End plates")
	return pages
