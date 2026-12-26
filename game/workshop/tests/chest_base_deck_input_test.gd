extends "res://tests/chest_base_hand_input_test.gd"
## The same for the hand-built pages of the base's floor over the player's head, from the side floors to the kerb screws.

func run() -> void:
	pages = ["Side floors","Side floor screws","Rear floors","Step edge","Floor planks","Rear plank and kerb","Kerb screws"]
	await super()

func named() -> String:return "CHEST_BASE_DECK_INPUT"
