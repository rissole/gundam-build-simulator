extends "res://tests/chest_ribs_hand_input_test.gd"
## The chest's spine by hand, as chest_ribs_hand_input_test does its ribs: the foot's washers and screws, the rungs, the
## screws of both sides.

func run() -> void:
	from = "Spine foot";until = "Second column side"
	await super()

func named() -> String:return "CHEST_SPINE_HAND_INPUT"
