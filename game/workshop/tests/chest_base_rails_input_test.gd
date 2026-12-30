extends "res://tests/chest_base_hand_input_test.gd"
## The same for what holds the rails and stands beside them: their screws, the wheel stops, the plank bearers.

func run() -> void:
	pages = ["Rail screws","Wheel stops","Plank bearers"]
	await super()

func named() -> String:return "CHEST_BASE_RAILS_INPUT"
