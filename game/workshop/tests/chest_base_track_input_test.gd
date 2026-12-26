extends "res://tests/chest_base_hand_input_test.gd"
## The same for the hand-built pages of the base's track, from the arms to the plank bearers.

func run() -> void:
	pages = ["Track arms","Gauge bars","Track rails","Rail screws","Wheel stops","Plank bearers"]
	await super()

func named() -> String:return "CHEST_BASE_TRACK_INPUT"
