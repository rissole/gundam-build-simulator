extends "res://tests/chest_base_hand_input_test.gd"
## The same for the hand-built pages of the base's track, from the arms to the rails.

func run() -> void:
	pages = ["Track arms","Gauge bars","Track rails"]
	await super()

func named() -> String:return "CHEST_BASE_TRACK_INPUT"
