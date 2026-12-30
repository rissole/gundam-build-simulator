extends "res://tests/chest_ring_nut_input_test.gd"
## The neck's underside cover by real input, as the ring nut: pushed up by a hand it hangs in the bottom plate, a quarter
## turn from below shuts it, and until then its seal waits. The rest is supplied.

func named() -> String:return "CHEST_NECK_COVER_INPUT"

func run() -> void:
	nest="chest_neck";at_stage="chest_neck_walls";nut="CH-371__001";under=.001;asks="Turn the cover"
	# On the underside there is nothing to stand up for.
	page_command="shut";low_word="Hold E"
	await super()
