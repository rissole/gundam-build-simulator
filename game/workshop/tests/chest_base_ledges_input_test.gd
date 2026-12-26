extends "res://tests/chest_base_hand_input_test.gd"
## The same for the hand-built pages of the base's spine and ledges, from the spine nuts to the ledge pins.

func run() -> void:
	pages = ["Spine nuts","Ledge brackets","Ledge rails","T-nuts","Ledge pins"]
	await super()

func named() -> String:return "CHEST_BASE_LEDGES_INPUT"
