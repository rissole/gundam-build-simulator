extends "res://tests/chest_base_hand_input_test.gd"
## The same for the hand-built pages of the base's legs, from the pins of the feet to the tie rods.

func run() -> void:
	pages = ["Front feet","Foot bolts","Leg shoes","Leg wedges","Leg heads","Leg head bolts","Tie rods"]
	if not test_part("last"):pages=pages.slice(0,4)
	elif not test_part("first"):pages=pages.slice(4)
	await super()

func named() -> String:return "CHEST_BASE_LEGS_INPUT"
