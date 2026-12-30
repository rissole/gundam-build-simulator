extends "res://tests/chest_base_hand_input_test.gd"
## The same for the bearers under the base's planks.

func run() -> void:
	pages = ["Plank bearers"]
	await super()

func named() -> String:return "CHEST_BASE_BEARERS_INPUT"
