extends "res://tests/chest_base_hand_input_test.gd"
## The same for the hand-built pages of the base's legs, from the pins of the feet to the tie rods.

func run() -> void:
	pages = ["Front feet","Foot bolts","Leg shoes","Leg wedges","Leg heads","Leg head bolts","Tie rods"]
	await super()

func named() -> String:return "CHEST_BASE_LEGS_INPUT"
