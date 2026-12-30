extends "res://tests/chest_base_hand_input_test.gd"
## The same for the hand-built pages of the base's track, the rail screws and the wheel stops.

func run() -> void:
	pages = ["Rail screws","Wheel stops"]
	await super()

func named() -> String:return "CHEST_BASE_STOPS_INPUT"
